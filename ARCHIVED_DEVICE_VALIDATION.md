# Archived device-data validation — HOPE Diagnostics v0.1.0

**Review date:** 31 December 2026  
**Status:** Passed offline validation on selected archived device records; not a fresh hardware session.

The unchanged v0.1.0 CLI was executed locally with normalized inputs derived from existing Project HOPE research captures. These are not synthetic demonstration results. Records are operator-supplied; no independent device or capture-origin verification was performed. The original source records, individual frame timestamps, raw logs, private links and checksums remain withheld.

## Memory analysis

| Archive | MemTotal (KiB) | MemAvailable (KiB) | Available (%) | SwapTotal (KiB) | SwapFree (KiB) | Swap used (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| A (Stage 39) | 5,764,488 | 830,680 | 14.410 | 5,242,876 | 2,318,116 | 2,924,760 |
| B (Stage 11) | 5,733,964 | 848,896 | 14.805 | 5,242,876 | 3,164,812 | 2,078,064 |
| C (v0.7.1 pre-workload) | Unknown | 1,007,580 | Unknown | Unknown | 3,965,436 | Unknown |

The four named meminfo values were extracted verbatim when present. For C, missing totals correctly remained unknown; no other capture was used to impute them. Available percent and swap used matched independent arithmetic for A and B. These distinct snapshots are not paired baseline/candidate memory experiments. Real memory PSI values and swap backing were not verified in the selected captures.

## Frame timing comparison

Three workloads from Stage 82 (v0.7.0) and Stage 83 (v0.7.1) were selected. One archived Android frame-statistics capture exists per version and workload in this analysis. Workloads are anonymized and treated separately. All 720 rows (120 per capture) passed normalization checks: Flags = 0, valid positive IntendedVsync and FrameCompleted timestamps, end greater than start, no duplicate timeline/time pair within the capture. Duration = (FrameCompleted − IntendedVsync) / 1,000,000 milliseconds. A separate offline transformation created the normalized CSV; this is not a built-in raw-trace parser. The original timestamps and rows are private.

| Workload | Frames per version | Median ms v0.7.0 → v0.7.1 | p95 ms v0.7.0 → v0.7.1 | Frames >16.67 ms v0.7.0 → v0.7.1 |
|---|---:|---:|---:|---:|
| A | 120 | 5.863 → 5.449 | 6.564 → 8.049 | 0 → 0 |
| B | 120 | 6.739 → 6.694 | 13.631 → 10.146 | 3 → 0 |
| C | 120 | 4.969 → 6.741 | 17.890 → 11.929 | 8 → 3 |

All frame counts, medians, nearest-rank p95s and over-budget counts matched separate arithmetic checks. The fixed 16.67 ms threshold is a comparison proxy, not an assertion of refresh rate or a measured missed-vsync count. The observed changes are mixed: A had a higher p95, C had a higher median, and B showed a lower p95 and fewer over-budget rows. Workload conditions, sampling history and repeatability are not independently established. One capture per condition does not meet the three-run target; no overall performance or bug-fix claim is warranted.

## Artifact integrity

The archived v0.7.1 build metadata text file was checked against its separately recorded entry in the same archived build's checksum manifest. Both SHA-256 and size matched (823 bytes); CLI returned MATCH. This confirms integrity of that metadata file against the provided record, not of the actual kernel binary, the entire artifact ZIP, or the independent authenticity of the manifest. Binary validation remains pending.

## Validation disposition

| Check | Result |
|---|---|
| Archived full memory inputs and arithmetic | PASS (2 captures) |
| Archived partial memory input; unknown values preserved | PASS (1 capture) |
| Normalized archived frame durations and arithmetic | PASS (720 frame records, six captures) |
| Archived build metadata integrity | PASS |
| Physical-device live collection, actual PSI, raw trace importer, binary artifact integrity and matched repeated runtime testing | NOT VERIFIED |

This validates selected toolkit processing functions on historical real-device inputs, not kernel runtime safety or overall device performance. Examples shipped in the repository are still synthetic. No device or source file was changed. No raw private evidence is included in this report.
