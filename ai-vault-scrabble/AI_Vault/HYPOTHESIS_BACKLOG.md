# Hypothesis backlog

Ranks for the next cycle. Status history stays in `HYPOTHESES.md`. Do not open a second copy of a closed claim.

Scores are qualitative: strength value, information value, compute, implementation, risk. Higher priority is the better next spend. Rejected rows stay here so they are not rerun by accident.

| ID | Name | Target | Status | Priority now | Cheap falsification | Adoption bar |
| --- | --- | --- | --- | --- | --- | --- |
| HY-019 | Cheap best play for reply and counter | EX-017 native wall ratio 3.878. Crowded native control 0.337 s (`generate_plays_max_score`) vs treatment 2.568 s (Python `generate_plays`) | **done (EX-018, D-020).** Native ratio **1.025**; depth-2 uses `generate_plays_best` | â€” | â€” | `EX-018_best_play_results.md` |
| HY-020 | Depth-2 on fewer candidates | Same second ply, less work | **deprioritized** after EX-018 profile pass | Lower; only if best-play path regresses | New id only | Do not call it EX-017 |
| HY-016 | Bounded depth-2, cap 2500 ms, 6Ã—4 | Search mean spread âˆ’30.95 vs heuristic | **untested**. EX-018 profile passed. EX-019 match **invalid** (1361 s). EX-020 prefix estimates 1505 s | Do not rerun seeds 20261010 or 20261050 as the strength sample | Cap 2500 at 6Ã—4 does not fit a 1200 s 40+40 match | +8 spread and CI lower > 0, on a **valid** run. Not met |
| HY-018 | Paired racks / isolated CRN | Ranking noise | **rejected** as a strength change (EX-015 inconclusive, EX-016 reject) | Closed | Already run | Do not adopt from a lower variance or fewer distinct moves |
| HY-015 | Root playout spread | Going-out on one ply | inconclusive (EX-014) | Closed for this formula | Done. 1/40 games changed | Do not add a reply-side bonus under EX-014 |
| HY-014 | Equity minus reply score | Utility mismatch | inconclusive (EX-013) | Closed for this swap | Done. +2.13, CI crosses 0 | Default stays legacy |
| HY-003 | Rack inference from observed plays | Uniform unseen samples | open, blocked on search speed | After a cheaper reply generator | A fixture where the posterior rack changes the chosen move | Preregistered match, not a variance chart |
| HY-001 | Hand leave table | Greedy opponent | inconclusive | Do not retune on those 30 games | A new sample or a model trained off that set | Frozen constants (D-007) |

## Session 24 rank

EX-021: search overrides equity on 59.6% of rollout decisions; the heuristic move is never outside the top 6. EX-022's pre-specified lead floor missed the +8 bar (mean âˆ’0.675) and the 1200 s wall. Do not refit that floor. Depth-2 and a new leave table are still not the next spend.

## Session 23 rank

HY-019 is done. Cap 2500 at 6Ã—4 does not fit the 1200 s match ceiling (EX-019, EX-020). Next spend is a **new** experiment that reduces depth-2 work, with a match-prefix gate, on seeds other than 20261010 and 20261050. Do not treat EX-019â€™s paired mean as a result.

## Why HY-019 outranks HY-020 and a new leave table

EX-017 showed the second ply executes and then blows the native budget because the extra generator is Python. A leave-table change does not remove that cost, and D-007 forbids fitting the old 30 games. A smaller candidate cap (HY-020) is cheaper to code and might still lose the wall-ratio gate for the same reason. Evidence that would flip the rank: a one-fixture profile where two Python full-play generations fit inside a 2.05Ã— native control decision. That profile does not exist.

## Superseded / rejected

EX-016's "fewer unique choices" result is not a reason to ship CRN. EX-017's profile is not a reason to ship depth 2.

## Disposed M670 hypothesis: symbolic timeout fallback

