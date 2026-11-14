# Implementation plan: NWL23 ladder â€” simming rungs + elite exit

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Active phase:** **`S-BELIEF-SEARCH-CORE`** (M-216-M-303+)
**Last phase:** **`S-SEARCH-CORE-REPLY-CAL`** (M-205â€“M-215) **DONE** 2026-10-25 â€” M-209 **HALT**; **EX-204** not run  
**Earlier phases:** M-1â€“M-204 **DONE** â€” see [phase index](#phase-index-detail-in-archive) and [`archive/plan-nwl23-phases-historical.md`](archive/plan-nwl23-phases-historical.md)  
**Status (2026-11-14):** rung 13 CLEARED for the M595 adaptive E4+S8 package on exact EX-182 (+58.4, 95% CI [+11.33,+105.47]); current union control also passed. The paired treatment-control mean was -26.85 but descriptive only. Champion/default remain unchanged pending independent relative comparison and adoption review. M-417–M-419 produced only a subthreshold spatial-prediction signal. M-420 showed that exact endgame solving caused the observed >6s decision outliers. M-428/M-429 corrected the apparent root/child minimax anomaly as a side-to-move perspective error; M-430 fixed the separate opposite-perspective API case and passed exhaustive tests. M-431 found an 8-point mean exact-regret reduction on three reused positions at equal compute; this remains a diagnostic signal only. Its anytime incumbent is opt-in and defaults remain unchanged. M-432's fresh validation cohort had zero exact-eligible states; the training diagnostic had no timeouts or move changes. M-433 targets fresh high-branching exact-endgame states. Champion/default/EX-182 unchanged.
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`tasks/todo.md`](todo.md)  
**Specs:** [`docs/spec/SPEC-rung13-rust-court.md`](../docs/spec/SPEC-rung13-rust-court.md), [`CAPABILITY-MAP-rung13-rust-court.md`](../CAPABILITY-MAP-rung13-rust-court.md), [`docs/spec/SPEC-engine-core-v2.md`](../docs/spec/SPEC-engine-core-v2.md), [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md), [`docs/plan/benchmark-seeds.md`](../docs/plan/benchmark-seeds.md)  
**Roadmap (postâ€“rung 13 draft):** [`docs/spec/SPEC-mitsake-ladder-supremacy.md`](../docs/spec/SPEC-mitsake-ladder-supremacy.md) Â· ops dashboard `python mitsake/scripts/ops_dashboard/server.py` â†’ http://127.0.0.1:8766/ (**Ladder roadmap** in toolbar + top panel)

**Victory so far:** EX-151/152 cleared `macondo-level5-prob` with depth-2 @ 1200 ms and `search_candidates=8` (panel court). See `session_checkpoints/2026-10-18-session72-nwl23-rung12-clear-ex151-152.md`.

---

## Operational snapshot (agents: read this file only)

**Latest evidence, 2026-11-11:** M-417 collection/audit passed; M-418/419 learned spatial predictors missed their frozen useful-effect gate. The M-417 test split was opened only for the preregistered M-419 one-shot and is retired. M-420 attributed three decision-time outliers to exact-endgame solves. M-428/M-429 corrected the apparent solver anomaly as a diagnostic perspective mistake; M-430 fixed the real opposite-perspective API edge. M-431's timeout incumbent lowered mean exact continuation regret from 9.67 to 1.67 on three reused states, but this is not independent confirmation or a strength claim. M-432 collection passed; its validation subset had zero exact-eligible states, and all six training candidates solved exactly with no move changes. M-433 targets fresh high-branching endgame states. The feature remains opt-in with production default false.

**Owner decision 2026-10-31:** EX-239 remains frozen and runs under its original preregistration. Starting with the next hypothesis, use the two-lane [research exploration policy](../docs/spec/RESEARCH-EXPLORATION-POLICY.md): allow coherent multi-component packages and exploration up to 6000 ms per Mitsake decision, with an 8-hour effort budget, 2-hour five-game screen cap, and 4-hour 20-game exploration-confirm cap. Promotion remains on the frozen EX-182 Rust court and requires the existing significant-win confirm.

**Latest evidence, 2026-11-14:** M595 passed integrity and the official EX-182 absolute significant-win gate for adaptive E4+S8 (+58.4; 95% CI [+11.33,+105.47]); the union control also passed. Rung 13 is CLEARED for the tested package; production defaults/champion remain unchanged. M596 fresh paired relative test was inconclusive (-40.30; t95 [-92.39,+11.79]) and post-hoc work audit found lower treatment throughput (87.98 vs 129.24 full trials/decision; 643 vs 783ms weighted search). Next M597 diagnoses budget underuse and separates root-set effects from allocation; no unchanged candidate rerun.

