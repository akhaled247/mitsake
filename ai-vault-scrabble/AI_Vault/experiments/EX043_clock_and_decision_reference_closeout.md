# EX043 clock preflight and M996 decision reference - 2026-12-13

## Clock feasibility

Pre-registered in `EX043_seedless_current_helper_clock_preflight_preregistration.md` before calls. Runtime metadata identifies Go 1.27.2 windows/amd64. Current metrics helper SHA256 `4CC6D4F4F0A639FDB8674C9DDDC3CD363B4A14A5A15119B9BF4982AC050B9C42`; explicit resolver/env was verified. Three seedless legal views exercised ordinary play, bag-empty play, and pass. All returned one legal move and exactly one complete telemetry record with empty context error; each measured `0 ns`, divisible by 100. Under the M985 frozen interval `[max(0,d-100), d+100)`, total lower bound is **0 ns**. Helper outer wall (79-141 ms) is retained separately and was not substituted. Verdict: **clock gate STOP**. No new game may use this clock route until a prospectively registered protocol passes.

Artifact: `EX043_seedless_current_helper_clock_preflight_20261213.json`. The 20301516 failed cluster remains retired and was not reused.

## Decision references

Source: eligible M996 baseline development trace; archive is complete and its existing helper trace had positive clock records. Views are public legal states with the acting rack. Cases were selected by the frozen observed-interval flag and the median decision wall among eligible ordinary search plays. Current local SearchAgent was configured with 6 candidates - 64 trials, depth-1 legacy reply scoring, same 64 sampled unseen racks across candidate roots; this is a local diagnostic on the current dirty checkout, not an exact historical binary replay.

- **ordinary_median_wall** - M996 seed 20301087, game 24, turn 10: recorded `1C AE 8` (8 points, 8.226 ms); local 64-trial reference chose `10J WEARY 44` (44 points, 4190.0 ms). Same public view/rack; candidate roots share 64 sampled unseen racks. Disagreement is observed; regret was not measured.
- **suspicious_negative_interval** - M996 seed 20301092, game 34, turn 12: recorded `2D FIR 14` (14 points, 7.961 ms); local 64-trial reference chose `O8 RITZY 63` (63 points, 1866.9 ms). Same public view/rack; candidate roots share 64 sampled unseen racks. Disagreement is observed; regret was not measured.

Both reference actions are generated as legal moves from the supplied views. The search disagreed with both archived actions, but this alone does not establish either archived choice as a mistake: search scores are not an independent outcome oracle. No held-out independent regret evaluation was completed, and there is no supported concrete engine intervention from this two-position sample. Do not infer strength from these examples or M996's exploratory match result.

Detailed trial traces and public-view hashes: `EX043_m996_decision_reference_20261213.json`. No new game, seed, formal panel, source change, or M1038 disposition change was made. Keep M1038 hold intact.