**Primary family:** Search structure and endgame solving; secondary Evaluation/value models. M670 implemented the frozen M669 ranker as an opt-in timeout fallback, but its preregistered development feasibility gate failed: 34/87 positions had no root incumbent in either 1,200ms arm, while only 11 had exact root references complete within 60s (minimum 25). No held-out labels were opened and comparative fallback value remains untested. Do not widen rack limits, oracle caps, or seeds and do not repeat unchanged. See `M-670_disposition.md`. No production default or official strength inference.

## Historical M671 hypothesis: champion-relative E4+S8 test (disposed through M672)

**Primary family:** Root candidate generation/action support (streak 1 after M670 Search). Compare the M595 E4+S8 settings as implemented in the current checkout against `champion-guarded-legacy-depth1` on fresh paired NWL23 seeds against Macondo, with a common 1,200ms maximum decision budget. This is an exploration/adoption diagnostic, not official EX-182, because the control differs from frozen `equity_score_union`. M595 tested absolute rung passage; M596 used the union control, not the registered production champion. Current source hashes differ from M595/M596 and their historical working files are unavailable, so freeze current sources, audit the E4+S8 path, and limit inference to that implementation. Do not tune on earlier cohorts. See `M-670_post_disposition_three_family_slate.md`.
# M673 disposition / M674 selection (2026-11-16)

M673's frozen minimax-regret reply selector did not demonstrate reduced heldout worst-case regret: +0.554 points, 95% stratified game-cluster CI [-0.825,+2.497], with 5/15 selected actions differing. Result is inconclusive, not evidence of improvement or harm. Do not tune or reuse its heldout utilities. Plausible explanations remain reply-model mismatch, noisy fixed allocation, or no value from worst-case regret. The next slate selected a distinct Compute-allocation hypothesis: allocate a fixed evaluator budget by decision-relevant uncertainty across root actions and reply models, then compare independent regret at equal calls. Keep the adaptive rule distinct from M648's rejected width-conditional sequential halving. See `M-673_disposition.md` and `M-673_post_disposition_three_family_slate.md`.

## Historical M674 preregistration (completed)

M674's final result is recorded below. Its preregistered active-state text is retained here as history; do not treat it as the current task.


## Completed M674: adaptive regret racing â€” evidence against (2026-11-16)

Heldout regret worsened +0.530 points (95% source-game CI [+0.057,+1.137]) at equal calls, meeting the registered evidence-against gate. Do not retune or reuse its cohort; see experiments/M-674_disposition.md.

## Historical M675 hypothesis (complete): observation-consistent hidden-information search

**Primary family:** Search structure and endgame solving (streak 1). On a tiny reachable NWL23 position with a nonempty unseen bag, compare clairvoyant determinization with an exact policy constrained to choose one action at indistinguishable public histories. A verified value/action gap would expose strategy fusion in the tested decomposition. Prior M618 bag-empty test found no fusion on its path; M670's larger exact-oracle overlap was infeasible. This is a new sharply reduced fixture, not a retest of heldout play values. First establish state legality, hidden-world enumeration, observation-key semantics, and oracle feasibility; preregister before implementing the experiment. Stop as feasibility-inconclusive if the bounded exact oracle cannot finish. Slate: experiments/M-674_post_disposition_three_family_slate.md.



M675 completed; final exact results and limits are recorded in `experiments/M-675_disposition.md`.



## Completed M675: bounded observation-consistent search diagnostic

Four of five selected heldout legal roots had positive clairvoyance gaps (mean +5.90 spread); one was zero. The five development roots matched the independent physical-subset oracle exactly. This supports local strategy fusion in a two-root-decision model against frozen GreedyAgent, not general play strength or its prevalence. See experiments/M-675_disposition.md. M676 is selected from the three-family slate: exact hidden-world support contraction conditioned on observed opponent actions, prediction/calibration first.



## Selected M676 hypothesis: exact low-bag action-conditioned rack belief

**Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1). At bag sizes 1–3, exhaustively enumerate old-rack and refill multiset branches, weighting by the frozen T6/gamma=1 public-action likelihood. Compare with the existing 64-particle implementation under the same likelihood; include uniform composition as a safeguard. The mechanism is reduced finite-particle integration noise, not correction of action-policy misspecification. M676 is preregistered; no seeds are reserved. Tier 1 physical-subset oracle tests and Tier 2 label-blind latency feasibility precede the source freeze and any Macondo seed reservation. See `experiments/M-676_exact_low_bag_action_conditioned_belief_preregistration.md`.

**M676 outcome:** Exact posterior math passed 10 tests, including physical-subset and 50k weighted-sampling checks. Local bag-1–3 runtime missed its hard maximum once (5.156s/28; 25/28 within 1.2s); no Macondo data were collected. This does not adjudicate predictive value. M677 is a selected infrastructure experiment: exact streaming softmax likelihood parity and latency. If it fails, preserve alternatives: policy-free possibility support (Belief) and late-bag information-set root action search (Search structure). See M676 disposition and three-family slate.

## Selected M677 infrastructure experiment

Test the existing Rust streaming all-legal softmax accumulator against the materializing all-plays probability path on identical legal rack batches. Require probability/count parity and rerun the exact-support runtime gate on new local legal bag-1–3 states. This is infrastructure-only and does not advance/reset the substantive family streak. Preregister before source changes or local seed use; no Macondo labels/seeds.

**M677 disposition:** Exact parity passed on 26 states; absolute exact runtime gate passed. Paired raw likelihood timing did not support speedup (median ratio 0.999; stream faster 13/26; one 1.408s vs 24.95ms). No rack labels or external data. M678 selected: share GADDAG prefix traversal across rack hypotheses with a rack-support bitset; first test exact parity on deterministic fixtures. See disposition and three-family slate.

**M678 component result:** Rack-support bitsets exactly matched a per-rack Counter oracle for all enumerated duplicate/blank requirements and incremental prefixes. The frozen synthetic kernel was 100.4x faster across 27 racks/301,688 transitions; this is not movegen or strategic evidence. M679 selected to integrate the bitset frontier into bounded native GADDAG traversal, with exact legal move/count/likelihood parity required. See M678 disposition and slate.

**M679 result:** Exact shared-super-rack likelihood parity passed; local paired median latency ratio 0.3473 and shared faster 27/27 (max 183ms). This validates only the likelihood compute kernel. M680 selected fresh low-bag prediction.

**M680 correction/failure:** Full hidden-rack prior must weight `old_rack = residual + played` by `product_t C(preplay_unseen[t], old_rack[t])`; residual-pool subset weights alone are wrong. The corrected analytic refill expectation matches an independent full-rack/refill oracle and passes corrected local feasibility. The fresh Macondo full-game helper panicked under the frozen fail-closed protocol; the entire seed block was retired, the partial labeled stream remains sealed, and the predictive hypothesis is unadjudicated. Do not reuse M680/M676/M642 labels or relax the one-shot rule.

**M681 result:** Exact physical-index oracle parity passed on a focused legal-tile fixture. The fresh cohort had 37 eligible roots; top 10 per split were frozen by public complexity. All 10 development treatment runs hit the 60-second cap, yielding no exact decision values. Heldout values remain unopened; this is feasibility failure, not strategic falsification. Retire seeds 6810201-6810240. Follow M681 disposition and three-family slate.

**M682 disposed (Compute allocation; streak 1):** Two development roots completed; three exact-oracle calls hit the 60-second cap, and seven selected roots were not attempted. Maximum possible completion 9/12, below the registered 10/12 gate. No regret statistics; heldout unopened; all local seeds 6820201-6820240 retired. Allocator quality remains unadjudicated. Selected M683 Search structure: public-observation MCTS with shared action statistics across hidden worlds, grounded in M675 strategy-fusion evidence but evaluated on fresh states. See M682 disposition and slate.

