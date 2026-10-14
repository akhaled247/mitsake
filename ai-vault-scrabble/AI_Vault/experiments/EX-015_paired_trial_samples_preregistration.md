# EX-015 — Paired opponent-rack samples across root candidates (HY-018)

Status: **preregistered** 2026-10-13 session 18.

## Hypothesis

Reusing the same `trials` opponent-rack draws for every top-`candidates` root move (common random numbers across candidates) lowers variance in the candidate comparison and improves paired spread vs `HeuristicAgent` by at least **8 points** over 40 games, with the paired 95% interval lower bound above 0, without increasing mean decision wall time by more than **5%**.

## Mechanism

Today each candidate draws its own opponent racks (`agents.py` candidate loop). With `trials=4`, ranking noise from independent samples can flip the argmax even when rollout means are close. Pairing samples holds the hidden rack fixed across candidates for each trial index, so differences reflect move quality under the same opponent tiles. Utility and reply policy stay `legacy` on `max_score` replies.

## Control and treatment

| Arm | `pair_trial_samples` | Other |
| --- | --- | --- |
| Control | `False` (default) | `reply_eval=max_score`, `rollout_utility=legacy`, `exact_endgame=True`, 6×4 |
| Treatment | `True` | Same |

Code: `SearchAgent.pair_trial_samples`, `match_eval --search-pair-trial-samples`.

## Evaluation opponent

`HeuristicAgent` — same baseline as EX-013/EX-014. Search should beat or approach it if candidate ranking is less noisy; wins vs `RandomAgent` are not informative.

## Match protocol

- ENABLE (`lexicons/enable1.txt`), `wespa_double`.
- 40 games, seed base `20261010`, alternate start.
- `SCRABBLE_NATIVE=1` (primary backend per EX-014).
- JSON: `EX-015_search_vs_heuristic_control_2026-10-13.json`, `EX-015_search_vs_heuristic_treatment_2026-10-13.json`.
- Record `agents.py` SHA-256 and dirty-tree `git_head` in results.

## Sample size and stopping rule

Fixed 40 pairs; no interim peeking or budget extension.

## Primary metric

Paired spread delta (treatment minus control), search seat as in EX-014 pairing script. Positive means treatment wins more spread.

## Secondary metrics

W/D/L, score-rate, total wall seconds, games with changed spread vs control, per-game `search_pair_trial_samples` flag.

## Adoption threshold

Adopt only if: (1) paired mean spread ≥ **8**, (2) 95% CI lower bound **> 0**, (3) wall-time ratio treatment/control ≤ **1.05**, (4) full pytest pass Python and native.

## Correctness gates

`python -m pytest -q --tb=line` and `SCRABBLE_NATIVE=1` same command exit 0 before matches.

## Failure conditions

Reject if CI includes 0 or mean < 8; inconclusive if 0 < mean < 8 with wide CI; invalid on config mismatch or overwrite of prior JSON.

## Ranking note (session 18)

Profile `profile_search_three_positions_2026-10-13_session18*.json` showed reply generation dominates wall time; a second ply would multiply reply work (~24+ gens/decision). Utility-only experiments (EX-013/014) moved ≤3 games. CRN is isolated, zero extra compute, and addresses the documented sampling issue (`SEARCH_OBJECTIVE_AUDIT_2026-10-12.md` § follow-ups). HY-016 deeper simulation remains proposed pending a feasible depth cap.