| Item | Value |
| --- | --- |
| Rung 12 | **CLEARED** (EX-151/152) |
| Rung 13 | **CLEARED for M595 adaptive E4+S8 package** -- exact EX-182 significant-win: +58.4, 95% CI [+11.33,+105.47]. Champion/default unchanged; comparative adoption remains unresolved. |
| Active phase | Paired-racing regret replicated under `legacy`, but online strength transfer remains unresolved. M-389 did not support naive 48-move widening; M-390 protected scouting was not evaluated because the native-call workload exhausted the 2h cap. M-391 will fix bounded execution/measure scalar versus batched native evaluation before another root cohort. Promotion remains frozen on EX-182. |
| Last phase | **S-SEARCH-CORE-REPLY-CAL** DONE â€” M-209 **HALT** Track C; **EX-204** not run |
| Next seeds | M-381 conditional confirm `20266799-20266818` remains retired unused. M-386 observation block `20266819-20266858` is consumed. M-417 consumed seeds `20267165-20267254`; M-420 is a no-new-seed compute diagnostic. Next unreserved game seed is `20267255`; register before collection. |
| Frozen simming court (panel) | **EX-182** â€” Rust depth-2 @ 1200 ms, 12 candidates, 8 trials, `equity_score_union` (see vault **EX-182** prereg) |
| Static rung 12 court | **EX-151** package |
| Deferred | Rungs 14â€“18, **M-20+** until rung 13 clear |

### Phase index (detail in archive)

| Phase | Tasks | Status | Plan / todo detail |
| --- | --- | --- | --- |
| S-SEARCH-CORE-REPLY-CAL | M-205â€“M-215 | DONE | [`todo.md`](todo.md) Â· [archive Â§ S-SEARCH](archive/plan-nwl23-phases-historical.md) |
| S-RUNG13-SIMMING-CLOSE | M-189â€“M-204 | DONE | archive |
| S-TIER-B-POMDP-CORE | M-170â€“M-186 | DONE | archive |
| S-TIER-B-SEARCH | M-154â€“M-169 | DONE | archive |
| S-TIER-A-MINOR | M-145â€“M-153 | DONE | archive |
| S-RUNG13-SERIAL-B | M-130â€“M-144 | DONE | archive |
| S-RUNG13-RUST-COURT | M-118â€“M-129 | DONE | archive |
| S-ENGINE-CORE-V2 | M-110â€“M-117 | DONE | archive |
| Older phases | M-1â€“M-105 | DONE | [`archive/`](archive/) |

**Full narrative plan (1200+ lines):** [`archive/plan-nwl23-phases-historical.md`](archive/plan-nwl23-phases-historical.md) â€” `agent_load: skip` unless debugging history.

### New phase checklist (owner)

1. Add `## Phase <ID> (active)` to [`todo.md`](todo.md) with tasks.
2. Add matching `## Phase <ID>` section to this file (goal, exit, dependency graph) **or** short pointer to spec.
3. Update `LOOP|...|status=ACTIVE|phase=<ID>|next=M-###` in todo header + [`AGENT_CURRENT.md`](../ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md).
4. Register seeds in [`benchmark-seeds.md`](../docs/plan/benchmark-seeds.md) before bench JSON.

## Phase S-BELIEF-SEARCH-CORE (active)

**Goal:** discover a stronger Rust search package for rung 13 under the existing exploration quality and promotion rules. M-309 is a time-boxed (24 hours from 2026-11-06) diagnostic exception focused on why Mitsake loses spread to Macondo. It does not implement a strategy, tune weights/defaults, or run a panel. Use live panel data as primary evidence and keep replay traces diagnostic-only. Subsequent strategy experiments, if justified, return to the approved exploration policy; rung 13 still requires a separately preregistered significant-win confirm on frozen EX-182.

**Ordered slices:** M-216 through M-303 prior mechanisms and data studies; M-304 EX-274 parallel GADDAG lanes (crushed; speed gate failed); M-305 EX-275 empirical WDL (ambiguous; compute mismatch); M-306/307 EX-276 (not crushed; compute mismatch; replayed); M-308/EX-277 chess move-instability clock (not crushed; compute mismatch; replayed); M-309 live forensic audit (25 games, 636 valid turns, no strength claim; report and corpus in `M-309_live_audit/`); M-310 preregisters fixed-court live data collection; M-311 executes it. The EX-278 strategy route was superseded; seeds `20266139-20266168` retired unused. Use M-309/310 live evidence to select the next strategy hypothesis rather than expanding into algorithm surveys by default.

