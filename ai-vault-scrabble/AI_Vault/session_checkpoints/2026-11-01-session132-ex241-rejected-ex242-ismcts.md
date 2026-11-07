# Session 132 — EX-241 disposition and EX-242 ISMCTS registration

## State

- HEAD: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; worktree remains dirty and uncommitted.
- Formal ladder: rung 13 `macondo-simming` remains **BLOCKED**. EX-241 is an exploration comparison and cannot clear a rung.
- The owner-approved exploration policy remains active after EX-239: coherent packages, up to 6,000 ms/Mitsake decision, 8-hour effort, 2-hour screen, 4-hour 20-game confirm. Promotion remains on frozen EX-182 at 1,200 ms.

## EX-241 evidence and disposition

- Treatment screen: +19.6 (95% CI -22.33..+61.53), score rate .60; not crushed. Matched control screen: -27.0 (95% CI -164.47..+110.47), score rate .40.
- Treatment confirm: **-47.4** (95% CI **-81.64..-13.16**), score rate .10 (1-9), significant loss on this exploration court.
- Matched EX-182 control confirm: **+7.4** (95% CI **-29.86..+44.66**), score rate .40 (4-6).
- Treatment-minus-control: **-54.8** (approx. 95% Welch CI **-109.06..-0.54**, df 17.87). Reject MCCFR+ hidden-rack response search; no champion/default changes and no rung clear.
- Guardrail: +51.4 (95% CI -100.97..+203.77), score rate .60; non-collapse.
- Treatment confirm telemetry: 112 CFR+ decisions, 5,479 iterations, 273,576 response visits, 3,683 information sets, mean root entropy 1.6686, no fallbacks; 5,789 ms mean search and .951 cap-hit fraction.
- Full pytest after implementation/telemetry correction: **450 passed, 1 skipped**. Release build and focused tests passed.
- All 35 panel games have same-seed replays. Treatment/control confirm replay MAE 99.5/51.3, signed replay-minus-panel means +62.9/-0.7; panel JSON remains the strength record. Treatment losing replay examples contain repeated 70–98 point opponent plays; do not repeat the already tested bingo-stratification mechanism.
- Full results: [`EX-241_mccfr_hidden_rack_response_results.md`](../experiments/EX-241_mccfr_hidden_rack_response_results.md). Survey: [`M-252_mccfr_hidden_rack_search_survey.md`](../experiments/M-252_mccfr_hidden_rack_search_survey.md).

## Next registered mechanism

- Survey/prereg: M-254, shared information-set Monte Carlo tree search with rack-legal response subsets and availability-adjusted UCB, based on Cowling, Powley, and Whitehouse (2012). This shares tree statistics across determinizations and differs from EX-241's local CFR+ response solver and EX-228's root-only PUCT allocator.
- Survey: [`M-254_information_set_search_survey.md`](../experiments/M-254_information_set_search_survey.md).
- Prereg: [`EX-242_information_set_mcts_preregistration.md`](../experiments/EX-242_information_set_mcts_preregistration.md).
- Seeds reserved first in `docs/plan/benchmark-seeds.md`: treatment/control screens `20264451`–`20264460`, confirms `20264461`–`20264480`, treatment guardrail `20264481`–`20264485`.
- Next task: M-255 implementation and correctness gates. The pre-change full pytest baseline is 450 passed, 1 skipped; repeat immediately before the code change if intervening code changes occur. Continue the exploration loop until rung 13 has an official significant-win confirm, then advance the ladder in order.
