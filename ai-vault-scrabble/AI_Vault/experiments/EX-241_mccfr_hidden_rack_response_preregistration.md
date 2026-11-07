# EX-241 preregistration: chance-sampled CFR+ for hidden-rack responses

## Hypothesis

The EX-240 complete-game rollout package did not outperform matched EX-182. Its fixed static-equity rollout policy did not model how an opponent selects a tactical response conditional on its private rack. A chance-sampled Counterfactual Regret Minimization Plus (CFR+) solver over a compact root-action / hidden-rack / opponent-response game will identify a stronger mixed root policy against rack-conditioned replies than EX-182's fixed max-score reply under the same 6,000 ms per-decision budget.

This is an exploration experiment. CFR+ convergence results do not guarantee strength for our finite abstract game or one-shot action selection. Exploration cannot clear a rung.

## Frozen package

Treatment enables one new default-off Rust mechanism, `search_depth2_mccfr_rack_response`:

1. Generate the 12 EX-182 `equity_score_union` root placements.
2. For each CFR+ iteration, sample one opponent rack uniformly without replacement from unseen tiles and shuffle the residual bag independently. This chance sample is hidden from the root player.
3. Construct a finite local extensive-form abstraction. The root chooses among the 12 public candidates before the opponent rack is dealt. The opponent observes its rack and the root move. Its information-set abstraction is keyed by root candidate plus its best legal score-reply band (`<30`, `30–49`, `50+`, or no legal play). Its response actions are the four highest-score legal plays plus the best static-equity play if distinct; if no play is legal, use the existing pass/exchange transition.
4. Leaf utility is the existing depth-2 legacy spread value after the selected root move and forced opponent reply, including the engine's best immediate root counter. The official evaluator, exact endgame threshold 6, and score-sacrifice guard remain unchanged.
5. Run chance-sampled CFR+ updates with regret matching+, alternating player updates and linear strategy averaging. Reuse the sampled rack across both player traversals within an iteration. Cap at 512 iterations or 6,000 ms, whichever comes first. Sample the engine's root move from the average regret-matched root strategy using its seeded RNG. If no complete iteration finishes, use the EX-182 highest-ranked root candidate for that decision.
6. Log completed iterations, average root strategy probabilities/entropy, response action visits, information-set count, cap hits, fallback decisions, and actual search time.

No full-game rollout, posterior update, stochastic top-K policy, parallel workers, progressive widening, or EX-222/223 constant changes are enabled. The matched control is unchanged EX-182 at 6,000 ms, 12 roots, `equity_score_union`, with 64 requested trials.

## Registered seeds and panels

The fresh EX-241 blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration:

- Treatment screen: `20264416`–`20264420` (5 games vs `macondo-simming`).
- Matched EX-182 control screen: `20264421`–`20264425` (5 games vs `macondo-simming`).
- Treatment confirm: `20264426`–`20264435` (10 games if eligible).
- Matched control confirm: `20264436`–`20264445` (10 games if eligible).
- Treatment guardrail: `20264446`–`20264450` (5 games vs `macondo-hasty-cgp`).

Screens run sequentially. Run both 10-game confirm arms if the treatment screen is not crushed and the solver completes iterations. Each five-game screen has a 2-hour wall cap; the combined 20-game confirm has a 4-hour cap. Any capped run is incomplete, consumes its seeds, and has no strength inference. Replay same-seed timelines for every completed game with all court flags mirrored.

## Gates and analysis

- Primary discovery comparison is independent-arm treatment mean spread minus control mean spread on the registered 10-game confirm arms. A positive signal requires **difference ≥ +8 and 95% Welch CI lower bound > 0**. Pair both mean spread and 95% CI in all summaries.
- A 5-game screen is crushed at mean spread ≤ −40 or score rate ≤ .15. A screen cannot clear a rung. Follow the frozen treatment-based stop rule: stop only for correctness failure, crushed treatment, or zero completed solver iterations; otherwise complete both confirm arms within cap.
- Report each arm's mean spread and 95% CI, score rate, realized search ms/decision, cap-hit/fallback fraction, complete MCCFR iterations, root-strategy entropy/action probabilities, opponent-response abstraction coverage, and panel wall time.
- Guardrail is diagnostic non-collapse only. No exploration result clears a rung or changes champion defaults.
- Before any panel require CFR+ unit tests on known small zero-sum matrices (including matching pennies), invariants for probability normalization and regret updates, legal Scrabble response/transition tests, hidden-rack non-leakage checks, fallback behavior, Rust/Python parity where applicable, release build, focused Python tests, and full pytest. Never run full pytest concurrently with a panel.
- Keep the official promotion court frozen at EX-182: Rust depth 2, 1,200 ms, 12 candidates, eight requested trials, `equity_score_union`, uniform racks, max-score inner reply, spread objective, legacy transition, threshold 6.

## Baseline and provenance

Pre-EX-241 implementation baseline: full pytest **448 passed, 1 skipped in 388.27s** after EX-240.

Sources: Zinkevich, Johanson, Bowling, and Piccione, [“Regret Minimization in Games with Incomplete Information”](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf); Lanctot, Waugh, Zinkevich, and Bowling, [“Monte Carlo Sampling for Regret Minimization in Extensive Games”](https://www.cs.cmu.edu/~kwaugh/publications/nips09b.pdf); Google DeepMind [OpenSpiel CFR implementation](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/cfr.py) (Apache-2.0, algorithm reference only). Implementation will be an independent rewrite; no code is copied.
