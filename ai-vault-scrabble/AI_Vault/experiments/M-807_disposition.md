# M807 disposition: bagless horizon search passed local feasibility

**Status:** correctness and feasibility gates passed. This is not a strength result; no production default or champion changed.

## Integrity

Fresh local capture reached eight nonterminal bag-empty positions, four with 7-10 total rack tiles and four with 11-14, across six games from the fixed M807 seed block. All 16 control/treatment calls persisted. All source hashes matched. Public unseen multisets reconstructed the opponent racks, every candidate key validated, all returned moves applied legally, and tile invariants held. The focused Rust test `shared_root_alpha_beta_matches_independent_candidate_searches` passed, including deterministic same-depth parity and a forced stop after depth one that returned the exact depth-one action/value.

## Frozen result

The native broad-screen treatment completed common depth six on **8/8** positions; the gates required depth one on at least 6/8 and depth two on at least 4/8. Candidate-set sizes were 15-20 plays. Full decision wall ranged from **146 ms to 4,645 ms** and process CPU from **125 ms to 4,484 ms**. All calls stayed below the 7,200 ms operational bound. The default control took 28-1,610 ms and chose the same move on 2/8 positions. These disagreements are diagnostic only; a depth-six greedy-leaf value is approximate, and no independent oracle or match outcome adjudicates which move is stronger.

## Interpretation and next action

This falsifies the idea that a six-second full exact proof is the only practical known-rack endgame option. A common-depth alpha-beta search with greedy completion is feasible and reliably reaches the registered maximum depth on this small balanced cohort. The treatment can cost materially more than the current default, and the cohort is not a strength or efficiency confirmation.

Proceed to a separate opt-in `SearchAgent` integration that dispatches only on bag-empty positions above the existing exact threshold, with the current full exact solver retained for eligible small endings and all defaults unchanged. Add bounded full-decision accounting and focused legality/interruption checks. The competitive development screen remains deferred until a host that can reliably complete long panels is available; do not launch one on the current Modern-Standby-prone laptop.

## Artifacts and reproduction

- Preregistration: `M-807_bagless_horizon_endgame_preregistration.md`
- Runner: `mitsake/scripts/m807_bagless_horizon_endgame.py`
- Freeze, positions, progress and result: `M-807_bagless_horizon_endgame_{freeze,positions,progress,results}.json*`
- Focused Rust test: `shared_root_alpha_beta_matches_independent_candidate_searches`
- Run from `mitsake/`: `.venv/Scripts/python.exe scripts/m807_bagless_horizon_endgame.py --preflight`, then the same command without `--preflight`.

M807 local seeds 8070101-8070116 are consumed/retired. M804, M805 and M806 local seed blocks are also retired and must not be reused. No official seed was reserved. M794 remains the latest valid competitive screen and did not select its treatment.
