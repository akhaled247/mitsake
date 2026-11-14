# M548 independent posterior replication results

**Classification:** independent mechanism replication; no action-quality or playing-strength claim.

## Gate result

The first-eligible selector found nine states; game index 9 had no qualifying state and was skipped without replacement under the registered >=8-state gate. All nine histories passed exact parity, inference ran 9/9, and no process timed out. The registered mechanism criterion **failed**: positive true-leave LiftBits occurred in 5/9 states (55.6%), below the 70% threshold.

| Seed | Mini-sims / 10 | Posterior racks | LiftBits | Wall |
|---:|---:|---:|---:|---:|
| 20269718 | 5/10 | 2329 | +1.367 | 4.15s |
| 20269719 | 6/10 | 715 | +0.611 | 3.56s |
| 20269720 | 3/10 | 1044 | +0.294 | 3.57s |
| 20269721 | 2/10 | 7466 | -0.023 | 3.56s |
| 20269722 | 5/10 | 26020 | -0.831 | 3.64s |
| 20269723 | 3/10 | 35014 | -0.986 | 4.25s |
| 20269724 | 5/10 | 265 | -0.115 | 3.78s |
| 20269725 | 5/10 | 7062 | +0.748 | 3.47s |
| 20269726 | 5/10 | 265 | +0.090 | 3.53s |

LiftBits were +1.367, +0.611, +0.294, -0.023, -0.831, -0.986, -0.115, +0.748, +0.090. Macondo reported context expiration in 9/9 calls; mini-sim counts ranged 2-6 despite a nominal budget of 10. The second fresh cohort therefore does not replicate M545's 5/5 positive direction at the preregistered 70% rate. M545's small positive result should be treated as an unstable discovery signal, not a general property of the inference mechanism.

The selector's first implementation aborted on the ineligible tenth game after producing nine fixtures; it made no inference calls. Retry1 changed only error handling, preserving the exact first-eligible criterion, skipped the ineligible game without substitution, and regenerated fixtures into a separate directory. Both attempts and hashes are retained.

This result measures true-leave probability, not decision quality or competitive strength. No production default/champion change. Next: classify the mixed lifts by preregistered behavioral descriptors and formulate a new falsifiable mechanism before any further tuning or strength test.
