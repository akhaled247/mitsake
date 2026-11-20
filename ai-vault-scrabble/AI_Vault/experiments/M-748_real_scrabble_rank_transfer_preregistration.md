# M748 preregistration: real Scrabble pilot/deep rank transfer

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support (streak 2 if this tests the substantive selector). **Secondary:** evaluation/runtime. **Study class:** one-root resource and mechanism diagnostic; no strength claim and no advancement inference.

## Question

Does the synthetic pilot/deep rank-reversal regime from M747 resemble a legal Scrabble decision state when cheap one-reply values and the native legal-state depth-2 evaluator score the same candidate moves under hidden-rack worlds?

M748 tests one deterministic fresh public root as a feasibility screen. A single root cannot estimate population prevalence or general playing strength. It can reveal implementation/runtime infeasibility and whether a full independent-root study is justified.

## Fixed fixture and arms

- Construct one local game with `Game.new(NWL23, seed=7480001)` and advance deterministically by max-score legal play, ties by the repository move tie key. Capture the first root at plies 8-40 with rack size 7, bag 1-80, and at least 32 legal plays. If none qualifies, fail and retire this fixture; no replacement seed/root.
- The fixture seed is local and is not a Macondo benchmark seed. It is not M744's checked-in opening or M744's fixture sequence.
- Candidate pool: the top 32 legal plays by native static equity. Support width K=12. Control: top 12 by mean cheap pilot value across 16 pilot worlds. Treatment: M747 conditional top-3 rank-pair coverage across the same 16 worlds, with static-equity anchor. M747 code rules and tie-breaking remain frozen; no threshold/selector tuning.
- Pilot world: public-uniform opponent rack sampled without replacement from `view.unseen`; pilot value is `move.score + rack_leave - opponent_max_score` under native max-score reply generation. Use 16 independent deterministic racks from local stream label `7480101`.
- Before deep values are computed, persist/hash the public root digest, candidate IDs, both 12-action supports, and pilot matrix. Neither selector receives deep values.
- Diagnostic same-world rank audit: evaluate all 32 candidates with the native legal-state depth-2 evaluator on those same 16 pilot racks, using evaluator seed stream `7480201`. This is diagnostic only and cannot change supports.
- Independent validation: evaluate all 32 candidates on 128 new public-uniform rack worlds sampled from the same unseen multiset using seed label `7480301`; evaluator seeds use `7480401`. Use native `diagnostic_depth2_trial_values`, transition `legal_state`, and the frozen `wespa_double` endgame mode.

## Outcomes

- Within each of the 16 paired pilot racks, compute Spearman correlation between the cheap pilot action ranking and the same-rack native depth-2 ranking; report mean, median, and minimum over racks.
- Report per-root top-3 action recall and mean rank shift on those paired pilot racks.
- On the 128 independent validation racks, calculate mean value for every candidate. Select the highest-mean action within each frozen support; oracle is the best validation mean among the full 32-action candidate pool. Report control/treatment regret and their difference descriptively, without confidence or strength claims.
- Report legal pool size, support uniqueness/width, candidate identity hashes, pilot/deep call counts, exact world hashes (rack contents remain unpersisted), elapsed time by stage, and peak working set.

## Feasibility gate and stop conditions

Pass only if the fixed root is eligible; all 32 candidates are unique/legal; both supports have exactly 12 unique legal actions; pilot and validation racks are physically consistent with unseen-tile counts; repeated world IDs do not overlap across pilot and validation; all matrices are finite and dimensionally complete; the native batch matches independent scalar values on a frozen four-action/four-world parity subset within 1e-8; total wall <=180 seconds; and peak RSS <=2 GiB.

Any failed invariant or cap closes M748 as infeasible. Retire seed 7480001 and all generated racks; no retry or fixture replacement. No Macondo seeds are reserved or used. If the gate passes, its one-root rank/regret numbers remain exploratory. A separate preregistration with fresh source-game clusters and heldout roots is required before any population claim or strength evaluation.

## External transfer and authority

M747's synthetic results motivate the question only; its matrices, cases, and RNG streams are not reused. The problem-driven scenario-evaluation transfer and its limits are in `M-748_post_disposition_three-family_slate.md`. No external code or data are copied. No champion/default/EX-182, benchmark, or ladder changes.

Freeze source, lexicon, native extension, fixture generator, and evaluator hashes in `M-748_implementation_freeze_v3.json` before invoking seed 7480001; amendment 01 supersedes the incomplete initial freeze. Reproduction is one-shot from `mitsake/`; do not rerun after an artifact exists.
