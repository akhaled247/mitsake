# Benchmark protocol

Use this for every match that might support a claim.

1. Name the git revision, lexicon file, endgame mode, agent names, seeds, and who starts.
2. Alternate the starting seat. `play_series` gives agent A the even indexes.
3. Give both sides the same decision procedure budget. For one-ply agents that budget is "full legal-move list, one evaluation." For search, record candidates, trials, and wall time.
4. Report games, wins, draws, losses, score-rate, mean score difference, and a 95% interval. The code uses the sample standard error. If every game has the same outcome, also report a Wilson interval, because the normal interval collapses.
5. Do not call a result significant on fewer games than the preregistered sample. A single demo game is a demo.
6. Keep the test lexicon and ENABLE results in separate sentences. Never label an ENABLE game as CSW24.
7. An external opponent, when one exists, must be named with version and settings. If it cannot be run, say so. Do not invent a win rate.
8. Ablation: full agent, agent without the new piece, previous baseline. An oracle that sees the hidden rack is allowed only as a diagnostic, and its moves are not the engine's moves.

Rough standard error for a win rate `p` over `n` independent games is `sqrt(p(1-p)/n)`. Score-rate in this project can be 0.5 on a draw, so the code uses the empirical standard error of the outcome instead of the Bernoulli formula. That is the right SE when draws exist. It is the wrong thing to trust when `n` is 1 or when `p` is 0 or 1 and the variance is 0.
