# M641 research slate after M640

**Date:** 2026-11-15. **Policy:** `docs/spec/RESEARCH-DIVERSITY-POLICY.md`. M640 was Data/opponent characterization, family streak 1. Compare distinct families before routing; no production changes are authorized.

## Evidence

M640's high-bag leave-value coefficient selected gamma=1.25 on development, passed disjoint validation (+0.046775 nats/play; game-cluster 95% CI [+0.005308,+0.095720]), and produced a positive but inconclusive independent confirmation (+0.023693; 95% CI [-0.011389,+0.062826]). The held-out interval crosses zero, while the lower-bound gate was fixed in advance. The result is unresolved rather than a pass or falsification. M640's seeds and labels are spent; any follow-up must use wholly fresh games and must keep gamma fixed.

## Candidate slate

| Candidate | Primary family | Mechanism and falsifiable prediction | Evidence and information value | Cost and uncertainty |
|---|---|---|---|---|
| A. Independent fixed-coefficient replication | Data, opponent characterization, empirical behavioral models | Freeze gamma=1.25 from M640 and test the same high-bag choice likelihood against gamma=1 on 80 new games. With no refit, test whether the independent action-log-score gain repeats under the original +0.02 nats/play and game-cluster lower-bound gates. | M640's validation passed and confirmation point estimate passed the mean gate, but the independent CI crossed zero. A larger, single held-out cohort directly resolves reproducibility without tuning on either old split. | Moderate collection/scoring cost; moderate uncertainty. Prediction only; no strength inference. |
| B. Transfer pilot-adaptive paired worlds to real roots | Compute allocation, sampling, and metareasoning | On a new broad-legal-action cohort, test whether M636's shared-world pilot allocation reduces root simple regret at a fixed native value-call budget. | M636 had strong synthetic positive-covariance results, but M637 found zero states under its frozen 4-12 move selector and evaluated no returns. A redesign could establish the missing legal-state transfer. | High cohort/oracle and implementation risk; could be high impact if the mechanism transfers. |
| C. Observation-history planning | Search structure and endgame solving | Compare an information-set tree that shares action-observation histories across hidden-rack particles against independent determinization at fixed node budget on small, exactable Scrabble endgames. | The primary ISMCTS paper stores search statistics at information sets; POMCP shares simulator trajectories with a history tree and particle belief. These mechanisms directly address hidden-state inconsistency, but M618 found no root fusion in standard depth 2 and M628 had only 3/20 eligible groups. | High structural and exact-oracle cost; potentially high impact and high uncertainty. No source code is copied. |

## Selection

Select A, the independent fixed-coefficient replication. It has the greatest expected information value per unit cost because the current evidence is a direct positive point estimate with insufficient game-cluster precision, and the proposed experiment can change only confidence in that specific predictive claim. This is not a gamma retune: freeze gamma=1.25, temperature 6, the M640 metric, original gates, and the scoring implementation before collecting any new games. M640 development and confirmation data are not inputs. A positive result remains action prediction only; a nonpositive upper interval falsifies transfer of this coefficient to the registered Macondo population; all other results remain inconclusive.

The replication makes Data/opponent characterization the second consecutive substantive experiment in this family. M642 must therefore use a different primary family. Preserve the slate's Compute and Search alternatives for that next selection; do not launch another Data hypothesis immediately after M641.

## External mechanism sources

- Cowling, Powley, and Whitehouse (2012), [Information Set Monte Carlo Tree Search](https://eprints.whiterose.ac.uk/id/eprint/75048/). Mechanism: search statistics are attached to information sets rather than independently to hidden-state determinizations. Original setting: imperfect-information games. M641 slate candidate C would test a bounded Scrabble endgame transfer; the paper does not establish Scrabble gains. No implementation copied; license/provenance risk avoided.
- Silver and Veness (2010), [Monte-Carlo Planning in Large POMDPs](https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf). Mechanism: POMCP combines a history tree, particle beliefs, and simulator rollouts. Original setting: large POMDPs with a generative model. Candidate C would require an explicit Scrabble transition simulator and exactable roots; no source copied.
- Macondo project documentation, [How Macondo works](https://domino14.github.io/macondo/howitworks.html). Public engineering notes describe GADDAG move generation, transposition tables, aspiration windows, and 1-in-the-bag pre-endgame solving. This is an implementation reference for assessing candidate C's overlap and feasibility, not evidence of relative strength. No Macondo code copied.
