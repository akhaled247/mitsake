# Session 172 — EX-275 disposition and EX-276 implementation

## Current state

- HEAD: `24f491e`; working tree remains dirty with the earlier search-core work and new EX-275/EX-276 changes. No commit was made.
- Rung 13 remains blocked. EX-275 did not promote or change defaults.
- M-304 / EX-274 was reconciled as closed: crushed screen and failed root-generation speed gate. The task checklist had been stale despite completed results and registered-seed disposition.
- M-305 / EX-275 is closed ambiguous. M-306 survey and EX-276 preregistration are complete. M-307 implementation gates are complete; paired screen is next.

## EX-275 disposition

Treatment confirm mean -5.70 (95% CI [-58.98, +47.58], score rate .40); control -35.35 ([-89.80, +19.10], score rate .40); paired mean +29.65 ([-25.21, +84.51]). Treatment averaged 6,203.35 ms/search decision versus 5,497.10 ms for control (+12.85%), outside the preregistered ±5% match gate. Result is ambiguous discovery evidence, not a matched-compute gain. The five-game hasty guardrail was +53.20 ([-49.49, +155.89], .80 score rate), non-collapse only. Keep `empirical_win_prob` default-off.

All EX-275 screen, replacement-confirm, and guardrail games were replayed. Confirm move-choice agreement with live panel logs was low: treatment 159/226 common decisions diverged; control 152/228. The detailed summary is `experiments/EX-275_empirical_win_rate_results.md`.

## EX-276 implementation

Registered before preregistration/implementation: paired screen `20266079-20266083`, conditional paired 20-game confirm `20266084-20266103`, and hasty guardrail `20266104-20266108`.

Treatment combines existing candidate-board bingo/non-bingo rack strata with an exact hypergeometric post-stratified WDL estimate. The estimator is `p*bingo_WDL + (1-p)*other_WDL`; ties count as 0.5 and mean spread breaks exact rate ties. One-stratum fallback uses the observed supported stratum. Control is uniform racks plus spread mean. This integrated package is exploration only; the EX-182 promotion court remains frozen.

Files: `experiments/M-306_bingo_aware_empirical_objective_survey.md`, `experiments/EX-276_bingo_aware_empirical_win_preregistration.md`, `docs/plan/benchmark-seeds.md`.

## Checks completed

- Focused pre-change baseline: 4 passed, 49 deselected.
- Rust post-stratified WDL unit checks: 3 passed (including bingo-pattern legality filter).
- Release binding rebuild: `VIRTUAL_ENV=C:\GitHub\scrabble\ai-vault-scrabble\.venv python -m maturin develop --release`, succeeded.
- Focused Python checks after implementation: 6 passed, 49 deselected. One initial test assertion expected the wrong existing validation message; the assertion was corrected and the focused selection passed. No project tests were weakened, skipped, or deleted.
- Full pytest was not run; the post-EX-239 policy requires focused checks and a release build, and preserves all quality floors.

## Next action

Run EX-276 treatment and control five-game screens serially, each within 2 hours. Replay completed games and apply the preregistered crushed, correctness, and ±5% compute-match gates before any confirm or guardrail. If eligible, complete the paired confirm and guardrail, replay all completed games, write results, and select the next surveyed mechanism. Formal promotion remains a fresh significant-win confirm on EX-182.
