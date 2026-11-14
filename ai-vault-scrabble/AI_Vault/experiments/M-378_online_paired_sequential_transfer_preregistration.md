# M-378: online paired sequential transfer

## Question and hypotheses

M-377 found lower holdout regret for paired sequential halving than independent uniform allocation on fresh full-rack, bag-positive roots under the fixed depth-2 diagnostic. M-378 tests whether the same allocation mechanism improves actual Mitsake decisions against `macondo-simming` when both arms have the same requested native-evaluation budget.

**H1:** At 12 candidates and 8 requested trials/candidate (96 candidate-world evaluations per decision), an equal-budget stage schedule with shared rack worlds and sequential elimination improves game spread over uniform independent allocation under a 6,000 ms per-decision cap.

**Falsification:** the transfer hypothesis is not supported if the 20-game paired confirm misses the predeclared signal threshold. A compute imbalance over 5% or systematic cap/fallback asymmetry invalidates a strength interpretation even if the raw spread favors treatment.

## External and prior mechanism evidence

- M-377, fresh cohort, showed a −2.068-point paired-sequential minus independent-uniform holdout-regret difference (root-bootstrap 95% interval [−3.629, −0.635]) across 36 complete roots. This is candidate-selection evidence only.
- Existing EX-209 exercised an earlier sequential-halving implementation. Its five-game screen was +78.8, but the fresh 10-game confirm was −15.7 (95% CI [−68.5, +37.1]); repeated seeds were highly variable because both agents were wall-clock stochastic. The result did not establish strength. M-378 is a distinct, fixed-evaluation-budget schedule motivated by M-377 and will separately report actual compute and opponent timing.
- Görder and Kolonko's Bayesian ranking-and-selection method explicitly models correlated system returns under common random numbers (CRN), and reports that value can remain when observations are not positively correlated. The transferable point is to model the joint outcomes or directly estimate paired differences; the paper's Gaussian Bayesian model is not copied into this implementation. [Paper](https://arxiv.org/abs/1410.6782).
- Wright and Ramsay show that CRN can induce negative correlation and increase variance. M-376/M-377 provide Scrabble-specific positive-covariance and selection evidence, but M-378 still treats actual outcomes and compute as falsifiable. [Paper](https://doi.org/10.1287/mnsc.25.7.649).
- Macondo documents a candidate-generation/equity-ranking/simulation pipeline and uses GADDAG move generation. This confirms the broad pipeline is conventional, not the allocation rule. M-378 changes only the distribution of a fixed root-evaluation budget. [Macondo search overview](https://domino14.github.io/macondo/howitworks.html).
- The new Rust implementation will be written independently. No Macondo or Quackle source is copied; existing Mitsake EX-209 code is preserved as the legacy allocator.

## Frozen treatment and control

Both arms use the same fresh game seed, lexicon, 12-candidate `equity_score_union` root list, depth-2 legacy transition/evaluator, max-score inner reply, uniform opponent-rack model, 8 requested trials, 6,000 ms rollout cap, and all remaining EX-182 search settings. Search starts in the same seat for each paired seed; panel-level alternation balances both arms 10/10 in the 20-game confirm. The opponent is the same pinned M-357 `macondo-simming` configuration.

- **Control:** independent uniform allocation, 8 worlds per each of 12 candidates = 96 requested candidate-world evaluations.
- **Treatment:** paired sequential halving. Share each sampled rack world across the active set. Split the 96-evaluation budget evenly across four elimination stages with active sizes 12, 6, 3, 2. This yields 2, 4, 8, and 12 additional shared-world rounds per stage, respectively; stage costs are 24 evaluations each, total exactly 96.
- Stable mean ranking and candidate-order tie-breaking are retained. If a decision clock expires, use the engine's existing frozen fallback and log the cap hit. Do not add an early stop or change the stage schedule after outcomes are seen.

## Tiered experiment and budgets

1. **Correctness:** targeted Rust schedule/budget and shared-world tests; focused Python configuration validation; release native build; required full quality-floor suite per current constraints. Confirm the control requests 96 calls and treatment requests exactly 96 calls before collecting games.
2. **Screen:** five fresh seed pairs `20266719-20266723`, one game per arm per seed, balanced across seats. Maximum 2 hours. Continue only if integrity/correctness passes, neither arm violates a quality floor, treatment is not clearly harmful (paired mean spread delta greater than −40), and compute parity is feasible: total completed candidate-world evaluation counts differ by at most 5%, and arm mean cap-hit fractions differ by at most 5 percentage points.
3. **Exploration confirm:** only after a screen continuation decision, collect 20 new seed pairs `20266724-20266743` (40 games total), maximum 4 hours. No retries, replacements, or reuse of screen games for the primary confirm metric.
4. **Total effort:** maximum eight agent-hours including implementation, correctness, both panels, analysis, and archive. If collection reaches a wall cap, classify the panel incomplete and make no strength inference.

Both arms are run on each seed with the same starting seat, so the seed is the pairing block and seat does not confound the within-seed difference. The panel runner assigns starting seat by game index; each arm's five-game screen is therefore balanced 3/2, and each arm's 20-game confirm is balanced 10/10. Run the screen control panel before its treatment panel; reverse the arm order in confirm. This order is fixed before collection. Freeze and report actual wall time per game, per-decision search time, full/fallback trial counts, and cap-hit fraction for both Mitsake and Macondo.

## Metrics and gates

- Primary confirm metric: paired per-seed difference in final spread (treatment minus control), averaged over 20 seed pairs. Report mean and paired bootstrap 95% interval (10,000 seed-pair resamples, seed `3780001`).
- **Exploration signal:** mean paired delta at least +8 points and bootstrap 95% lower endpoint above 0, with completed native candidate-world evaluations within 5% between arms and no material cap-hit asymmetry. This is an exploration signal only; it cannot clear rung 13.
- **Harm signal:** paired 95% upper endpoint below 0 or mean delta at most −8; otherwise classify by the registered interval as ambiguous/no signal.
- Report W-D-L, score rate, final spreads, all per-game seeds/seats, timing, cap hits, requested and completed trial counts, M-310/privacy audit, and exclusion reasons. Never substitute seeds.
- Discovery screen metrics are not combined into the 20-pair confirm estimate and do not authorize promotion.

## Promotion and interpretation

M-378 is exploration, not the frozen EX-182 promotion court. No champion/default change follows this study. A positive result authorizes only a separate implementation review and independent fresh confirmation. Rung 13 remains blocked until the existing EX-182 significant-win requirement is met. A compute mismatch, harness issue, or opponent timeout is an evaluation failure, not an algorithm win.

## Source and artifact freeze

The source review and transfer notes are archived in `M-378_external_research_notes.md`. The new allocator is isolated under `search_depth2_allocator="paired_sequential_halving"`; the legacy `depth2_sequential_halving` implementation remains unchanged. The registered implementation, Rust extension, panel runner, opponent binary, and analyzer fingerprints are in the preregistration JSON. From `mitsake/`, set `SCRABBLE_ENGINE=rust`, `PYTHONUNBUFFERED=1`, and `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`. Run identical EX-182-derived arguments for both arms: `--search-trials 8 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-opponent-rack-model uniform --search-candidate-pool equity_score_union --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-depth2-allocator <arm>`. Use the same seed base/count per pair, distinct output paths/experiment IDs, and set `<arm>` to `uniform` or `paired_sequential_halving`. Run M-310 on each arm before analysis or phase disposition.
