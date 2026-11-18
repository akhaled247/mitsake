# M629 preregistration: action-conditioned one-tile leave posterior

**Date:** 2026-11-14. **Status:** preregistered before implementation and data collection. **Class:** held-out hidden-rack prediction diagnostic; no strength claim.

## Family and selection

- **Primary family:** Belief state, rack inference, and hidden-information modeling.
- **Secondary family:** Opponent action/reply policy, because the hidden-rack posterior uses an explicit choice likelihood.
- **Family streak:** M628's substantive family was Search structure/endgame solving (streak 1). M629 changes to Belief state; at M629 disposition the Belief-state streak becomes 1.
- **Selection record:** `M-628_post_disposition_research_slate.md` compared Belief state, root candidate support, and Search structure. The selected action-conditioned rack posterior tests a different latent variable from M615's reply-policy type model and addresses the sparse unconditioned worlds observed in M628.

## Hypothesis

On fresh Macondo NWL23 plays where the opponent uses six of seven tiles, a posterior over the one-tile leave that weights the unseen-tile prior by the observed play's likelihood under a fixed static-equity choice model will predict the actual leave better than the unchanged hypergeometric prior. The primary measure is the per-game mean held-out log-score gain, in nats per eligible play.

This tests one restricted mechanism on one opponent configuration. A positive result predicts a hidden leave; it does not prove improved move choice or playing strength.

## Frozen posterior

For each eligible Macondo play, reconstruct the pre-move game state from the fresh game seed and legal move stream. From the search player's `PublicView` immediately before the Macondo action, form the unseen multiset, which contains the hidden opponent rack and bag. Identify the six exact physical tiles played from the board delta, preserving blanks as blank tiles; subtract those six tiles from the unseen multiset. The remaining multiset is the candidate pool for the one-tile leave.

For each distinct tile token `t` with positive remaining count `c_t`, define the hypergeometric prior

`prior(t) = c_t / sum_u c_u`.

Construct a candidate seven-tile rack from the six revealed physical tiles plus `t`. Generate the complete legal play set for that rack on the pre-move board. For each legal play `m`, compute the repository's frozen static equity `equity(board, rack, m, lexicon_name="NWL23")`. Define the observed-play likelihood as

`likelihood(observed | t) = softmax_m(equity(m) / 4)[observed]`.

The exact observed play is identified by the full set of newly occupied squares and physical tile identities, including blank status. Normalize `posterior(t) ∝ prior(t) * likelihood(observed | t)` across the complete candidate-token support. Use a stable log-sum-exp implementation. If any candidate rack cannot legally produce the observed play, or if support/probabilities fail integrity, invalidate the stage; do not drop that token or renormalize a reduced support.

The frozen baseline predictive probability is `prior(actual_leave)`. The treatment probability is `posterior(actual_leave)`. The per-play gain is `log(posterior(actual_leave)) - log(prior(actual_leave))`. No policy temperature, static-equity feature, prior, support, or eligibility change is fitted on development or confirmation data.

## Eligibility and leakage boundary

Include only a Macondo action satisfying all of these conditions:

1. `move_kind == play` and the reconstructed acting rack has exactly seven tiles.
2. The move consumes exactly six physical rack tiles and leaves exactly one physical tile before refilling.
3. The game is NWL23, the move is uniquely legal under Mitsake's reconstructed state, and the public unseen multiset after subtracting the move has nonempty support.
4. The acting rack label from the telemetry is exactly the rack reconstructed from the seed and legal history; after subtracting the six played physical tiles it yields one actual leave token present in the candidate pool.

The posterior predictor accepts only the board, the search player's own rack and unseen multiset from `PublicView`, and the observed legal move. It must not accept the Macondo rack label, reconstructed full `Game`, bag order, or hidden-state fields. Use the Macondo rack label only after the posterior has been emitted, to score and audit the actual leave. The scorer's caller and serialized output must keep predictive inputs separate from labels. No search-rack or full-game-state value may enter posterior computation.

Reconstruct each game from `Game.new(NWL23, seed)` and replay turns in order. Match every telemetry event to the reconstructed player, scores, board, rack sizes, bag size, and legal action. For the Macondo action, reconstruct legal plays using the replay state's acting rack and match the board delta uniquely; for search-seat moves, use the replay state's own rack. Apply every action to advance the deterministic bag RNG. Fail the whole stage on any replay mismatch, hash mismatch, tile-invariant failure, or rack-label mismatch. Never repair or selectively omit an integrity-failing game.