**Exit:** continue exploring and testing new hypotheses under the policy's effort and wall-time caps. Each package receives a documented go/no-go with focused correctness gates, required quality-floor verification, diagnostics, actual compute, replay, and a matched-budget panel disposition. A rung clear still requires a separately preregistered promotion confirm to meet mean spread â‰¥ +8 and 95% CI lower > 0 on the frozen EX-182 Rust court.

### Next research order (based on panel evidence and the supplied bibliography)

1. **Do not repeat EX-270 exact candidate-board bingo sampling or EX-276 board-stratum support generation.** EX-270 was crushed and overran deadlines; EX-276 treatment used 73.90% more search time than control, hit the cap on 92.86% of decisions, and averaged 9,727ms/decision.
2. **Do not retune the EX-271 rack-point control variate.** It was crushed at âˆ’46.4, increased variance by 3.2%, and cost 18.9% more search compute than the raw-value control.
3. **Use a grouped supervised dataset before fitting a learned evaluator.** M-300 collected 19 training and 8 validation games plus 8 original test games, which were retired after pre-freeze aggregate audit access. M-301 collected eight replacement test games at `20265956-20265963` and sealed them; M-302 must freeze its full evaluation pipeline before opening those rows. M-299?s five groups remain training-only.
4. **Keep promotion separate.** Exploration can select or reject packages, but rung 13 still requires a fresh significant-win confirm on the frozen EX-182 court.

Deprioritize more generic chess endgame optimizations and Go-style neural MCTS for the immediate next experiment. LMR, aspiration/PVS, TT, B*, CVaR, hidden-rack search, and bingo-threat extension have already been tried with crushed, fidelity-failed, or ambiguous results. Keep the full user-supplied bibliography in [`RESEARCH_INDEX.md`](../ai-vault-scrabble/AI_Vault/RESEARCH_INDEX.md), including sources not used in the ordered sequence.

### Verification

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

### EX-270 disposition (2026-11-05)

EX-270 exact candidate-board bingo strata were crushed (?58.4; 95% CI ?141.24..+24.44; score rate .20, 1?4). Control was ?108.8 (95% CI ?227.68..+10.08; rate .20, 1?4). The paired delta was +50.4 (95% CI ?133.32..+234.12), diagnostic only because treatment used 2.57 the mean search compute and violated the timing gate (39/60 decisions >100ms late; p99 15,194.7ms). Treatment had 55/60 cap hits, 2,560 completed parallel jobs, and 62,848 depth-1 fallbacks. All ten games were replayed; treatment replay MAE was 70.0 and control 36.8. No confirms, guardrail, or promotion. Retire EX-270 conditional blocks; next fresh seed 20265826. See [EX-270 results](../ai-vault-scrabble/AI_Vault/experiments/EX-270_parallel_board_bingo_results.md).

**M-434 continuation, 2026-11-11:** M433 collection integrity passed but the high-branch validation cohort had only two eligible game groups, below the fixed minimum of five. M434 preserves all eligibility/analysis criteria and preregisters 90 fresh validation groups to address scarcity. Collector/runtime freeze verified; run the frozen cohort and use only the public audit until the minimum is met. No algorithmic conclusion or strength claim from M433.

**Runtime-control finding (M434, 2026-11-11):** The M434 cooperative collector returned only after 34,573s against its 3,600s batch cap; it completed one training game and started a second, with no validation data. The manifests cannot determine whether host suspension or a stalled call caused the delay. Its full seed block is retired. M435 adds an independently tested process-tree watchdog and Windows idle-sleep prevention before repeating the unchanged cohort on fresh seeds.

**M-435 runtime/cost finding:** Five five-game batches completed, taking roughly 2.5 hours; a sixth batch trace is partial and the collector/session ended without an aggregate manifest. The seed block is retired and no validation outcomes were opened. This rate rules out 90 validation games within the four-hour budget. M436 first estimates eligibility on 15 training games against Macondo-hasty, with hard process-tree timeouts, before sizing any independent validation cohort.


### M506 result and next research action (2026-11-13)

M506 isolated seat reversal while holding opening racks fixed, but one process interruption retired seed 20269518, leaving 199 complete pairs. The attrition-aware analysis found a positive conditional move-order interval (+21.21, t95 df198 [+3.05,+39.36]); the 200-pair preregistered gate remains incomplete. Overall pair-average spread is -11.32 (95% [-22.15,-0.49]), so no strength or promotion inference. Preserve the frozen analysis and all raw artifacts. Next source-audit information-set correctness of the hidden-rack response search and create an exact counterexample/diagnostic before any fresh strength experiment.


