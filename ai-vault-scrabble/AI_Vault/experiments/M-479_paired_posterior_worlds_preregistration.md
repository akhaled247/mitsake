# M479 preregistration: common posterior rack worlds for root comparison

## Motivation and hypothesis

M478 found that the 64-particle posterior changed 5/25 early-game moves, with three moves better and two worse under the one-reply proxy; median regret was tied in all five states. The current native sampler draws posterior racks independently for each root candidate. This adds sampling noise to candidate differences even though every candidate is evaluated against the same public position.

M479 transfers common-random-number variance reduction to the posterior search: draw one posterior rack (and residual draw order) per trial index, then evaluate every root candidate on that same world. This preserves each candidate's marginal world distribution and compute budget while correlating candidate returns. The exact posterior model and all other search settings remain fixed.

The primary source is Glasserman and Yao, *Some Guidelines and Guarantees for Common Random Numbers* (1992): CRN reduces comparison variance only when the induced response covariance has the helpful sign; it can increase variance otherwise. Scrabble transfer: retain paired rack worlds only if paired root-action differences improve on held evaluation. Source: [Management Science paper](https://pubsonline.informs.org/doi/abs/10.1287/mnsc.38.6.884?journalCode=mnsc). No source code is copied.

H1: paired posterior worlds reduce posterior-reference root-action regret versus independent posterior draws on at least three of five development states, with negative equally weighted mean per-state median regret delta. Any benefit must arise from reduced comparison noise, not from changing the target rack distribution.

## Frozen inputs and selection

- Reuse the five earliest public-state transitions selected for M478 from `M-476-panel/M-476_control.jsonl`; trace SHA-256 `b2f47c3241653ba7e610fc792d489a0f86046091ea508e419b336880795f5fab`.
- Use the same M310 control audit SHA-256 `96d64c49e1c7b22ddfaadca52fbcb27b44fc0c9b52c45c62b4c2eb51f493055f` and require five-game cohort identity and candidate coverage.
- Development only: no held-out confirmation, no new Macondo game seeds, and no strength or promotion claim. Reuse does not make the M476 states independent validation data.

## Arms and protocol

- Control: `observed_play_softmax_native_budgeted_posterior`, 64 proposals, tau 3, 500ms inference budget; posterior rack sampled independently for each root-candidate trial.
- Treatment: identical posterior and search settings, with `pair_trial_samples=true`; Rust samples one posterior rack per trial index and reuses it across all root candidates.
- Both: same state and search seed per pair, 12 `equity_score_union` candidates (preserve the engine's actual expanded pool), 48 trials, max-score reply, legacy utility/transition, 6,000ms whole-decision deadline, 250ms reserve, flat clock, uniform allocator, exact threshold 6. Alternate arm order by state/repetition. Five measured repetitions/state plus one excluded warmup pair/state.
- Independently generate one full 64-particle posterior per state and two fixed evaluation rack sets of 256 racks (posterior-weighted and public-uniform), shared across both arms. Evaluate all root candidates using the same batched one-reply max-score legacy evaluator as M478.
- Record move IDs, regret under both reference distributions, depth-2 completed/fallback trial counts, posterior status/time, wall time, deadline behavior, and paired sample configuration.

## Primary metric and falsifiers

Primary: within each state, median across five repetitions of treatment-minus-control regret under the posterior-weighted one-reply reference; then equally weight the five state medians. A development signal requires a negative mean state median and lower treatment median regret in at least 3/5 states.

Falsify H1 if the state-median delta is nonnegative or fewer than two states improve. Otherwise record an inconclusive result. Report uniform-reference regret separately to detect model sensitivity. No statistical significance or general-strength claim is made from five reused game groups.

Correctness fails if pairing is not enabled in the native posterior path, if incomplete posterior particles are sampled, if candidates/rack evaluator inputs differ by arm, if moves are illegal or outside the frozen candidate pool, or if scalar/batched scoring parity fails.

## Implementation boundary

Extend the existing `pair_trial_samples` mechanism to draw from valid posterior particles when present; preserve the existing uniform path exactly. Do not change the posterior likelihood, proposal count, temperature, candidate generation, evaluator, or production defaults. Add a focused native integration test that exercises posterior + paired samples, confirms completed legal decisions and posterior telemetry, and verifies unpaired defaults remain unchanged. Freeze sources and the compiled release extension before measured repetitions.
