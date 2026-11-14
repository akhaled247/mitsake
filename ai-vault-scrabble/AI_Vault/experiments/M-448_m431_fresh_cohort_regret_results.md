# M448 result: M431 on fresh mobility-source validation states

## Outcome

The M447 audit unlocked 22 high-branch validation rows across 11 game groups. The frozen paired analysis completed all 22 rows in 19.541 seconds.

| Measure | Result |
|---|---:|
| Baseline exact solves completed | 22/22 |
| M431 treatment exact solves completed | 22/22 |
| Incomplete solves | 0 |
| Differing actions | 0/22 |
| Mean game-macro treatment-minus-baseline regret | 0 points |
| Validation groups improved | 0/11 |
| Maximum decision latency | 1,449.078 ms |
| Maximum search exact nodes | 19,764 |

All actions were legal. Because every exact solve completed in both arms, the preregistered timeout-incumbent mechanism was not activated. The result is classified as no signal, as preregistered. The negative regret gate also did not pass.

## Interpretation

M446/M447 successfully generated more bag-empty endgames with candidate slates of at least 16 moves, but this descriptor did not identify positions where the exact solver was likely to time out. On these validation states the median exact node count was only 561 and the slowest decision took about 1.45 seconds under a 5.75-second exact budget.

This does not falsify the completed-root incumbent on positions that actually time out. It falsifies the assumption that slate width alone is a useful enough proxy for that condition in this source distribution. M431 remains opt-in/default-off; no champion, EX-182, or ladder change.

## Reproduction

Use the 73-input M448 freeze and the frozen analysis runner. Validation rows are the sole primary cohort; training values and test data were not opened.