**M689 disposed (Root candidate generation/action support; streak 1):** Tier1 retry passed 16/16; native top-four/top-eight equity support passed 24/24 value-parity checks on 12 fresh public states. Treatment p95 1,097.05ms exceeded the registered 1,000ms ceiling and median paired latency ratio 0.9763 exceeded 0.70; treatment completed median 17 simulations vs 11.5 control. No moves/rewards/scores persisted, no strength claim, no Macondo seeds. Retire 6890001-6890040; preserve candidate opt-in. The next slate selects M690 Compute allocation: test fixed-budget root best-arm identification on fresh scenarios with explicit independent reference and cost accounting. Do not reuse M689 roots or repeat its clock/top-K tuning.


## M708 - posterior-TV-bounded adaptive mixture

Preregistered. Evaluate M704 temperature components by descending frozen weight and stop only when omitted likelihood mass certifies posterior TV <=0.10. Tier1 implementation and algebra/exact parity tests pending; then one 20-transition high/low-bag local feasibility frame. No Macondo data. Primary family Belief; streak becomes 2, so the next new hypothesis must differ in family. See M708 preregistration.


## M709 - public-information one-reply root ranking

Selected from M708 three-family slate; preregistration pending. Search-structure family (streak 1 after Belief streak 2). Test one common root action over compatible hidden-rack worlds and exact per-world best immediate reply on fresh tiny-bag states, with static-equity and exact finite-world references. Do not reuse M675/M681 roots or outcomes.

M709 implementation update (2026-11-17): preregistration is complete. `mitsake/scrabble_engine/m709_one_reply.py` implements exact multiset rack marginalization and common-action expected-reply ranking; `tests/test_m709_one_reply.py` passes 5/5 including physical-index probabilities and native/Python move-set parity. Native adapter and tiny-fixture parity are implemented. Remaining Tier1: independent exact expected-reply/value oracle, transition/inventory fixtures, collector, and source freeze.

## M713 — covariance-sign-gated paired-world continuation

**Closed, inconclusive; do not repeat unchanged.** Fresh low-bag evaluation roots showed the adaptive choice identical to unconditional paired sampling on all 20 heldout roots; 20/20 covariance pilots chose shared continuation. Primary delta 0.0 with bootstrap interval [0,0] did not satisfy either frozen gate. Paired common worlds descriptively reduced simple regret versus independent uniform, but that was secondary and is not a competitive-strength result. Preserve as evidence that the covariance-sign policy often collapses to unconditional CRN in this selected domain. See `experiments/M-713_disposition.md`.

## M714 — counterfactual value distillation

**Closed, inconclusive; do not tune or repeat on these roots.** A fixed-alpha ridge model trained on 40 Random-vs-Greedy roots was compared with static equity on 20 independent roots using 128 shared reference worlds/action. Model-minus-equity simple regret was +0.573 points/root (root-bootstrap 95% [0,+1.291]); model/equity oracle match rates were 65%/75%; inference p95 passed at 0.286ms. The improvement and evidence-against gates both failed. The test targeted the frozen depth-2 evaluator and a 12-action support; it is not terminal utility or strength evidence. Integrity passed after a pre-analysis file-digest linkage correction, with criteria unchanged. See `experiments/M-714_disposition.md`.

**M715 selected:** from `experiments/M-714_post_disposition_three_family_slate.md`, test whether the already frozen M714 model transfers to fresh current-SearchAgent roots without refitting. Primary family Data/opponent characterization. New source games and value streams are required; M714 heldout outcomes and roots cannot tune the test.

## M715 — frozen M714 model transfer to SearchAgent roots

**Stopped at registered result-serialization hard failure; unadjudicated.** The public cohort froze 20 roots from 23 new SearchAgent-vs-opponent games. The first root's 1,536 native references were computed, then result construction raised `KeyError` because the root lacked seat/profile fields present in its source-game manifest. No durable result row or analysis exists; ephemeral comparisons were not inspected. The M715 hard-failure rule bars retry. Retire the cohort, source seeds 7150201-7150223, and unused frame 7150224-7150500. No transfer or strength conclusion. See `experiments/M-715_disposition.md` and protocol-failure JSON.

