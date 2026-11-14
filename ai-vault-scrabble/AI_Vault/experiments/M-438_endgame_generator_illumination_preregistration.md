# M438: Public endgame generator illumination pilot

## Hypothesis and mechanism

The source policy changes the reachable endgame phenotype. M433's five training games contained three groups with an empty bag, combined racks at most six, and candidate slates at least 16 (observed slate sizes 17, 20, and 22). M436's 15 Macondo-hasty games contained 11 rows satisfying the first two conditions but none with a slate of 16. The hypothesis is that a policy which explicitly preserves board frontier can produce more wide-slate exact-endgame positions than score-greedy or static-equity self-play.

This tests only position-source feasibility. It does not test move quality, M431, general playing strength, or natural opponent frequency.

## Frozen comparison

This fresh seed block repeats the M437 preregistered mechanism comparison after M437 was invalidated by a pre-freeze launch. M437 traces remain unopened and are not reused.

- Use five fresh common seeds, `20267495-20267499`, under three deterministic self-play controllers: maximum immediate score (greedy), maximum static equity (equity), and frontier-seeking. Each controller plays both seats in its own games.
- Frontier-seeking lexicographically maximizes the change in the number of empty orthogonal frontier squares after a legal placement, then immediate score, static equity, and stable move ordering. If no play exists, use the engine's legal fallback exchange/pass behavior.
- Measure each game's count of public states with empty bag and combined racks at most six, the count among those whose frozen equity/score-union candidate slate has at least 16 moves, and the maximum slate size among exact-eligible states.
- Record only seed, controller ID, game-completion status, row counts, and slate-size summaries. Do not store move identities, chosen actions, candidate values, score outcomes, hidden racks, or future draws.
- Five seeds are paired across controllers. This is a low-power exploratory mechanism screen; report paired game-group counts descriptively, with no inferential strength claim.
- Hard-cap each five-game controller batch at 900 seconds; hard-cap the whole run at 2,700 seconds with an external process-tree watchdog. Any timeout/error retires the full seed block; no retries or substitutions.

## Predictions and falsification

Prediction: frontier-seeking self-play will produce at least one qualifying game group and a higher paired qualifying-group count than greedy self-play. The static-equity policy tests whether any gain is merely due to ordinary rack-aware play.

The hypothesis is not supported in this pilot if the frontier controller produces zero qualifying groups, or if it does not exceed greedy on the paired group count. A positive pilot only licenses a separately preregistered fresh feasibility replication; it does not license reading move-level data or evaluating M431.

## Analysis boundary

Use only public eligibility summaries. No model fitting, outcome comparisons, candidate/action inspection, validation or test access, or champion promotion. Preserve all three controller traces and failures. The seed block and exact code/runtime hashes are frozen before launch.
