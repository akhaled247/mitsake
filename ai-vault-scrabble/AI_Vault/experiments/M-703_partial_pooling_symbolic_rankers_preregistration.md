# M703 preregistration: partial pooling of contextual symbolic ranks

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (consecutive streak 2). **Status:** preregistered before implementation/data. The next substantive experiment after M703 must switch primary family under the research-diversity policy.

## Hypothesis

M702's hard context experts had opposite heldout deltas: modest gain for rack totals 2-4 and a larger loss for totals 5-6. The smaller context had only 10 development / 12 heldout groups. Independent experts may therefore overfit context-specific action ordering. A fixed partial-pooling ranker should preserve useful local rankings while shrinking their influence toward a global ranker.

For each root, score every legal action with a frozen global symbolic GP and the matching frozen context GP. Convert each model's action scores to average-tie rank fractions in [-1,+1]. The pooled score is `global_rank_fraction + 0.25 * context_rank_fraction`; choose the maximum, breaking ties by lower action ID. The 0.25 coefficient is fixed before fresh data and will not be tuned. Controls are global-only and hard context switching using the same frozen programs. This is a ranking ensemble, not a claim that either program predicts calibrated terminal values.

**Prediction:** on fresh heldout groups, pooled minus global action selection reduces exact mean regret by at least 0.25 points/game with a 95% game-cluster bootstrap lower endpoint above zero; neither context's global-minus-pooled delta is below -1.0 point. The hard-switch arm is secondary and cannot be used to change the coefficient.

## Fresh data and model construction

- Fresh NWL23 local Greedy-vs-Greedy frames: development seeds **7030201-7030360** (160 games) and heldout **7031001-7031160** (160 games). Use the first reachable unfinished decision/game with empty bag and combined rack 2-6; at most one position per game. M702/M669 states, labels, programs, and outputs are prohibited.
- Freeze membership and split by source game before exact labels. Minimum eligibility: 50 positions per split and at least 20 positions in each context (`small` rack total 2-4; `large` 5-6). If any floor fails, dispose as cohort-infeasible; no expansion/replacement.
- Label every legal play and pass with exact bag-empty minimax. Independently cross-check 10 seed-ordered development roots against the recursive solver before heldout labels. Heldout labels remain sealed until all three selected programs are frozen.
- Train one global GP on all development roots and two context GPs on their respective development roots. Use M702's fixed grammar, 31-node/depth-6 limits, deterministic operators and fitness. Evaluate 2,048 unique programs/model; total candidate-action feature evaluations across the two contextual models must exactly equal the global model's budget. The common initial 64 programs use seed 7035000; separate evolution streams use 7035001-7035003. Same complete label files, no heldout selection.
- Collection cap 1,200s; each label stage cap 1,800s; total evolution/scoring cap 2,400s. Stop at any cap, preserve outputs, and do not relax gates.

## Outcomes and gates

Primary endpoint is per-game `global exact regret - pooled exact regret`; positive favors partial pooling. Bootstrap whole game groups, 10,000 resamples, NumPy PCG64 / fixed RNG seed 7035001. Report global, hard-switch, pooled, and static-equity regret, plus context-specific deltas. Require all integrity and support gates, pooled improvement >=0.25 with 95% lower endpoint >0, and both context deltas >=-1.0. Any failure means this fixed 0.25 pool does not advance; no heldout retuning, no parameter sweep, no model refit.

A pass supports only a later fresh decision-value or competitive test. There is no Macondo, strength, default/champion/EX-182, or production inference in M703.

## Correctness and information handling

Require exact legal-action IDs, tile conservation, full-value completeness, native/Python move-set parity, ten independent exact checks, split disjointness, selected-program hash validation, and exact candidate-action budget parity. At bag-empty positions the opponent rack is reconstructible from public tile accounting; record explicitly that hidden bag order is absent. Label scripts must fail closed on stale source, position, program, or result hashes. No partial solve values count.

## Research basis

M702's heldout rows are summarized only to motivate this new hypothesis; they are not inputs. The cross-domain motivation is shrinkage/rank pooling: combine a broadly trained signal with a narrower specialist while limiting the specialist's influence. The coefficient is fixed in this preregistration. Any literature source added later must be recorded before implementation; no external code is copied.
