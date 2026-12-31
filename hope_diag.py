#!/usr/bin/env python3
"""HOPE Diagnostics: offline, read-only analysis of local inputs."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import sys

VERSION = "0.1.0"
MEM_FIELDS = ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree")

def finite(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Non-finite numeric value")
    return result

def memory(path, psi_path=None):
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        key = line.split(":", 1)[0]
        if key in MEM_FIELDS:
            m = re.fullmatch(r"(\w+):\s*(\d+)\s+kB\s*", line)
            if not m or key in values:
                raise ValueError(f"Malformed or duplicate meminfo field: {key}")
            values[key] = int(m[2])
    total, available, swap, free = (values.get(k) for k in MEM_FIELDS)
    if total is not None and total <= 0:
        raise ValueError("MemTotal must be positive")
    if total is not None and available is not None and available > total:
        raise ValueError("MemAvailable exceeds MemTotal")
    if swap is not None and free is not None and free > swap:
        raise ValueError("SwapFree exceeds SwapTotal")
    psi = {}
    if psi_path is not None:
        for line in Path(psi_path).read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if not parts or parts[0] not in ("some", "full"):
                continue
            if parts[0] in psi:
                raise ValueError("Duplicate PSI category")
            fields = dict(part.split("=", 1) for part in parts[1:])
            row = {}
            for k in ("avg10", "avg60", "avg300"):
                v = finite(fields[k])
                if not 0 <= v <= 100:
                    raise ValueError("PSI percentage out of range")
                row[k] = v
            row["total_us"] = int(fields["total"])
            if row["total_us"] < 0:
                raise ValueError("Negative PSI total")
            psi[parts[0]] = row
        if not psi:
            raise ValueError("No recognized PSI categories")
    return {
        "meminfo_kib": {k: values.get(k) for k in MEM_FIELDS},
        "missing_fields": [k for k in MEM_FIELDS if k not in values],
        "available_percent": round(100 * available / total, 3) if total and available is not None else None,
        "swap_used_kib": swap - free if swap is not None and free is not None else None,
        "psi": psi or None,
        "limitations": ["Snapshot only; logical swap is not physical RAM.",
                        "Swap backing and cause of memory pressure are not inferred.",
                        "PSI absent or unmeasured is not evidence of zero pressure."],
    }

def percentile_nearest_rank(values, percentile):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(percentile / 100 * len(ordered)) - 1)]

def frame_metrics(values, budget):
    if not values:
        raise ValueError("No valid frame durations")
    return {"frames": len(values), "median_ms": round(statistics.median(values), 3),
            "p95_ms": round(percentile_nearest_rank(values, 95), 3),
            "maximum_ms": round(max(values), 3),
            "over_budget_count": sum(v > budget for v in values),
            "over_budget_percent": round(100 * sum(v > budget for v in values) / len(values), 3)}

def load_frames(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["condition", "run_id", "frame_duration_ms"]:
            raise ValueError("Expected CSV header: condition,run_id,frame_duration_ms")
        groups = {}
        for line_no, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed frame CSV row {line_no}")
            condition, run_id = row["condition"].strip(), row["run_id"].strip()
            if not condition or not run_id:
                raise ValueError(f"Empty condition/run_id on row {line_no}")
            duration = finite(row["frame_duration_ms"])
            if duration <= 0:
                raise ValueError(f"Duration must be positive on row {line_no}")
            groups.setdefault(condition, {}).setdefault(run_id, []).append(duration)
    if not groups:
        raise ValueError("No frame data")
    return groups

def frames(path, budget):
    if not math.isfinite(budget) or budget <= 0:
        raise ValueError("Frame budget must be positive and finite")
    output = {}
    for condition, runs in load_frames(path).items():
        details = {rid: frame_metrics(vals, budget) for rid, vals in runs.items()}
        metrics = {}
        for key in ("median_ms", "p95_ms", "over_budget_percent"):
            vs = [d[key] for d in details.values()]
            metrics[key] = {"median": round(statistics.median(vs), 3), "min": min(vs), "max": max(vs)}
        output[condition] = {"run_count": len(runs), "runs": details,
                             "across_runs": metrics, "three_run_target_met": len(runs) >= 3}
    comparison = None
    if set(output) == {"baseline", "candidate"}:
        comparison = {}
        for key in ("median_ms", "p95_ms", "over_budget_percent"):
            comparison[key] = round(output["candidate"]["across_runs"][key]["median"] -
                                    output["baseline"]["across_runs"][key]["median"], 3)
    return {"budget_ms": budget, "conditions": output,
            "candidate_minus_baseline": comparison,
            "limitations": ["Input durations must use the same measurement method and matched workloads.",
                            "Over-budget frame-duration proxy is not Android's actual missed-vsync rate.",
                            "Per-run p95 uses nearest rank; across-run median weights each run equally.",
                            "No automatic pass/fail or causal attribution; sample counts and missing runs matter."]}

def artifact(path, expected_sha=None, expected_size=None):
    if expected_sha is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha):
        raise ValueError("Expected SHA-256 must be exactly 64 hexadecimal characters")
    if expected_size is not None and expected_size < 0:
        raise ValueError("Expected size must be nonnegative")
    digest = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    actual = digest.hexdigest()
    checks = {
        "sha256_match": actual == expected_sha.lower() if expected_sha is not None else None,
        "size_match": size == expected_size if expected_size is not None else None,
    }
    supplied = [v for v in checks.values() if v is not None]
    status = "MATCH" if supplied and all(supplied) else "MISMATCH" if supplied else "UNVERIFIED"
    return {"sha256": actual, "size_bytes": size, "checks": checks, "status": status,
            "limitations": ["Only byte integrity against supplied expectations is checked.",
                            "A match does not establish trusted provenance, successful compilation or runtime safety."]}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("memory", help="Analyze a saved meminfo snapshot and optional PSI data")
    p.add_argument("meminfo")
    p.add_argument("--psi")
    p = sub.add_parser("frames", help="Summarize and compare recorded frame durations")
    p.add_argument("csv")
    p.add_argument("--budget-ms", type=float, required=True)
    p = sub.add_parser("artifact", help="Hash a local build artifact; optionally compare expected values")
    p.add_argument("file")
    p.add_argument("--sha256")
    p.add_argument("--size", type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == "memory":
            result = memory(args.meminfo, args.psi)
        elif args.command == "frames":
            result = frames(args.csv, args.budget_ms)
        else:
            result = artifact(args.file, args.sha256, args.size)
        print(json.dumps({"tool_version": VERSION, "analysis": args.command, **result}, indent=2, sort_keys=True))
        return 1 if result.get("status") == "MISMATCH" else 0
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        print(f"HOPE Diagnostics: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
