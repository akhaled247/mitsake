# M729 disposition: collection infrastructure failure; mechanism untested

**Date:** 2026-11-17. **Status:** INCOMPLETE / NO STRENGTH INFERENCE.

M729 did not test the registered playing-strength hypothesis. Three complete HASTY arms were collected (max-score, shared-T4, and hasty-T2; 30 games each). While the fourth HASTY arm (simming-T6) was partway through game 17, the collector raised `PermissionError: [WinError 5] Access is denied` during `os.replace` of the outer manifest heartbeat. The collector's exception handler stopped the supervised process tree. The partial panel has 16 logged games and no panel JSON. The four SIMMING arms never launched.

The durable manifest was reconciled to mark the worker `INTERRUPTED`, the four unstarted arms `RETIRED_NOT_STARTED`, and the collection `INCOMPLETE`. The collector PID and worker PID were absent at reconciliation; no Macondo process remained. The 753-byte partial panel log and all completed arm artifacts are preserved. The partial log spreads were not pooled or analyzed. Because a launched profile block failed and the confirmation protocol forbids replacements, **all reserved M729 seeds are retired**: HASTY 20296818-20296847 and SIMMING 20296848-20296877. No collection restart, seed replacement, paired strength analysis, or promotion is allowed.

- Collection manifest SHA-256 after reconciliation: `5368dca7f5d5cbb4ba671072c1556c4f87119ed43af49852c27f367378cf10ef`
- Seed-retirement record SHA-256: `04dd823ed3b5bdb0eff2b9a88a605d3278e666cd5e6daee72e134e9348e7b893`
- Completed arm panels: 3 ? 30 games, each panel and sidecar digests retained in the manifest.
- Interrupted arm: HASTY simming-T6; 16 game lines, no terminal JSON.
- Tier 1 and Tier 2 remain verified feasibility results only; they are not playing-strength evidence.

The error occurred while replacing the outer manifest, not in Macondo. A subsequent atomic write succeeded, so the failure appears transient, but the specific lock/access cause is unknown. The frozen collector has no bounded retry for `PermissionError` and aborts the active panel on any heartbeat persistence exception. Correct that operational failure mode and validate with a deterministic concurrent-reader/fault-injection harness before another expensive panel; retain append-only panel state and never reuse this seed frame.

The hypothesis (frozen M704 profile-conditioned stochastic depth-2 replies improve matched-profile spread) remains **unadjudicated**. M728 and M729 yielded no complete paired treatment cohort. No production defaults, champion, ladder rung, or EX-182 status changed.

## Recovery and reproduction

- One-shot command: `mitsake/.venv/Scripts/python.exe scripts/m729_collect.py` (do not run again).
- Reconciliation artifact: `M-729_interruption_reconciliation.json`.
- Preserve completed/partial panel artifacts under `bench-external/`; do not run `scripts/m729_analyze.py`.
- Exact seed disposition is `M-729_seed_retirement.json`.
