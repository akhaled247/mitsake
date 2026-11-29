# M833 disposition: synthetic allocator did not transfer to the captured root mix

**Date:** 2026-11-22. **Primary family:** Compute allocation, sampling, and metareasoning. **Status:** registered fresh-root transfer gate failed. No competitive strength inference.

## Integrity and execution

The first attempt stopped before evaluator values because it assumed all roots retained two unseen blanks. Amendment01 correctly made the active blank strata root-specific. A second runner then computed one root's native value matrix but failed before estimator scoring due to a missing M831 helper; that root and its whole seed frame were retired without inspecting or persisting comparative metrics. Amendment02 records that API failure. A new frozen runner then captured six fresh roots from seeds 8330201-8330215 and completed all checks.

The completed run used local NWL23, the parity-checked legal top-12 M736 depth-two kernel, three independent 64-world estimator replicates per arm/root, and a separate 256-world noisy reference per root. All six roots passed legal support, public unseen accounting, finite matrix, and immutability checks. Root-specific active-stratum probabilities and fixed/adaptive world budgets were valid. The small-bag brute-force and deterministic adaptive replay preflight passed. All 6 root progress records and the post-run hashes validate. Runtime was 158.47 seconds of 500 seconds.

## Results

| Measure | Outcome | Gate |
| --- | --- | --- |
| Aggregate held-out centered contrast-MSE reduction | **0.239%** | Missed 10% minimum |
| Roots with lower adaptive MSE | **1/6** | Missed 4/6 minimum |
| Roots with worse adaptive reference regret | **0/6** | Passed <=2/6 |
| Paired root-bootstrap interval for fixed-minus-adaptive MSE | **[0.00000, 0.02265]** | Diagnostic interval includes no gain |

Four of six roots had only the zero-blank-count stratum active, so adaptive and fixed policies were necessarily identical there. The remaining two roots had one unseen blank and active strata `{0,1}`; none of the six retained both unseen blanks. The observed MSE reduction was concentrated in one of those two roots, while reference regret was unchanged on average.

## Scientific disposition

The frozen general fresh-root gate failed. This does not establish that the variance proxy is harmful: it was neutral where only one stratum existed, and the captured late-draw cohort rarely retained blank-count support. It does show that M832's large synthetic gain does not transfer to this registered low-bag root mix at the tested budget. Close this exact general-cohort claim; do not tune the bonus or reuse these roots/worlds.

The principal anomaly is support/phase mismatch. M832's synthetic model had three active strata, while all M833 roots had at most two and four had one. A new opening-only test may be informative because public unseen racks at the first turn often retain both blanks. It must be independently preregistered and reported as an opening-regime diagnostic, not as general strength evidence.

No Macondo, cloud asset transfer, competitive seed, engine integration, champion/default change, or playing-strength claim occurred. All licensed data remained local.

## Reproduction

Attempt history and checksums: `M-833_attempt01_manifest.json`, `M-833_attempt02_manifest.json`, and `M-833_manifest_v03.json`. The final run command was `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m833_adaptive_strata_fresh_root_v03.py`. The result JSON's free-text amendment pointer says amendment01 by mistake; `M-833_postrun_correction01.md` records that the frozen code and manifest show amendment02 was used. Do not alter the archived result artifact.
