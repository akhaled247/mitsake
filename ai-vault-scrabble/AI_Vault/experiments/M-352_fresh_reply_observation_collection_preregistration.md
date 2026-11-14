# M-352: Fresh live reply-observation collection preregistration

**Date:** 2026-11-07. **Purpose:** collect public action traces plus Mitsake's own acting rack for a later offline opponent-model study. This is not a treatment, strength panel, or promotion test.

## Hypothesis and rationale

M-350 found sizable max-score/max-static-equity mismatch on the reused M-310 cohort. M-351 found no disjoint archived trace with the required next-turn Mitsake rack observations. A fresh, independent cohort can determine whether a more expressive action-choice model has stable held-out predictive value beyond the frozen M-314 normalized static-equity softmax. This collection itself tests no model or strength claim.

## Locked collection

- Use the M-310 live-reply court unchanged: `macondo-simming`, NWL23, Rust depth 2, 6,000ms search cap, 12 `equity_score_union` candidates, 48 trials, uniform rack model, spread objective, max-score reply, legacy utility/transition, exact-endgame threshold 6.
- Use the existing harness option `--include-search-rack-in-turns`, which emits the acting Mitsake rack only on Mitsake search-seat turns. Never log Macondo's rack, hidden particles, or bag order.
- Initial reservation `20266259-20266278` was attempted on 2026-11-07 but failed at the first move before a game record: the Python bridge was newer than the installed native extension (63 arguments passed, maximum 61). Under the any-start rule, `20266259` is consumed; retire `20266260-20266278` unused and do not recycle. The mismatch was repaired by rebuilding and installing the release wheel into the exact preregistered Python environment; the loaded native signature now includes all 63 arguments.
- Replacement: run 20 games serially on fresh seeds `20266279-20266298`, with the harness's deterministic balanced seat schedule. Any-start consumes a seed; no reruns or substitutions. Four-hour wall cap; abort and retain partial artifacts if exceeded.
- Record the exact command, source hashes, environment, per-game status, and raw turn JSONL. Do not begin any candidate model fit during collection.

## Files and command

The failed initial attempt left an empty trace at `M-352_live_collection_20266259.jsonl`; preserve it. Replacement raw turns: `ai-vault-scrabble/AI_Vault/experiments/traces/M-352_live_collection_replacement_20266279.jsonl`.
Replacement panel summary: `ai-vault-scrabble/AI_Vault/experiments/bench-external/M-352_live_collection_replacement_20266279_20games.json`.

From `mitsake/`:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:PYTHONUNBUFFERED='1'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id M-352 --macondo-opponent macondo-simming --base-seed 20266279 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --search-opponent-rack-model uniform --search-reply-eval max_score --search-rollout-utility legacy --search-depth2-objective spread --search-depth2-transition legacy --search-exact-endgame-tile-threshold 6 --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --include-search-rack-in-turns --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-352_live_collection_replacement_20266279_20games.json
```

## Analysis separation

After collection, preregister a separate M-353 analysis before fitting. Freeze a deterministic game-level training/evaluation partition (15 train, 5 held-out) and compare the frozen M-314 baseline with a preregistered mixture-choice model. Score held-out game-cluster log loss and calibration only. Do not use M-352 evaluation rows for parameter selection, do not access hidden Macondo racks, and make no strength claim. Any strength intervention requires separate fresh seed registration and matched-compute Macondo testing. Next fresh strength seed after the replacement observation block: `20266299`.

## Resource and integrity conditions

No tests or other panel runs concurrently. Require all games and output rows accounted for, balanced seats as expected, valid NWL23 raw artifacts, and search-rack fields only on Mitsake's own acting turns. If collection is incomplete or the telemetry violates the private-information boundary, retain artifacts and do not run the model screen. No production defaults or champion registry changes.

## Final disposition (2026-11-07)

Replacement collection completed on `20266279-20266298`: 20/20 games, zero truncations, 3,941.4 seconds total. Integrity passed for 456 trace rows and 225 search turns; all unseen-multiset checks passed and there were zero privacy violations. The initial block's seed `20266259` was consumed by a stale native extension; `20266260-20266278` were retired. Full details: [`M-352 results`](M-352_fresh_reply_observation_collection_results.md). Panel score is descriptive only. Next strength seed is `20266299`.
