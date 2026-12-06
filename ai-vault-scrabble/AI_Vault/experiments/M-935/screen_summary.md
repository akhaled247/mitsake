# M-935 matched game screen results

All ten paired seeds passed the registered integrity checks. The preregistered analysis ran once after closure; no champion or default promotion is authorized.

## Strength

Refill-corrected minus pre-M934 mean spread was **−2.4 points/game** (n=10 paired clusters, 95% t CI **[−88.5, +83.7]**). Absolute mean spread was −8.1 for the corrected arm versus −5.7 for baseline; score rates were .40 and .50. The effect is uncertain and the treatment did not meet its advance gate.

## Total thinking time and work

The geometric paired ratio of total Mitsake thinking wall time was **1.152** (two-sided 95% log-t interval **[0.860, 1.545]**, one-sided 95% upper **1.461**). Mean recorded thinking wall was 7,488 ms/game for the corrected arm and 6,351 ms/game for baseline. The corrected arm also averaged 12.4 versus 11.9 search decisions/game. Both arms had zero depth-two fallbacks and zero depth-two cap hits, completing an average 1,686 versus 1,607 full depth-two root trials/game.

The panel process used 12.51 versus 11.50 CPU seconds/game; the Macondo helper used 1,043 versus 1,017 CPU seconds/game and 265 versus 258 seconds wall/game. Those helper totals vary with the divergent game trajectories. Macondo had the same pinned configuration in both arms, but its compute was not matched to Mitsake.

## Decision

The registered screen gate failed on paired spread and total thinking time. The rules-correct refill transition remains in source as a model-correctness repair, but M-935 gives no evidence that it improves competitive strength or thinking efficiency. Do not tune on these seeds or promote a strategy claim. Any follow-up needs a new independent seat-swapped comparison against the frozen pre-M934 binary and must retain uncertainty and full-game thinking-time gates.

Raw per-game, per-decision, work, process, helper and integrity records are in `analysis.json`, `progress.jsonl`, and the seed folders.