### M507 continuation

Before any competitive panel or public-state approximation cohort, complete native reply/value parity on fixed synthetic Scrabble positions using reproducible residual-bag worlds and exhaustive enumeration. Then characterize the opt-in expected-response mode over a bounded public-state cohort. Preregister the state source, fixed eight-world treatment, larger shared-world reference, metrics (reply agreement, expected-value error, runtime distribution), and feasibility limits. This addresses the unresolved approximation and compute cost from M507. Only a passing diagnostic justifies a separate fresh-seed compute-matched Macondo screen; promotion remains governed by existing gates.


### M508 run

Execute the frozen 16-state, 512-world response-estimator diagnostic under the registered 300-second cap. Analyze only the preregistered regret, reply agreement, candidate error, and timing metrics with eight game clusters. Keep any strength evaluation behind the stated accuracy gate and a separate fresh-seed preregistration.


### M508 runtime correction

Run the corrected per-state worker implementation from freeze v2. Preserve the no-outcome first attempt and use the exact original seeds/metrics. A worker timeout is an infeasible state/runtime result and must be checkpointed; do not substitute states or extend the 300s cap.


### M508/M509 status

M508 did not satisfy its cohort completion gate; preserve its 9-state partial JSON and do not compute pooled accuracy. Execute M509's frozen geometric world-count timing diagnostic on the identified late-board public state. Its result will determine whether eight-world production cost is viable and what reference budget a fresh estimator-accuracy cohort can support.


### M508 corrected sampler

Keep M508 v2 as a runtime/sampler failure with nine partial states and no pooled accuracy statistic. The v3 amendment samples residual-bag permutations with replacement across trials. After verifying the v3 freeze, rerun the exact same deterministic state cohort to the new v3 artifact path. M509 is retired before evaluation.


### M508 v4 correction

Do not use M508 v2/v3 accuracy outcomes. V2's impossible unique-world requirement timed out; v3 had a full-rack input that made every world identical. V4 applies a public root action and evaluates its post-play state with a shared root refill sampled before opponent reply comparison. Execute only after verifying the v4 freeze.


## M515 continuation

M515 fixed-four-world replication did not confirm and had four search-deadline overruns, invalidating paired strength inference. Close unchanged K4. Next investigate selective response-computation allocation on newly generated public states, with a preregistered accuracy/cost diagnostic and verified strict-deadline accounting before any fresh strength evaluation.


## After M517: root-level compute allocation

M516 response racing improved over K8 but not K4; M517 full-search screen had one deadline violation, a negative descriptive paired mean, and substantially fewer depth-2 trials than score-only. Close this unchanged candidate. Next inspect the repository's existing paired/root racing work and formulate a materially distinct, preregistered public-state diagnostic for allocating expensive reply computation only among close root actions. Do not use M517 seeds for tuning; preserve EX-182 defaults/champion.


### Open-ended research snapshot (2026-11-13)

The current owner mission continues beyond the historical M490 routing line. M519 did not pass its positive screen gate. M520 information-set root-action diagnostic was insensitive and exploratory because source hashes were recorded post-run. Keep champion/default/official EX-182 unchanged. Resume by inspecting the latest vault checkpoint and preregistering a diverse-state or structural search experiment.


M521 closed with an eligibility/sensitivity failure and no strength inference. Preserve the frozen result; the next local diagnostic may collect a larger fresh toy-position cohort using only legal-root-action count for eligibility.


M522 closed as a sensitivity failure; no inference from zero root reversals. Continue with M523 candidate: verify effective Macondo per-decision budget and feasibility of an equal-wall-clock comparison before reserving fresh benchmark seeds.


M524 exposed an endgame crash in Macondo v0.13.9 at a 1.2s context and an overrun in Mitsake's 1.2s control; the paired experiment is invalid and its seed block is retired. Next M525 candidate tests equal 3s clocks for feasibility before game collection.


### M530 disposition / current route (2026-11-13)

M528-M530 close scalar-temperature recalibration: M530 fresh-game exact replay passed integrity, but tau6 was 0.39% worse than uniform rack-composition Brier and favored in 5/20 game clusters. No strength inference/default/promotion change. The next authority is M531: audit Macondo v0.13.9 `SIMMING_INFER_BOT` and `SIMMING_WITH_ML_EVAL_BOT`, verify pinned helper feasibility and the current local ladder inventory, then freeze a fresh matched-budget challenge against the strongest runnable configuration. Seed 20269698 is next and is not yet reserved.


