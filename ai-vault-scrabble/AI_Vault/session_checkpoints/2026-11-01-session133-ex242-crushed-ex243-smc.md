# Session 133 — EX-242 crushed; EX-243 persistent rack SMC preregistered

**Date:** 2026-11-01  
**HEAD:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`  
**Tree:** dirty; EX-242 implementation and previous uncommitted work are not contained in the JSON revision. No commit made.

## EX-242 disposition

The preregistered treatment was crushed on its five-game exploration screen: **−50.8 mean spread** (95% CI **−175.79..+74.19**), score rate **0.30**, 1 win / 1 draw / 3 losses. Per preregistration, no treatment or control confirm was run. The matched EX-182 control screen was **−6.4** (95% CI **−48.02..+35.22**), 2–3; this is ambiguous and diagnostic only. The hasty-cgp guardrail was **−0.4** (95% CI **−57.52..+56.72**), 3–2, a non-collapse diagnostic. The treatment-control screen difference was −44.4 and is not a confirm statistic. No rung promotion.

Search diagnostics: treatment had 42/60 cap-hit decisions (.700), 18,882 ISMCTS iterations, 696 information sets, 79,905 response availabilities, 14,716 sampled rack worlds, mean root entropy 2.341, and 5,298 ms mean measured search time per decision. Control cap-hit fraction was .559 and mean measured search time 7,569 ms; guardrail treatment cap-hit fraction was .817, with 14,851 iterations and 5,187 ms mean search time. The control's measured mean exceeds its nominal 6,000 ms cap and is a compute comparison caveat.

All gates passed before panels: release native build, ISMCTS Rust tests 2/2, focused Python tests 2/2, `tests/test_depth2_rollout.py` 28/28, full pytest **452 passed, 1 skipped**. All 15 games received same-seed timelines (treatment 123 turns, control 122, guardrail 125). Replay MAE was 81.0 / 63.6 / 16.6 and signed replay-minus-panel means −1.8 / +38.8 / +1.8 respectively. Timeline notes include opponent bingos `QUIRE` and `DEMOTION`, endgame `SILESIA` and `CONVERSO`, plus the control replay's `OVERHELD`; full per-game details are in [EX-242 results](experiments/EX-242_information_set_mcts_results.md).

Artifacts: treatment, control, and guardrail panels in `experiments/bench-external/EX-242_*`; mirrored timelines in `experiments/traces/EX-242-*.jsonl`; preregistration `experiments/EX-242_information_set_mcts_preregistration.md`.

## Next

Under the owner-approved exploration lane, M-256 surveyed and preregistered EX-243: persistent history-conditioned opponent-rack particle filtering, with exact public tile transitions, the unchanged EX-222 likelihood at temperature 6, ESS-triggered systematic resampling, and the existing depth-2 simulator. Seeds `20264486`–`20264520` were registered first. M-257 implementation is next. The EX-182 1,200 ms promotion court remains unchanged.
