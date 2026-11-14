# M533 preregistration: CGO-enabled inference-budget replication

**Date:** 2026-11-13. **Class:** fixed-position helper feasibility only; no strength inference.

## Hypothesis

M532's nine budgeted calls narrowly exceeded its registered 3.000s process-wall criterion using a CGO-disabled helper. A CGO-enabled build may remove enough runtime overhead for the same deterministic leaf budgets (50, 100, 200) to meet that already fixed threshold. This only diagnoses build-mode sensitivity on one previously used public position; it cannot establish latency tails or playing strength.

## Frozen procedure

- Use the exact M532 fixed CGP (SHA-256 `cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e`), one thread, fixed helper seed, 3.0s move context, 15s per-call timeout, and three repeats for budgets 0, 50, 100, 200. The no-budget group is control only.
- Use the isolated v0.13.9 helper, unchanged source from M532, freshly built with `CGO_ENABLED=1` and the installed MSYS2 UCRT64 GCC. Run groups sequentially through the identical M532 runner logic. No retries or code changes.
- Primary gate repeats M532 unchanged: all nine budgeted calls return within 3.000s and each budget group has at least 2/3 action agreement. Process wall includes startup. Report every outcome; no threshold changes.
- This is a diagnostic replication on a reused fixed state, not an independent sample and not a competitive game. Do not reserve or consume benchmark seeds; do not infer Macondo ranking, strength, or promotion.

## Falsification

The build-mode explanation is not supported if any budgeted call exceeds 3.000s or a budget group lacks 2/3 action agreement. Even a pass authorizes only a later fresh-position latency-tail pilot, not a strength panel.