**M716 selected:** fresh Evaluation-family test of a fixed 8-way context-by-action interaction map against frozen additive M714 ridge and equity. Train using only M714 development labels; new local roots, fresh references; no M714 heldout or M715 data. See `experiments/M-716_contextual_action_value_preregistration.md`.

## M716 — contextual action-value ridge

**Closed, inconclusive; no retuning on these roots.** The frozen eight-interaction model achieved -0.748 points/root versus static-equity regret (95% root bootstrap [-2.378,+0.669]); contextual minus additive was -0.075 ([-0.215,0.000]). Both primary gates failed; inference p95 was 0.559ms. This is only a fixed-top-12 diagnostic against the frozen depth-2 evaluator. Retire all M716 seeds. See disposition and result artifacts.

**M717 closed, inconclusive:** B3 minus equal-call equity-top32 independent-uniform regret +4.270/root (95% bootstrap [-1.059,+10.694]); paired-uniform secondary +3.629 ([-1.015,+8.401]). Both gates missed. B3 sampled 20 distinct actions and spent 12/32 calls on repeats; static equity-top1 regret was 1.884. Retire seeds 7170201-7170500; no strength inference. Do not retune on the cohort.

**M718 closed:** The tiny shared-information counterexample passed Tier 1 (value 0/PLAY versus PIMC -0.6/SAFE); the fixed seed-free Scrabble probe timed out at the 6,000ms parent cap before diagnostics. Retire fixture 7180001; do not rerun or widen the cap. The strategy-fusion mechanism is supported in the toy game, while Scrabble adapter feasibility failed and no strength claim follows. See `experiments/M-718_disposition.md`.

**M719 stopped at fixture feasibility:** pairwise model freeze and Tier 1 passed from M714 development only, but fixed fixture 7190001 had no eligible root and the no-replacement rule stopped before native calls. Ranking hypothesis remains unadjudicated; no source seeds. Preserve the model as reusable. See M719 disposition.

**M720 closed, inconclusive:** integrity passed on 20 fresh roots/31,104 calls. Both equity-top12 and 4+8 behavior-cell support selected the best union-reference action on every root; paired regret delta 0.000 (95% CI [0,0]). Treatment support changed on 14 roots but did not improve fixed-depth-2 regret. Retire seeds; no strength inference. See M720 disposition.

**M721 closed, inconclusive:** on 20 fresh SearchAgent roots, frozen M719 pairwise minus equity regret was +0.765/root (95% [-0.088,+1.824]); pairwise minus frozen M714 ridge was +0.093 ([-0.273,+0.504]). Model/equity/ridge reference-match rates were 45%/60%/55%. Integrity passed, but neither advancement nor evidence-against gates passed. Retire all seeds; do not refit or reuse roots. See `experiments/M-721_disposition.md`.

**M722 closed at integrity gate; action-support hypothesis untested.** The 9,856-call seed-free runtime passed (146.47s) and freeze/Tier1 passed. The first target root failed a bundled Python/native legal-list/order/top-12 parity assertion before any depth-2 value calls. Retire used seeds 7220201-7220222 and unused reserved 7220223-7220500. Do not retry this frame. See `experiments/M-722_disposition.md` and protocol-failure artifact.

**M723 selected:** Fresh-seed continuation of equal-call all-legal screening, with Rust full-list order canonicalized and separate Python/native set and top-12 prefix checks. This is a correctness repair after a no-value implementation failure; no M722 values or roots are reused. Four focused parity tests pass; next implement public collector, complete pre-call result shell, runtime probe, and source freeze before any fresh target reservation. Search family streak=2; next substantive experiment after M723 must use a different family. See M722 three-family slate and M723 preregistration.
**M847 disposition:** Reject practical main-diagonal TT reuse for the sampled reachable bagless stratum: 0/8 node reductions, with exact value/action parity. Symmetric synthetic stepping stones did not transfer to these naturally asymmetric boards. The test does not estimate other phases. Do not repeat/tune on the cohort; CPU speed is unadjudicable because of timer quantization.
