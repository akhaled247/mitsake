---
title: EX-222 public-play-conditioned opponent rack posterior preregistration
agent_load: optional
---

# EX-222 — public-play-conditioned rack posterior vs `macondo-simming`

**Preregistered:** 2026-10-27, before implementation or panel runs.

## Hypothesis

Uniform rack samples ignore public evidence from the opponent's previous play. Conditioning sampled old racks on the tiles actually played, then weighting those hypotheses by how well the observed move compares with each rack's best static-equity alternative, should improve the current opponent-rack posterior. Propagating each hypothesis through a refill count sampled from its residual bag keeps draws consistent with the public tile counts without assuming refill letters are known. Better belief should improve the depth-2 reply distribution against a strong simming opponent.

Macondo documents Bayesian importance weighting of rack hypotheses by play likelihood, and its latest inference work adds replay-based ordering diagnostics and calibrated leave imputation ([PR #480](https://github.com/domino14/macondo/pull/480), [PR #531](https://github.com/domino14/macondo/pull/531)). These are mechanism references only; Macondo is GPL-3.0 and no code is copied. EX-222 uses mitsake's move generation, public board, racks unseen multiset, and independent likelihood implementation.

## Single intervention

Add an opt-in stateful model, `search_opponent_rack_model=observed_play_posterior`:

1. Track the previous public view and our selected move. At the next decision, recover opponent-placed tiles from the board delta and our own refill multiset from our rack transition. Validate that the current unseen multiset equals the prior unseen multiset minus our known refill tiles and the opponent's played tiles. The public transition reveals the opponent's refill count from bag counts, but not the refill letters; do not claim otherwise. Disable the update on an exchange/pass, inconsistent transition, or unavailable prior.
2. Draw 256 old-rack particles conditionally on containing the observed played-tile multiset. For each particle, compare the observed move's static equity with that rack's best static-equity play. Weight with `exp((observed_equity - best_equity) / 6.0)`; a rack that cannot produce the observed move receives zero weight.
3. Remove the played tiles from each old-rack particle, sample the refill count without replacement from that particle's residual bag, and retain the resulting current-rack particles. The current unseen multiset is checked against the public transition, while each rack and refill remains a legal subset of the residual world. Resample trial racks from the weighted posterior. When the posterior has no valid particles, fall back to the existing uniform sampler.
4. Pass pre-sampled racks into Rust depth-2 evaluation. All simulated refills continue to draw without replacement from each world's residual bag. No hidden rack contents or game RNG are read.

The six-point likelihood temperature and 256-particle budget are fixed for this EX; no post-result tuning. Record posterior update count, particle count, effective sample size, fallback count, sampling time, and exact-search timing.

## Court

EX-182 kwargs plus the posterior model:

- Opponent: `macondo-simming`
- `search_rollout_depth=2`
- `search_rollout_depth_ms_cap=1200`
- `search_candidates=12`
- `search_trials=8`
- `search_candidate_pool=equity_score_union`
- `search_reply_eval=max_score`
- `search_rollout_utility=legacy`
- `search_exact_endgame_tile_threshold=6`
- `search_opponent_rack_model=observed_play_posterior`
- `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`

## Seeds, panels, and artifacts

- Fresh block `20263901`–`20263920` registered in `docs/plan/benchmark-seeds.md`.
- Regression guardrail block `20263931`–`20263935` registered before the panel.
- Guardrail: 5 games vs `macondo-hasty-cgp`; diagnostic only, no strength promotion.
- SC-RUN: 5 games `20263901`–`20263905`, crushed-regression screen only.
- If not crushed, run the preregistered 20-game confirm on `20263901`–`20263920` and same-seed 20-game timelines.
- If crushed, no confirm; run matching timelines for the five screen seeds where resource limits allow.
- Results JSONs: `bench-external/EX-222_scrun_20263901_5games.json`; if warranted, `bench-external/EX-222_confirm_20263901_20games.json`.

## Gates

The 5-game SC-RUN may stop only if mean spread ≤ −40 or score rate ≤ 0.15. Classify the 20-game confirm using S4: significant win requires mean ≥ +8 and 95% CI lower > 0; significant loss requires mean ≤ −8 and CI upper < 0; otherwise ambiguous. No promotion on the screen. Rung 13 clears only with a significant-win confirm.

## Required diagnostics

Record mean spread and 95% CI, score rate, W-D-L, cap-hit fraction, posterior updates/ESS/fallbacks, exact-solve nodes/time, wall time, git revision, exact commands, and 3–5 loss patterns from matching timeline JSONL. Verify the posterior uses only public transitions and that residual tile draws remain legal and without replacement.
