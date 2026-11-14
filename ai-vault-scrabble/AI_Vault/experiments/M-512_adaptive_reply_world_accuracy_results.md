# M512 result: adaptive and fixed world-count diagnostics

**V2 completed all 16 fresh public states in 68.57 seconds. The registered adaptive allocator failed its compute gate.** Its accuracy was good against the 512-world reference, but the frozen leader-gap rule chose eight worlds in every state, yielding no projected saving. V1's negative-regret analysis is invalid and excluded; see the separate v1 amendment.

## V2 adaptive result

- Adaptive mean reference regret: **0.163 points**; eight-game cluster bootstrap 95% percentile interval **[0.000, 0.473]**.
- Top-reply agreement: **87.5%**.
- Worlds selected: **K=8 in 16/16 states**.
- Projected median adaptive time: **38.2 ms**, equal to the fixed-eight median.
- Decision: accuracy gate passed; adaptive compute gate failed. Do not implement this 12-point gap rule as written.

## Fixed-count secondary results

| Worlds | Mean reference regret | Agreement | Median native evaluation |
|---:|---:|---:|---:|
| 2 | 0.302 points | 81.25% | 9.53 ms |
| 4 | 0.180 points | 87.5% | 16.64 ms |
| 8 | 0.163 points | 87.5% | 38.18 ms |

Fixed four-world selection retained the eight-world agreement on this cohort, with 0.18 mean reference regret and about **2.3× lower measured evaluation time**. These are secondary, small-cohort public-state diagnostics; they do not measure playing strength or yet account for performance in the full depth-2 loop.

## Interpretation and next experiment

The confidence-style leader-gap heuristic was too conservative: no state had a 12-point lead after four worlds. A fixed four-world estimator is more promising. Implement it as a distinct opt-in mode, verify fixed-world parity and legal full-search output, then compare it with the score-only control on fresh paired Macondo seeds at equal 1,200ms decision budgets. Keep production defaults and champion unchanged.

V2 raw values and per-state timing are in `M-512_v2_adaptive_reply_world_accuracy_results.json`; reproduction command from `mitsake/`: `python scripts/m512_adaptive_reply_world_accuracy.py --output ..\ai-vault-scrabble\AI_Vault\experiments\M-512_v2_adaptive_reply_world_accuracy_results.json`. The output was created before analysis and is immutable.
