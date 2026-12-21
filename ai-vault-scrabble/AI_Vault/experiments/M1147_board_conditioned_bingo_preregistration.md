# M1147: board-conditioned next-turn bingo opportunity

Status: registered before M1147 cohort preflight and world sampling. This is a predictor diagnostic, not a strength test.

## Question

Does KLV2 value of Mitsake's retained leave track the chance of a legal bingo on the actual board after the opponent's intervening best-score play and our refill? M1138 measured intrinsic bingoability only on an empty board; M1145/M1146 found that board-specific blocking based on small public rack samples did not yield a useful policy signal.

## Cohort and information boundary

Use 12 outcome-blind legal-play views from M1126 depth-2 traces, four each for bag phases early (>=45), middle (20-44), and late (7-19), with distinct clusters. Use the deterministic M1144 cohort selector and freeze all view/action hashes before utility sampling. Require seven tiles on our rack, at least six static-equity roots, local NWL23/KLV2, and exact public inventory conservation. Outcomes and the opponent's recorded future rack are excluded.

## Common-world simulation

For each view, sample 128 deterministic unseen-tile worlds. Sample a hidden opponent rack uniformly without replacement from public unseen; both the opponent rack and each root's refill are shared/common across roots by world ID and shuffled draw order. For each of the six static-equity roots: apply our move, refill our rack from the residual bag, generate the opponent's legal plays on the resulting board, apply its maximum-score play (or pass if none), then test whether our refilled seven-tile rack has any legal seven-tile play on that board. This binary measure is next-turn bingo availability, not chosen-play probability, score, equity, or win probability. Do not draw the opponent's post-move replacement rack because it cannot affect the board or our bingo legality.

## Analysis and interpretation

Report per-root leave values, per-world outcomes, bingo counts/rates, within-view Spearman correlation, and the fraction of views where the highest-leave root also has the highest estimated board-conditioned bingo rate. Bootstrap the mean correlation across views with nonconstant root bingo rates (10,000 replicates; seed 1147); preserve and report constant-rate views as undefined rather than dropping them silently. Verify all public and simulated tile counts, legal roots, opponent replies, and final rack sizes.

Strong association (mean >=0.50 and 95% lower bound >0.25) supports KLV2 as a useful proxy under this richer board process and argues against a separate simple bingo feature. Weak association (mean <0.20 or 95% upper bound <0.40) permits a separate prospective policy screen for board-conditioned leave value. Intermediate or sparse/constant outcomes are inconclusive. No outcome authorizes production integration or a strength claim without a separate registered policy and strength comparison.

## Reproducibility

Persist preflight fixtures before worlds, progress, per-world outcomes, runtime, and local source/lexicon/KLV2 hashes. No match seeds, games, external services, or champion changes.
