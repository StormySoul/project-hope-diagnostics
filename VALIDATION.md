# Validation — review candidate v0.1.0

Automated tests were executed in Python 3.12.16 on Linux on 31 December 2026:
11 tests passed, zero failures/errors.

Covered: valid memory/PSI parsing; missing data; invalid memory and PSI;
frame summaries, budget boundary, invalid values, insufficient runs;
artifact hashing/matching/mismatching; and CLI exit codes.

## Archived real-device data validation

An additional offline check processed two complete and one partial memory
capture, 720 normalized historical frame records in six captures, and one
archived build metadata file whose hash and size matched its recorded manifest.
The separate report is [ARCHIVED_DEVICE_VALIDATION.md](ARCHIVED_DEVICE_VALIDATION.md).
These validations do not imply independent or fresh live-device tests.

Not covered: Windows/macOS execution, live device capture, real PSI, built-in raw
trace extraction, kernel binary integrity or independent CI provenance,
matched repeated runtime testing, independent reproduction, or real-world
improvement claims.
