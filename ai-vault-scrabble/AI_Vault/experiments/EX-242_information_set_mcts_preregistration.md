# EX-242 preregistration: shared information-set MCTS for hidden-rack responses

## Hypothesis

EX-241's compact CFR+ response game did not beat the matched EX-182 control. Its rack-conditioned action abstraction and regret-based root policy may not use a finite per-move budget effectively. A single-observer Information Set Monte Carlo Tree Search tree with availability-adjusted response selection will pool evidence across opponent-rack determinizations and choose root plays that perform well across hidden racks, beating the same-cap EX-182 control.

This is exploration only. A positive result cannot clear a ladder rung.

## Frozen package

Treatment enables one default-off Rust mechanism, `search_depth2_ismcts_rack_response`:

1. Start with the 12 EX-182 `equity_score_union` root candidates.
2. For each iteration, sample one opponent rack uniformly without replacement from unseen tiles and a residual draw order. Restrict the iteration to legal actions in that sampled world.
3. Traverse a compact root-play → opponent-response → root-counter tree. Root action identity and public board/action history define shared nodes across sampled racks. Opponent response nodes represent the root observer's information set; only replies legal with the sampled rack are available on that iteration.
4. Bound each sampled opponent response set to the four highest-score legal plays plus the highest static-equity play if distinct. If no play is legal, use the existing legal pass/exchange transition.
5. Select among currently legal actions using UCB1 with the parent-visit numerator replaced by the number of visits on which that action was available (subset-armed bandit correction). Use a frozen exploration constant `c=0.7`, following the published ISMCTS study. Backpropagate legacy depth-2 spread utility after the root's best immediate counter. Select the root action with the most visits, using mean backed-up value only to break visit ties.
6. Stop at 512 iterations or 6,000 ms per decision. If no full iteration completes, choose the EX-182 top-ranked root candidate. Keep the official evaluator, exact threshold 6, and score-sacrifice guard unchanged.
7. Log iteration count, root visit/value distribution, response action availability/visit counts, sampled rack-world coverage, mean entropy of root visit fractions, cap hits, fallbacks, and actual elapsed search time.

The mechanism is shared information-set tree search; it is not a CFR update, independent tree per determinization, root-only PUCT allocation, posterior update, or full-game rollout. No other experimental feature flag is enabled.

## Registered seeds and panels

Fresh EX-242 blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration:

- Treatment screen: `20264451`–`20264455`, 5 games vs `macondo-simming`.
- Matched EX-182 control screen: `20264456`–`20264460`, 5 games vs `macondo-simming`.
- Treatment confirm: `20264461`–`20264470`, 10 games if eligible.
- Matched control confirm: `20264471`–`20264480`, 10 games if eligible.
- Treatment guardrail: `20264481`–`20264485`, 5 games vs `macondo-hasty-cgp`.

Run both screens first. If treatment is not crushed and the tree completes iterations, run both registered confirm arms. Each screen has a 2-hour wall cap; the combined 20-game confirm has a 4-hour cap. A capped run is incomplete, consumes its seeds, and has no strength inference. Replay same-seed timelines for every panel game with flags mirrored.

## Analysis and gates

- Primary discovery comparison: treatment mean spread minus matched control mean spread across the registered confirm arms. Positive signal requires **difference ≥ +8 and 95% Welch CI lower bound > 0**.
- A 5-game screen is crushed at mean spread ≤ −40 or score rate ≤ .15. Screens do not clear a rung.
- Report both arm means and 95% CIs, score rates, treatment-control difference and 95% Welch CI, search ms/decision, cap-hit/fallback fractions, iterations, response availability, rack-world coverage, and replay divergence. Inspect opening bingos, reply misses, endgames, and timeouts.
- Hasty guardrail is diagnostic non-collapse only. No exploration result clears a rung or changes defaults.
- Before panels: Rust unit/invariant tests for UCB availability, availability-set correctness, and tree information-set sharing; legal reply/transition and hidden-rack non-leakage tests; release build; focused tests; and full pytest. Preserve all quality floors.
- Same-cap exploration control uses EX-182 search at 6,000 ms, 12 candidates, 64 requested trials, `equity_score_union`. The official promotion court remains frozen at EX-182: 1,200 ms, 12 candidates, 8 trials, uniform racks, max-score reply, spread objective, legacy transition, threshold 6, and the existing score guard.

## Baseline and provenance

Pre-implementation baseline after EX-241: full pytest **450 passed, 1 skipped**. Tree was dirty at revision `24f491e`.

Mechanism source: Peter I. Cowling, Edward J. Powley, and Daniel Whitehouse, [*Information Set Monte Carlo Tree Search* (2012)](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf), especially its single-observer ISMCTS and subset-armed availability correction. The implementation will be an independent rewrite; no source is copied.
