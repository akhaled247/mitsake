# M478 preregistration: posterior decision value on fixed public states

## Question and scope

M477 found that deadline-truncated prefixes are uninformative in the high-cost state, while fully completed posteriors were closer to the 64-proposal target in two ordinary states. M478 tests the next causal link: does the native deadline-aware posterior change root choices in a way that lowers regret under an independent shared rack evaluation?

This is a development diagnostic on already observed M476 control-game public states. It is not held-out confirmation, a strength comparison, or a promotion result. It will not change production defaults. No M477 partial fields are used.

## Frozen cohort

- Input: `M-476-panel/M-476_control.jsonl`, SHA-256 to be recorded in the implementation freeze.
- Integrity: `M-476_control_M310_audit.json`; require `integrity_pass`, 5/5 valid games, no exclusions or privacy violations.
- Select the earliest eligible transition in each of the five games: a Mitsake search move, followed by a Macondo play, followed by the next Mitsake search turn. Reconstruct the previous public view/move and current public view with the existing M312 helpers. Do not read hidden opponent racks or any treatment-arm state.
- One excluded warmup pair per state, then five measured repetitions per state. Per-state and repetition seeds are derived deterministically from M478 identifiers and frozen before execution.

## Arms and compute

- Control: `SearchAgent(opponent_rack_model="uniform")`.
- Treatment: `SearchAgent(opponent_rack_model="observed_play_softmax_native_budgeted_posterior")`, 64 proposals, tau 3, 500ms native inference cap, uniform fallback on incomplete inference.
- Both arms use identical M476 search settings: Rust depth 2, 12 equity-score-union candidates, 48 trials, max-score reply, legacy utility/transition, 6,000ms total decision deadline, 250ms reserve, exact threshold 6, flat clock, uniform depth-2 allocation. Same state and decision seed in each pair; alternate arm order by state/repetition.
- Record selected stable root action, posterior update/fallback, candidate IDs/coverage, full decision time, native search time, depth-2 complete/fallback trials, and deadline status.

## Independent action evaluation

For each state, build one independent full 64-proposal tau-3 posterior using a preregistered evaluation RNG seed. Draw 256 weighted rack samples from this posterior and 256 uniform public-consistent rack samples using separate frozen seeds. Evaluate the common root candidate pool on both rack sets with `evaluate_candidates_on_racks` (`max_score`, `legacy`). Use the same evaluation rack sets for both arms' selected moves.

For each distribution, define regret as the highest candidate mean utility in the shared pool minus the mean utility of the action selected by that arm. Primary descriptive outcome: treatment-minus-control posterior-weighted regret, paired by state/repetition and summarized first by per-state median, then equally weighted across five states. Secondary outcome: uniform-rack regret, selected-action disagreement, and compute.

This evaluator is a one-reply action-value proxy; it does not reproduce the engine's complete depth-2 value or reveal the true opponent rack. Results are mechanism evidence only. If either chosen move is absent from the frozen candidate pool, mark that pair invalid and report it; do not silently expand the pool.

## Hypothesis and falsification

H1: where the 500ms posterior completes, posterior sampling will lower posterior-weighted root-action regret versus uniform sampling on at least three of five states, with an equally weighted mean per-state regret delta below zero. Treatment may be less helpful under the uniform reference, which is reported as a model-mismatch diagnostic.

H1 is falsified if treatment regret is not lower on at least two states or if the equal-weighted mean posterior-regret delta is nonnegative. Otherwise classify the result as a small development signal or inconclusive according to the state pattern; no p-value or general-strength claim is permitted.

The implementation is invalid if rack legality/public-information checks fail, root candidate coverage differs between arms, evaluation racks differ across paired arm scoring, posterior particles reach Rust on an incomplete update, or any reserved file hash changes after freeze.

## Reproduction

From repository root, run the frozen M478 implementation after creating the freeze manifest. The runner refuses to overwrite output, verifies the source/audit hashes, and writes raw pair and action-evaluation records plus a concise report.
