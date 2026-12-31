# What the frozen outcome model adds after accounting for the turn

**Exploration · 27 December 2026 · released M1474, M1475 and M1476 controls**

Keep the [prefix correction](PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.md).
The frozen M1373 network was built for a player who has just moved. Most
of its apparent pre-move deficit disappears in a simple turn sensitivity
check. The remaining differences are small relative to variation across
deals. There is no basis here to prefer an action, train a successor or
claim competitive gain.

## Two observation times

The [calculator](tools/post_action_residual.py) independently constructs
5,331 pre-move rows over 440 games and 220 distinct seat-paired deals.
Only earlier moves can mark owners. The play flag stays constant here, as
in the correction. I verified the correction's baseline and network
Brier and log loss on each cohort to 0.00001.

For 4,891 rows, a later Search turn records the actor's own rack after
refill. The other player's move cannot modify that rack. The post-action
position uses the earlier **after-board**, updated owners, scores and bag
just before the reply, and that post-refill rack. Checks cover board
continuity, tile expenditure, refill against public unseen counts,
rack size, and one own exchange. The final Search decision of each
game is absent by construction. This conditions on another Search turn
occurring. The refill would be unknown when choosing the action.
Terminal labels enter scoring only after computing the forecasts.
The M1476 post-action row count and both proper scores reproduce M1486
within 0.00001. No private opponent allocations enter either evaluation.

## Turn sensitivity

For the score baseline, final spread is normal with mean equal to current
actor lead and SD `25 sqrt(1 + bag/8)`. A draw lies between −0.5 and +0.5.
The tempo variant adds 15 to the mean before Search moves and subtracts
15 after Search moves. A half-turn of 15 is a heuristic. It was held
fixed across the three cohorts. The blend averages the model and tempo
probabilities equally. All entries below are summed three-class Brier
losses, lower is better. The standard error for a difference uses
paired deal totals of row differences centered at the overall row mean,
with the finite cluster adjustment. Rows within a deal can be dependent.

| Post-refill control | Rows | Score | Tempo | Model | Model − tempo ± SE | Blend | Blend − tempo ± SE |
|---|---:|---:|---:|---:|---:|---:|---:|
| M1474 | 1,341 | .30765 | .28290 | .27844 | −.00446 ± .01157 | .27381 | −.00908 ± .00586 |
| M1475 | 1,338 | .33748 | .30227 | .29237 | −.00990 ± .01290 | .29048 | −.01178 ± .00673 |
| M1476 | 2,212 | .38323 | .35466 | .35001 | −.00465 ± .00971 | .34461 | −.01005 ± .00502 |

The model advantage over tempo is below one SE in each cohort. Equal
weight per game leaves the sign unchanged. At post-action bag 1–6 the
differences are −.00157, −.01443 and −.02813 on 83, 90 and 152 rows.
At bag zero they are −.00764, +.00950 and +.01037. Blending can help
simply by reducing calibration error. These are adaptive comparisons.

In a separate sensitivity check, add 30 to the actor's **score and lead**
features before inference on pre-move positions. This is the gap between
the two assumed turn offsets. It is an artificial feature perturbation,
never a change to game scoring or to the target.

| Pre-move control | Rows | Score | Tempo | Model | Shifted model | Shifted − tempo ± SE |
|---|---:|---:|---:|---:|---:|---:|
| M1474 | 1,461 | .29272 | .29009 | .32191 | .28913 | −.00097 ± .01080 |
| M1475 | 1,458 | .29694 | .30424 | .32040 | .29426 | −.00998 ± .01145 |
| M1476 | 2,412 | .34999 | .35244 | .37876 | .35446 | +.00202 ± .00880 |

The shift removes much of the raw loss gap. It cannot identify why.
For instance, a fixed score shift can also cancel a general calibration
bias. The shift loses to score alone in the largest cohort.

## Can forecasts distinguish identical scores and bag counts?

Pair positions at exactly equal **actor lead and bag count**, excluding
pairs sharing a deal. Swap their original unshifted predictions. A method
using only lead and bag has zero cost under every swap. For predictions
p and q and one-hot outcomes y and z, mean Brier increase per row equals
`(p − q) · (y − z)`. Positive values favor the original assignment.
Every unordered pair counts once. Delete each of the 220 deals and all
its incident pairs for the jackknife SE. Direct Brier enumeration with
repeated rows per deal, mismatches and four deal deletions reproduced
the formula and SE on a synthetic check.

| Timing and comparison | Pairs | Different labels | Swap cost ± SE |
|---|---:|---:|---:|
| Pre, all | 29,070 | 14,139 | .02192 ± .00890 |
| Pre, within cohort | 10,172 | 5,006 | .01923 ± .00911 |
| Pre, from third ply | 1,080 | 265 | .01262 ± .00843 |
| Pre, within cohort from third ply | 352 | 106 | .01632 ± .01585 |
| Post, all | 1,359 | 476 | .01740 ± .00963 |
| Post, within cohort | 467 | 165 | .02559 ± .01284 |
| Post, from third ply | 798 | 187 | .00963 ± .01294 |
| Post, within cohort from third ply | 267 | 68 | .02060 ± .01810 |

Over 96% of pre-move pairs disappear on excluding the first two plies.
Pairs heavily weight common states and reuse deals. The apparent residual
association could reflect rack, score levels, board, turn or selection.
It gets less precise away from the opening. Any future use should first
distinguish **alternative moves at the same decision**, integrate unknown
refills and vary the reply model. A ranking of different positions does
not establish such discrimination. DEV-1489 remains separate negative
evidence for its particular leaf evaluation.

## Reproduce locally

```powershell
mitsake\.venv\Scripts\python.exe -B docs\research\discovery\tools\post_action_residual.py
```

The script prints aggregate JSON with full control hashes verified by
[paired_prefix.py](tools/paired_prefix.py). Frozen weights are
`M1373_models/candidate.pt` with SHA-256
`5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31`.
References under `ai-vault-scrabble/AI_Vault/experiments/` are
`PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.json` and
`M1486_zero_shot_validation.json`. CPU PyTorch 2.14.0, one thread.
No fitting, new games, seed allocation, search integration or defaults.
