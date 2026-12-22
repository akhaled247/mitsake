# M1331 closeout — fair-clock parity and game-total time

## Result

Both arms completed 80 games (40 paired seat-swapped clusters) against Macondo Zig v1.0.8+NWL23. The independent outcome-excluding audits passed with zero integrity errors, all 80 games per arm, and a 2,050 ms audited decision limit. The preregistered exact shared-state action/RNG parity gate passed: 0 changed Mitsake actions across 770 shared public action states.

The opt-in sole-feasible rollout skip passed the registered game-total time gate. Candidate-minus-control Mitsake search time averaged **-662.57 ms per paired cluster** (cluster-bootstrap 95% CI **[-785.40, -551.09] ms**), a **39.02%** reduction in the ratio of arm totals (67,917.284 ms control; 41,414.629 ms candidate). Mean Macondo time difference was +17.47 ms. Control completed 24 simulations on 920/968 search decisions; candidate completed zero on 481/965 decisions and 24 on 484/965.

The recorded outcomes are not evidence of strength: control W-D-L was 27-0-53, candidate 28-0-52; match-point delta +0.0125 (95% CI [-0.05,+0.0875]) and spread delta +4.125 (95% CI [-4.5,+13.2375]). M1331 was preregistered as an efficiency/parity screen, so no playing-strength inference or champion-default change is permitted. Keep the option opt-in. M1330's local exact-action/RNG preflight plus M1331's fresh full-game confirmation establish a reproducible efficiency improvement, not recovered wins.

## Integrity and artifacts

Seeds 20303010–20303049 are consumed after both panels, blind audits, and the aggregate summary succeeded. Smoke seed 20303050 remains invoked-retired. Both arm audit JSON files exclude outcome fields and hash their panel/progress/turn inputs. Full summary: `M1331_summary.json`; preregistration and frozen dependencies are recorded in `M1331_fair_clock_game_total_time_preregistration.md` and `M1331_source_freeze.json`.

## Disposition

Retain the existing opt-in optimization. Do not promote it by default or claim a strength gain. Next work should seek a decision-changing improvement that uses computation on positions where it can alter the selected move, with fresh development evidence and a separate fair-clock strength comparison.

## Validation

The focused changed-surface suite passed **10/10** (`test_search_score_sacrifice_guard.py`, `test_ex043_progress.py`, and `test_ex043_replay_positions.py`). Python compilation and the panel CLI help check passed. Full Python and native pytest each stopped during collection on the same **16 missing-dependency import errors** already recorded on the frozen baseline in M1322/M1330 (SciPy, psutil, and torch unavailable); neither run reached the test suite, and no new collection errors appeared. The repository's baseline-failure exception applies.
