# Changelog

## 0.1.0 (unreleased)

First release: a Claude Code plugin of four thin skills for playful and professional UI motion in React apps with a FastAPI back end. Built against the research report in `SPEC_LOCK.md`; `docs/TRACEABILITY.md` maps every requirement to a file, a test and a status.

- **Skills:** `playful-ui`, `professional-microinteractions`, `website-easter-eggs` and `fastapi-milestones`.
- **Repository:** LICENSE (MIT), VERSION, `SPEC_LOCK.md` (verbatim research report with its sha256), `SOURCES.md` and `THIRD_PARTY_NOTICES.md` (each upstream licence and where it was read), `docs/TRACEABILITY.md`.
- **Tests:** `scripts/tests/test_spec_lock.py` checks the SPEC_LOCK body byte for byte against its sha256; `scripts/tests/test_traceability.py` checks that every requirement has exactly one row with an owner, file, anchor, test and status.
