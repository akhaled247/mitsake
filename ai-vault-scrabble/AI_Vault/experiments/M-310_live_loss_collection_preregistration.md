---
title: M-310 live loss-data collection preregistration
agent_load: optional
---

# M-310: live loss-data collection design

**Date:** 2026-11-06. **Purpose:** observational data and model-based candidate comparisons only. This is not an engine treatment, strength panel, or promotion test.

## Question

On the named EX-264 Rust court, how often do the live reply patterns found in M-309 recur in a fresh independent 20-game block, and how does the actual chosen move rank against the alternatives under one fixed, public-information-only counterfactual evaluator?

## Fixed live court and seeds

Run `macondo-simming`, NWL23, Rust, depth 2, 12 `equity_score_union` candidates, 48 requested trials, 6,000ms rollout cap, uniform rack model/allocation, spread objective, max-score reply, legacy rollout utility/transition, exact endgame threshold 6, and the score-sacrifice guard. The exact CLI and worktree/source hashes must be recorded before execution. Use `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` and `PYTHONUNBUFFERED=1`.

Collect 20 games on fresh seeds `20266169-20266188`, in one serial panel with a four-hour wall cap. These seeds were registered before this preregistration and any instrumentation. Balance the search seat by using the harness's existing deterministic seat schedule. Do not rerun a seed or substitute another block if a game is incomplete; report the scheduled, completed, truncated, and excluded counts.

## Execution lock (2026-11-06, before panel)

