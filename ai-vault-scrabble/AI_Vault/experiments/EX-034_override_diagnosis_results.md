# EX-034 results — stored EX-033 overrides

Preregistration: `EX-034_override_diagnosis_preregistration.md`. No new games. No champion change (D-034).

Source: 233 primary rows, 10 games, in `EX-033_stage_margin_main_2026-10-14.json`. Intervals resample those games. Bootstrap seed `20261631`. Leave-one-game-out is not an independent sample.

## Agreement

Search and the heuristic pick the same move on **100 / 233** positions. Agreement rate **0.429**, 95% CI **0.368 to 0.491**.

The other **133** are overrides. Their mean margin is **−1.654**, median **−2**, 95% CI **−3.086 to −0.571**. Percentiles: p10 −12, p25 −6, p50 −2, p75 2, p90 10. Dropping any one game leaves the disagreement mean between **−2.044 and −1.150**.

## Concentration

79 disagreements have a negative margin. The 8 most negative (10%) hold **0.358** of that negative mass. The worst game holds **0.172**. Both are below 0.50, so the label is **SPREAD**. A handful of overrides does not account for the negative result.

## Components

Paired predicted reply is **unavailable**. Only the selected search move has `search_predicted_mean_reply`.

The favoring term is the stored equity piece that most helps the search move. It is not a cause.

| Favoring term | Overrides | Games | Mean margin | Mean score gap (S−H) | Mean leave gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stored terms oppose | 68 | 10 | −2.147 | −3.368 | −0.915 |
| Leave | 50 | 10 | −3.320 | −5.440 | +1.596 |
| Score | 12 | 8 | +7.083 | +1.833 | −1.625 |
| Exposure | 3 | 2 | +2.333 | −5.667 | +1.433 |

On 68 overrides, score, leave, and exposure all fail to favor search, and the mean margin is still negative. On 50, leave is higher by about 1.6 while immediate score is lower by about 5.4. The 12 overrides that do score more are a small group with a positive point estimate, not a confirmed benefit.

Among the 79 harmful overrides, search's immediate score is lower on **0.911**, 95% CI **0.859 to 0.965**. That passed the locked gate.

## Exploratory rule

The only rule tried: keep the heuristic move when search's immediate score is strictly lower. It rejects 97 overrides. On these same 10 games the policy mean is **+0.592**, 95% CI **0.088 to 1.137**. Leave-one-game-out stays positive.

That interval is not a confirmation. The rule was applied to the sample that suggested the score-sacrifice pattern. Held-out seeds `20261640`–`20261649` were not run. The champion is unchanged. This is not a win rate.

## Tests

`python -m pytest tests/test_ex034_override_diagnosis.py -q --tb=short`. Exit 0. 7 passed. The script does not play games.
