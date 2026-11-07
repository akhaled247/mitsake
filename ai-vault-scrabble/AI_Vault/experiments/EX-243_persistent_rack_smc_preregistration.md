# EX-243 preregistration: persistent history-conditioned rack SMC

## Hypothesis

The one-step rack posterior (EX-222) fails to accumulate evidence across earlier opponent choices and rack transitions. A persistent 256-particle filter that conditions on every observed opponent play, conserves known tile transitions, and resamples low-weight hypotheses will produce a more informative rack distribution and improve the existing depth-2 response search against macondo-simming compared with a matched-budget EX-182 control.

This is exploration only. It cannot clear a ladder rung.

## Frozen package

Treatment enables one default-off mode, `persistent_observed_play_smc`, in the Python-to-Rust depth-2 path:

1. Initialize 256 uniformly sampled opponent racks from `PublicView.unseen` on the agent's first decision; retain per-particle rack hypotheses and normalized weights across that game.
2. When the agent next acts, use the previous public view, its own previous move, current rack/bag counts, and public board delta to reconstruct the observed opponent play and exact draw counts.
3. Condition each particle on the agent's known draw using the exact multivariate hypergeometric probability of drawing that tile multiset from the particle-specific residual bag. Give zero weight to particles that cannot supply the observed opponent tiles. For compatible particles, multiply by the unchanged EX-222 static-equity move likelihood at temperature 6.0. Do not change that likelihood, its temperature, or the score/equity conversion.
4. Remove the opponent's played tiles from each particle rack and sample the exact observed refill count from that particle's residual tile pool. Reject any state inconsistent with public unseen tiles, rack sizes, bag count, or tile multiplicity. If the opponent passes or exchanges and public history does not reveal the returned rack tiles, use the uniform-rack fallback for that decision and reinitialize from the next public unseen state.
5. Normalize the surviving particle weights. If ESS is below 128, apply systematic resampling to restore 256 equally weighted particles. If fewer than 16 valid hypotheses survive, or any public transition invariant fails, fall back to uniform rack sampling for that decision and reinitialize from the next public unseen state.
6. Feed the persistent weighted rack set to the existing Rust depth-2 search. Keep 12 `equity_score_union` candidates, 64 requested trials, score-based legacy utility/reply, threshold 6, spread objective, score-sacrifice guard, and a 6,000 ms cap. No ISMCTS, MCCFR, or other optional feature flag is enabled.
7. Log particle count, ESS before/after resampling, resampling events, valid hypotheses, transition fallbacks, history length, posterior sampling time, and actual search time.

## Registered seeds and panels

Fresh EX-243 blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration:

- Treatment screen vs `macondo-simming`: `20264486`–`20264490` (5 games).
- Same-budget EX-182 control screen: `20264491`–`20264495` (5 games).
- Treatment exploration confirm: `20264496`–`20264505` (10 games), only if the treatment screen is not crushed and the matched screen comparison merits continuation.
- Control exploration confirm: `20264506`–`20264515` (10 games), only with the treatment confirm.
- Treatment guardrail vs `macondo-hasty-cgp`: `20264516`–`20264520` (5 games), diagnostic non-collapse only.

Run both screens first. Each screen is capped at 2 hours; the combined 20-game exploration confirm is capped at 4 hours. A timed-out panel consumes its seeds and has no strength inference. Replay same-seed timelines for all completed games with treatment flags mirrored. Record exact commands and the dirty-tree revision status.

## Gates and analysis

- Before implementation: full pytest baseline; preserve every quality floor.
- Before panels: Rust tests for systematic-resampling frequencies and normalization; exact tile conservation with blanks, duplicates, bag exhaustion, exchanges/passes, and alternating own/opponent draws; first observation matches the intended uniform prior; multi-turn posterior consistency; hidden-rack non-leakage; release native build; focused Python/Rust parity tests; full pytest.
- Primary exploration statistic: treatment mean spread minus matched-control mean spread and its 95% Welch CI across the eligible confirm arms. Positive exploration evidence requires difference ≥ +8 and CI lower > 0. Screens do not clear rungs.
- A treatment screen with mean spread ≤ −40 or score rate ≤ .15 is crushed; do not run confirms. If the screen is ambiguous, decide within the exploration budget whether evidence merits the confirm.
- Report both means and 95% CIs, score rates, difference and Welch CI when available, per-move search and opponent time, cap hits, ESS/resampling/fallbacks, replay divergence, and 3–5 loss patterns.
- Formal rung 13 promotion remains frozen to the official EX-182 1,200 ms court and its significant-win requirement. Exploration success only motivates a locked, separately preregistered promotion panel on fresh seeds.

## Baseline, boundaries, and provenance

Baseline after EX-242 implementation: full pytest **452 passed, 1 skipped**. Tree was dirty at revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`.

Sources: Richards & Amir (2007), [*Opponent Modeling in Scrabble*](https://ijcai.org/proceedings/2007/239); Doucet, Godsill & Andrieu (2000), [*On Sequential Monte Carlo Sampling Methods for Bayesian Filtering*](https://doi.org/10.1109/78.857623); Gilks & Berzuini (2001), [*Following a Moving Target—Monte Carlo Inference for Dynamic Bayesian Models*](https://doi.org/10.1111/1467-9868.00280). No source implementation or protected data is copied.