## Data and frozen environment

- Development: 20 fresh games, seeds **20270733–20270752**.
- Confirmation: 20 independent fresh games, seeds **20270753–20270772**, collected only if the frozen development advancement rule passes. If development fails, leave the block unused and retire it.
- Use pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, the M615 EX-182 union-control Mitsake settings, 12-second Macondo helper context, one Macondo thread, and the established rack-telemetry boundary. Use a new experiment ID, new collector output names, and separate stage artifacts. Do not reuse M615/M628 seeds or outcomes; no replacements, retries, pooling, or seed substitution.
- Preserve the M615 search settings: 8 trials, 12 candidates, rollout depth 2, 1200ms rollout cap, `equity_score_union`, max-score reply, legacy rollout utility, spread objective, native warmup. Freeze exact binaries, lexicon, configuration, environment, source, Python/Rust runtime, collector, replay/audit, and scorer hashes before collection.
- Per-stage collection wall cap: 3,600 seconds. Development and confirmation are independently frozen before scoring. Confirmation prediction scores and summaries remain unopened until its collection, replay audit, and hash freeze pass.
- No strength-panel outcomes, game spreads, or win rates are primary M629 metrics.

## Feasibility and metrics

Each analyzed split requires at least 15 complete game groups and at least 50 eligible one-tile-leave plays from at least 15 different games. If development misses either minimum, classify as cohort infeasibility and do not collect confirmation. If confirmation misses a minimum, report infeasible; do not replace seeds.

For each eligible play, calculate the log-score gain above. Average plays within each game, then average equally across games with eligible plays. The primary estimate is the mean game-cluster log-score gain. Calculate a two-sided 95% percentile interval with 20,000 game-cluster bootstrap resamples and fixed PRNG seed 629. Report all per-game counts and gains, prediction entropy, posterior/prior mass assigned to the actual leave, candidate support size, scorer runtime, and bootstrap uncertainty.

- **Development advancement:** feasibility minimum passes and the mean gain is at least **+0.02 nats per eligible play**. The interval is descriptive only. No model change, support reduction, or threshold tuning is allowed.
- **Independent confirmation:** use the unchanged model and criteria. Predictive improvement is supported only if the 95% game-cluster interval's lower endpoint is **greater than +0.02 nats per play**. Evidence against useful gain requires the upper endpoint at or below 0; otherwise report inconclusive. A feasible result with lower endpoint at or below +0.02 does not confirm.
- A zero or numerically underflowing posterior for the actual leave is a valid loss under the registered model and must remain in the log-score calculation; if it makes the mean non-finite, report a model feasibility failure, not a data exclusion.

## Falsification, limits, and promotion

Reject the registered useful-prediction hypothesis for this opponent/configuration if development fails the +0.02 advancement point or independent confirmation's upper endpoint is at most zero. A confirmation interval that overlaps the region from 0 through +0.02 is inconclusive. Any confirmed predictive gain establishes only calibrated hidden-leave prediction under this action-likelihood model.

Do not alter production rack sampling, search, defaults, champion, benchmark, official Macondo ladder, or promotion rules based on M629. Any integration requires a separate preregistered equal-compute decision/strength experiment against frozen Macondo and additional credible opponents. Keep M621 held-out values sealed.

## External source transfer and provenance

Richards and Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, enumerate possible opponent leaves, use unseen-tile counts for a hypergeometric prior, and condition that prior on a deterministic model of which play the opponent would select. Their example reduced 372 candidate leaves to 27, and the paper reports a 630-game result against Quackle 0.91. The work used TWL06 and its own static evaluator; those old strength results do not transfer as evidence to current NWL23/Macondo. M629 tests only the action-conditioned posterior mechanism and does not copy external code. Source: https://ijcai.org/proceedings/2007/239.

## Reproduction and stopping

Freeze all inputs and implementation before development collection. Score development once. Collect confirmation only after the frozen development gate passes; freeze its raw game streams and integrity report before revealing scored metrics. Preserve all failures and exact commands. No automatic promotion or champion change.
