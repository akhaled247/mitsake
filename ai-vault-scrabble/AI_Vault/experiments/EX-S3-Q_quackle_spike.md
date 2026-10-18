# S3-Quackle spike — outcome

**Date:** 2026-10-18  
**Decision:** **D-S3-Q** (blocked install)

## Attempt

- Checked repo `.tools/` — **Macondo v0.13.8 present**; **no Quackle binary** vendored.
- Upstream pin documented in `docs/plan/benchmark-opponents.md` (`35e11bb21a3b`).

## Blocker

Fair **ENABLE** panel requires lexicon parity investigation (Quackle tree ships Collins/NASPA assets). No automated CGP harness exists in-repo (unlike Macondo `ex043_macondo_panel.py`).

## Outcome

**HALT** Quackle strength path for S3. Deliverable = this note + opponents doc update. Revisit with dedicated `EX-###` after ENABLE-fair protocol is specified.

## Cross-discipline note

Comparing bots across lexicons is **not** a zero-sum game — outcome is undefined (different action spaces). Like evaluating chess engines on different rule sets.