The tree is dirty at git HEAD `24f491e`; the run records the exact current sources below and does not claim those edits are in HEAD. Environment: `SCRABBLE_ENGINE=rust`, `PYTHONUNBUFFERED=1`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, using `ai-vault-scrabble/.venv/Scripts/python.exe`. The exact command is:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:PYTHONUNBUFFERED='1'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id M-310 --macondo-opponent macondo-simming --base-seed 20266169 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --search-opponent-rack-model uniform --search-reply-eval max_score --search-rollout-utility legacy --search-depth2-objective spread --search-depth2-transition legacy --search-exact-endgame-tile-threshold 6 --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --include-search-rack-in-turns --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-310_live_collection_20266169_20games.json
```

SHA-256 source fingerprints at lock time:

| File | SHA-256 |
| --- | --- |
| `mitsake/scrabble_engine/game.py` | `67C2C7C0ABF4AAF7B029B617668A827097591EB0B5C823D78710F23A8367B96C` |
| `mitsake/scrabble_engine/macondo_match.py` | `C6A938E3D70A9E23D28672220345CD2A5BA3179DB2DE744F7FF618922A1C9656` |
| `mitsake/scrabble_engine/native_bridge.py` | `51B4C38F8F6DAE7326824DA494AE225D638CFEC9CC03DC5E386935FEF945E081` |
| `mitsake/scripts/ex043_macondo_panel.py` | `75AA1A90CA62294EEF01D23F81FA19A8FFF18161C7F1493D01A4F4607C7E1B4C` |
| `mitsake/scripts/m309_live_loss_audit.py` | `30EDD17A63B211ECF9435DAC0747628E04E70C6E980E4AC3CFD3606846CC54A1` |
| `mitsake/scripts/m310_candidate_audit.py` | `BF6AF16954FFB99BEBD02AD61E1DED91DACC4FA785228ED4AEEA69DD08163F7A` |
| `mitsake/scripts/m310_live_data_audit.py` | `DA66EB22C58FE0162C62ACD376E6C88E05B489C79D0C2ACB42C425BC4C25BC32` |
| `mitsake/scrabble_native/src/search.rs` | `4522D5B6F0536C5483DCCB3E5D784687B05B618F883337343CAF2214EF23E4A8` |
| `mitsake/scrabble_native/src/lib.rs` | `262C1BE7B63B687D6C357C55943125C9ACA72AB7185ED8E70D2F30B6634517FF` |

## Live telemetry and privacy boundary

Keep the validated live-turn schema and add, on **Mitsake search-seat turns only**, the acting Mitsake rack immediately before its move. This is the private information available to the acting engine and is needed to regenerate legal alternatives. Store no Macondo rack, opponent rack particle, inferred rack, hidden tile order, or exact bag contents. Existing public fields remain: turn, seats, scores, board, bag count, rack sizes, move, and terminal state. Derive the canonical actual play from the live `board_before`/`board_after` transition and verify it against move notation and score; do not reconstruct it from replay.

For each Mitsake search turn, derive the publicly feasible unseen multiset from the NWL23 tile distribution, public pre-move board, and the acting Mitsake rack. Verify its count equals `bag_count_before + opponent_rack_size`. This multiset describes the unknown opponent rack plus bag together; it must not be split using hidden information. Reject a row if this invariant or any M-309 board/score/bag/seat continuity invariant fails. Run the M-309 integrity checks on the new corpus and scan the serialized rows for prohibited field names and values.

The model-based evaluator also requires the public consecutive-scoreless-turn count for exact `legal_state` terminal transitions. Derive this value deterministically from the preceding live `move_score` events within the same validated game; do not reconstruct it from replay or inspect hidden state.

## Frozen model-based candidate evaluation

Candidate evaluation is offline and cannot change live choices. Select at most four positions per game: the earliest Mitsake search turn in each fixed pre-move bag bin `61+`, `31-60`, `15-30`, and `0-14`. If a bin has no eligible turn, it contributes no position. Do not select positions by reply score, outcome, spread swing, or known bingo.

At each selected state:

1. Regenerate legal plays from the recorded board and Mitsake rack with the Rust move generator. Freeze the top 12 candidates using `equity_score_union`; verify Rust/Python candidate order parity. Derive the actual chosen play only from the live board transition. Report whether it is present in the 12-play set; do not silently insert or replace a candidate.
2. Sample exactly eight opponent-rack/refill worlds without replacement from the feasible unseen multiset using a deterministic position seed. Reuse the same eight public-consistent worlds for all 12 candidates (common random numbers). Each world contains no actual or inferred Macondo rack identity.
3. Evaluate each candidate in all eight worlds with one fixed Rust depth-2 spread evaluator: max-score opponent reply, legacy utility, `legal_state` terminal transitions, exact endgame threshold 6, and the same legal refill order semantics for every candidate. Record each candidate's eight values, mean, completion count, compute, and fallback state. The model-based evaluator must use equal requested worlds per candidate. If the 6,000ms per-position cap interrupts any candidate, mark that position incomplete and exclude the entire position from candidate-ranking summaries; retain it in an incomplete-position count.
4. Report the actual played move's model-based rank and regret against the best of the 12 only when it is in the pool and all candidates completed all eight worlds. Label these as model-based counterfactual estimates; they do not establish that an alternative would have produced the same realized game or improved strength.

## Outcomes and analysis

Primary live descriptive outcomes, calculated at the **game** level: (a) at least one actual reply erases a positive Mitsake-relative lead to zero or below; (b) at least one actual reply scores 70+ points; and (c) at least one adjacent pair of actual reply scores totals at least 100. Keep these historical markers fixed; do not optimize their cutoffs. Report counts, proportions, and Wilson 95% intervals for the fresh 20-game cohort. Also report final spread mean and game-level t 95% CI, score rate, per-game loss count, actual reply score distribution, and bag/phase strata. Do not count opening opponent moves as a reply to a Mitsake choice.

Report candidate-regret and rank outcomes only after aggregating positions within each game; use a game-cluster bootstrap 95% interval. Give candidate-pool coverage and complete-position counts. Do not treat turns or candidate rows as independent games. Keep the fresh block separate from EX-264 in all primary estimates because the prior panel's dirty source state was not fingerprinted. Show EX-264 as a descriptive reference only; no unverified pooling.

Never substitute replay data for live observations. Replay is not required for this collection; if performed for debugging, store it separately and exclude it from all estimates. No causal claim, strategy choice, strength claim, champion change, or rung advancement follows from this observational package alone.

## Integrity, quality, and time gates

- Preserve all EX-182 formal promotion requirements and all project quality floors.
- Before collection, run focused telemetry schema/own-rack privacy tests, Rust/Python candidate-order parity, and a release build if native code changes. Do not require full pytest solely under the superseded pre-EX-239 iteration rule; never run pytest during the Macondo panel.
- Run M-309 integrity validation with new own-rack constraints. Require contiguous turns, correct seats, board/score/bag transitions, terminal events, final score agreement, candidate legality, unseen-multiset count equality, and zero prohibited hidden-state fields. Report any exclusions and reasons.
- Four-hour maximum wall time for the 20-game live panel. Stop at the cap and label the data incomplete; do not fill missing games with new seeds.
- The offline candidate stage is capped at two hours and uses at most four positions per game, eight shared worlds per position, and a 6,000ms cap per position. Report incomplete evaluations; never use partial candidate sets as complete rankings.

## Decision after collection

M-310 ends with the verified data artifacts, descriptive outcomes, integrity report, candidate-coverage report, and a recommendation for the next hypothesis. A future engine intervention requires a separate post-EX-239 exploration survey, fresh seed registration, preregistration, focused correctness/parity/release gates, matched-compute screen, and replay. A future rung clear still requires a separately preregistered significant-win confirm on frozen EX-182: mean spread at least +8 and 95% CI lower bound above zero.

