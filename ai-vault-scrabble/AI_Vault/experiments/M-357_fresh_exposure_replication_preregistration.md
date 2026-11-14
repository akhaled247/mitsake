# M-357: Fresh candidate-board exposure replication — preregistration

**Date:** 2026-11-07. **Type:** independent descriptive replication on fresh games. No strategy intervention, model fitting, strength claim, or production change.

## Rationale and hypothesis

M-355 found public-rack mean opponent best-score exposure correlated with the next Macondo raw placement score, but failed its conjunctive Pareto-dominance gate. M-356 found a positive partial rank association after adjusting for phase, chosen equity, legal-action count, and total decision time, but reused the same 20 M-352 games. Before exploring an exposure-aware move policy, test whether the predictive association replicates on a new cohort.

**H1:** On independent M-357 games, a selected move's public-uniform mean opponent maximum raw score is positively associated with Macondo's next raw placement score.

**Falsification:** The game-cluster bootstrap 95% CI lower endpoint for this association is at or below zero, or the data/integrity checks fail.

## Frozen collection

- Fresh seeds `20266299-20266318`, 20 complete games, balanced seat schedule, serial execution.
- Same collection baseline as M-352: Macondo `macondo-simming`, NWL23, Rust, depth 2, 6,000ms rollout cap, 12 `equity_score_union` candidates, 48 trials, uniform rack model, max-score replies, legacy utility/transition, spread objective, exact-endgame threshold 6, score-sacrifice guard.
- Log public turn actions and only Mitsake's acting rack on its own turns. Do not log Macondo racks, hidden particles, or bag order.
- Four-hour wall cap; no retries, substitutions, or reruns. Any-start consumes the seed block. Record exact commands, hashes, statuses, timing, and all raw traces.

## Frozen analysis

Apply M-355's candidate-board procedure unchanged to every search-seat play with a following Macondo `play` row:

1. Reconstruct the public board, Mitsake rack, and unseen multiset. Require the public count invariant.
2. Rebuild native and Python `equity_score_union` rankings, truncate each to the first 12, require exact ordered parity. Validate the selected move from the trace; append it as a labeled thirteenth comparison action only when outside the root pool.
3. Draw eight deterministic public-consistent opponent racks without replacement using the M-355 SHA-256 seed rule and common racks across counterfactual boards. Do not condition samples on following Macondo tiles.
4. For each nonterminal comparison action, compute the opponent's maximum raw legal score in each sampled rack. Validate the next observed Macondo raw placement score from its public board delta; preserve terminal settled score delta separately.
5. Primary statistic: Spearman correlation between the selected action's mean exposure and next Macondo raw placement score, with a 10,000-replicate game-cluster percentile bootstrap 95% CI. The replication signal passes only if the lower endpoint is above zero.

Report eligible/evaluated counts, games, candidate parity, root coverage, legal-action counts, robust-dominance fraction and CI (descriptive only), exposure/reply correlation and CI, frozen phase strata, runtime/cap, score conventions, and hashes. Do not fit or tune an exposure coefficient. Do not replace the replication threshold after seeing results.

## Resource and integrity gates

Require 20/20 complete games, valid own-rack privacy, no hidden-rack fields, exact unseen counts, all eligible positions evaluated, exact 12-action parity, all eight rack worlds, valid selected and observed reply scores, zero row errors, and no four-hour cap. A failure makes the collection/analysis incomplete; no partial inference. No treatment/control arm is run. No champion, defaults, or promotion court changes.

## Reproduction

From `mitsake/`:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:PYTHONUNBUFFERED='1'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id M-357 --macondo-opponent macondo-simming --base-seed 20266299 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --search-opponent-rack-model uniform --search-reply-eval max_score --search-rollout-utility legacy --search-depth2-objective spread --search-depth2-transition legacy --search-exact-endgame-tile-threshold 6 --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --include-search-rack-in-turns --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-357_fresh_exposure_replication_20266299_20games.json
```

Then run `scripts/m357_fresh_exposure_replication.py` on that exact trace with the output JSON path in `AI_Vault/experiments/`.
