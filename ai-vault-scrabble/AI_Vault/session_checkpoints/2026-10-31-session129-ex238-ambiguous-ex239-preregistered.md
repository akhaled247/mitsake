# Session 129 checkpoint — EX-238 ambiguous; EX-239 preregistered

Date: 2026-10-31  
Initiative: `NWL23-MACONDO-ELITE`  
Formal ladder head: rung 13 `macondo-simming`, still **BLOCKED**.

## DONE packet: EX-238 disposition

EX-238 tested four-worker independent rollout jobs under the frozen EX-182 depth-2 court. The 20-game confirm was **ambiguous**: mean **−23.45** (95% CI **−70.93..+24.03**), score rate **.25** (5–15). No rung advancement and no champion default change. The screen was +30.6 (CI −33.34..+94.54), not crushed; hasty guardrail +74.0 (CI +2.45..+145.55), non-collapse only.

The confirm completed 31,798 full depth-2 trials with 26 depth-1 fallbacks; cap-hit fraction was .0043. Four worker totals were `[7950, 7940, 7956, 7952]`. The increased throughput/reduced cap hits did not produce evidence of a stronger policy.

Gates: pre-change pytest **445 passed, 1 skipped**; Rust tests **20/20**; release binding build succeeded; focused Python tests **47/47**; post-change pytest **446 passed, 1 skipped in 447.35s**. No pytest ran concurrently with a strength panel.

All matching timelines completed: screen 118 turns, confirm 474, guardrail 115. Confirm replay/panel mean absolute spread difference was **37.65** (signed mean −1.95, max 202); guardrail replay matched all five final spreads. Panel JSON is authoritative. Loss patterns in the confirm replay repeatedly feature very high scoring Macondo plays; these are not labeled bingos because the trace omits tile counts.

Evidence: [`EX-238_leaf_parallel_rollouts_results.md`](../experiments/EX-238_leaf_parallel_rollouts_results.md), screen/confirm/guardrail JSONs under `experiments/bench-external/`, and the three `EX-238-*.jsonl` traces. JSON revision `24f491e`; worktree dirty, no commit.

## EX-239 handoff

The next registered mechanism is antithetic opponent-rack sampling within each candidate's eight trials. Four pairs sample rack B from the unseen pool after rack A is removed; each rack keeps a uniform marginal, while tile-composition indicators are negatively associated in the pair. Residual draw orders remain independent and each rollout retains its correct marginal. This does not share worlds across root candidates (EX-220's common-random complete-world mechanism was crushed) and does not enable EX-238 parallelism.

Seeds were registered before preregistration:

- Screen/confirm: `20264356`–`20264375`
- Hasty guardrail: `20264376`–`20264380`

Survey: [`M-248_monte_carlo_antithetic_sampling_survey.md`](../experiments/M-248_monte_carlo_antithetic_sampling_survey.md). Preregistration: [`EX-239_antithetic_rack_pairs_preregistration.md`](../experiments/EX-239_antithetic_rack_pairs_preregistration.md). EX-239 baseline full pytest passed **446 passed, 1 skipped in 439.87s** before implementation. No EX-239 code or strength panel has run.

The rung mission continues; do not treat a screen, ambiguous confirm, or guardrail as a clear.
