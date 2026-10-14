# EX-026 — Decision component replay

Preregistered before the diagnostic comparison. No strength match. No champion change. No leave retune. Cross-reference only: `EX-021_disagreement_audit_results.md` and `EX-021_disagreement_audit_2026-10-13.json`. That JSON is not rewritten.

## Question

On the EX-021 rollout decisions, which part of the champion trial utility `score - reply_score + leave` makes `SearchAgent` return a move other than the equity-best move?

This is a mechanism study. Override counts are not a strength result.

## Reproduction

Replay the four games from EX-021 (seed base **20261120**, ENABLE, `wespa_double`, search candidates 6, trials 4, depth 1, `legacy`, `max_score`, exact endgame on, native when `SCRABBLE_NATIVE=1`). Seating and one-shot seeds match `scripts/ex021_disagreement_audit.py`: playing search keeps one `SearchAgent(seed=game_seed)`; heuristic seats use `SearchAgent(seed=game_seed * 1000 + ply)`.

Exact reproduction means every recorded row matches on `ply`, `search`, `heuristic`, `equity1`, `exact`, and `override`.

If any row differs, the run is **approximate**. Results stay exploratory and do not claim the EX-021 mechanism is established. Do not switch to a synthetic fixture after seeing component tables unless reproduction has already failed.

## Champion formula

Read from `SearchAgent` / `_rollout_trial_value` on this tree: depth-1 `legacy` + `max_score` is `move.score - reply_score + leave`. Exposure is in `equity` and is not in that trial value. Tie-break is the existing strict `>`: an earlier candidate in equity order stays on an equal mean. `equity_lead_floor` stays off, so a floor must not change the returned index (`rollout_index == selected_index`). If it does, stop and record the confound.

## Shared-rack comparison (one factor)

After the independent champion pass matches the recorded notation:

- Rescore every top-6 candidate on the racks already stored for the equity-best candidate.
- Do not draw a new sample. Do not advance `SearchAgent.rng` or the game bag.
- Candidate order, trial count, and the utility formula stay fixed.

A fresh diagnostic seed would change which racks are drawn and whether they are shared. That is two factors. It is not an arm. `diagnostic_shared_trial_racks` exists so tests can show an isolated generator; the comparison does not call it.

If the equity candidate's rescored mean differs from its recorded mean by more than `1e-6`, stop that decision as `confound_equity_rescore_mismatch`.

## Measures (locked)

Deltas are **chosen minus equity-best** on the independent samples.

- Reply reduction = equity mean reply − chosen mean reply.
- Score-plus-leave sacrifice = (equity score + equity leave) − (chosen score + chosen leave).
- Q1: share of independent overrides with reply reduction `> 0`.
- Q2: share of independent overrides with reply reduction `>` sacrifice. Also report that share among overrides whose sacrifice is `> 0`.
- Q3: share of independent overrides that remain overrides on the shared racks.
- Q4 bins, report only: bag phase `early` (`bag_count >= 60`), `mid` (`20 <= bag_count < 60`), `late` (`bag_count < 20`); exposure delta `0` vs not `0`. A phase or exposure claim needs at least 15 overrides in the bin and a rate at least 0.15 away from the overall override rate. Otherwise the split is descriptive.
- Q5: `drop_reply` returns the equity move when the max-score reply term created the independent override. Shared-rack disappearance means the override needed different racks per candidate. Paired-trial agreement is the fraction of shared-rack trials whose argmax equals the shared-rack mean argmax, counted on independent overrides that rescore cleanly.

Ablations (`drop_*`, `hold_*`, `drop_exposure`) are explanations. They are not policies. Holding a component at the equity-best value ranks the same as dropping it when the held value is constant across candidates. `drop_exposure` must not change the champion argmax, because exposure is outside the trial utility.

## Decision rules

No agent is promoted. Defaults stay depth 1, `legacy`, `max_score`, floor off, flip off.

- If at least 70% of overrides that **remain** under shared racks have reply reduction `> 0` and reply reduction `>` sacrifice on those shared racks, write a hypothesis that the max-score reply term, not sampling assignment, is the override mechanism. That hypothesis is not a strength claim.
- If the independent override rate and the shared override rate differ by at least 0.10, or at least 20% of rollout decisions change selected notation, sampling assignment is a separate mechanism.
- If neither gate trips, name the remaining discrepancy. Do not open another strength experiment from this file.
- A later strength test needs a new preregistration and must fit the 1200-second combined ceiling.

## Non-goals

40-game match. Depth-2. `TILE_LEAVE` edit. CSW. Commit. Push. Overwrite of EX-021.
