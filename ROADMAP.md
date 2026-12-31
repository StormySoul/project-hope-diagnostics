# Suggested 90-day toolkit roadmap

This is a proposal. A preliminary offline validation using archived device
records is already documented in [ARCHIVED_DEVICE_VALIDATION.md](ARCHIVED_DEVICE_VALIDATION.md).
Fresh live-device capture and repeated comparisons remain future work.

| Period | Task | Acceptance evidence |
|---|---|---|
| Days 1–15 | Maintainer review, select license, release v0.1.0 if authorized; test real meminfo/PSI capture on permitted hardware | Review record, successful tests and one sanitized sample (missing PSI explicitly recorded if needed) |
| Days 16–30 | Document a repeatable frame-duration extraction method; add supported trace parser | Fixture-based tests including malformed and incomplete traces |
| Days 31–60 | Execute controlled baseline/candidate comparisons on supported hardware with at least three valid runs each | Sanitized run records, median/range and failure log |
| Days 61–90 | Improve artifact provenance checks, documentation and reproducibility | Independent expected artifact record, test summary, release notes and limitations |

Equipment and compute support would enable real-device experiments; no
device access or performance outcome is assumed. Keep original repositories
and sensitive evidence private. Do not publish any sample that reveals
personal identifiers or secrets.
