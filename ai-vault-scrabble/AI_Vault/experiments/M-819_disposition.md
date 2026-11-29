# M819 disposition: candidate support on M816 endgame states

**Status: exploratory mechanism diagnosis complete; no inference or promotion.** The cached Macondo actions are policy references, not exact best-move labels.

## Findings

All eight cached Macondo SIMMING actions were legal in the corresponding frozen M816 positions, and candidate ranking left every game state unchanged. Six of eight reference actions were already in Mitsake's `equity_score_union` top-12 support. The two unsupported references occurred exactly on the two states where M808/M809 bagless treatment disagreed with Macondo. In the full equity-score-union ordering those reference actions ranked 15th and 26th; the `candidates=24` union included both. The other six reference actions were already in top-12 support, so availability alone does not explain every search decision.

This partitions these eight disagreements descriptively: two had a root-support omission, while two were disagreements despite the reference action being available. The result does not establish that Macondo's choice was superior, that wider support improves strength, or that wider support is affordable. The audit reused M816 data by preregistration, invoked no Macondo executable, consumed no seed, and made no production change.

## Next experiment

Test the concrete mechanism on a fresh local cohort: compare the existing default-off bagless route with 12 versus 24 root candidates, under the same 6,000 ms decision cap, and obtain pinned Macondo SIMMING decisions on the same positions as a diagnostic reference. Register the full procedure before capture. Report action alignment, depth/fallback, wall, and CPU. A candidate support increase is useful only if it improves decisions enough to justify its extra screening cost; do not infer strength from eight policy matches.

## Reproduction

From `mitsake/` run `.\.venv\Scripts\python.exe scripts\m819_root_candidate_support_audit.py --preflight`, then without `--preflight`. Frozen inputs, ranking code, rows and hashes are in `external_runs/M819/`. Artifacts are write-once.
