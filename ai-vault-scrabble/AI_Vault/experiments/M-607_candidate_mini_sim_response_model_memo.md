# M606 candidate memo: search-calibrated opponent action likelihood

**Status:** discovery memo only. Not preregistered; do not run or treat as evidence until a frozen data split, compute contract, and experiment registration exist.

## Why this is a distinct candidate

M604 found only 42.1% target-action support for both its 64-rack T4 posterior and uniform rack mixture. M530 found no composition-calibration gain from T3/T6 static-equity posteriors over uniform. M605 tests whether a local resample-move rack kernel improves coverage while holding the T4 static-equity response model fixed.

An alternative explanation is model misspecification: the response likelihood is the wrong function of a hypothetical rack. Macondo's `SIMMING_INFER_BOT` evaluates candidate replies with mini-sim win probabilities, applies logit to those values, then softmaxes the log-odds. That gives it a look-ahead signal for setup plays and blocking that single-turn static equity cannot express. This is structurally different from increasing particle diversity.

## External source and implementation facts

César Del Solar, “Bayesian Rack Inference in Macondo: Teaching a Scrabble Bot to Read Minds” (June 7, 2026), [author's technical article](https://cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/). The article describes `P(leave | play) ∝ P(play | leave) P(leave)`, with `P(play | leave)` derived from candidate mini-sim win probabilities transformed to log-odds and softmaxed at τ=0.05. It reports 20 seconds per inference turn, 200 mini-sim iterations per candidate, and a 750-leaf exhaustive threshold. The author reports 51.9% ±0.8% versus BestBot over a large NWL23 run, and 53.3% for an exact-leave oracle. Treat these as author-reported results, not independent confirmation; the test opponent and compute regime differ from EX-182.

The same article reports a sharp temperature result: only τ=0.05 among six tried values cleared 50%, while neighboring values did not. Its proposed mechanism is mini-sim ranking noise amplified by a low-temperature softmax. This is a useful falsifiable interaction hypothesis, not a settled fact: increase per-leave mini-sim iterations and test whether the best τ moves lower.

Local project records already constrain transfer. M531 found v0.13.9 `SIMMING_INFER_BOT` returned on one fixed position in 1.193 seconds, but its default 20-second inference context was created from `context.Background()` and the panel helper exposed no leaf-count, τ, or mini-sim budget. It is therefore not yet a fair EX-182 opponent configuration. The local Macondo source tree also contains `cmd/inferlab` controls for τ, mini-sim iterations, leaf budget, enumeration ceiling, proposal mode, and common-seed repeats; those can support a bounded diagnostic without copying engine code. M530's failed T3/T6 composition test is not a test of this mini-sim likelihood.

## Minimal falsifiable experiment

On a **fresh held-out** panel with true rack telemetry, first compare conditional next-action log likelihood for:

1. Existing `softmax(static_equity/4)` given the true rack.
2. A two-ply mini-sim `softmax(logit(win_probability)/τ)` policy, with τ fixed to 0.05 and a preregistered mini-sim budget.

Use the observed legal action as the label; hold out by game; report action coverage, game-cluster likelihood difference, and compute per state. Freeze τ and simulation settings before labels. If the new response model fails to improve action likelihood at equal compute, reject this model-transfer path. If it wins, separately test a hidden-rack posterior using its likelihood on another fresh cohort; do not infer strength from action prediction alone.

## Quality-diversity candidate descriptors

Keep this branch distinct from M605's resample-move kernel. Record response-model family, support rate, log-likelihood/calibration, per-state compute, and performance on setup/blocking, exchange, bingo, and ordinary play states. A structural rack proposal family remains a separate candidate if M605 raises particle uniqueness without raising observed-action coverage. No source code was copied; use pinned local source only as a behavioral reference and retain its license/provenance before any implementation transfer.
