# M642 research slate after M641

**Date:** 2026-11-15. M640 and M641 are two consecutive substantive experiments in Data/opponent characterization. Under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, M642 must use a different primary family and be selected from this three-family slate.

## New evidence

M641 independently replicated the fixed gamma=1.25 leave-value choice likelihood on 80 fresh Macondo games: +0.02613 nats/play, 95% game-cluster CI [+0.00133,+0.05306], with 587 eligible plays/80 games and integrity gates passing. M640 confirmation remains inconclusive and must not be pooled with M641. Earlier M638 found a small high-bag rack-composition Brier gain from T6 vs T3, but that was a different likelihood contrast. The current open question is whether the newly replicated leave-value likelihood improves hidden-rack inference when used as a Bayesian observation likelihood.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Evidence and expected information value | Cost and uncertainty |
|---|---|---|---|---|
| A. Calibrated action likelihood in rack posterior | Belief state, rack inference, hidden-information modeling | For each public observation in a fresh high-bag trajectory, update the unseen-tile prior with the likelihood of Macondo's observed play under each sampled candidate rack, using `softmax((score + 1.25 * leave_value)/6)`. Compare rack-composition Brier against the same particle proposals and compute cap using gamma=1.0. | M641 established out-of-sample action prediction; M638 showed that changing action likelihood temperature can improve rack Brier. This directly tests whether the leave correction transfers from choice prediction to belief quality. A null or harmful result would locate the failure at the likelihood-to-posterior bridge. | Moderate implementation and collection cost; moderate uncertainty due particle degeneracy and candidate-rack move legality. Use fresh labels only after public predictions are frozen. |
| B. Pilot-adaptive paired-world allocation on legal roots | Compute allocation, sampling, and metareasoning | With a broader, preregistered reachable-root cohort, test whether pilot-selected common worlds reduce fixed-call-budget simple regret and identify adverse covariance regimes. | M636's synthetic result was strong, but M637 evaluated no legal roots because its 4-12 move selector yielded zero states. This remains high-value but repeats the unresolved Compute transfer lineage. | High cohort/oracle risk; high possible search impact. |
| C. Information-set search for hidden-rack endgames | Search structure and endgame solving | On exactable fresh endgames, compare action statistics shared by public information set against independently determinized trees under equal node budgets. | ISMCTS and POMCP provide concrete information-set/history-tree mechanisms; M618 found no fusion in standard depth 2 and M628's eligible cohort was only 3/20. | High structural and exact-state construction risk; potentially high upside. |

## Selection

Select A, primary family Belief state. It is a different family from the just-completed Data streak and is the shortest causal bridge from M641's confirmed behavior model to a strategically relevant hidden-information capability. M642 must use fresh Macondo games beginning at seed 20271143 and must not reuse M641 turns or outcomes. Freeze candidate-rack likelihood semantics, legal-action support, particle proposal stream, compute cap, prediction artifact, and rack-label opening point before data collection. Hold the historical M638 scoring gates fixed unless the preregistration justifies any change before observing new data. A predictive pass does not authorize search integration or strength claims.

**Implementation audit constraint:** `update_rack_posterior` currently uses equity softmax in scalar, batched-native, and deadline-budgeted paths. An opt-in `score + gamma * leave_value` likelihood must be added consistently and parity-checked; the 500ms M638 cap is not presumed feasible. See `M-642_action_likelihood_transfer_source_audit.md`. M641 outcomes are not inputs.

### Cross-domain sources

- Cowling, Powley, and Whitehouse (2012), [Information Set Monte Carlo Tree Search](https://eprints.whiterose.ac.uk/id/eprint/75048/): information-set statistics address strategy consistency across hidden states; candidate C is a bounded endgame transfer, not a direct copy.
- Silver and Veness (2010), [Monte-Carlo Planning in Large POMDPs](https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf): history-tree planning with particle beliefs is a more structural alternative to posterior reweighting. Candidate C would need a validated Scrabble generative model.
- Richards and Amir (2007), [Opponent Modeling in Scrabble](https://www.ijcai.org/Proceedings/07/Papers/239.pdf): Bayesian updating from observed plays is the source-level mechanism; M642 adapts it with M641's replicated leave coefficient and tests rack-composition prediction, not strength.
