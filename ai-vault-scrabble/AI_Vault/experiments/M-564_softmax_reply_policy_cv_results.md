# M564 results: grouped-CV softmax reply-policy likelihood

**Status:** Strong exploratory model-selection signal; not independent confirmation.

## Frozen comparison

On the 20 complete M563 games (12-second Macondo context), M564 compared a score-only softmax with a softmax over `U_lambda = (1-lambda)*score + lambda*static_equity`. The five outer folds were fixed by game index modulo five. Each fold selected temperature and, for the treatment, lambda using only its 16 training games. The 239 observed plays were evaluated on held-out games; 16 exchanges were excluded.

## Result

The mean equal-game-weighted held-out log-likelihood improvement was **+0.490 nats per play**, with a game-cluster bootstrap 95% interval **[+0.290, +0.693]**. The registered exploratory threshold (>+0.05 nats lower bound) passed.

Every training fold chose `lambda=1` (static equity). Four folds chose temperature 4; one chose temperature 8. The score-only control chose temperature 8 in all five folds. The treatment's per-game held-out log-likelihood gain was positive on 17/20 games.

## Interpretation and limits

This is materially different evidence from raw action-rank comparison: a probabilistic leave-aware policy assigned substantially more probability to Macondo's selected play than a separately temperature-calibrated score-only policy. It supports testing a static-equity softmax as an opponent action-likelihood model. M564 is exploratory because M563's secondary rank results motivated the model family, the folds share overlapping training data, and all data come from one Macondo version at one budget. It does not establish rack-inference calibration, strategic value, or playing-strength improvement.

M565 will prospectively compare the frozen treatment `lambda=1, temperature=4` with the frozen control `lambda=0, temperature=8` on new games at the same 12-second Macondo context. No parameters will be refit on M565. No production, champion, default, or promotion change follows from M564.

See the preregistration, analysis freeze, and row-level results JSON for the folds and per-game outcomes.
