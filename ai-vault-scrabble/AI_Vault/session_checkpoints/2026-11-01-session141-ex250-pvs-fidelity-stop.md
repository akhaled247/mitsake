# Session 141 — EX-250 PVS fidelity stop

Date: 2026-11-01  
Head: `24f491e` (dirty worktree; panel JSON records this revision)

## Result

EX-250 treatment screen on replacement seeds 20264811–20264815: mean spread −6.0 (95% CI −68.63 to +56.63), 1–4, score rate .20, cap-hit .1356, wall 582.0s. Matched control on 20264781–20264785: mean −12.6 (95% CI −85.59 to +60.39), 1–4, score rate .20, cap-hit .6545, wall 2333.7s. The independent-arm descriptive mean difference is +6.6; screens do not constitute promotion evidence.

Treatment registered 17,638 PVS scouts and 37 re-searches, but its PEG run recorded eight finalists, zero physical finalist worlds, and two fallbacks. The preregistered gate required at least one completed world and zero fallbacks. It failed; neither exploration confirm was launched. Rung 13 remains blocked and promotion remains on EX-182.

## Replay and seeds

Same-seed timelines completed for all ten screen games:

- `experiments/traces/EX-250_treatment_replay.jsonl` — 127 turns.
- `experiments/traces/EX-250_control_replay.jsonl` — 117 turns.

Replay outcomes diverged from panel outcomes in nine of ten games. Treat traces as diagnostic only. The replacement treatment block 20264811–20264815 and control block 20264781–20264785 are consumed. Confirm blocks 20264786–20264805 and guardrail 20264806–20264810 were not run and cannot be recycled. Original interrupted treatment 20264776–20264780 is consumed. EX-250 details are in [results](../experiments/EX-250_pvs_peg_results.md).

## Verification and routing

The Rust release build, 29 release Rust tests, focused native/Python/panel tests, and full pytest (466 passed, 1 skipped) completed before the panels; no source changed after those checks. Both JSON files report HEAD 24f491e; worktree was dirty.

M-265 is disposed. Continue the active rung-13 search phase with a new survey, preregistration, and fresh seeds after 20264815. Preserve the owner-authorized integrated exploration lane and all quality floors.
