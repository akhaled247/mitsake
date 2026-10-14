# EX-026 results — decision component replay

Recorded 2026-10-13. Mechanism study. No strength claim. No champion change. EX-021 is cross-referenced and was not rewritten.

## Reproduction

**Exact.** Native replay of seed base 20261120 matched all 117 recorded rows (`ply`, `search`, `heuristic`, `equity1`, `exact`, `override`). Mismatches: 0. Four games ended `playout` with 31, 30, 27, and 29 rows.

The EX-021 JSON has notations and seeds, not boards. The boards were rebuilt by the same seating and agent lifetimes as `scripts/ex021_disagreement_audit.py`. Hidden racks were not a search input.

| Count | Value |
| --- | --- |
| Decisions compared | 117 |
| Rollout decisions | 109 |
| Exact-endgame decisions | 8 |
| Candidates traced | 654 (6 on every rollout) |
| Overrides | 65 |
| Override rate | 0.596 (65/109), same as EX-021 |

Wall 312.2 s, of which the shared-rack rescore was 101.9 s. Backend for this table: native. Artifact: `EX-026_decision_component_replay_2026-10-13.json`.

## Formula

Champion trial value is `score - reply_score + leave`. Exposure is in equity and not in that value. Tie-break is strict `>`. `rollout_index` matched `selected_index` on every rollout (floor off).

Mean component delta on the 65 overrides, chosen minus equity-best:

| Component | Mean delta |
| --- | --- |
| Immediate score | −3.15 |
| Leave | −0.08 |
| Exposure | +0.14 |
| Mean reply | −15.82 |
| Mean utility | +12.58 |

## Questions

1. The chosen move predicted a lower opponent reply on **65/65** overrides.
2. That reduction was strictly larger than the score-plus-leave sacrifice on **64/65** overrides, and on **56/57** overrides that actually sacrificed score plus leave. The exception is game 0 ply 1 (`I7 DEX 40` vs `I7 VEX 44`): sacrifice 4, reply reduction 4, utility lead `8.88e-16`. That is a float tie, not a separate objective.
3. On the equity candidate's own racks, the override remained on **37/65** (0.569). It disappeared on 28/65. Shared-rack override rate **0.413** versus independent **0.596**. Selected notation changed on **60/109** rollout decisions (0.550).
4. Early override rate 0.710 (22/31), mid 0.739 (34/46), late 0.281 (9/32). Lower-reply rate was 1.0 in every bin. Exposure delta was 0 on 60 overrides and nonzero on 5. No bin clears the locked claim rule (at least 15 overrides and a rate at least 0.15 from 0.596). Late is descriptive only.
5. Removing the reply term returns the equity move on **62/65** independent overrides. The other three do not fall back to equity: game 0 ply 8 and game 2 ply 9 pick a third candidate, and both return to equity when the racks are shared; game 3 ply 24 (`2M HIP 27` vs `14I UH 26`) still prefers the search move on score plus leave, and the shared racks keep it. On the 37 overrides that survive identical racks, the shared reply is lower and the reduction exceeds the sacrifice on **37/37**. Paired trials match that shared mean winner on **162/260** trials (0.623). `drop_exposure` matches the champion pick except the same 1e-16 tie.

A fresh diagnostic seed was not an arm. It would change the sample and the sharing pattern together. `diagnostic_shared_trial_racks` is tested and was not used for these rates.

## Decision

Both locked gates trip. They describe different slices.

- **HY-026:** on identical racks, every override that remains is a max-score reply advantage larger than the score-plus-leave sacrifice (37/37, gate was 70%).
- **HY-027:** sharing those racks changes rankings (override rate down 0.183; notation changes on 55% of rollout decisions).

Neither gate adopts a policy. Defaults stay depth 1, `legacy`, `max_score`, floor off, flip off (D-026). Ablations are not candidate policies.

## Python backend

Unset `SCRABBLE_NATIVE` also reproduced all 117 EX-021 rows (0 mismatches). The 109 rollout records match the native file once `shared_seconds` is removed. Same override counts, same component means, same ablation counts. Wall 845.2 s versus native 312.2 s. Shared-rack rescore 295.3 s versus 101.9 s. Artifact: `EX-026_decision_component_replay_2026-10-13_python.json`.

Pytest: both backends 188 passed, 2 skipped, exit 0. Native suite 85.95 s. No choice difference between backends on this sample.
