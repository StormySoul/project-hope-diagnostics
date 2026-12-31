# HOPE Diagnostics — experimental v0.1.0

Read-only, offline analysis of Android/Linux diagnostic records, inspired by
Project HOPE's published research methodology:
https://github.com/StormySoul/project-hope-public

This is a new, AI-assisted prototype prepared for maintainer review. It contains
no original kernel source, private logs, device identifiers or financial data.
Selected archived real-device records have been processed offline: memory, frame
timing and build-metadata integrity checks. No fresh on-device session or
independent capture verification was performed. See [archived device-data
validation](ARCHIVED_DEVICE_VALIDATION.md). Example files remain entirely
synthetic; example results are demonstrations, not HOPE benchmarks.

## What it does

| Command | Input | Result |
|---|---|---|
| memory | Linux/Android meminfo text; optional memory PSI text | Available-memory percentage, logical swap used, PSI averages, missing data |
| frames | Normalized frame duration CSV | Median, p95, maximum and over-budget count per run; median and range across runs; baseline/candidate differences |
| artifact | Local file, optional expected SHA-256 and byte size | Streaming SHA-256, size, expected-value match or mismatch |

## Requirements

Python 3.10 or newer (tested with Python 3.12). Standard library only; no
packages, API keys, paid accounts, network requests or device changes.
Works from a terminal on Windows, Linux or macOS with Python installed.
Only the Linux test environment has been exercised in this version.

## Try it with synthetic inputs

From the extracted toolkit directory:

```sh
python hope_diag.py --help
python hope_diag.py memory examples/meminfo.txt --psi examples/psi-memory.txt
python hope_diag.py frames examples/frames.csv --budget-ms 16.67
python hope_diag.py artifact examples/demo-artifact.txt
python -m unittest discover -s tests -v
```

On systems where the Python command is `python3`, substitute `python3`.

JSON results go to standard output. Redirect them to a local file if useful;
no files are written by the tool itself, and no data is transmitted.
The artifact command without expected values returns UNVERIFIED. To compare
with a trusted, separately recorded expected hash, supply the 64-character
hex digest using `--sha256`. A byte count can be supplied via `--size`.
Exit code 0 means analysis completed, 1 means artifact mismatch, 2 means
invalid or unreadable input. A successful exit is not proof of device safety.

## Use with real records

### Memory

On an Android device you are authorized to test, and with ADB already installed
and connected, you may capture readable diagnostics without modifying device settings:

```sh
adb shell cat /proc/meminfo > meminfo.txt
adb shell cat /proc/pressure/memory > psi-memory.txt
python hope_diag.py memory meminfo.txt --psi psi-memory.txt
```

If PSI is unsupported or access is denied, omit the PSI argument rather than
treating missing measurements as zero. On Windows PowerShell, ensure any
captured file is saved in UTF-8 (or use cmd for redirection). No privilege
escalation is required by this toolkit. It does not install or configure ADB.

Meminfo values are expressed in KiB (the kernel reports these as kB).
The available-memory percentage is MemAvailable divided by MemTotal; swap
used is SwapTotal minus SwapFree. Neither value proves which processes or
workloads caused pressure. The PSI totals are cumulative microseconds and the
averages are percentages over the reported windows; comparable sampling
requires the same observation window and device state.

### Frame timing

Prepare a CSV of already measured frame durations with the exact header:

```csv
condition,run_id,frame_duration_ms
baseline,01,12.4
baseline,01,18.2
candidate,01,13.1
```

Use `baseline` and `candidate` as the condition names to obtain comparison
deltas. Each run should have the same workload and observation window.
Choose a frame-duration budget appropriate for the test (for example,
16.67 ms for an approximate 60 Hz budget). The tool counts duration strictly
greater than this threshold; it does not determine actual missed vertical
sync events. It does not directly import raw Android gfxinfo, Perfetto or
SurfaceFlinger traces in this version. Document how you measured and extracted
the frame durations, and do not combine unlike timing definitions.

The p95 uses the nearest-rank method. Each run contributes equally to the
across-run median and range. Candidate-minus-baseline deltas are in milliseconds
for timing and percentage points for over-budget percentage. The three-run
target is a count check, not a guarantee of matched conditions.

### Artifact integrity

Supply an expected hash from a separately authenticated CI or release record.
Keep the source commit, toolchain, configuration and expected hash in an
independent record. This tool only measures byte integrity; anyone can create
a matching digest for an untrusted artifact. It does not check GitHub Actions,
validate signatures or inspect kernel binaries.

## Research safeguards

- Use matched warm-up, thermal, power, network and workload conditions.
- Aim for at least three valid comparable runs per condition. Preserve failures.
- Missing data stays unknown, rather than becoming a fabricated pass.
- Review inputs and JSON before sharing; labels can contain identifying data.
- Do not publish unreviewed logs, device details, tokens or private source paths.
- Do not interpret a single timing delta, PSI snapshot or hash match as proof
  of a bug fix, improvement or independent replication.

## Release status

This is a publicly available experimental prototype (v0.1.0), not a production-ready tool. The standalone toolkit is licensed
under the [MIT License](LICENSE) with maintainer approval, to the extent rights
in the new material apply. No license for upstream kernel code, private
research archives or third-party materials is implied. The toolkit does not
embed or redistribute upstream kernel code.

See [ROADMAP.md](ROADMAP.md), [VALIDATION.md](VALIDATION.md) and
[examples/README.md](examples/README.md). A sponsor-facing release should
include the limitations alongside any measured results.
