# M615 preregistration: online Bayesian reply-policy type inference

**Date:** 2026-11-14. **Class:** held-out action-prediction diagnostic; no strength claim.

## Family and lineage

- **Primary family:** Data, opponent characterization, or empirical behavioral models. This is the first family change after M613 and M614's consecutive Search structure/endgame experiments.
- **Mechanism:** infer one latent reply-policy archetype online from that opponent's observed plays within the current game; do not infer hidden rack composition and do not change Mitsake's policy or rollout code.
- The selection rationale and three-family comparison are in `M-614_post_disposition_research_slate.md`.

## Hypothesis

Macondo's public play choices within a game contain enough evidence about its reply-policy style that a fixed, small Bayesian mixture over frozen choice policies predicts later choices better than always using `softmax(static_equity/4)`. This tests whether online opponent characterization adds predictive information beyond M565's fixed model. The transfer is inspired by Bayesian opponent-model methods; no poker equilibrium prior, private-card update, external code, or learned parameter is imported.

## Frozen policies and update

For each Macondo play in a game, enumerate the complete legal play set from the observed pre-move board and the actual acting rack captured only after the choice. For each legal move (m), compute immediate score (s(m)) and Mitsake static equity (e(m)). The three fixed archetypes are:

1. (q_1(m|s)=\mathrm{softmax}(s(m)/8))
2. (q_2(m|s)=\mathrm{softmax}(e(m)/4)) (the M565 fixed-model baseline)
3. (q_3(m|s)=\mathrm{softmax}(e(m)/8))

At the start of each game, assign equal prior probability 1/3 to the three latent types. Before scoring play (t), predict its chosen move with the posterior mixture (p_t(m)=\sum_j w_{t,j}q_j(m|s_t)). After recording its predictive score, update (w_{t+1,j}\propto w_{t,j}q_j(m_t|s_t)). Reset the posterior at every game boundary. No hyperparameter, temperature, feature, prior, archetype, or threshold is fitted on M615. Exchanges, passes, and terminal playout settlement actions are integrity-audited but excluded from the play likelihood and do not update the posterior, matching M565's play-only estimand.

## Data and split

- Use pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, the EX-182 union-control Mitsake configuration, 12-second Macondo context, one Macondo thread, and the same rack-telemetry boundary as M565. Search-seat rack telemetry is forbidden. Record exact binary/data/config hashes.
- Development: seeds **20270493-20270512**, 20 games.
- Confirmation: seeds **20270513-20270532**, 20 games, collected only if development advances. Never inspect confirmation action scores or summary metrics before that gate. If development fails, leave this block unspent and record it as retired unused.
- No replacements, retries, pooling with M565, or seed substitution. Per-stage collection cap: 3,600 seconds. Freeze raw games, turn streams, scorer, runtime, and split hashes before scoring each stage.
- Require at least 15 complete game groups and 200 eligible legal plays in each analyzed split. If the development minimum fails, stop before model scoring. Confirmation feasibility is assessed only after the development gate passes.

## Metrics and gates

For each eligible play, record `log p_t(actual) - log q_2(actual)`. Average within game, then equally across games. The primary statistic is the mean game-cluster gain in nats per play; compute a two-sided 95% percentile interval from 20,000 game-cluster bootstrap resamples with fixed seed 615.

- **Development advancement:** at least 15 complete games and 200 plays, and point estimate at least **+0.02 nats/play**. No interval-based selection or archetype changes on development.
- **Independent confirmation:** same feasibility minimum; support requires the confirmation interval's lower endpoint **> +0.02 nats/play**. If the upper endpoint is <=0, classify as evidence against the adaptive mixture; otherwise inconclusive.
- Report per-game score, eligible/excluded action counts, type-posterior entropy by turn, and scorer runtime. Posterior diagnostics are descriptive and cannot replace the primary gate.

## Correctness, falsification, and limits

Require pinned opponent/version/lexicon identity, no search-rack leakage, exact legal-action replay for every scored move, unique board-delta reconstruction, tile conservation, and a normalized finite probability distribution for every archetype and mixture. A parse, replay, legality, rack, or hash failure invalidates that stage before scoring.

The hypothesis is rejected for this cohort if development misses +0.02 nats/play; it is not permissible to alter archetypes or thresholds afterward. A development pass followed by a confirmation interval that does not clear +0.02 is not a verified predictive improvement. Even a positive confirmation establishes action prediction only. It does not show stronger decisions, better hidden-rack inference, or improved play against Macondo. A separately preregistered equal-compute decision/strength experiment is required before any engine integration or promotion consideration.

## Source transfer and provenance

- Ganzfried & Sandholm, *Game Theory-Based Opponent Modeling in Large Imperfect-Information Games*, AAMAS 2011: https://www.cs.cmu.edu/~sandholm/opponentModeling.aamas11.pdf. Their DBBR mechanism observes action frequencies, combines them with an approximate-equilibrium prior, and updates an opponent model online before responding. They assume a useful equilibrium prior and enough observations in relevant public histories; Scrabble has no available equilibrium prior, so M615 tests only a compact predictive mixture.
- Ganzfried & Sun, *Bayesian Opponent Exploitation in Imperfect-Information Games*, 2016: https://arxiv.org/abs/1603.03491. Their posterior-mean response result and Dirichlet methods motivate a finite Bayesian mixture, while the paper explicitly identifies unobserved private information as a difficulty for direct conjugate updates. M615 does not update hidden racks.
- M565's fixed `softmax(static_equity/4)` on fresh Macondo v0.13.9 games is a frozen model component, not a reused outcome cohort. M602's full-support rollout harm stop motivates the offline-only boundary.

## Reproduction and stopping

Freeze before data collection: this preregistration, seed ledger, Macondo v0.13.9 binary and NWL23 data, EX-182 configuration, collector, turn observer, scorer, Python/Rust environments, lexicon, and all source hashes. Run development first. Do not collect confirmation games unless its frozen advancement rule passes. No production defaults, champion, official benchmark, or EX-182 setting changes.
