# Validation — review candidate v0.1.0

Automated tests were executed in Python 3.12.16 on Linux on 31 December 2026:
11 tests passed, zero failures/errors.

Covered: valid memory/PSI parsing; missing data; invalid memory and PSI;
frame summaries, budget boundary, invalid values, insufficient runs;
artifact hashing/matching/mismatching; and CLI exit codes.

Not covered: Windows/macOS or physical-device validation, raw trace extraction,
actual CI artifact provenance, large datasets under sustained device workloads,
independent reproduction, or real-world improvements.
