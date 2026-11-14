# M545 fresh-history bounded posterior results

**Date:** 2026-11-13. **Classification:** fresh-cohort mechanism confirmation; no playing-strength claim.

## Result

The frozen first-eligible-per-game selector produced five valid states, one from each M544 game. All five GCG histories passed exact state parity; all five calls attempted inference, no helper process timed out, and the preregistered directional gate passed: **5/5 positive true-leave LiftBits** (threshold >=3/5).

| Seed | Inference mini-sims / 10 | Posterior racks | LiftBits | Process wall |
|---:|---:|---:|---:|---:|
| 20269703 | 4/10 | 183 | +0.214 | 4.11s |
| 20269704 | 5/10 | 2377 | +0.657 | 3.23s |
| 20269705 | 6/10 | 8881 | +0.289 | 3.40s |
| 20269706 | 7/10 | 5201 | +2.035 | 3.80s |
| 20269707 | 5/10 | 2041 | +0.460 | 4.89s |

LiftBits ranged from +0.214 to +2.035 (median +0.460). Inference used 4-7 of ten requested mini-simulations under the 3s decision context. Macondo reported context expiry in all five calls; only 2/5 process walls were <=3.5s. The result confirms that the history-aware posterior carried positive information about these five fresh true leaves, while the strict decision-time feasibility issue remains unresolved.

This measures posterior probability on the previous mover's leave, not decision quality, win rate, or strength. All states came from the five-game M544 discovery collection and remain a small cohort. No candidate action or production default was promoted. Full raw output, five fixtures, selection freeze, inference freeze, and integrity audit are retained.

Next: independently repeat the same frozen selector and bounded inference mechanism on a larger fresh cohort before testing whether posterior use changes move quality under equal compute.