**Current route (2026-11-13):** M530 calibration gate failed and temperature-only recalibration is closed. M531 found no strongest Macondo configuration; M532 and CGO-enabled M533 both missed the registered 3s fixed-position process-wall gate. Next M534: instrument internal BestPlay timing/context and separate process startup from decision work. No strength inference, seed use, or champion/default/EX-182 change.


**Current route (2026-11-13):** M534 showed Macondo BestPlay consumes almost all of the 3s context; M535 produced zero posterior racks in all nine later-state calls. Both diagnostic gates are documented; neither provides strength evidence. Next M536 instruments pinned Macondo v0.13.9 RangeFinder preparation/inference errors, elapsed work, leaf count, and posterior length. No competitive seed use; next benchmark seed 20269698.

### M559 disposition and next route

M559's rule-derived spread envelope was deliberately broad. All three 4096x4 reduced games passed LP feasibility; all 12 rack worlds had full [0,1] H11 equilibrium ranges and no cross-scenario separation. The result does not identify a policy and does not establish arbitrary branchwise robustness. Close the constructed signaling fixture. M560 performs a read-only, source-backed audit of the frozen Macondo promotion reference, active runtime configuration, and latest valid opponent comparisons before selecting the next general-strength experiment. No seeds or defaults changed.

### M560 baseline audit disposition

The active rung-13 spec, not the dated ENABLE champion registry, defines EX-182 as the formal promotion reference. Runtime defaults are distinct from the court override. The latest EX-182 and M500 direct comparisons are inconclusive, and EX-277 failed matched-compute. M-215 suggests reply-policy mismatch but its holdout is too small and exact move identity is not a value metric. M561 will first verify rack-observation feasibility, then measure reply score/value regret on a fresh cohort before changing the policy.


### M561 disposition / M562 route (2026-11-13)

M561 met its minimum with 17 complete games and 215 replies. The registered material mismatch alternative was supported: median max-score regret 9; 36.3% >=15 (game-cluster 95% CI [26.7%,45.7%]). A frozen board-transition amendment recovered all actual actions uniquely and separated terminal playout settlement. Secondary static-equity ranks were high. No strength inference or defaults/champion changes. M562 is preregistered on fresh seeds 20269758-20269777 to test whether static-equity percentile rank exceeds score rank by at least five points under a game-cluster CI.


### M562-M564 disposition / M565 route (2026-11-13)

M562 retired infeasible after Macondo's 6s endgame panic at six games; no metrics. M563 completed a fresh 20-game cohort at 12s. Its static-equity rank lift was +4.63 percentile points, 95% game-cluster CI [+3.21,+6.20], below the preregistered five-point lower-bound gate. M564 grouped CV on M563 found a strong exploratory likelihood signal for softmax(static_equity/4) over softmax(score/8): +0.490 nats/play, CI [+0.290,+0.693]. Model family was chosen after M563 and is not independently confirmed. M565 tests these fixed distributions on fresh seeds 20269798-20269817 at 12s. No policy/default/champion/promotion changes.


### M565 disposition / M566 route (2026-11-13)

M565 independently confirmed the fixed static-equity action model at Macondo v0.13.9 12s: +0.483 nats/play vs score-softmax control, 95% game-cluster CI [+0.301,+0.655], 17/20 positive clusters. This confirms choice likelihood, not rack inference or strength. M566 evaluates whether switching the existing normalized rack posterior from T3 to T4 improves true hidden-rack composition Brier on one preregistered fresh state/game, against uniform as a secondary reference. No defaults/champion/promotion change.

### M566 disposition / M567 route (2026-11-13)

M566 passed the preregistered T4-vs-T3 posterior Brier gate on 19 eligible states (mean paired delta -0.00009654; game bootstrap 95% CI [-0.00020887,-0.00001381]). Uniform nevertheless remained better than T4 by 0.00004481. The action-likelihood calibration improves relative performance but does not establish useful rack inference over the prior. Next test a fixed 50:50 T4/uniform composition mixture against raw T4 on a fresh cohort. No defaults/champion/promotion change.


### M590 invalidation and continuation

M590 treatment failed before a game because Rust rejected the new pool name; paired seeds 20270178?20270182 are retired and control outcomes were not analyzed. M589 native correctness was incomplete because its initial test ran Python mode. The native branch is now implemented and explicit focused Rust/Python checks pass. Next action: preregister and freeze M591 on fresh seeds 20270183?20270187, inspect the exact panel command/configuration and candidate dispatch first, then run the bounded paired screen. No production default or champion changes.
