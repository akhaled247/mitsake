M1271 CLOSED / INTEGRITY STOP / NO INFERENCE: Both 80-game arms completed; independent outcome-excluding audits found 5 raw and 6 guarded Macondo decisions over the strict 2,000 ms cap (max 2,007.155 / 2,006.271 ms). No outcomes were analyzed. Seeds 20302787-20302826 remain INVOKED_RETIRED. Evidence `experiments/M1271_integrity_closeout.md` and JSON.









M1272 CLOSED / NO DEMONSTRATED GAIN: Both arms passed independent legal and clock audits. Guarded-minus-raw MP -0.00625, paired-cluster 95% CI [-0.1250,+0.10625]; spread -0.1125 [-22.0625,+21.8000]. Neither gate passed. At 2,000 ms requested/decision, raw depth1 6x4 median was 55.756 ms and p95 189.991 ms; guarded median 54.885 ms and p95 203.452 ms. Mean SearchAgent game-total time was 1,014.6 / 932.1 ms (raw / guarded). Seeds 20302827-20302866 consumed; no default change. Evidence `experiments/M1272_score_guard_macondo_closeout.md`, summary, audits, and clock diagnostic.









M1273 CLOSED / DEVELOPMENT DIAGNOSTIC: 12 unused M1126 views, 16 paired native 6x4 streams, 64 split common depth2 worlds. Raw/guard modal share 0.490/0.880; guard overrides 42.7%; guard-minus-raw holdout value +1.759, seven-cluster CI [+0.061,+2.432]. M1272 external panel found no guard gain. Broader pool best root outside six on 2/12 views with positive holdout deltas, conflicting with M1254; no source/default change. Evidence `experiments/M1273_native_root_error_decomposition_closeout.md`.









M1274 CLOSED / NO ADVANCE: 12 cluster-disjoint middle views; union-minus-equity heldout delta -0.113 (95% cluster bootstrap CI [-0.340,0.000]); outside-equity-six choices 3/96; 1.44x call time. Gate failed. No source/default/external inference. `experiments/M1274_candidate_pool_confirmation_closeout.md`.









M1275 CLOSED / NO ADVANCE: Native depth2 6x4 under a 1,800 ms cap did not improve depth2-reference holdout value over production depth1 6x4 (mean -0.201 points/view; 95% cluster-bootstrap CI [-1.240,+0.542]); no cap hits, fallbacks, or >2,050 ms calls. Mean elapsed 87 ms / 279 ms (depth1/depth2). Evidence `experiments/M1275_depth2_clocked_development_closeout.md`.




M1280â€“M1281 CLOSED / NO VALUE ADVANCE: M1280's 12 external views found no depth2-reference best root outside equity-six, but unstable 6x4 choices (modal share 0.578) and 4.196 points mean regret for static equity top; reference is a proxy, not terminal truth. M1272 raw depth1 6x4 averaged 80.6 ms/decision at a requested 2,000 ms, with p95 190 ms; the cap rarely binds. M1281's local teacher reduced cross-fitted action MSE 0.2486â†’0.1201 on 6,695 examples, but switched only 2/8 roots and produced 0.000 match-point delta (cluster/world 95% CI [-0.0586,+0.0547]) on reused M1279 worlds. Candidate omission and reliable teacher transfer are unsupported; no production change. Evidence: `experiments/M1280_external_view_root_error_diagnostic_closeout.md`, `M1281_local_afterstate_teacher_closeout.md`. Next: use independent public competitive losses to identify a recurring, causally actionable decision error; no uniform trial multiplication.




M1282-M1283 CLOSED / PAIRING SCREEN FAILED TO ADVANCE: On 12 independent M1282 views, four-trial depth1 regret was 2.536 points (95% cluster CI [1.742,3.381]); one depth2 proxy-best root was outside equity-six. Guard proxy regret fell 1.135 [-2.978,-0.024], but M1272 found no external WDL gain. M1283 same-work common-rack pairing reduction was +0.534 simulated [-0.038,+1.036] and +0.736 actual-search proxy [-0.085,+1.588], so its gate failed.









M1284 CLOSED / PAIRING HURT ON THIS MACONDO PANEL: Both 80-game arms passed independent audits. Pairing candidate vs guarded champion: W-D-L 25-0-55 vs 35-0-45; paired match-point delta -0.125 (95% cluster CI [-0.250,+0.0125]); spread delta -21.14 [-45.29,+3.25]. Mean SearchAgent game-total time 1811 vs 1690ms. Registered signal failed; pairing rejected for this profile. Evidence: M1284_results.md.









M1285 CLOSED / MULTI-FIDELITY CORRECTION REJECTED: On 12 unique public clusters, mean D1/D2 action-gap correlation was 0.706, but at equal measured cost pure D2 regret was 1.455 vs 2.709 for fixed-beta paired correction; pure-D2-minus-correction delta -1.254 points (95% cluster CI [-1.782,-0.757]); action-gap error variance 37.00 vs 88.93. Independent replay verified all 768 replicates. No engine change. Evidence: M1285_multifidelity_gap_feasibility_closeout.md.









M1286 CLOSED / NO GENERAL ERROR ASSOCIATION: On 12 M1284 control clusters balanced by phase and W/L, loss-minus-win actual-root D2-reference regret was +0.810 points (95% stratified cluster CI [-4.154,+5.581]); D1-best regret +2.421 [-0.933,+5.682]; four-world sampling regret -0.217 [-0.609,+0.173]. A single late loss had a +15.03 outside-equity-six D2 proxy candidate. Audit passed 768 schedules; hidden tiles excluded. Evidence: M1286_audited_game_loss_decision_diagnostic_closeout.md.









M1287 CLOSED / RARE LATE OMISSION REPLICATED: In 16 disjoint late views (8W/8L), D2 union-best was outside equity-six once, in a loss, with +4.45 proxy points; none in wins. Mean omission delta 0.278; loss-minus-win +0.556 (95% CI [0.000,+1.669]). Combined with M1286: 2/20 late views, both losses, 0/10 wins. A bounded late-only candidate-admission prototype is justified; no production or strength inference. Evidence: M1287_late_root_omission_replication_closeout.md.









M1288 BLOCKED / REGISTERED COHORT INFEASIBLE: after excluding M1286/M1287 clusters, eligible M1284 late views are 8 wins and 4 losses; M1288 requires 6/6. The balanced proxy screen was not invoked. A disjoint implementation smoke confirmed Python/Rust six-root parity; no value or strength inference. Evidence: `experiments/M1288_late_score_root_replacement_closeout.md` and preflight JSON.









M1289 CLOSED / LATE SCORE-ROOT RULE REJECTED: all 12 remaining clusters, without outcome grouping; 16 matched choices/arm/view, exact 6x4 work. Candidate-minus-control D2-reference regret +0.0365 (95% cluster CI [-0.1828,+0.3286]); gate +0.50 and CI lower >0 failed. Choices changed 2.60%; mean wall 64.03 vs 58.12 ms. Separate deterministic replay audit passed. Engine prototype reverted. Evidence: `experiments/M1289_late_root_replacement_unstratified_closeout.md`.









M1290 CLOSED / INVALID-RUN TERMINAL CONTINUATION: the exact solver rejected a post-move terminal state; 40/50 progress rows are preserved without aggregate inference. M1291 is the terminal-safe rerun of the same cohort, not an independent replication.









M1291 CLOSED / NO ENDGAME FOLLOW-UP: independent audit passed all 50 public bag-empty turns / 35 clusters; 7 exact roots, 34 continuations including one terminal settlement, 7 paired solves, zero W/D/L category misses. Registered gate failed (required 3 misses and 8 pairs). No endgame dispatch change. `experiments/M1291_bag_empty_terminal_safe_exact_rerun_closeout.md`.









M1292 CLOSED / PHASE SUBSTITUTION GATE FAILED: 8 clusters / 16 seat-swapped games per arm against Macondo Zig v1.0.8 `go auto`; all 32 games passed blind legal/routing/clock/deal audit. Both arms 4-0-12 W-D-L; paired MP delta 0.000 (95% CI [-0.3125,+0.3125]); spread +24.0 ([-15.94,+66.94]); 3/8 clusters favored hybrid. Only 10/16 games reached 3 teacher calls; mean challenger game-total time 1.381s control / 5.457s hybrid. No strength/default inference. `experiments/M1292_phase_policy_substitution_closeout.md`.









Next: inspect the historical E4+S8/budget96 package for current Macondo v1.0.8 and 2,000 ms feasibility. M1076 lost match points against v0.13.9 and M1258 rejected raw trial multiplication, so require a seedless work/deadline falsification screen before any game panel. Do not reopen late-root admission or exact bag-empty dispatch.









M1293 STOPPED BEFORE CANDIDATE / NO PACKAGE INFERENCE: the seedless smoke exceeded the 2,050 ms ceiling on a trace-enabled cold-start control decision (2,060.824 ms) before budget96 ran. No official seeds/outcomes; do not retry or revise that gate. `experiments/M1293_budget96_clock_feasibility_closeout.md`.









M1294 FEASIBILITY GATE PASSED: eight fresh paired opening decisions after the production native-trie warm-up, tracing off. E4+S8 budget96 mean 511.1 ms, max 680.7 ms; 780 full depth-2 trials, 0 cap hits/fallbacks; 8-12 roots, all selected moves legal/in-support. M1293's different harness stop remains valid. This is computational feasibility only. `experiments/M1294_budget96_untraced_clock_screen_closeout.md`.









M1295 CLOSED / EXACT E4+S8 BUDGET96 PACKAGE DID NOT ADVANCE: both 40-game arms passed independent blind audits vs current Macondo Zig v1.0.8 `go auto`. Candidate W-D-L 12-1-27 vs champion 16-0-24; paired MP delta -0.0875 (20-cluster bootstrap 95% CI [-0.225,+0.050]); spread +4.75 [-25.525,+34.650]. Candidate game-total SearchAgent time 7.822s vs 0.838s control (9.34x); 43,261 full depth-2 trials, 1,716 fallback trials and 70 cap hits. Both primary advancement and no-cap/no-fallback criteria failed; interval does not prove candidate weakness. Seeds 20302915-20302934 consumed. No champion/default change. Evidence `experiments/M1295_budget96_current_macondo_results.md`, summary, both audit sets and source freeze.









M1296 CLOSED / LABEL-FEASIBILITY PASS: 8 fresh current-policy views, 4 shared hidden worlds/view, 128 terminal rollouts, all replay/integrity checks pass; no hidden fields. Five views had nonzero mean W/D differences under both continuations, signs agreed on all five; the other three tied under at least one. Max-score won one stable view and lost four. Collection 9.73s, rollouts 74.91s. This is not strength evidence and no learner was fit. `experiments/M1296_on_policy_counterfactual_advantage_results.md`, summary, source freeze and progress.









Next: run M1297's preregistered disjoint pairwise train/holdout pilot with the fixed seven-feature linear model. Fresh current-policy seeds only; require >=24 training and >=8 held-out views, >=20 stable train labels with >=6 per class. The held-out model must improve terminal W/D by >=0.05 with cluster-bootstrap lower CI >0 under both continuation policies and switch at least three views before any executable prototype. M1295/M1296 states and seeds, official seeds and defaults are excluded. If the registered gate fails, close this learner mechanism without held-out retuning.



















M1242 FROZEN BASELINE REPLAY COMPLETE / GATE UNRESOLVED: Frozen HEAD full suite 1,683 passed, 15 skipped, 8 failed in 1,256.54 s. Candidate run 1,978 passed, 22 skipped, 7 failed; test inventories and failure sets differ. The baseline exception is not established; M1242 remains uncommitted. Evidence `experiments/M1242_frozen_baseline_replay_20261220.json`.









M1243 CLOSED / NO ADVANCE: Held-out relative WDL log-loss improvement 1.163% (0.005385), meeting the relative threshold; registered 20,000-resample game-bootstrap CI lower bound gate failed, observed CI [-0.002005,+0.012900]. Accuracy control 0.787831 vs candidate 0.788223. No root-transfer, strength, production integration, or champion inference. Evidence `experiments/M1243_heldout_evaluation.json`, `experiments/M1243_spatial_value_auxiliary_closeout.md`.









M1240 CLOSED / INVALID WORK-COUNTER STOP / NO INFERENCE: Runner stopped after two positions on a combined full-work/no-fallback/no-cap check. Six requested equity_score_union candidates yielded eight actual roots and 32 evaluations in a follow-up smoke check; configured simulations=24 is not completion telemetry. Stop artifact lacks individual counters, so cap/fallback status is unknown. No aggregate or strength claim. Evidence `experiments/M1240_clocked_crn_partial_draw_screen_closeout.md`.




title: Agent current routing




audience: agent




agent_load: default




---









# Route









M1241 CLOSED / NO ADVANCE: Fresh 12-position cohort; regret reduction +0.4171 points/view, 95% position-bootstrap CI [-1.5091,+2.8766]; treatment/control root-wall geomean 0.8395, worst ratio 1.7305. Both registered gates failed. No strength/default inference. `experiments/M1241_clocked_crn_partial_draw_behavior_closeout.md`.









M1245 CLOSED / INTEGRITY FAILURE / NO STRENGTH INFERENCE: All 200 games completed but the independent audit failed. Macondo exceeded the 1,100 ms decision limit 46 times (max 2,174.929 ms); 200 per-turn/game clock comparisons exceeded the audit's 0.05 ms tolerance. Mitsake had zero decisions above 1,100 ms. Launcher exit code was null; audit was run manually. Raw panel JSON was accidentally printed before audit and excluded from inference. Seeds `20302211â€“20302310` remain `INVOKED_RETIRED`. `experiments/M1245_macondo_elite_integrity_closeout.md`.









M1246 CLOSED / INTEGRITY FAILURE / NO STRENGTH INFERENCE: Retry02 control completed 200/200 and passed its independent audit; 24-trial candidate stopped after 142 completed games on an SIU response timeout at game_index 142 (seed `20302582`), with no candidate audit or paired summary. The shared block `20302511â€“20302610` remains `INVOKED_RETIRED`. Failure diagnosis exposed candidate per-game spread lines in stdout; no comparison/inference was computed and retry02 outcomes are excluded. All 192 source/dependency freeze hashes matched after termination. No champion change. `experiments/M1246_protocol_amendment_03.md`.









M1247 CLOSED / INTEGRITY STOP / NO INFERENCE: All 48 view-generation games passed integrity audit; action freeze then failed because the archived-trace selector required an `arm="champion"` field absent from EX-043 telemetry. No views/actions/holdout/outcomes analyzed. Seeds `20302611â€“20302634` remain `INVOKED_RETIRED`. Evidence `experiments/M1247_view_freeze_integrity_closeout.md`.









M1248 CLOSED / STOP_BEFORE_HOLDOUT / NO INFERENCE: Generation audit passed 48/48 games, 24 clusters, 1,171 turn events, zero errors. Action freeze changed 12/24 moves; search-wall geomean 1.09023 exceeded the preregistered 1.05 cap, so no holdout started. Seeds `20302635-20302658` remain `INVOKED_RETIRED`. One completed-game row was accidentally exposed before audit; documented and not used for decisions. Evidence `experiments/M1248_common_world_extra_trial_closeout.md`.









M1249 CLOSED / REVERTED AFTER FULL-SUITE DELTA: Baseline full suite 2,022 passed / 11 skipped / 6 failed; candidate 2,021 passed / 11 skipped / 7 failed. M1026 cap failure passed isolated reruns on both builds but remains unresolved under retention rules. Cross-mask optimization reverted. Evidence `experiments/M1249_reply_crossmask_hoist_closeout.md` and JSON.




M1250 CLOSED / SEEDLESS SMOKE FAIL: A control fixture exceeded the registered 1,200 ms budget (1,313.7 ms), completed zero trials, and used fallback. No official game ran; seeds `20302659?20302682` stay `RESERVED_NOT_INVOKED`. Evidence `experiments/M1250_selective_common_world_preflight_closeout.md`.









M1251 CLOSED / INTEGRITY STOP / NO INFERENCE: All 48 view-generation games completed, but the outcome-excluding audit found one clock reconciliation failure in game 10 (0.919 ms mismatch vs 0.5 ms tolerance). No action freeze or holdout ran; seeds `20302683-20302706` remain `INVOKED_RETIRED`. The panel summary times start after public-view construction while turn events include it. Evidence `experiments/M1251_selective_common_world_integrity_closeout.md`.









M1252 CLOSED / CLOCK TELEMETRY FIX KEPT: Summary decision clocks now reuse charged turn-event timing whenever a turn observer is enabled. A regression test injects view-construction overhead; focused surface checks pass (14). Candidate full suite 2,026 passed / 11 skipped / 7 failed; pre-fix baseline 2,025 passed / 11 skipped / the same 7 failures. This is integrity infrastructure only, with no strength claim. Evidence `experiments/M1252_clock_telemetry_boundary_closeout.md` and `experiments/M1252_telemetry_baseline_pytest.log`.









M1240 CLOSED / INTEGRITY STOP / NO INFERENCE: Paired common-rack sampling plus native partial draws failed the live 6Ãƒâ€”4 work-integrity gate after two positions; runner did not preserve the individual cap/trial/fallback values. No aggregate or strength claim. M1240 court-enablement code was reverted; M-1005 remains confined to 12Ãƒâ€”64. Evidence `experiments/M1240_clocked_crn_partial_draw_screen_closeout.md`.









M1239 CLOSED / INTEGRITY STOP / NO INFERENCE: Exact M1099 Mitsake opportunity/conversion enumeration stopped on a zero phase denominator in a registered paired-cluster bootstrap resample after two separately documented pre-aggregate integrity corrections. No aggregate, source change, or strength claim. Any new estimand/bootstrap requires a fresh preregistration and independent evidence. Evidence `experiments/M1239_m1099_mitsake_bingo_opportunity_conversion_closeout.md`.









M1177 DIAGNOSTIC: Across 1,893 M1126 Mitsake decisions, depth-2 mean max-score regret was 2.30 in wins vs 2.63 in losses (ÃŽâ€ -0.33, 40-cluster bootstrap 95% CI [-1.06,+0.38]); max-score tie rate was 65.3% vs 58.1% (ÃŽâ€ +7.2 pp, CI [+0.7,+13.7]). Small retrospective association; mean regret unclear and not causal. No engine/default/seed change. Evidence `experiments/M1177_full_trace_score_opportunity_closeout.md`.









M1176 DIAGNOSTIC: First-turn score regret did not explain depth-2 outcome differences: wins gave up 2.91 points and losses 2.58 vs max legal score (difference +0.33, 40-cluster bootstrap 95% CI [-1.71,+2.38]); both intervals cross zero. Max legal score was 38.8 in wins vs 28.1 in losses, aligning with M1175's first-rack association. Retrospective/noncausal; no source/default/seed change. Evidence `experiments/M1176_first_turn_score_opportunity_closeout.md`.









M1175 DIAGNOSTIC: On first Mitsake turns in 160 M1126 games, depth-2 empty-board rack bingoability was 25.0% in wins vs 5.6% in losses (difference +19.4 pp, cluster-bootstrap 95% CI [+3.5,+36.0]); control agreed directionally. Rack gap predates Mitsake's own play/refill in this retrospective sample; noncausal. No engine/default/seed change. Evidence `experiments/M1175_first_mitsake_rack_bingoability_closeout.md`.









M1174 DIAGNOSTIC: On 1,893 M1126 Mitsake views, empty-board rack bingoability was 18.0% in candidate-arm wins vs 9.7% in losses (difference +8.27 points, 40-cluster bootstrap 95% CI [+3.96,+12.91]); current-board opportunity was 21.0% vs 11.8%. Board-suppression difference was inconclusive. Retrospective/noncausal; no engine/default/seed change. M1175 found the gap already on first Mitsake turns. Evidence `experiments/M1174_empty_board_bingoability_closeout.md`.









M1173 CLOSED / NO ADVANCE: Corrected M1128's exchange tile order to draw replacements before returning exchanged tiles; verified identical frozen view/action hashes and used fresh M1173 diagnostic worlds. Exchange selected 2/12 views (early only); held-out -1.093 utility/view, two-level bootstrap 95% CI [-3.587,+0.662]. All unchanged gates failed. Independent aggregate/bootstrap replay exact; tile conservation passed. M1128 is rule-invalid and carries no inference. No engine/default/seed change. Evidence `experiments/M1173_draw_exchange_rules_correction_closeout.md`.









M1172 CLOSED / NO ADVANCE: Board-scored expected next-turn bingo value changed 5/12 roots; held-out +0.6328/view, hierarchical 95% CI [-2.2122,+4.3411]. Early -0.3203, middle +1.5859; mean and CI gates failed. No engine/default/seed change. Evidence `experiments/M1172_board_scored_bingo_value_closeout.md`.









M1171 INTEGRITY STOP / NO INFERENCE: Two views completed before the runner failed on a four-root position; partial rows excluded and preserved. M1172 used a disjoint cohort and root-count preflight. Evidence `experiments/M1171_board_scored_bingo_value_integrity_stop.md`.









M1170 CLOSED / NO ADVANCE: Bag-conditioned expected KLV2 after refill changed 4/16 roots (2 early, 2 middle); held-out gain +0.8125/view, hierarchical 95% CI [0.00,+2.25]. Mean and positive-lower-CI gates failed. No engine/default/seed change; do not retune this cohort. Evidence `experiments/M1170_bag_conditioned_leave_closeout.md`.









M1166 CLOSED / NO ADVANCE: Geometric-rank posterior on 20 frozen M1126 control views changed no roots vs T=3 softmax. Both had mean restricted-root regret 0.536; gain 0.000 (cluster CI [0,0]); tile-count Brier 0.2076 vs 0.2100 descriptively. No engine change. Evidence `experiments/M1166_rank_posterior_root_screen_closeout.md`.









M1168 COMPLETE / INDEPENDENT REPLICATION PASSED: Fixed rank model reduced immediate Quackle reply-score MAE on 12 disjoint views from 18.97 (max-score policy) to 11.77; gain +7.19, cluster CI [+2.61,+11.03], all gates passed. Next register root transfer; no source/strength conclusion yet. Evidence `experiments/M1168_rank_model_reply_score_replication_closeout.md`.









M1169 CLOSED / ROOT TRANSFER FAILED: Rank-policy root changed 3/12 frozen views and lost 0.593 points/view against max-score root under exact-rack rank-policy utility (cluster CI [-1.422,-0.014]); early/middle both regressed. Do not integrate or retune. Evidence `experiments/M1169_rank_reply_model_root_transfer_closeout.md`.









M1167 FIRST REPLY-SCORE SCREEN: MAE gain +5.29, but CI [-0.41,+10.41] crossed zero. Unchanged independent replication M1168 passed. Evidence `experiments/M1167_rank_model_reply_score_prediction_closeout.md`.









M1165 COMPLETE / RANK LIKELIHOOD PASSED HELD-OUT GATE: Fit on 467 Quackle turns in M1126 clusters1Ã¢â‚¬â€œ30 (lambda=0.262); on 150 held-out control turns in clusters31Ã¢â‚¬â€œ40, NLL 2.372 vs 3.202 top-23 and 6.349 uniform, gain +0.830 nats/action (cluster CI [+0.610,+1.044]). Advance to a research-only hidden-rack posterior screen; no rack calibration/root transfer/strength claim yet. Evidence `experiments/M1165_rank_likelihood_validation_closeout.md`.









M1164 COMPLETE / STATIC TOP-1 POLICY REJECTED: Quackle actual play ranked top-1 by Mitsake KLV2 on 34.1% of 616 turns, top-5 71.8%, top-23 99.0%. This rejects a deterministic top-static policy under this evaluator; no engine change. Evidence `experiments/M1164_quackle_static_policy_fit_closeout.md`.









M1163 COMPLETE / POLICY MODEL UNRESOLVED: across 634 M1126 turns, public-rack vs exact-rack oracle root switched 38.5% (cluster CI [34.8,42.3]); restricted-set regret +3.05 (CI [2.51,3.64]). Quackle chose a max-score reply on only 32.9% of 620 play replies, so this is hindsight proxy sensitivity, not attainable strength. Existing max-equity/phase-softmax root-transfer attempts failed. Evidence `experiments/M1163_hindsight_root_rack_sensitivity_closeout.md`.









M1162 NO ADVANCE: equal-call sequential halving changed 5/12 roots; held-out +0.177 (95% CI [-3.362,+3.532]), early +1.866/middle -1.513; p90 wall ratio 0.965. Mean, CI, and middle no-harm gates failed. No engine change. Evidence `experiments/M1162_root_racing_closeout.md`.









M1161 REPLICATION FAILED / NO ADVANCE: unchanged M1160 refill-bingo proxy on disjoint clusters25Ã¢â‚¬â€œ36 changed 7/12 actions; held-out +0.844 (95% CI [-0.726,+3.134]), early +0.154/middle +1.534. Mean and CI gates failed. No policy/default change; do not pool or retune. Evidence `experiments/M1161_refill_bingo_leave_replication_closeout.md`.









M1160 PROXY INCONCLUSIVE: changed 6/12; held-out +4.40 (95% CI [0,+11.58]); strict CI lower gate failed. Replication M1161 failed. No production change. Evidence `experiments/M1160_refill_bingo_leave_closeout.md`.









M1159 CLOSED / DIRECT BINGO MISSES RARE: Exact replay on 952 Mitsake turns found a legal bingo in 161 and selected in 159 (98.8%, cluster-bootstrap 95% CI [96.9,100]). Losses had lower early bingo availability than wins (26/176 vs 56/221); outcome-stratified and noncausal. Direct misses were rare; refill-bingo proxy did not replicate. Evidence `experiments/M1159_mitsake_available_bingo_closeout.md`.









M1158 CLOSED / NO LOSS ENRICHMENT: 32/96 Quackle bingos in losses newly legal after last Mitsake move (33.3%, CI [23.7,42.7]); wins 24/66 (36.4%, [27.1,45.2]). Immediate board opening not enriched in losses. No exposure penalty justified. Public-uniform and one-turn bingo routes failed.









M1127 COMPLETE / STATIC EXCHANGE DIAGNOSTIC ONLY: M1126 traces show Quackle exchanged 63 times; existing static override would alter 23/1,525 eligible Mitsake plays (1.51%) and triggers in 21/59 eligible Quackle exchange contexts. The follow-up exchange screen is closed in M1173 after a rule-corrected proxy failed its gates. M1126 depth-2 panel remains no-advance (44-0-36 vs 43-0-37; paired MP +0.0125 [-0.1000,+0.1375], candidate wall 1.59Ãƒâ€”). Evidence `experiments/M1127_static_exchange_opportunity_closeout.md`, `experiments/M1126_quackle_depth2_closeout.md`, and `experiments/M1173_draw_exchange_rules_correction_closeout.md`.









**M1088 OFFICIAL-TABLE MAGPIE PANEL COMPLETE / INTEGRITY PASS:** All 80 games and 40 seat-swapped clusters completed on 20301721?20301760. Startup: 80/80 first-attempt READY, mean 79.637 ms, no retries; separate startup logs persisted. Decision views 2,054/2,054; no hidden state or forfeits; max side clock 17.668 s. Champion 1,016 decisions, zero fallbacks/root interruptions/depth2 caps/>1 ms overruns. MAGPIE W/D 20/0/60; score rate 0.250, paired cluster-bootstrap 95% CI [0.1625,0.3500], delta CI [?0.3375,?0.1500]; signed spread ?83.325 [?103.35,?62.2375]. Charged wall MAGPIE/champion 764.121/107.850 s. Exploratory, no promotion. Block CONSUMED; next seed 20301761. M1038 held. See `M1088_magpie_startup_reliability_closeout.md`, summary and progress artifacts.









**M1084 OFFICIAL-TABLE MAGPIE PANEL / CLOCK INTEGRITY STOP:** Block 20301639Ã¢â‚¬â€œ20301678 is INVOKED_RETIRED. At seed 20301665, champion used 65,130 ms on one turn and exceeded its 60 s cumulative cap; one forfeit stopped the frozen run. 26 clusters plus one partial pair; no inference/retry. Prefix audit passed 1,406 legal turns, no hidden state; failed choice has no decision-start view/search telemetry. Before any new panel, bound champion decision tail and capture timeout-start view/provenance, verify on disjoint seedless fixture, then register fresh seeds. Evidence `experiments/M1084_magpie_clock_integrity_stop.md`; progress `experiments/M1084_magpie_progress.jsonl`. M1038 remains held.




**M1083 MAGPIE FEASIBILITY PAIR COMPLETE / NO STRENGTH CLAIM:** Seed 20301638 completed two seat-swapped full games, 1-1, and independent public audit passed 49/49 turns with zero hidden-state fields, three exact calls, ten through plays, four blanks and no forfeits. Equal 60 s cumulative caps; actual MAGPIE/champion choose-wall 18.136/2.657 s. Sparse local table is feasibility-only. Seed consumed; M1038 remains held. Evidence `experiments/M1083_magpie_closeout.md`.









**M1077?M1081 EXTERNAL OPPONENT ROUTE CHECK / NO VIABLE NEW PANEL:** SIMMING legal best-so-far and easy exact/pass seedless calls passed, but M1079?s two fresh seat-swapped games both exact-no-proof forfeited at the frozen 2.5 s cap; no strength inference. FAST_ML current bridge lacks required cgo/Triton inference; M988 adapter mismatch/old partial failure; no installed Quackle/MAGPIE profile. Do not invoke another game until a pinned opponent passes legal-action and cumulative-clock preflight. M1078 seed 20301636 remains INVOKED_RETIRED; M1079 seed 20301637 CONSUMED. Next unused seed 20301679. M1038 remains RESERVED_NOT_INVOKED. Evidence `M1077-M1081_opponent_route_closeout.md`.














**M-1039 CLOSED / DIAGNOSTIC_GATE_FAILED / NO COMMIT:** deadline propagation implemented, incomplete trials rejected. Local action parity 3/3; bounded treatment interrupted 3/3 and stayed <1320 ms. Full pytest 1936 passed, 10 skipped, 5 failed; baseline replay absent. Preregistered parity metric failed: `depth2_trials_full` observed 960 to 1536, not 768; criteria unchanged. Release build and focused Rust cancellation/parity tests passed. Evidence `M-1039_profile.json`, `M-1039_closeout.md`, runner `mitsake/scripts/m1039_parallel_inner_movegen_deadline_diagnostic.py`. M-1038 remains held, reserved, not invoked; exact seed disposition is in the seed registry. Follow-up requires corrected prospective metric and fresh fixtures.









**M-1042 RETAINED OPT-IN / M-1043 POLLING CADENCE REVERTED:** cooperative absolute deadline propagates through parallel inner movegen and interrupted trials are discarded. M-1042 cap-origin profile passed its registered integrity/clock gates. M-1043 completed fresh local early/mid/late screens; no-deadline parity and integrity passed, but treatment/control full-trial ratios were 99.56%, 92.11%, and 97.29% against the frozen 98% per-phase keep floor. Only the M-1043 polling cadence was reverted. Evidence `experiments/M-1042_closeout.md`, `experiments/M-1043_closeout.md` and profiles. No default or competitive-strength claim. Full pytest after cadence revert: 1937 passed, 10 skipped, 4 failed; three reproduced baseline failures are M-1011 telemetry, M-1013 activation, and serial BAI bridge. The fourth was corrected TASK pointer syntax; focused lifecycle test then passed. No full rerun. M-1038 remains held and uninvoked. Next objective: persist replayable search-seat public views and bilateral per-decision clocks for valid Macondo games.














- **M-1035 CLOSED / GATES_FAILED / NO ADVANCE / SCOPED REVERT:** M-1034 recovery Ã¢â‚¬â€ `counter_score_min_top4` vs `score`; fixtures **103510007Ã¢â‚¬â€œ103510117**; **768** sims/arm target; mechanism **12/12**; action change **0/12**; regret reduction **0.0**; wall geo **1.065**, worst **1.289**; work gate **fail**. `counter_score_min_top4` hunks scoped-reverted. Evidence `experiments/M-1035_profile.json`, `M-1035_depth2_counter_score_min_top4_closeout.md`, execute logs `M-1035_execute_stdout.log`. LOOP **ACTIVE** Ã¢â‚¬â€ select next; no **103510xxx** / **103410xxx** retune.




- **M-1034 CLOSED / INTERRUPTED_NO_INFERENCE / NO VALID PROFILE:** fixtures **103410007Ã¢â‚¬â€œ103410117** **retired**; execute interrupted (no profile, no recoverable process output); not hypothesis evidence. Closeout `experiments/M-1034_depth2_counter_score_min_top4_integrity_stop_closeout.md`; M-1034 runner execute **forbidden**. LOOP **ACTIVE** Ã¢â‚¬â€ completed via **M-1035**.




- **M-1033 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `reply_eval=equity_softmax_phase_stream` vs `max_score` on late-bag fixtures **103310007Ã¢â‚¬â€œ103310117**; **768** sims/arm target; mechanism **12/12**; action change **0/12**; regret reduction **0.0**; wall geo **0.994**, worst **1.111**; work gate **fail** (cap/trial mismatch). No engine revert. Evidence `experiments/M-1033_profile.json`, `M-1033_depth2_phase_stream_reply_late_game_closeout.md`; prereg `M-1033_depth2_phase_stream_reply_late_game_local_screen_preregistration.md`; runner `mitsake/scripts/m1033_depth2_phase_stream_reply_late_game_local_screen.py`. LOOP **ACTIVE** Ã¢â‚¬â€ select next; no **103310xxx** retune.




- **M-1032 CLOSED / AUDIT NO_DISTINCT_POLICY / DIAGNOSTIC GATES PASSED / NO ENGINE CHANGE:** allocation audit excludes EX-199, M-961 BAI, M-996, closed halving/UCB-V/PUCT, M-1030/31 admission; no distinct fixed-budget allocator authorized. Diagnostic fixtures **103210007Ã¢â‚¬â€œ103210117**; bootstrap wrong-top-1 activation **12/12**; median wrong-top-1 **0.7925**; first-8 wrong top-1 **9/12**; wall **~49 s**. Evidence `experiments/M-1032_source_allocation_audit.md`, `M-1032_diagnostic.json`, `M-1032_closeout.md`. LOOP **ACTIVE** Ã¢â‚¬â€ M-1021 `spread_min_top4` was exercised and failed in M-1022; select a distinct non-allocator mechanism; no M-1033/1035 reply or allocator retune.




- **M-1031 CLOSED / GATES_FAILED / SCOPED REVERT:** matched fixed-12 near-score admission vs `equity_score_union_fixed12`; fixtures **103110007Ã¢â‚¬â€œ103110117**; **768** full trials/arm; support differs **4/12**; action change **0/12**; regret reduction **0.0**; wall geo **0.959**, worst **1.007**; work telemetry gate fail (root-id census unwired; trial totals matched). Ranking hunks reverted; evidence `experiments/M-1031_depth2_near_score_fixed12_cardinality_closeout.md`, `M-1031_profile.json`. LOOP **ACTIVE** Ã¢â‚¬â€ select next; no **103110xxx** / **103010xxx** retune.




- **M-1030 CLOSED / GATES_FAILED / SCOPED REVERT:** `equity_score_union_near_score_top12` vs `equity_score_union`; fixtures **103010007Ã¢â‚¬â€œ103010117**; **12Ãƒâ€”64 @ 6000 ms**; support activation **11/12**; action change **0/12**; regret reduction **0.0**; wall geo **0.734**, worst **1.010**; equal-work gate **fail** (control **12Ã¢â‚¬â€œ18** roots). Ranking hunks reverted; evidence `experiments/M-1030_depth2_near_score_top12_closeout.md`, `M-1030_profile.json`. LOOP **ACTIVE** Ã¢â‚¬â€ select next; no **103010xxx** retune without matched-cardinality court.




- **M-1029 CLOSED / GATES_FAILED / SCOPED REVERT:** depth-2 `reply_eval=max_equity` vs true max-score opponent reply (`opponent_reply_max_score`); fixtures **102910007Ã¢â‚¬â€œ102910117**; **768** sims/arm; activation **12/12**; action change **1/12**; regret reduction **Ã¢Ë†â€™1.292**; wall geo **0.991**, worst **1.292**. Not `depth2_inner_eval` / not exchange posterior. Hunks reverted; evidence `experiments/M-1029_depth2_reply_eval_max_equity_closeout.md`, `M-1029_profile.json`. LOOP **ACTIVE** Ã¢â‚¬â€ select next distinct mechanism; no **102910xxx** retune.




- **M-1028 CLOSED / FEASIBILITY_GATES_FAILED (G4) / NO ENGINE CHANGE:** fixed **12**-seed (**102820007Ã¢â‚¬â€œ102820117**), **12**-ply greedy warm-up; exchange-last **0/12** (G4 **fail**); warmup exchange **0/12**; integrity **12/12**; bag Ã¢â€°Â¥7 **12/12**; **no** SearchAgent. Prior broad seedÃƒâ€”warm-up scan **INTERRUPTED_INCOMPLETE** Ã¢â‚¬â€ not rerun. `experiments/M-1028_closeout.md`, `M-1028_diagnostic.json`. LOOP **ACTIVE**.




- **M-1027 CLOSED / DIAGNOSTIC GATES_FAILED (G4) / NO ENGINE CHANGE:** seedless opponent rack-inference audit; fixtures **102710007Ã¢â‚¬â€œ102710117**; play-last **12/12**; warmup exchange **0/12** (G4 **fail**); reference uniform vs `draw_conditioned` root action **1/12** (belief-wired). No engine hunks. `experiments/M-1027_closeout.md`, `M-1027_diagnostic.json`. M-1028 feasibility **failed** Ã¢â‚¬â€ exchange posterior deferred. LOOP **ACTIVE**.




- **M-1026 CLOSED / NO ADVANCE / GATES_FAILED:** `move_stability` vs `flat`; fixtures **102610007Ã¢â‚¬â€œ102610117**; EX-277 **12Ãƒâ€”64 @ 6000 ms**; **768** sims/arm; activation **12/12**; action change **1/12**; regret reduction **Ã¢Ë†â€™0.030**; wall geo **0.654**; control cap hit **3/12**. No engine hunks. `experiments/M-1026_move_stability_local_screen_closeout.md`, `M-1026_profile.json`. No **102610xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1025 CLOSED / NO ADVANCE / GATES_FAILED:** existing `depth2_inner_eval=static_equity` vs `score`; fixtures **102510007Ã¢â‚¬â€œ102510117**; **768** sims/arm; mechanism **12/12**; action change **1/12**; regret reduction **Ã¢Ë†â€™1.506**; wall geo **1.197**. No engine hunks. `experiments/M-1025_depth2_static_equity_closeout.md`, `M-1025_profile.json`. No **102510xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1024 CLOSED / NO ADVANCE / GATES_FAILED:** `own_leave_max_top4` vs `score`; fixtures **102410007Ã¢â‚¬â€œ102410117**; **768** sims/arm; activation **12/12**; action change **1/12**; regret reduction **+0.275**; wall geo **0.987**. Mechanism reverted post-screen. `experiments/M-1024_depth2_own_leave_max_top4_closeout.md`, `M-1024_profile.json`. No **102410xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1023 CLOSED / NO ADVANCE / GATES_FAILED:** existing `equity_charge` vs `score`; fixtures **102310007Ã¢â‚¬â€œ102310117**; **768** sims/arm; action change **0/12**; regret reduction **0.0**; wall geo **0.989**. No engine hunks. `experiments/M-1023_depth2_equity_charge_closeout.md`, `M-1023_profile.json`. No **102310xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1022 CLOSED / NO ADVANCE / GATES_FAILED:** fresh-cohort `spread_min_top4` vs `score`; fixtures **102210007Ã¢â‚¬â€œ102210117**; **768** sims/arm; activation **12/12**; action change **1/12**; regret reduction **+0.752**; wall geo **1.188**. Mechanism reverted. `experiments/M-1022_depth2_spread_min_top4_closeout.md`, `M-1022_profile.json`. No **102210xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1021 CLOSED / DIAGNOSTIC GATES PASSED / NO ENGINE CHANGE:** seedless top-4 reply spread-proxy dispersion; fixtures **102110007Ã¢â‚¬â€œ102110117**; activation potential **12/12**; median gap **5.343**; disposition **AUTHORIZE_FUTURE_OPT_IN_PREREG** (future opt-in `spread_min_top4` screen only Ã¢â‚¬â€ not this cycle). No Macondo/official seeds. `experiments/M-1021_closeout.md`, `M-1021_diagnostic.json`, `M-1021_source_selection_analysis.md`. LOOP **ACTIVE** Ã¢â‚¬â€ select next distinct mechanism.




- **M-1020 CLOSED / NO ADVANCE / GATES_FAILED:** symmetric root dedup on **12Ãƒâ€”64 @ 1200 ms**; **zero-ply** fixtures **102010007Ã¢â‚¬â€œ102010117**; **same primitive** as **M-951Ã¢â‚¬â€œM-959/EX-182**, **new court** Ã¢â‚¬â€ activation **12/12** + orbits **12/12**; action change **0/12**; regret reduction **0.0**; wall geo **0.960**. Eligibility/telemetry reverted. `experiments/M-1020_depth2_symmetric_root_12x64_closeout.md`, `M-1020_profile.json`. No **102010xxx** retune. LOOP **ACTIVE** Ã¢â‚¬â€ select next.




- **M-1019 CLOSED / DUPLICATE / INTEGRITY STOP / NO INFERENCE:** depth-2 `empirical_win_prob` vs `spread` on fixtures **101910007Ã¢â‚¬â€œ101910117**; same mechanism as **EX-275** / **EX-276**; execute interrupted before valid profile; cohort **retired**; no official seeds; no engine change. `experiments/M-1019_duplicate_integrity_stop_closeout.md`; prereg/runner/tests provenance only. No `empirical_win_prob` retune without materially new prereg. LOOP **ACTIVE**; select next.




- **M-1018 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `static_equity_reply` vs `score`; fixtures **101810007Ã¢â‚¬â€œ101810117**; mechanism active **2/12**; action change **2/12**; regret reduction **+0.415**; wall geo **1.080**. Mechanism reverted. `experiments/M-1018_depth2_static_equity_reply_closeout.md`, `M-1018_profile.json`.




- **M-1017 CLOSED / PRIMARY FAIL / INTEGRITY PASS:** Macondo v0.13.8 `macondo-level5-prob`; M-1016 parallel inner movegen vs control; **80/80** games/arm; **20301435Ã¢â‚¬â€œ20301474** **CONSUMED**. Cluster ÃŽâ€ **+11.91** (95% CI **[Ã¢Ë†â€™13.75, +37.58]**); primary **fail**; treatment absolute **+35.9** vs Macondo (descriptive). Wall cluster means **13.80 s** / **14.40 s**; ÃŽâ€ **+0.60 s**; cap hits **839**/**892**; process-CPU **unavailable**. `experiments/M-1017_closeout.md`, `M-1017_analysis.json`. No Macondo competitive-support/default/commit. M-1038 remains owner-held; consult the seed registry before any official run.




- **M-1016 CLOSED / GATES_PASSED / RETAIN OPT-IN:** `search_depth2_parallel_inner_movegen`; held-out **101710007Ã¢â‚¬â€œ101710117**; wall geo **0.6164**, CI **[0.5816, 0.6588]**; **12/12** parity; opt-in retained; external **M-1017** measured strength (primary fail). `experiments/M-1016_depth2_parallel_inner_movegen_closeout.md`, `M-1016_performance.json`. Not default.




- **M-1015 CLOSED / GATES_FAILED / REVERTED:** profile hotspot `trial_body` (median share **0.98**); **inner_movegen ~0.94**; cross-mask **~0.01**; `reuse_cross_mask_buffer` held-out wall geo **0.9936**, CI **[0.9758, 1.0079]**; parity **12/12**; mechanism reverted. **`incremental_cross_masks` not a follow-on** (**EX-232** ambiguous). `experiments/M-1015_depth2_stage_hotspot_performance_closeout.md`; `M-1015_profile.json`, `M-1015_performance.json`.




- **M-1014 CLOSED / DUPLICATE OF EX-200:** same `leave_weighted_rack_sample=0.25` as **EX-200** confirm (**Ã¢Ë†â€™43.2**, crushed). No profile; no official seeds; runner/tests removed. `experiments/M-1014_depth2_leave_weighted_rack_sample_closeout.md`.




- **M-1013 CLOSED / INTEGRITY STOP / NO INFERENCE:** pre-execute unauthorized probe on **101310xxx**; no profile; cohort retired. `experiments/M-1013_depth2_static_equity_integrity_stop_closeout.md`. Do not inspect probe output or rerun.




- **M-1012 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `opp_leave_min_top4` vs `score` on **12Ãƒâ€”64** serial spread court; fixtures **101210007Ã¢â‚¬â€œ101210117**; **768** sims/arm; action change **1/12**; held-out regret reduction **+0.831**; wall geo **1.001**, worst **1.215**; control activation gate **fail** (counter reset / afterÃ¢Ë†â€™before instrumentation). Mechanism hunks scoped-reverted; profile/closeout `experiments/M-1012_depth2_opp_leave_min_top4_closeout.md`. No **101210xxx** retune.




- **M-1011 CLOSED / INTEGRITY FAIL / NO INFERENCE:** `spread_min_top4` profile `M-1011_profile.json` (**descriptive only**; invalid zero-control gate Ã¢â‚¬â€ cumulative counter instrumentation); interrupted duplicate execute; mechanism reverted. `experiments/M-1011_depth2_spread_min_top4_closeout.md`. No **101110xxx** rerun.




- **M-1010 CLOSED / INTERRUPTED BEFORE RESULT / DUPLICATE OF EX-231:** same `bingo_quiescence_extension` as **EX-231** (confirm mean **Ã¢Ë†â€™34.35**, CI includes 0); no profile; runner/tests removed. `experiments/M-1010_depth2_bingo_quiescence_closeout.md`.




- **M-1009 CLOSED / DUPLICATE BEFORE INVOCATION:** same mechanism family as **EX-199** (top-4 trial rebalance; mean spread **Ã¢Ë†â€™59.6**). No profile; no official seeds; unrun runner removed. `experiments/M-1009_selection_stop_closeout.md`; prereg status appendix.




- **M-1008 CLOSED / PRIMARY FAIL / INTEGRITY PASS:** Macondo v0.13.8 `macondo-level5-prob` paired panel; M-1005 flags vs control; **80/80** games/arm; seeds **20301395Ã¢â‚¬â€œ20301434** **CONSUMED**. Cluster ÃŽâ€ **Ã¢Ë†â€™6.96** (95% CI **[Ã¢Ë†â€™27.91, +13.98]**); primary bar **fail**; treatment absolute **+40.0** vs Macondo (CI lower **+21.25**) descriptive only. Mitsake game-total decision wall cluster means **14.16 s** control vs **22.40 s** treatment (paired ÃŽâ€ **+8.24 s**, 95% CI **[Ã¢Ë†â€™7.87, +24.34]**); depth-2 cap hits **847**/**849**; process-CPU and Macondo wall telemetry **unavailable** in JSON. No Macondo support for M-1005 over control; opt-in retain unchanged. `experiments/M-1008_closeout.md`, `M-1008_analysis.json` / `.md`.




- **M-1007 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `threat_min_top4` vs `score` on **12Ãƒâ€”64** serial spread court; fixtures **100710007Ã¢â‚¬â€œ100710117**; **768** simulations/arm; activation **12/12**; action change **2/12** (gate **fail**); held-out spread regret reduction **+1.170** (gate **pass**); wall geo **1.174**, worst **1.367**; CPU geo **1.174**. Mechanism hunks reverted; evidence retained. `experiments/M-1007_depth2_threat_min_top4_closeout.md`; profile/prereg nearby. No **100710xxx** retune.




- **M-1006 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `score_exch` vs `score` on **12Ãƒâ€”64** serial spread court; fixtures **100610007Ã¢â‚¬â€œ100610117**; **768** simulations/arm; activation **12/12**; action change **3/12**; held-out spread regret reduction **Ã¢Ë†â€™0.951** (gate **fail**); wall geo **1.019**, worst **1.142**. Activation-counter hunks reverted; evidence retained. `experiments/M-1006_depth2_score_exch_closeout.md`; profile/prereg nearby. No **100610xxx** retune.




- **M-1005 CLOSED / GATES_PASSED / RETAIN OPT-IN:** native partial opponent-rack draw + `pair_trial_samples` CRN; fresh fixtures 100510007-100510117; 768 simulations/arm; zero cap/fallback; action change 3/12; held-out spread-regret reduction +0.535; wall geo 0.8734, worst 1.0322; CPU geo 0.8707. Full pytest retain gate: 1856 passed, 3 skipped, 0 failed (836 s). Initial two failures were fixed (native bridge positional contract; duplicate stale seed pointers in TASK). Opt-in only; no champion/default or Macondo claim. Closeout `experiments/M-1005_native_partial_crn_rack_pairs_closeout.md`; profile/prereg nearby. LOOP active; select next distinct mechanism.




- **M-1004 CLOSED / NO ADVANCE / GATES_FAILED:** antithetic opponent-rack pairs on EX-256 **12Ãƒâ€”64** serial court; fixtures **100410007Ã¢â‚¬â€œ100410117**; **768** simulations/arm; no fallback/cap hit. Action change **3/12**; held-out spread regret reduction **Ã¢Ë†â€™2.35**; wall geo **0.9813**, worst **1.0755**; CPU geo **0.9786**. Eligibility hunks scoped-reverted. Closeout `experiments/M-1004_depth2_antithetic_rack_pairs_closeout.md`; profile/prereg nearby. LOOP active; pick distinct completed-trial proxy; do not retune **100410xxx**.




- **M-1003 CLOSED / NO ADVANCE / GATES_FAILED:** depth-2 `equity_select` own-response correction on 12 fresh fixtures 100310007-100310117. Focused tests and validate-only passed; all root moves legal, repeated actions stable, 768 root simulations/arm. Action change 1/12; regret reduction 0.00; full-trial counts matched only 3/12 positions; wall geo 0.9894, worst 1.1273; CPU geo 0.9860. Unequal work under the matched time cap limits interpretation. Source hunk scoped-reverted. Closeout `experiments/M-1003_depth2_equity_select_closeout.md`; profile/prereg nearby. LOOP remains active; select a distinct mechanism with a completed-work-controlled proxy.




- **M-1002 CLOSED / NOT_SUPPORTED / GATES_FAILED:** parallel trial worker movegen board-context cache; **12** fixtures **100210007Ã¢â‚¬â€œ100210117**; parity **96/96**; median-of-medians wall **1.0099**; p90 rel **+4.07%**; wiring reverted. `experiments/M-1002_profile.json`, closeout `experiments/M-1002_parallel_trial_movegen_cache_closeout.md`. Not Macondo/strength/default.




- **M-1001 CLOSED / NO ADVANCE / GATES_FAILED:** local depth-2 `imm_backup` vs `spread`; **12** fixtures **100110007Ã¢â‚¬â€œ100110117**; repeatability **pass**; `imm_backup_active` **12/12**; action change **2/12**; wall geo **1.2802**; worst **2.5019**; profile `experiments/M-1001_profile.json` / `M-1001_profile.md`. Not Macondo strength; no default change. **Active:** select next distinct mechanism; no Macondo until context-deadline integrity resolved; do not retune **100110xxx** or `score_exch` Macondo blocks.




- **M-1000 CLOSED / INTEGRITY STOP:** block **20301295Ã¢â‚¬â€œ20301394** **INVOKED_RETIRED**; baseline exit **1**; candidate not started; no `M-1000_results.json`; Macondo `context_error` at decision **0** = **`context deadline exceeded`**; helper trace **11** all rc=0/no timeout. Closeout `experiments/M-1000_phase2_integrity_stop.md`; audit `experiments/M-1000_integrity_audit.json` / `M-1000_process_status.json`. No strength inference or retry.




- **M-999 CLOSED Ã¢â‚¬â€ phase 2 INTEGRITY STOP:** block **20301195Ã¢â‚¬â€œ20301294** **INVOKED_RETIRED**; baseline stopped during first game (wrapper rejected nonempty `context_error` at decision 0); helper trace **11** records rc=0; candidate not started; no results/analysis. Closeout `experiments/M-999_phase2_integrity_stop.md`; audit `experiments/M-999_integrity_audit.json`. Prereg/freeze/runner/logs unchanged.




- **M-998 CLOSED Ã¢â‚¬â€ phase 1 local GATES_PASSED; phase 2 INTEGRITY STOP:** block **20301095Ã¢â‚¬â€œ20301194** **INVOKED_RETIRED**; baseline exit **1** before first game (`PYTHONPATH` missing `isolated_native_site`); closeout `experiments/M-998_phase2_integrity_stop.md`. Local prereg unchanged. LOOP **ACTIVE**.




- **M-997 CLOSED / NO ADVANCE / SCOPED REVERT:** local held-out depth-1 immediate-backup screen; **12** fixtures **99710007Ã¢â‚¬â€œ99710117**; **no** Macondo/official games. Correctness **pass** (deterministic legacy/treatment; root sample digests matched all **12**). Effect: held-out mean ÃŽâ€ **Ã¢Ë†â€™0.50** pts/action; bootstrap 95% CI **[Ã¢Ë†â€™1.49, 0.00]**; action change **1/12**. Cost: wall geo **5.47**, worst **11.20**; gates **failed**. Depth-1 selector/diagnostics/harness reverted; depth-2 `imm_backup` retained. `experiments/M-997_depth1_imm_backup_closeout.md`, `M-997_profile.json` / `M-997_profile.md`. Not strength/default/promotion.




- **M-996 CLOSED / NO ADVANCE / MORE-TRIALS HYPOTHESIS NOT SUPPORTED:** both arms integrity **pass**; **40** games/arm, **20** clusters; seeds **20301075Ã¢â‚¬â€œ20301094** **CONSUMED**; Macondo v0.13.9 SIMMING_BOT; **2500** ms; one worker; **6Ãƒâ€”64** vs **6Ãƒâ€”4**. Spread ÃŽâ€ **Ã¢Ë†â€™4.35** (95% CI **[Ã¢Ë†â€™33.14,+24.44]**); W-D-L **0-0-40** both; match-points ÃŽâ€ **0**; wall geo **9.7508** (one-sided 95% UB **10.9956**); all advance gates **failed**. Exploratory; no hurdle/paper/default/promotion/commit. Turn diagnostic descriptive only Ã¢â‚¬â€ do not tune on M-996 positions. `experiments/M-996_analysis.md`, `M-996_analysis.json`, `M-996_turn_diagnostic.json`; prereg `experiments/M-996_search_budget_paired_screen_preregistration.md`.




- **M-993 CLOSED / PARALLEL LEGACY INCREMENTAL CROSS-MASK REFRESH NOT SUPPORTED / REVERTED:** parity held on three fresh greedy midgame positions (99310007/99310017/99310027); pooled median-of-position-medians treatment/control wall ratio **1.0009** vs required **Ã¢â€°Â¤0.95**; p90 +1.49% relative. Rust parity test and 6 focused pytest nodes passed pre-screen. Hunks removed from `search.rs`/`lib.rs`. See `experiments/M-993_parallel_legacy_incremental_crossmask_closeout.md` and `M-993_profile.json`. No strength or game-total claim.




- **M-991 CLOSED / TRUSTED CROSS-MASK SCORING FAILED LATENCY GATE / REVERTED:** result/count parity held on 2 focused fixtures and 16 local states. Cohort median treatment/control ratios were 0.9812 development and 0.9116 held-out versus <=0.90 required; held-out p90 regressed. Diagnostic source/API removed. See `experiments/M-991_trusted_crossmask_closeout.md` and `experiments/M-991_trusted_crossmask_profile.json`. No strength or game-time claim.




- **M-990 CLOSED / WORD-MAP SPEED GATE FAILED / REVERTED:** closeout `experiments/M-990_wordmap_response_closeout.md`, profile `experiments/M-990_wordmap_response_profile.json`. Exact selected result and legal count matched on two focused fixtures and 10 local positions, but candidate was slower on every sampled position. Median position ratios were **2.443x** development and **3.373x** held-out; preregistered requirement was <=0.90x on both cohorts. Prototype source/API removed; unrelated `lib.rs` edits preserved. No strength, game-total time, or production inference.




- **M-989 CLOSED / DIRECT-DRAW GATE FAILED / REVERTED:** closeout `experiments/M-989_production_rack_draw_closeout.md`. Five paired 10,000-call batches at rack size 7: candidate/control medians 0.79635 at pool 20, 0.55929 at 40, and 0.34826 at 80. Preregistered requirement `<0.75` for each pool failed at 20; reverted only `_sample_tiles`. Focused sampling tests passed; draw-only evidence, no whole-decision or strength inference.




- **M-988 CLOSED / OFFICIAL INTEGRITY STOP / NO STRENGTH OR EFFICIENCY INFERENCE:** closeout `experiments/M-988_official_integrity_stop.md`. Smoke `98800001` passed the corrected outcome-blind audit. The official 100-pair rung-17 FAST_ML panel under matched 10,000 ms ceilings was invoked once for `20300975-20301074`; progress reached game 98/200 and 1,179 helper records. Macondo helper exited with raw Windows code `3221225794`; panel exited 1 without results JSON or terminal status. No outcome fields inspected; no retry or strength/time inference. Seed block permanently retired; no default change.




- **M-987 CLOSED / SMOKE INTEGRITY STOP / STRENGTH UNTESTED:** closeout `experiments/M-987_smoke_integrity_stop.md`. Full data bundle matched source tree, but smoke `98700001` exited 1 after 15.32s before complete game/results. Helper rc=0, elapsed 6.7471534s and `context deadline exceeded` under 5 s; M972 bridge omitted explicit call ID, entry, response fields, so telemetry parse failed closed. No outcomes inspected or strength/time inference; no official block reserved. Smoke seed retired; no retry/default change.




- **M-986 CLOSED / SMOKE INTEGRITY STOP / STRENGTH UNTESTED:** closeout `experiments/M-986_smoke_integrity_stop.md`. Smoke `98600001` exited 1 after 7.94s before BestPlay or a complete game; helper rc=1, no timeout/CPU cap, no response/timing, no results JSON. Exact cause: bundle omitted `data/letterdistributions/english`. No official seed block reserved, no outcomes inspected. Retire smoke seed; no retry or defaults changed.




- **M-985 CLOSED / OFFICIAL INTEGRITY STOP / STRENGTH UNTESTED:** closeout `experiments/M-985_integrity_stop.md`; launcher/seed amendment `experiments/M-985_launcher_freeze_stop.md`. Smoke `98500001` passed. Initial block `20300575-20300674` retired before panel launch due freeze mismatch. Replacement `20300675-20300774` invoked once; panel exited 1 after 10,330.24s, 1,719 helper records, no results JSON. Final helper call 1719 exited 2 before BestPlay/response; pinned v0.13.9 emitted `context deadline exceeded` and panicked in `ai/bot.endGameBest` at `elite.go:166` on an empty sequence. Outcome-blind audit failed; no outcomes inspected or strength/time inference. Both blocks permanently retired; no retry or defaults changed.




- **M-984 CLOSED / QPC calibration gate failed before game:** `experiments/M-984_qpc_bestplay_clock_preregistration.md`, closeout `experiments/M-984_clock_validation_stop.md`, probe `experiments/M-984_clock_probe.json`. Go zero no-op readings 99,999/100,000; QPC 6,467/100,000 at 10 MHz (100 ns); monotonic. One 50 ms sleep bracket measured 53.12 ms, failing registered Ãƒâ€šÃ‚Â±2 ms; no smoke/seed/panel. QPC helper/parser edits scoped back out. No strength result.




- **M-983 CLOSED / OFFICIAL INTEGRITY STOP / STRENGTH UNTESTED:** preregistration `experiments/M-983_static_equity_simming_preregistration.md`; closeout `experiments/M-983_integrity_stop.md`; isolated source/artifacts at `C:\GitHub\scrabble-wt-m967-depth2-deadline`. Smoke `98300001` passed. Official block `20300475-20300574` is permanently `INVOKED_RETIRED`. One panel invocation exited 1 after 214.181s; games 1 and 2 started, no results JSON. Trace call 39 had helper rc=0, entered=true, response present, empty errors, but `bestplay_elapsed_ns=0`; strict parser rejected it. Remaining 38 elapsed values were positive. Cause unknown; no outcome analysis, strength/time claim, retry, seed reuse, relaxed gate, or default change. Next: independently diagnose zero-time provenance before another external panel.




- **M-982 interrupted / no valid measurement:** `experiments/M-982_interruption_closeout.md`. Smoke seed `98200001` has empty logs and no process status/trace/result after Cursor monthly usage exhaustion; helper entry is unknown, so retire seed and do not resume. Focused provenance tests passed (32 Python; Go `./...` passed), but do not treat them as smoke evidence. Official block `20300475-20300574` was not reserved or invoked. No strength/time claim or default change.




- **M-981 closed SMOKE INTEGRITY STOP / HYPOTHESIS UNTESTED; LOOP ACTIVE:** existing opt-in Rust depth-two `depth2_inner_eval=static_equity` vs pinned Macondo v0.13.9 SIMMING_BOT, matched 5000ms/12ÃƒÆ’Ã¢â‚¬â€8/one worker/NWL23-WESPA; prior EX-206 five-game 1200ms test was not repeated unchanged. Protocol `experiments/M-981_static_equity_macondo_preregistration.md`; closeout `experiments/M-981_smoke_integrity_stop.md`. Exact frozen M-968 source/harness/helper/lexicon verified; isolated release extension built and focused tests **27+52 passed**. One nonofficial full-game smoke **98100001** exited **1** (64.778s) with **no results JSON** after strict wrapper found `BestPlay wall[12] = 0`. No official invocation, outcome analysis or strength/efficiency verdict; no retry on this route. Official seeds **20300375ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300474 RESERVED_NOT_INVOKED**, next unused **20300475**. No champion/default change or commit. Older "next unused" pointers below are historical.




- **closed route:** **M-976/M-980 valid native comparison / meaningful speed gain NOT SUPPORTED; M-976 scoped rollback complete.** Prospective prereg `experiments/M-980_native_dispatch_draw_order_preregistration.md`; freeze `experiments/M-980_source_freeze.json` SHA-256 `473473574de76b7f38a9c53c13a8f2d82cba6202cd609e70302a1231edb5b34f`; closeout `experiments/M-980_native_draw_order_closeout.md`; raw `experiments/M-980_native_draw_order_profile.json` and research-log result row preserved. Exact M-977 inputs/sources/binary verified; focused Python **7 passed**, Rust control **1 passed** (historical comparison checks). Pre-timing Rust dispatch eligible; **60/60** native paired full decisions, matching IDs/work, **8304** full trials per arm, no fallback/cap. Position-level wall ratio **0.9984163** (95% bootstrap CI **[0.9569994, 1.0432005]**): misses registered <=0.95 and upper <1.00. Removed only the M-976 implicit serial residual-order helper/branch and M-977/M-980 private comparison switch/API and dependent tests; explicit fixed-world draw, rackout, inner exchange, BAI and telemetry edits remain. No M-976 candidate retained. M-957 development public states only; prior outcomes/actions/scores unopened. **Next: select a new, distinct candidate from the integration-efficiency mission/gap matrix under a new prospective route.** No quality/strength or performance gain claimed; no full suite, games/Macondo, official seeds, champion-default change, commit or push. LOOP **ACTIVE**.




- **closed route:** **M-979 INTEGRITY STOP / native speed hypothesis unmeasured**, `experiments/M-979_integrity_stop.md`. Prospective prereg/freeze passed static hash checks; focused runner tests **6 passed**. One control `choose` at position 0 repeat 0: 136 full trials, empty IDs/visits, fallback 0, cap false; **0/60 pairs, no treatment, no ratio/CI**. Static source diagnosis: `isolated_trial_sampling=True` excludes native dispatch, so M-976 native change was never exercised; tracing cannot cure wrong-path eligibility. No retry; M-977/M-978 remain distinct closed zero-pair stops. No M-957 outcome fields read. M-976 exploratory, mixed dirty sources preserved. New native comparison needs a distinct prospective dispatch/trace protocol. No log hypothesis row, games, Macondo, official seeds, default, full suite, commit, push, strength/quality claim. LOOP **ACTIVE**.




- **closed route:** **M-978 INTEGRITY STOP / HYPOTHESIS UNMEASURED**, `experiments/M-978_integrity_stop.md`. New prereg/freeze passed exact M-977 source/binary/input hash checks; focused runner tests **2 passed**. One control `choose` at position 0 repeat 0: 136 full trials and simulations, fallback 0, cap false, root IDs/visits empty; `uniform`/`equity_score_union` does not expose the registered root/visit census. Pre-timing static eligibility check missed this. **0/60** pairs; no treatment, ratio or CI. Closed without retry, retune, source rollback or performance inference. M-976 remains exploratory/unretained, mixed dirty source preserved. M-977 separately closed with its exact subcondition unknown; no M-957 outcomes/analyses/actions/scores read. No full suite, game, Macondo, official seeds, default, promotion, commit or log hypothesis row. LOOP **ACTIVE**.




- **closed route:** **M-977 INTEGRITY STOP / HYPOTHESIS UNMEASURED.** First pre-M-976 control decision failed complete-work/cap gate at position 0 repeat 0; **0/60** paired decisions, no timing ratio/CI or performance verdict. One pinned release binary and verified M-957 *input/metadata only*; focused Rust tests **5+3 passed**. Closeout `experiments/M-977_integrity_stop.md`; prereg `experiments/M-977_native_draw_order_decision_profile_preregistration.md`, freeze `experiments/M-977_source_freeze.json`, stop artifact `experiments/M-977_native_draw_order_profile.json`. Do not retry under the closed protocol; M-976 exploratory/unretained, production treatment unchanged. No M-957 outcomes/analyses, games, Macondo, official seeds, full suite, promotion, commit, or default. LOOP **ACTIVE**.




- **historical route:** **M-976 exploratory native serial fixed-world draws rolled back after valid M-980 NO_SUPPORT verdict.** Pinned Macondo v0.13.9 simulation bag-copy behavior was the source reference; `experiments/M-976_native_world_draw_order_preregistration.md` records scope and historical focused results (**5** fixed-world tests and **3** exchange tests passed). The M-976-only implicit-order branch was removed without reverting other dirty Rust edits. No retest/retune of this mechanism on the M-957 development cohort. LOOP **ACTIVE**.




- **closed route:** **M-975 BLOCKED_INPUT_INTEGRITY / HYPOTHESIS UNTESTED**. Prereg `experiments/M-975_python_decision_rack_sampling_preregistration.md` specified 36 paired Python whole-decisions on frozen M-950 positions versus M-974 partial draw; no comparison ran. No substitutions, timing pairs, actions, scores, or verdict. Any future comparison requires a new prospective route with a verified exact position+lexicon pair. M-974 remains exploratory. LOOP **ACTIVE**.




- **M-975 input-integrity stop:** position JSONL SHA `56fef483ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦8388` vs preregistered `3d46d7ceÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦191`; local NWL23 lexicon SHA `fe303b9bÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦40b` vs preregistered `5254d445ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦56b`. Preflight exited 1 before any SearchAgent decision (twice); no result JSON. Focused sampling tests 23 passed, one pre-existing skip. No input substitution on closed M-975. Exact facts/commands in M-975 prereg `#input-integrity-stop-before-any-decision-result`. LOOP **ACTIVE**.




- **exploratory candidate:** **M-974 PARTIAL PYTHON OPPONENT-RACK SAMPLING / EXPLORATORY SCREEN COMPLETE**. Prereg and result `experiments/M-974_partial_rack_sampling_preregistration.md`; full unseen-pool shuffle replaced with uniform partial `Random.sample` in `scrabble_engine/search_sampling.py`. Focused tests **23 passed, 1 pre-existing skip**; direct synthetic draw median partial/full wall ratio **0.332420** over three 10,000-call batches per arm. Candidate left exploratory, not retained/promoted. Any future independent whole-decision comparison requires a new prospective route with a verified exact position+lexicon pair; route-required retention gate only if retaining. No official seed, game, Macondo, full suite, commit, default or strength claim. Next unused **20300375**. LOOP **ACTIVE**.




- **closed route:** **M-973 OFFICIAL INTEGRITY STOP / NO STRENGTH INFERENCE.** Earlier pre-smoke telemetry stop in main checkout was superseded by isolated-worktree execution: nonofficial smoke `97300002` passed integrity; official panel invoked once, rc=1 after **1497.85s**, no official results JSON. Wrapper rejected actual BestPlay wall **0** at decision 14 (must be positive). No score/play/win/spread inspection or strength result. M-973 **20300275ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300374 INVOKED_RETIRED permanently**, no retry. M-970ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“M-972 blocks remain separately reserved. Next unused **20300375**. Evidence `C:\GitHub\scrabble-wt-m972-fast-ml\ai-vault-scrabble\AI_Vault\experiments\M-973_official_integrity_stop.md` and `M-973_process_status.json`/stderr/trace; earlier path checkpoint is historical. No commit/default change. LOOP **ACTIVE**.




- **prior route:** **M-972 SMOKE INTEGRITY STOP / NO STRENGTH INFERENCE / NO OFFICIAL INVOCATION.** Exact GPLv3 Macondo ladder source `14c080b576080ab38d090bfd238a83092f7f59d3` verified as post-v0.13.8-tag with identical FAST_ML bot code; clean pinned executable and separate telemetry CGP helper built in ignored `.tools`, no GPL source copied into Mitsake. Isolated native M-972 worktree retained; hashes in `experiments/M-972_candidate_freeze_manifest.json`. Bridge Go tests passed; targeted rack-out/external tests **59 passed**. One nonofficial `97200001` smoke failed before first BestPlay: helper rc **1**, `NWL23.kwg: no such lexicon data file is published`, panel rc **1**, no result or full game. Audit `experiments/M-972_smoke_integrity.json`; checkpoint `session_checkpoints/2026-12-12-m972-bridge-built-smoke-stop.md`; prereg `experiments/M-972_fast_ml_rackout_preregistration.md`. No smoke outcome fields inspected. **Stop this attempt**; do not retry seed/smoke or launch panel. M-972 **20300175ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300274 RESERVED_NOT_INVOKED**; M-970/M-971 rows separate/unchanged. No champion/default/commit/stage/reset/cleanup/push. LOOP **ACTIVE**.




- **prior route:** **M-971 OPENED / SOURCE STOP / NOT SMOKE-ELIGIBLE**. Separate bounded-SIMMING feasibility investigation after M-970's strict smoke stop. Pinned v0.13.9 `BotConfig` has no main-simulation iteration cap; SIMMING BestPlay calls uncapped `Simulate(ctx)`, Stop99 has no wall guarantee, and PEG/endgame branches are separately selected. No defensible cap or serious/equivalent bounded opponent was established. No helper/source edit, rebuild, smoke, match, M-969/M-970 outcome inspection, or strength inference. Existing isolated M-970 rack-out candidate worktree preserved; focused helper `go test ./...` passed. M-971 seeds **20300075ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300174** `RESERVED_NOT_INVOKED` after collision scan; do not invoke on present proof. M-970 original **20299975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300074** still `RESERVED_NOT_INVOKED` and cannot be reused. Historical next unused official seed **20300175** (now M-972 reserved). Prereg `experiments/M-971_bounded_simming_source_preregistration.md`; checkpoint `session_checkpoints/2026-12-12-m971-bounded-simming-source-stop.md`. Require prospective, distinct, pinned serious bounded baseline and matched wall/operational limits before any new smoke. LOOP **ACTIVE**; champion defaults unchanged.




- **prior route:** **M-970 SELECTED / NOT INVOKED / STRICT SMOKE BLOCK; source diagnosis complete, no helper-only fix**. Isolated worktree `C:\GitHub\scrabble-wt-m970-rackout-macondo` HEAD `cf6cd80f`. First unofficial 5s smoke `97000001` failed (11/12 nonempty context errors). Before any official seed invocation, prospective matched **10s** amendment was recorded in `experiments/M-970_rackout_macondo_preregistration.md`, launcher and freeze. Previously focused changed-surface tests **92 passed**; frozen pins/native hashes MATCH. Exactly one new unofficial smoke `97000002` completed legally (panel rc 0; 11/11 helper rc 0, no timeout or illegal), but **10/11** BestPlay decisions returned `context_error="context deadline exceeded"`: strict zero-error gate **FAILED**. Pinned v0.13.9 SIMMING BestPlay does not expose a helper main-sim iteration cap; its `Simulate(ctx)` can return a legal move on context expiry; inference env knobs cannot fix it. Source audit `session_checkpoints/2026-12-12-m970-source-deadline-diagnosis.md` (no new test or smoke); integrity-only report `experiments/M-970_amended_smoke_97000002_integrity.json`. Preserve original M-970 and M-969 smokes; no panel or strength analysis. Official block **20299975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300074** stays `RESERVED_NOT_INVOKED`. Do not retry this route or invoke official seeds; a new prospectively pinned opponent/protocol is needed for bounded main SIMMING work. Champion defaults unchanged. LOOP **ACTIVE**.




- **closed integrity stop:** **M-969** **INTEGRITY STOP / NO STRENGTH INFERENCE**. Audit `experiments/M-969_integrity_audit.json` SHA-256 `6ab7978dab00df795cc1682f0660fa05b833880f77956b88969b5f40bfaede54` overall **fail**; `M-969_results.json` **absent**; exit **1**. Stdout empty; helper **12** records `returncode=0`; wrapper rejected nonempty Macondo `context_error` at decision 0 (`m962_outcome_blind_panel.py:150`). Exact `context_error` text unobserved. Seeds **20299875ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299974** `INVOKED_RETIRED` permanently; never reuse; no retry; no strength analysis. Helper-trace play/score fields not opened this closeout. Prereg appendix on `experiments/M-969_score_exch_macondo_preregistration.md`.




- **closed integrity stop:** **M-967** **INTEGRITY STOP / NO STRENGTH INFERENCE**. Audit `experiments/M-967_integrity_audit.json` SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c` overall **fail**; `M-967_results.json` **absent**; exit **1**. After **144/200** progress lines, helper record **1808** returned **2**; `context deadline exceeded` then v0.13.9 `endGameBest` panic at `elite.go:166`. Seeds **20299675ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299774** `INVOKED_RETIRED` permanently; never reuse; no retry; no strength analysis. Helper-trace play/score fields not opened this closeout. Prereg appendix on `experiments/M-967_depth2_deadline_macondo_preregistration.md`.




- **closed integrity stop:** **M-965** **INTEGRITY STOP / INSTRUMENTATION ONLY / NO STRENGTH INFERENCE**. Audit `experiments/M-965_integrity_audit.json`: exit **0**; **200** legal games; **100** pairs; exact seeds; freeze/pins; helper trace **3343** rows clean; elapsed under cap; `games_detail` **0/200** Macondo BestPlay/context/helper/CPU rows (`merge_external_scores` dropped wrapper fields). Strength analysis not started. Seeds **20299475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299574** `INVOKED_RETIRED` permanently; never reuse; no retry. `M-965_results.json`, `M-965_helper_trace.jsonl`, and panel stdout/stderr were opened **for integrity-only** checks; outcome fields were not analyzed or reported. Do **not** reopen them for outcomes. Strength analysis not started. Prereg appendix on `experiments/M-965_unchanged_m964_freeze_macondo_preregistration.md`.




- **closed integrity stop:** **M-964 Stage B** **INTEGRITY STOP / EXECUTION INTERRUPTED / NO INFERENCE**. Process gone; `M-964_results.json` absent; helper trace **1045140** bytes **unopened**; no exit code. Seeds **20299375ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299474** `INVOKED_RETIRED` permanently; never reuse. Stage A PASS stands as helper-contract only. Prereg appendix on `experiments/M-964_helper_fractional_deadline_macondo_preregistration.md`.




- **closed integrity stop:** **M-962** stopped **before first game**. `--search-total-decision-deadline-ms 2500` is invalid with champion `rollout_depth=1`. `agents.py` 538ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“541 raises `ValueError: total_decision_deadline_ms requires a positive deadline and rollout_depth=2`. No game, Macondo helper, `M-962_results.json`, or helper trace. Seeds **20299175ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299274** `INVOKED_RETIRED` permanently; **no inference**. Not FAIL/INCONCLUSIVE on spread or wall. Prereg execution-stop appendix on `experiments/M-962_macondo_simming_champion_baseline_preregistration.md`.




- **closed diagnostic:** Opt-in **serial top-two IDS + GK16 BAI** (`search_depth2_allocator="serial_top_two_ids_gk16"`) frozen-position screen is **closed NOT_SUPPORTED / NO RETUNE / NO DEFAULT / NO COMMIT**. Independent audit of raw JSONL + summary. Fixtures **12120101ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“12120112**; n=12; 120 timed calls (60/arm); **3072** complete trials every call; **no GK16 early stops**; no cap hits; wall **2088.61554** s of **21600**; integrity pass; seed **20299175** unused; seed-registry hash unchanged. Mean regret delta **0.30449869196066476**. Runner-reported 95% nested-oracle CI **[-0.6089726525048414, 1.3837577973269315]** **cannot be independently reproduced** (JSONL omits the 12ÃƒÆ’Ã¢â‚¬â€64 oracle outcome matrix; do not overclaim Gate (a) CI verification). Gate (b) fails: full-trial geomean **1.0** [1,1]; wall **0.9889153694410877** [0.9436152944911322, 1.0408136190652642]; CPU **0.9887916027759405** [0.9432358272427311, 1.0412101137439982]; none meets point ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤0.95 and CI upper <1.00. **No efficiency gain; no SUPPORT** irrespective of Gate (a). Not Macondo/strength/paper-threshold. Champion remains `uniform`. Named prereg `session_checkpoints/2026-12-11-serial-bai-top-two-ids-gk16-preregistration.md`; profile `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.jsonl` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md`. JSONL SHA-256 `a6fb0ce39294b9e3d310e16dda890031033efe0f6465e52ff70eb58145fa5a55`; MD `b28efb2f9f73b6d2266dce3d96c3839764011fc8a4711a3a1b29ada4d0f2b306`; prereg `d0359a1e9042f4a5d439587819c4221acfdb447966fb86b97ed51daf5fa10604`; BAI-run native `.pyd` `b6ffb606c7be9659ca2cd5e25755b53034dbaa4a954389ad2daec88d348efb48`. Macondo pin `38d54a2`; MAGPIE pin `39ac9b1bb0818aa910f2323bdcfbead1b8607223`. MAGPIE bag-cycle vs IID equal-work diagnostic remains **closed NOT_SUPPORTED** (independent raw-JSONL audit; not Macondo strength; not production). Integrity passed (fixtures **12110101ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“12110112**; 12 frozen / 12 oracle / 480 replicates / 12 summaries; 240 blocks/arm; 120 timed; 64 evals/replicate; AB/BA `i=0..4`; cycle coverage **1.0**; **450.6186767000472** s of **14400**; seed **20299175** unused; no board/rack/action strings). Primary MSE geomean **1.2326396879304549**, 95% CI **[0.9583912932143805, 1.5778258284419377]**; mean paired regret diff **0.08713290844543863**, CI **[-0.36888788861904426, 0.43536990700725475]**; mean rank cycle **1.4666666666666668** vs IID **1.6375**; wall geomean **1.0001361931969561**, CI **[0.9706061004172994, 1.0313586026875388]**; CPU (`process_time`) **1.0340690103813597**, CI **[0.9975777630045656, 1.067957098189236]**. Do **not** retune or adopt. Serial legacy opponent bagless rack-out repair remains **closed as a correctness improvement** (not Macondo strength, not a paper/rung hurdle). Reviewed full normal pytest **1698 passed, 3 skipped**, exit 0, **809.87s**. Reviewed full native pytest **1697 passed, 3 skipped, 1 failed**, exit 1, **651.22s**; sole failure `tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening` (`depth2_trials_full=0`; reply **1.3471s** / wall **1.4797s** vs 1.2s cap). Same node ABBA: frozen and reviewed both exit 1; reply s frozen **1.3101** / **1.2924**, reviewed **1.3007** / **1.3151**; all zero full depth-two trials. Reviewed `cargo test` **151 passed, 4 ignored**, exit 0, **393.43s**. Frozen same-command native pytest **1691 passed, 4 skipped, 6 failed**, **39685.42s** (opening-cap plus rack-out expected **-22.0** got **-7.2**; M664 trainer; M688 public-search budget; M943/M944 expected **-64** got **-38.8**). Candidate keeps only the common opening-cap failure and **eliminates the other five**; rack-out regression check passes. **CONSTRAINTS.md** pre-existing baseline-failure exception: retain allowed; do **not** block on clean-green native pytest. No commit. SHAs: frozen `.pyd` `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`; reviewed `58c649bc13580d762ec21ab0cde0380252ead612a8e1303beb528f79dffe1507`. Execute-time bag-cycle `.pyd` `e07026fdedd7a0985f61520556cd7a514ae615b4a564377dd3a4c387b48dbff4`. That diagnostic did not use official seed **20299175** and ran no match. Do **not** retune BAI on that cohort. Do **not** run matches or official seeds **on this closed diagnostic**. M-966 is closed **FAIL** (seeds **20299575ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299674** `INVOKED_RETIRED` permanently). **No candidate selected.** M-965, M-964 Stage B, M-963, and M-962 are integrity stops. M-961 worker-scaling closed; bag-cycle closed; serial BAI closed.




- **Historical M-975 status:** input integrity stop. See closed route above.




- **route scope:** No-games / no-Macondo / no-official-seed limits on serial BAI, MAGPIE bag-cycle, M-961, rack-out, and bag-empty ID are **historical and route-scoped** to those closed diagnostics. M-962, M-963, M-964 Stage B, M-965, M-966, M-967, M-968, and M-969 panel authorizations are **closed**. M-975 comparison is closed on input integrity; M-974 remains an exploratory candidate, with no live comparison protocol. Do not convert a closed diagnostic in place; do not retune closed knobs; do not reuse retired/consumed/invoked-retired blocks.




- **LOOP:** `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` / `COMPETITIVE_FEEDBACK_REPLAY_AND_CLOCK_CAPTURE`. M-1038 replication remains owner-held before smoke/invocation; seed disposition is unchanged in the registry. Do not mark LOOP/phase DONE.




- **Macondo external panels:** **M-1008** integrity-clean **v0.13.8** `macondo-level5-prob` panel (**20301395Ã¢â‚¬â€œ20301434** **CONSUMED**; timing/game-total wall correction in `M-1008_analysis`). **Not** globally blocked. **SIMMING/elite** (context-deadline) routes remain integrity-blocked (M-970Ã¢â‚¬â€œM-1000 class) until a separate prospective fix.




- **next official seed routing:** use `docs/plan/benchmark-seeds.md`; the next reserved block remains owner-held. Older SIMMING-reserved blocks remain separately `RESERVED_NOT_INVOKED` / retired; never reuse invoked/retired/consumed rows.




- **named evidence:** M-969 integrity-stop checkpoint `session_checkpoints/2026-12-12-m969-integrity-stop.md`; audit `experiments/M-969_integrity_audit.json` SHA-256 `6ab7978dab00df795cc1682f0660fa05b833880f77956b88969b5f40bfaede54`; prereg `experiments/M-969_score_exch_macondo_preregistration.md`; freeze `experiments/M-969_candidate_freeze_manifest.json`; launcher `experiments/M-969_launch.ps1`; launching checkpoint `session_checkpoints/2026-12-12-m969-launching.md`; prior block checkpoint `session_checkpoints/2026-12-12-m969-prepared-blocked-mixed-dirty.md`. M-968 analysis `experiments/M-968_analysis.md` SHA-256 `557a9aa9d9432a51598a0168400a09dc1a6d280523dbb847b4ae73cdded520a9` / `M-968_analysis.json` SHA-256 `aeaaba9ce30f49326cf68280ba1abb7503c2cfb2ceb1969110ee95225be580a6`; prereg `experiments/M-968_depth2_deadline_macondo_preregistration.md` SHA-256 `f1ab1129e4ec1d0197a202500b7a134dc193e63f1cc314030643deb00605fa6d`; freeze `experiments/M-968_candidate_freeze_manifest.json`; launcher `experiments/M-968_launch.ps1`; integrity audit `experiments/M-968_integrity_audit.json` SHA-256 `f4ab4e74e0460c4412d941cf2eb3e8375b9ff903af34d4640822ddd8563fc1f4`; results SHA-256 `fc87e73d2b7b6d97df7a4cea7357d709dcfa78faf245c11b012b22bf114a29d0`; checkpoint `session_checkpoints/2026-12-12-m968-strength-fail.md`. M-968 launching checkpoint `session_checkpoints/2026-12-12-m968-launching.md`. M-967 prereg `experiments/M-967_depth2_deadline_macondo_preregistration.md`; freeze `experiments/M-967_candidate_freeze_manifest.json`; launcher `experiments/M-967_launch.ps1`; integrity audit `experiments/M-967_integrity_audit.json` SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c`; prior selection checkpoint `session_checkpoints/2026-12-12-m967-depth2-deadline-selected.md`. M-966 analysis `experiments/M-966_analysis.md` / `M-966_analysis.json`; prereg `experiments/M-966_telemetry_persistence_macondo_preregistration.md`; freeze `experiments/M-966_candidate_freeze_manifest.json`; launcher `experiments/M-966_launch.ps1`; integrity audit `experiments/M-966_integrity_audit.json` SHA-256 `8dca03565ccbcea6cb8ddc5422dd62ec2c4bbd6f4f97466b7c812a9d671e29f8`; checkpoint `session_checkpoints/2026-12-12-m966-strength-fail.md`. M-965 integrity-stop prereg `experiments/M-965_unchanged_m964_freeze_macondo_preregistration.md`; audit `experiments/M-965_integrity_audit.json` (M-965 results/trace/logs already opened for integrity-only checks; do **not** reopen for outcomes; M-963/M-964 traces remain unopened). M-964 interrupted Stage B prereg `experiments/M-964_helper_fractional_deadline_macondo_preregistration.md`; Stage A JSON `experiments/M-964_seedless_helper_diagnostic.json`; freeze `experiments/M-964_candidate_freeze_manifest.json` (do **not** open `M-964_helper_trace.jsonl`). M-963 retired integrity-stop prereg `experiments/M-963_depth1_total_decision_deadline_macondo_preregistration.md`; freeze `experiments/M-963_candidate_freeze_manifest.json`. M-962 integrity-stop prereg `experiments/M-962_macondo_simming_champion_baseline_preregistration.md`. Serial BAI closeout `session_checkpoints/2026-12-11-serial-bai-top-two-ids-gk16-preregistration.md` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.jsonl` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md`. MAGPIE bag-cycle closeout `session_checkpoints/2026-12-11-magpie-bag-cycle-equal-work-preregistration.md` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.jsonl` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md`. Rack-out repair closeout `session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-repair.md`; prereg/baseline `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-preregistration.md` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.json`. M-961 prereg `session_checkpoints/2026-12-10-m961-m752-16vs4-clone-memo-preregistration.md`; M-960 closeout `session_checkpoints/2026-12-10-m960-interrupted-incomplete.md`; bag-empty ID exact **GO_FURTHER_DIAGNOSTIC** `session_checkpoints/2026-12-07-bag-empty-id-exact-preregistration.md` / `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md` (not promotion). Closed `simPliesFor`/9ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“14-ply: `TASK.md`. Gap matrix: `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.




- **history (paths only):** `session_checkpoints/2026-12-07-*` sparse-crossmask / pruned-trie / generator-order / streaming / MTD(f) / TT / PVS **NO_CANDIDATE**; word-graph completeness PASS (unwired); KEEP `experiments/2026-12-07-lane-anchor-mask-preregistration.md`; search-root-exchanges FAIL/REVERTED. Pre-slim: `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md`.




- **live files:** `TASK.md`; this file; `AGENT_LOAD_RULES.md`; mission `docs/plan/mitsake-integration-efficiency-mission.md`; `CONSTRAINTS.md`; `RESEARCH_LOG.md` (relevant IDs only). Engine cwd: `mitsake/`.




- No champion/defaults without adoption evidence. No NASPA. No NWL23 cloud transfer. M869ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“M873 stopped (no M874 from that stop); that does not permanently ban bounded, source-backed exploration targeting decision quality per total thinking time, independent validation, and honest external-strength claims. Closed/failed ideas stay closed unless a materially new mechanism is proposed. Fair matched comparisons, prospective thresholds, and fresh seeds remain required. Missing local Macondo/lexicon resources block only the comparison that needs them; other valid work continues.




- **M-1036 CLOSED / RETIRED_STOP / NO INFERENCE / TREATMENT REMOVED:** source audit, fixtures, and evidence are recorded above. M-1038 remains preregistered but held before smoke/official invocation; its seed row remains `RESERVED_NOT_INVOKED`. M-1039 deadline code is under fresh M-1041 local clock/work review.




M1098 PHASE-AWARE SIMMING FEASIBILITY COMPLETE / INTEGRITY PASS / NO STRENGTH INFERENCE: Corrected route completed two seat-swapped games with full legal replay and both clocks under 60s; Mitsake 0-0-2 W/D/L. One exact proof, two capped exact calls recovered by legal static fallback, one reserve-triggered fallback. M1097 seed 20301825 remains INVOKED_RETIRED; M1098 seed 20301826 consumed; M1038 held. No default change. Evidence `experiments/M1097_M1098_simming_phase_reserve_closeout.md`.









M1239 CLOSED / INTEGRITY STOP / NO INFERENCE: Exact M1099 Mitsake opportunity/conversion enumeration stopped on a zero phase denominator in a registered paired-cluster bootstrap resample after two separately documented pre-aggregate integrity corrections. No aggregate, source change, or strength claim. Any new estimand/bootstrap requires a fresh preregistration and independent evidence. Evidence `experiments/M1239_m1099_mitsake_bingo_opportunity_conversion_closeout.md`.




M1297 CLOSED / NO LEARNER ADVANCE: recovery used the exact frozen 32-train/12-holdout public views, completed 352 world/policy cells and 704 terminal traces with runner replay checks passing. The registered training gate failed at 5/32 stable labels (4 champion, 1 max-score) vs 20 required and 6/class; no model or held-out evaluation. An ad hoc audit exposed held-out stable-label summaries after the gate failed; all held-out outcomes are quarantined and retired. No strength claim. Evidence `experiments/M1297_pairwise_counterfactual_policy_results.md`, closeout, audit and recovery outputs.







Next: inspect the completed M1295 current-Macondo game traces for recurring public-state decision errors and compute-cost patterns, as an exploratory postmortem only. Keep M1297 holdout and seeds quarantined; do not reuse any M1295 seeds for matches.




M1298/M1299 CLOSED / NO POLICY EVIDENCE ADVANCE: 100 exactly shared SearchAgent states in M1295; budget96 switched 35 actions, with 27 different word sets and 17 different scores, while median same-state time rose 63.46ms to 710.78ms. On first switch per each of 20 clusters and four paired hidden worlds, W/D deltas were +0.0125 [-0.100,+0.125] and +0.05625 [-0.03125,+0.1375] under max-score and depth1-search continuation. Both lower CIs cross zero. No independent strength claim/default change. Evidence `experiments/M1298_M1299_closeout.md` and linked diagnostics.







Next: profile local terminal-rollout throughput and optimize only a measured bottleneck whose speed gain can buy stronger decision evaluation, with exact game-transition/output parity checks.




M1300-M1303 CLOSED / NO RETAINED THROUGHPUT CHANGE: 24-game profile attributed 96.5% worker CPU to native top-K and 0.73% to Python transitions. Native single-result return preserved 96-game trace parity but throughput was 0.9980x; stable small-K ordered insertion passed semantic equivalence but throughput was 0.9985x. Both failed the preregistered >=10% gain gate and were removed. Release extension rebuilt from baseline. Evidence `experiments/M1300_M1303_closeout.md`.







M1295 postmortem completed in M1304; its broad 50+ point opponent-play count did not isolate a causal weakness.









M1304 CLOSED / POSTMORTEM ONLY: M1295 control games had 89 Macondo 50+ point plays across 40 games; all games had at least one. Losses averaged 2.50 and wins 1.81, not an actionable causal signal. M1292 already tested midgame phase substitution and failed activation/W-D gates. Next: direct terminal-outcome policy pilot with a fresh compact parameterization only if decisions activate and paired-world W/D directions agree. M1295 seeds remain barred for new matches; M1297 holdout quarantined. Evidence `experiments/M1304_M1295_postmortem_and_route_selection.md`.









M1304's proposed policy parameterization was tested in M1305 and failed its action-activation gate.









M1305 CLOSED / INACTIVE: fixed late-only `+0.5 Ã— KLV2(leave)` changed 1/8 fresh SearchAgent roots vs 4/8 required; no terminal rollouts. Corrected smoke passed replay and deterministic-repeat checks. No retuning/default change. Evidence `experiments/M1305_late_leave_terminal_policy_closeout.md`.









M1306 CLOSED / STAGE A ACTION GATE FAILED: on 12 distinct fresh public play states, current 6Ã—4 changed static rank one only 1/12 times; static ablation ran zero simulations vs 24 and averaged 9.8ms vs 79.9ms. No official seed or panel. Ablation source is being removed. Next: M1307 measure repeated subrack leave lookups in native top-K and cache only if attribution justifies it. Evidence `experiments/M1306_static_root_ablation_closeout.md`.









M1307 CLOSED / CACHE NOT JUSTIFIED: 12 fresh early/mid/late roots averaged 533 legal plays, 55 unique leaves, and 88.2% repeated leave evaluations. Static equity added only 0.232ms median vs score-only (13.4%), below the registered 0.5ms floor. No code change. Next: M1308 evaluate action-length/refill tempo with paired terminal outcomes on fresh admitted roots. Evidence `experiments/M1307_rack_local_leave_profile_closeout.md`.









M1308 CLOSED / NO ACTIONABLE TIMING SIGNAL: 8 roots, 12 paired hidden worlds/root and two continuations; 5/8 roots had a consistent nonzero W/D sign (gate 6/8). Mean deltas -0.0625 [-0.2083,+0.0469] max-score and +0.0156 [-0.1042,+0.1406] depth1; spread directions also differ. All 384 traces replayed; deterministic repeat passed. No default/source change. Close generic tile-turnover bonus route; next use fresh public competitive decisions to identify one recurring causal error, then separate root omission, sampling, evaluation and override effects before implementation. experiments/M1308_action_length_terminal_pilot_closeout.md.








M1309 CLOSED / NO ROOT-SELECTION ADVANCE: 8 fresh roots, 8 search replicates/root, 8 paired worlds/root split 4/4, two continuations. All 1,152 traces and deterministic repeat passed. Mean raw/guard modal share 0.453/0.875; guard overrides 46.9%. Discovery winner vs modal guarded root had held-out W/D +0.03125 (3/8 positive) max-score and 0 (2/8 positive) depth1, below registered >=0.08 and >=6/8 gate. Only one winner was outside equity-six. Close root noise/guard/union routes as strength hypotheses on this evidence. Next assess adoption-ready ladder-cleared configurations under their prospectively registered champion criteria; retain current champion until that gate is met. `experiments/M1309_terminal_root_error_decomposition_closeout.md`.








M1310 CLOSED / INTEGRITY STOP / NO INFERENCE: The forced-static arm used Python and failed the 2,050ms clock gate, so no official outcomes were analyzed. Seeds 20302936-20302943 remain INVOKED_RETIRED. Cause and repair are recorded in `experiments/M1310_rollout_action_ablation_integrity_closeout.md`.







M1311 CLOSED / INCONCLUSIVE: Eight fresh paired Macondo clusters completed; both blind audits passed. Rollout-minus-static MP +0.25, paired-bootstrap CI [-0.0625,+0.5625]; spread +26.44, CI [-36.13,+96.81]; actions changed 16/43. Positive estimates but registered MP interval crossed zero; no default change or superiority claim. Native calls: 186/186 rollout and 193/193 static SearchAgent decisions. Freeze metadata has a stale seed-block string; the exact executed block 20302948-20302955 is confirmed by preregistration, ledger, panel records, audits and analysis. Seeds consumed. Evidence `experiments/M1311_rollout_action_ablation_closeout.md` and `M1311_summary.json`.







M1312 CLOSED / NO USEFUL POST-GUARD ACTIVATION: Eight fresh public roots, fixed native equity-six support, four shared rack samples/root, frozen 3x3 leave/reply coefficient grid. Baseline component parity passed 8/8. One raw candidate changed under higher leave weight but the score guard vetoed it. Every single-factor post-guard switch count was 0/8 vs 2/8 required. No terminal worlds or strength claim; no source/default change. Evidence `experiments/M1312_component_response_closeout.md` and `M1312_component_response.json`.







M1313 CLOSED / API TIE DIFFERENCES ONLY: On eight fresh public roots and eight duplicate/blank synthetic cases, production ranking matched an independent full legal-play sort 16/16; fast values matched static equity and were nonincreasing 16/16. Seven sequence differences were equal-value order; two synthetic top-six support differences were tied at the boundary. Actual public-root top action agreed 8/8; zero non-tie mismatches. No arbitrary tie change or strength claim. Compiled `.pyd` hash provenance is corrected in `M1313_environment_hash_correction.json`. Evidence `experiments/M1313_fast_policy_contract_closeout.md` and `M1313_policy_contract.json`.







M1314 CLOSED / STOP LOW TERMINAL INFORMATION: Eight fresh public roots, four paired hidden rack/bag worlds/root, two continuations; 128 terminal traces replayed. Seven roots had identical champion/static actions. On the only changed-action root, all eight paired world/policy match-point differences were zero; 64/64 total deltas were zero. Mean spread delta -2.30, root-cluster CI [-6.17,+0.80]. No model fit or strength claim; M1297 data remain quarantined. First smoke aggregator failure and fresh corrected smoke are recorded. Evidence `experiments/M1314_tie_aware_terminal_value_pilot_closeout.md`.







M1315 CLOSED / NO ADVANCE: Both 64-game arms passed independent blind audits and the 2,050ms clock cap. Rollout-minus-static MP -0.015625/cluster (95% CI [-0.15625,+0.12500]); spread +3.203 ([-21.703,+29.516]); actions changed 52/217. Registered strength gate failed; no default change. Mean SearchAgent game-total time 858.510ms rollout / 777.541ms static. Seeds 20302957-20302988 consumed. Evidence `experiments/M1315_rollout_marginal_value_replication_closeout.md`.









M1316 CLOSED / REJECT CONSTRAINED SELECTOR: On 207 rollout-eligible exact shared public states from audited M1315 games, the unchanged-work candidate activated 17 times (8.21%) and respected static rank one's score floor on all states. Independent 256-rack common-sample holdout value was -0.150 per eligible state (32-cluster bootstrap 95% CI [-0.419,-0.017]); 13/17 changed decisions favored current. No fresh panel or source/default change. Evidence `experiments/M1316_constrained_score_guard_closeout.md`.









M1317 CLOSED / NO W-D SIGNAL IN FIRST-DISAGREEMENT SUFFIXES: On M1315's 64 matched games, the first exact shared public state with different rollout/static action occurred in 52 games across all 32 clusters (42 early, 7 middle, 3 late). Continued suffixes produced 21 wins per arm; cluster MP delta 0.000, CI [-0.171,+0.171], spread +10.96 rollout. Descriptive only; later policy divergences remain. Evidence `experiments/M1317_first_disagreement_suffix_closeout.md`.









Next: M1318 portable leave-value feasibility. Estimate the reachable rack-leave census and test current local leave values against independent terminal continuation values on fresh development racks. Do not train or wire a replacement unless held-out terminal-value signal improves; keep restricted KLV2 assets local and do not bundle or transfer them.









M1318 CLOSED / LEAVE SUBSTITUTION REJECTED: KLV2 and portable fallback choices differed on 8/16 fresh roots. All 128 paired-world terminal games replayed. KLV2-minus-portable W/D was -0.125/root under max-score continuation and +0.15625 under depth1; equal-policy mean +0.015625 with 95% root-cluster CI [-0.140625,+0.171875]. The preregistered no-negative-continuation gate failed; no panel/default change. Evidence `experiments/M1318_leave_value_terminal_pilot_closeout.md`.









Next: M1319 outcome-blind sole-feasible-root fast-path preflight. On fresh non-endgame native 6x4 public states, measure how often static rank one is the only root meeting the unchanged score floor, verify ordinary guarded choices remain static there, and estimate saved rollout work. Implement only if the eligible share is material and the RNG/deadline contract can be preserved; retain current policy semantics and require focused correctness plus paired game-total timing before claiming efficiency.









M1319 PRE-FLIGHT PASS: On 16 fresh outcome-blind states, static rank one was sole score-feasible on 8/16. Each of those ordinary decisions returned static rank one after 24 simulations; mean rollout time 94.14ms. No strength inference.









M1320 CLOSED / CONTROL DATA INCOMPLETE: The prototype's sole-feasible subgroup passed 8/8 roots × 8 repeats, selected static, skipped 24 simulations and matched RNG after 24 rack shuffles. Four non-sole roots did not reproduce M1319 historical actions because pre-decision RNG state was not stored; full-matrix parity is **not verified**. No candidate retained; candidate patch archived and baseline extension rebuilt. Next: M1321 fresh paired opt-in contract run; freeze exact SearchAgent RNG state alongside each public view, then compare baseline/candidate from the identical pre-decision state. Keep opt-in until parity and deadline behavior are demonstrated.














M1321 PRE-FLIGHT PASS: 16 fresh views captured with pre-decision RNG states; 11/16 sole-feasible. All 128 opt-in/control pairs were action/RNG/deadline-status identical. Mean decision time 116.00ms baseline vs 33.81ms candidate; candidate ran zero of 24 simulations on sole-feasible roots. Full Rust passed 178/4 ignored; focused Python native surface passed 23. The 16 missing scipy/psutil pytest collection errors also reproduce on frozen HEAD. Candidate is explicitly opt-in; no game-total or strength inference.









M1322 CLOSED / OPT-IN REJECTED BY REGISTERED GATE: Both 32-game arms passed blind audits. Skip candidate reduced game-total SearchAgent time 20.37% at the point estimate, but paired cluster CI for candidate-minus-control was [-666.41,+46.24]ms, failing the preregistered upper-bound gate. MP delta +0.03125 (CI [-0.0625,+0.125]), spread +11.531 (CI [-4.25,+28.156]); 0/268 shared-state action changes. Scoped source revert and release rebuild passed; no default change. Seeds 20302993-20303008 consumed. `experiments/M1322_sole_feasible_skip_macondo_panel_closeout.md`.









M1323 CLOSED / BOUNDED EXACT PARITY: Fresh 19-state confirmation across four Wolges development games: 8,221 native and 8,221 Wolges actions, 0 omissions/extras/score mismatches; no exporter cap. Eight boards contained a played blank. A separate empty-board blank-rack fixture also matched all 20,755 actions and scores. No discrepancy, source change, official seed change, or strength claim. Lexicon and word-bearing traces stayed local. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1323_movegen_parity_confirmation_closeout.md` and JSON.









M1324 CLOSED / CENSUS PREFLIGHT PASSED: Exact physical-tile conditional weights matched all 63 exhaustive toy cases. Twelve fresh max-score self-play boards, 6,000 sampled full racks, and 714,000 leave-subrack visits completed in 22.61s (265 native max-score calls/s including board collection). Only 1,829/3,423 three-tile, 1,906/18,412 four-tile, and 206/40,583 five-tile leaves reached support 20. No KLV2 read, per-leave value, source change, or strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1324_conditional_leave_census_preflight_closeout.md` and JSON.


M1325 CLOSED / LOW ACTIVATION: The original conditional max-score leave census retained 28,712 supported leaves after 60,000 training racks, but changed only 2/16 fresh root actions (12.5%) against the portable fallback, below the frozen 4/16 gate. No terminal worlds were generated, so there is no value or strength inference. No KLV2 read; leave values and hidden data stayed in memory. Runtime 250.76s. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1325_conditional_leave_terminal_pilot_closeout.md` and aggregate summary.

M1326 CLOSED / SHARED-SUPER-RACK PREFLIGHT FAILED: On 16 fresh post-root boards and 64 independent rack pairs, shared legal counts matched the optimized batch and all pairs fit ?15 tiles, but superset expansion was 2.28? median / 5.20? p90 and the shared-likelihood cost proxy was 2.84? / 6.74? the optimized batch. No score-only reducer or source change. Reject simple super-rack reuse on ordinary-board pairs; no strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1326_shared_superrack_maxscore_preflight_closeout.md` and JSON.
M1331 CLOSED / OPT-IN EFFICIENCY CONFIRMED: Both 80-game arms passed blind audits and the 2,050 ms cap. Exact shared-state action parity was 770/770. Candidate-minus-control SearchAgent game-total time was -662.57 ms per paired cluster (95% CI [-785.40,-551.09]); ratio-of-totals reduction 39.02%. MP delta +0.0125 (CI [-0.05,+0.0875]); spread +4.125 (CI [-4.5,+13.2375]). No strength inference; leave option off by default. Focused surface tests passed 10/10; full Python/native collection repeated the documented 16 missing-dependency baseline errors (SciPy, psutil, torch); no new errors. Seeds 20303010-20303049 consumed. See `M1331_fair_clock_game_total_time_closeout.md` and `M1331_summary.json`. Next: identify a decision-changing use of compute with fresh development evidence, then run a separately registered fair-clock strength comparison.










M1332 CLOSED / NO LOCAL VALUE SIGNAL: On 120 outcome-blind public roots from 40 M1331 clusters, current 6x4 changed 56 actions (opening/middle/late 15/16/25). Six fresh paired hidden worlds per changed root yielded 336 pairs / 672 terminal games; replay checks passed. Current-minus-static MP +0.020833/root, 40-cluster bootstrap 95% CI [-0.004167,+0.048611]; transitions 34 current wins / 283 ties / 19 static wins; mean spread +2.747/root. Registered lower-CI gate failed; no strength panel, default or source change. Independent hashes, row pairing, transition totals and exact bootstrap replay passed. Runtime 6.662s mean / 24.198s max terminal game, 4478.4s total. Evidence `experiments/M1332_competitive_state_disagreement_terminal_closeout.md` and `M1332_summary.json`.

M1333 CLOSED / NO LOCAL VALUE SIGNAL: Late 6×16 changed 8/32 actions over 6×4. Twelve fresh paired worlds on each changed root gave 96 pairs / 192 terminal games; replay passed. Across all 32 roots, MP +0.0078125 (cluster bootstrap 95% CI [-0.0104167,+0.0286458]); transitions 8/83/5, mean spread +2.997. Registered lower-CI gate failed. No match panel/default change. Evidence `experiments/M1333_late_rollout_terminal_closeout.md` and `M1333_terminal_audit.json`. Next: a materially distinct late-game search method; do not increase depth-one trials again from this cohort.

M1334 CLOSED / LOW ACTIVATION: Late 6×4 depth2 changed 5/32 actions vs depth1, below gate; no fallbacks, 221.84 vs 69.33 ms mean native time. No terminal worlds/value inference. Next research must leave late rollout-parameter variants and target a different loss mechanism.

M1335 CLOSED / INSUFFICIENT ELIGIBLE ROOTS: Self-play yielded 8/32 eligible bag-empty 7–8-tile states; threshold-8 exact completed 5 and changed 5. No value stage. A public M1331 scan shows unused bagless states on 20 distinct clusters after excluding M1332-selected positions; test these with exact WDL/spread continuation next.

M1336 CLOSED / ACTIVATION GATE FAILED / NO VALUE INFERENCE: The outcome-blind public cohort had 20 roots across 20 clusters after excluding 120 M1332 positions; threshold-8 exact completed 7/20 and changed 14/20. The gate required 12 completions, so no forced-action terminal values ran. Incomplete exact calls consumed ~1,979 ms of the 2,000 ms allowance and returned legal fallbacks; fallback harm was not evaluated. No strength/default inference. Evidence experiments/M1336_competitive_bagless_exact_value_closeout.md.

M1337 CLOSED / TERMINAL-VALUE GATE FAILED / NO INFERENCE: On the reused 20-root M1336 development cohort, threshold-8 baseline action relation and completion flags reproduced 20/20; completed-root preservation changed 9/20 actions. Exact after-action continuation completed 57/60 distinct actions within 10 seconds, so the preregistered all-actions-complete gate failed. Individual records exist, but no aggregate was computed or interpreted. No value or strength inference; preservation stays opt-in. Evidence experiments/M1337_completed_exact_incumbent_value_closeout.md.

M1338 CLOSED / CROSS-IMPLEMENTATION MOVEGEN PARITY PASS: On 40 outcome-blind M1331 public roots from 40 clusters (13 opening, 15 middle, 12 late), complete Python and Rust legal play identities and scores matched 40/40; zero one-sided moves and zero duplicates. M1332 and M1336 roots excluded. No engine/default change or strength inference. Evidence experiments/M1338_cross_implementation_movegen_parity_closeout.md.

M1339 CLOSED / ACTIVATION AND VALUE GATES FAILED: On 20 leading public roots from 20 M1315 clusters, fixed 0.75-mean / 0.25-CVaR10 selector changed 3/20 actions, below the 4-root gate. Fresh rack holdout mean one-ply utility delta +0.531 points/root (95% CI [0.000,1.148]); CVaR10 delta +0.669 ([-0.032,+1.916]); max-reply-score >=50 rate 18.48% to 18.01%. Reused public roots and one-ply values only; no terminal/strength inference or source/default change. Evidence experiments/M1339_lead_defense_reply_tail_closeout.md.
M1340 CLOSED / POSITIVE BUT INCONCLUSIVE: 24 fresh bag-empty roots; 17 changed, 12 threshold-8 exact completions; all changed-action W/D/L proofs completed. One positive transition, zero negative; mean MP +0.0417 and conservative 95% cluster interval [0,+0.125]. Candidate mean decision wall 1,391.6ms vs 9.7ms champion. Advance gate failed; no source/default/strength change. M1337 outcomes remain unopened. Next investigate immediate forced-loss threats at the bag-emptying boundary, preceded by outcome-blind fresh-world support/cost preflight.
M1341 CLOSED / MECHANISM GATE FAILED: 20 unused audited bag-1–6 roots × 32 fresh physical worlds and existing equity-top-six support completed. Immediate opponent winning-rack-out estimate 4.375% [95% cluster interval 1.09–8.44%]; mean best admissible reduction 1.875pp; only 1/20 roots reached the registered 12.5pp gate under ≤5 equity-point sacrifice. No terminal continuation or strength inference. Next selected route: outcome-focused proof-number search for bagless W/D/L certificates, motivated by M1336–M1340 completion/activation evidence.

M1342 CLOSED / REGISTERED ADVANCE GATE FAILED / NO STRENGTH INFERENCE: Fresh 24-root bagless cohort; DFPN changed 8/24 actions and completed 22/24 searches. Fixed-action certificates found 0 positive and 0 negative W/D/L transitions; conservative all-root delta/cluster interval [0,0]. Mean candidate/champion decision wall 426.5/10.8 ms. No external panel/default change. Native suite 178 passed, 4 ignored. Evidence experiments/M1342_dfpn_bagless_root_policy_closeout.md and JSON.

M1343 CLOSED / EXACT SIBLING-LANE OPPORTUNITY CONFIRMED / NO STRENGTH INFERENCE: 12 public roots × six supported actions × eight common reply racks; 7,800/14,544 exact lane signature hits across sibling boards (53.63%), anchor-weighted 32,456/63,728 (50.93%). Reverse sibling order reproduced all root hit counts. Python signature construction 519.0ms; no native savings measured. Proceed to bounded native cache prototype and AB/BA end-to-end timing. Evidence experiments/M1343_sibling_lane_reuse_preflight_closeout.md and JSON.

M1344 CLOSED / MAX-SCORE CACHE MECHANISM FAILED ON LIVE 6x4 PATH: 12 public depth-two decisions, 24 trials each, identical actions 12/12; cache hits/misses/peak entries were 0/0/0 on every root. Paired wall ratio median candidate/control 1.120, seven roots >5% slower; separate medians 126.4/129.9ms are noise because the cache never activated. No performance or strength gain. Follow-up, if pursued, must target the live best-play generator with new registration. Evidence experiments/M1344_native_sibling_lane_cache_screen_closeout.md and JSON.

M1345 CLOSED / BEST-PLAY SIBLING CACHE REJECTED: In 12 public depth-two roots, candidate/control actions matched 12/12 and all 24 trials completed. Cache activated on 3/12 roots (36 hits, 14,751 misses; peak 1,440); registered activation gate was 8/12. Paired median wall ratio 1.054 (5.37% slower), with 7/12 roots >5% slower; arm medians candidate/control 104.4/96.2ms. Exact best-play/count fixture passed. Prototype removed from playing tree; candidate source patch retained for replay. No strength inference. Evidence experiments/M1345_native_best_lane_cache_screen_closeout.md and JSON.

M1346 CLOSED / ROUTE TOO RARE IN AUDITED CORPUS: Outcome-blind scan of 80 M1126 control traces and 941 public Mitsake decision views found zero states at 4 or 5 consecutive zeros. Five-zero tactical-value gate (>=10 roots across >=5 clusters) failed. No completion events/results inspected, no tactical screen or strength inference. Evidence experiments/M1346_scoreless_termination_exposure_census_closeout.md and JSON.

M1347 CLOSED / BINGO-EXPOSURE MECHANISM GATE FAILED: From 20 outcome-blind public roots across 20 M1315 seed clusters, six supported actions × 32 common physical opponent racks completed. Mean current legal-bingo exposure 11.41%; best admissible alternative 8.91%, mean reduction 2.50pp. Zero roots reached both registered 12.5% exposure and 12.5pp reduction thresholds (gate 4). No terminal-value or strength inference. Evidence experiments/M1347_opponent_bingo_exposure_preflight_closeout.md and JSON.

M1348 CLOSED / INTEGRITY INCOMPLETE / NO INFERENCE: 24 fresh roots, 19 actions changed, all changed-action W/D/L outcomes equal, but the pre-run freeze omitted the loaded native `.pyd` hash. Excluded from later aggregation. M1349 reran on disjoint seeds with the extension hash frozen.
M1349 CLOSED / REGISTERED ADVANCE GATE FAILED: 24 fresh roots, 17 actions changed, all 34 fixed-action proofs complete; zero positive, one negative W/D/L transition. Candidate-minus-champion mean -0.02083 MP/root; conservative cluster CI [-0.0625,0.0000]. Candidate mean decision wall 1,264.2ms vs 7.75ms; 13/24 exact completions, 11 fallbacks. No external panel/default change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1349_frozen_extension_wdl_confirmation_closeout.md`.
M1352 CLOSED / EXPLORATORY LOSS DIAGNOSIS: M1350 rack-out endings were 15 Mitsake terminal moves in control (4 W/10 L plus one six-zeros L) and 19 in capfill (10 W/9 L). Macondo immediately racked out after bag-emptying Mitsake moves 5/48 control (all losses) and 4/41 capfill (3 losses, 1 win); five of nine had no safe non-emptying alternative, and other alternatives cost 9-28 static points. Capfill changed 47/149 exact shared states at bag>=20, 1/3 bag7-19, 0/2 bag-empty; none matched at bag1-6. Post-hoc descriptive only; no causal inference, and M1350 gate unchanged. Evidence `experiments/M1352_m1350_loss_archetype_diagnostic_closeout.md`. Next: test whether safe bagless decision time can be transferred to higher-value early/midgame search under a matched game-total budget.


M1353 CLOSED / COMPLETE-ROUND CHECKPOINT REJECTED: In 16 hash-selected cap-hit roots per mode, checkpoint changed 3/16 union actions and 0/16 capfill actions. Six fresh terminal worlds per changed union root under M1328 Macondo v1.0.8 continuation: 36 games, 18 paired worlds, all replayed; checkpoint transitions 0 wins / 14 ties / 4 losses. All-root MP -0.0417 (95% cluster bootstrap CI [-0.1042,0.0000]); spread -12.91. Gate failed, candidate source removed, no external panel/default change. No official seeds. Evidence experiments/M1353_complete_depth2_round_checkpoint_closeout.md.


M1354 CLOSED / NO STABLE FACTOR TO ADVANCE: On 16 fresh public roots, support contrasts changed 2/16 actions; capfill allocator changed 2/16 under union and 3/16 under 4+8 support; full package changed 1/16. The sole activated allocator factor failed exact deterministic replay: action matched, but full trials changed 280 to 281 and one root visit shifted at the same cap. No terminal or strength evaluation. No source change. Evidence experiments/M1354_support_capfill_factorial_closeout.md. Next: test whether safe bagless decision time can be transferred to higher-value early/midgame search under a matched game-total budget.


M1355?M1356 CLOSED / NO DECISION VALUE: The E4+S8 census found repeated leave families in 11/20 roots and admissible omitted alternatives in 16/20. On 20 fresh action-screen roots, same-width family replacement activated in 15, but changed only 2 actions and selected a new family on 0; preregistered terminal gate failed. Mean full calls were 71.90/72.25 with same mean width 9.45. No outcome evaluation, source change, or strength inference. Evidence experiments/M1355_leave_family_census_closeout.md and experiments/M1356_leave_family_support_action_closeout.md. Next: test whether safe bagless decision time can be transferred to higher-value early/midgame search under a matched game-total budget.

M1357 CLOSED / SAFETY GATE PASSED, TRANSFER UNPROVEN: 6×4 depth one changed 6/16 fresh bag-empty roots and saved median 1,076.64 ms vs 12×8 capfill depth two. Six changed fixed actions had zero negative W/D/L transitions across 12 replay-verified terminal games; mean MP delta 0.000 (95% CI [0,0]), spread −3.3125 ([-14.375,+3.75]). Sample is limited to six changed roots and the physically determined opponent rack. No source/default change. Evidence `experiments/M1357_bag_empty_budget_safety_closeout.md`. M1358 now tests whether a bounded 600ms early/midgame cap increase buys completed work and better independently continued actions.

M1358 CLOSED / TRANSFER ACTION GATE FAILED: Raising the cap from 1,200 to 1,800 ms on 20 fresh early/midgame roots increased full depth-two calls 1.504× but changed only 2/20 actions (registered gate 4). Median additional wall 600.14 ms; maximum decision 1,787.90 ms. Outcomes were not read, no terminal comparison ran, and no time-bank or source/default change was made. Evidence `experiments/M1358_budget_transfer_feasibility_closeout.md`. Next M1359: fresh outcome-blind transpose-equivariance screen, measuring support and tie-class changes separately from finite-search action changes.

M1359 CLOSED / NO ASYMMETRY OBSERVED: legal move/score transpose parity and mapped champion 6×4 action parity were both 20/20 on fresh roots; no unequal-score discrepancy (max 1,577.27 ms). No source/default or outcome test. Evidence `experiments/M1359_transpose_equivariance_closeout.md`. Next M1360 is a compact local TD afterstate feasibility test with disjoint terminal labels and an action-activation gate.

M1360 CLOSED EARLY / TD VALUE MODEL FAILED: the frozen linear fitted TD(λ=0.7) model trained on 120 fresh games had validation residual MAE 85.45 vs 49.64 constant, RMSE 106.46, and prediction/target correlation 0.053 on 24 disjoint validation games. Smoke and data labels passed. Stopped before action screen; no holdout outcomes, tuning, integration or default change. Evidence `experiments/M1360_td_afterstate_closeout.md`. Next: select a materially different action-level decision mechanism from fresh competitive evidence; do not repeat state-residual prediction.

M1361 CLOSED / PREFLIGHT STOP: See `experiments/M1361_macondo_level1_common_ladder_closeout.md`; no game or outcome inference.

M1361 CLOSED / PREFLIGHT STOP: Macondo v0.13.8 `LEVEL1_COMMON_WORD_BOT` could not launch because local executable and NWL23 KWG are absent. v1.0.8 helper does not support required commonwords mode. Main seeds remain uninvoked; no outcome inference. An automatic NWL23 fetch occurred in a direct helper probe and its received artifact was removed immediately; no local lexicon was sent. Resume strength work against supported Macondo Zig v1.0.8 `go auto`. See `experiments/M1361_macondo_level1_common_ladder_closeout.md`.



M1366 CLOSED / NO ADVANCE: Eight six-tile synthetic exact-search fixtures completed with exact score/action parity 8/8. M669 symbolic ordering median node ratio 0.914975 missed the <=0.90 gate; worst fixture was 2.388x baseline. No time or strength inference; prototype removed. Evidence experiments/M1366_symbolic_endgame_ordering_closeout.md. Next: adapt the cached Macondo Zig v1.0.8 API for local SIMMING_BOT activation, using the local NWL23 KWG only; establish a version-matched smoke before reserving any games.


M1367 PREFLIGHT PASS: Pinned Macondo v1.0.8 utomatic.GameRunner activated SIMMING_BOT with local NWL23 and complete local strategy assets. One legal activation turn chose 8H EDIFY for 32 from BDEFIUY; first-turn wall 3,347ms includes setup/lazy work. No match inference. Evidence experiments/M1367_simming_v108_activation_closeout.md. Next: build a version-matched paired-game harness, verify clock/rules/seat-swap integrity, then register fresh seeds before games.


M1368 CLOSED / SMOKE CLOCK INTEGRITY STOP: Macondo v1.0.8 SIMMING was configured with SimStopCap=2000, which the pinned source defines as a rollout-count cap, not milliseconds. In the registered 2-game blind smoke, 10/23 Macondo decisions exceeded 2,050ms (max 129,314.007ms); Mitsake exceeded 0/23 (max 1,287.322ms). Outcomes/spreads were not analyzed. Smoke seed 20303106 is INVOKED_RETIRED; main block 20303107-20303126 remains RESERVED_NOT_INVOKED. Any SIMMING rerun needs a real enforceable clock and fresh preregistration/seeds. Evidence experiments/M1368_smoke_integrity_closeout.md and JSON.


M1369 CLOSED / 100-ROLLOUT CLOCK FEASIBILITY FAILED: Direct v1.0.8 SIU screen with fresh development seed 13690002 returned 19 legal moves; decision 20 timed out at 2,000.918ms without a move. No outcomes/spreads or official seeds. M1368 standard SIMMING rung remains untested. M1370 now prospectively tests cap 10 under the same <=2,050ms wall gate on fresh seed 13690003. See experiments/M1369_simming_clock_probe/M1369_closeout.md.


M1370 CLOSED / BUDGETED SIMMING CLOCK FEASIBILITY FAILED: Pinned Macondo v1.0.8 with a 10-rollout cap returned 24 legal decisions then timed out on decision 25 at 2,001.555ms; source hash matched freeze. No final score/W-D-L or official seeds. Standard SIMMING remains untested. See experiments/M1370_simming_clock_probe_closeout.md.
NEXT M1371: Test the unchanged champion against the existing hard-clock Macondo v1.0.8 SIU go auto path, explicitly reported as go auto rather than BotRequest SIMMING_BOT. Fresh smoke/main blocks 20303127 and 20303128-20303147 are RESERVED_NOT_INVOKED; clear bar +8 spread and paired 95% lower bound >0. Prereg experiments/M1371_macondo_auto_current_preregistration.md.


M1371 CLOSED / POSITIVE BUT INCONCLUSIVE: After an outcome-excluding replay/configuration/clock audit passed, the current champion scored 23-0-17 vs Macondo Zig v1.0.8 SIU go auto; mean spread +23.225, 20-cluster 95% CI [-16.725,+62.650]. Gate failed on uncertainty. Max clock 2,007.726ms, both engines one worker; actual mean game-total was 0.828s Mitsake vs 21.239s Macondo. No ladder-clear claim. Results experiments/M1371_results.md.
M1372 preregistered 231-cluster independent WDL confirmation against the same go auto config, primary cluster match-point CI lower >0.5, spread supporting. Smoke/main seeds 20303148 and 20303149-20303379 are reserved. The larger n follows the observed cluster variance, not a changed M1371 criterion.


M1372 LIVE: launched frozen 231-cluster / 462-game independent confirmation vs Macondo Zig v1.0.8 SIU go auto under 2,000ms actor clocks. Main seeds 20303149-20303379 are INVOKED_RETIRED. Monitor progress/turn paths in experiments/M1372_live_status.json; do not read outcomes before complete blind audit. All 16 user-listed stale directories remain absent.


M1372 CLOSED / FAILED: 228-0-234 vs pinned Macondo v1.0.8 SIU go auto; mean cluster match points 0.4935 with 95% CI [0.4481, 0.5411]; mean spread 14.251 with CI [4.063, 24.771]. Audit passed. See experiments/M1372_results.md.


M1388 CLOSED / TERMINAL MP NEUTRAL: native top-32 shortlist made opt-in level5_mix reply choice meet clock (p95/max 778/820 ms) with exact top-three parity 192/192; changed 2/8 roots. 32 paired worlds: arms 24-0-8 each; MP delta 0.0 (95% CI [0,0]); spread +5.28 ([-6.75,+22.59]). Advance gates failed. Deterministic SHA-256 rack-key seeding retained in opt-in path; no default change, no official seeds. See experiments/M1388_native_level5_reply_closeout.md.
NEXT: pursue a materially different live strength mechanism on fresh evidence; do not expand this LEVEL5 reply cohort. Keep defaults unchanged.

M1420 CLOSED / NO ADVANCE: Both 120-game arms passed blind integrity audits. Candidate vs control W-D-L 57-2-61 vs 60-1-59; paired MP delta -0.0208 (95% cluster CI [-0.0625,+0.0208]), mean spread delta -2.192 (95% CI [-9.517,+5.142]). Mean SearchAgent game-total time 755.3 vs 797.9ms. Registered gate failed; no default change. Seeds 20303587-20303646 and smoke 20303647 consumed. Keep the rackout override opt-in only. Evidence experiments/M1420_results.md and M1420_summary.json.
M1422 CLOSED / NO TRAINING FOLLOW-UP: 200 fresh first bag-empty roots; proof completed 55 (27.5%), with 4 realized-label disagreements (7.27%), below the preregistered 10% training continuation bar. Audit confirmed the opponent rack is exactly recoverable from public tile counts at bag zero and present in M1373 unseen-count features. These are genuine policy-dependent label errors, but sparse coverage does not justify training. Evidence `experiments/M1422_results.md`, result JSON, and public-rack audit JSON.
M1423 CLOSED / FEASIBILITY PASS: 12 M1379 development roots, 19 distinct actions; score-shift invariance exact. Evidence `experiments/M1423_results.md`.
M1424 CLOSED / LOCAL GATE PASS: 412/1,344 choices changed; MP +0.02902/root (95% CI [+0.01339,+0.04464]), mean spread +4.293, corrected decision p95/max 142.85/281.83 ms. This is a static-rank-one/local-suffix result, not champion or serious-opponent strength. Evidence `experiments/M1424_results.md` and `M1424_results.json`.
M1425 CLOSED / TRANSFER REJECTED: 1,344 fresh roots; frozen M1424 gate changed 436 choices, paired MP -0.00744/root (95% CI [-0.02418,+0.00893]), W/D/L 750-4-590 vs 759-6-579, mean spread -1.56. Corrected decision p95/max 286.6/679.8ms; zero overlap. Evidence `experiments/M1425_results.md` and results JSON.
M1426 CLOSED / MODEL ROUTE REJECTED: production-pair fit changed 431/1,344; MP -0.00409/root (95% CI [-0.01860,+0.01079]), spread -0.562, W/D/L 776-7-561 vs 781-8-555. No overlap; corrected p95/max 279.8/606.4 ms. Stop margin-gate line. Evidence `experiments/M1426_results.md`.
NEXT M1427: diagnose audited M1372 Macondo losses from public decision/GCG records by phase and actionable decision failure; use one recurring weakness to drive the next fresh production-comparator screen.

M1420 CLOSED / NO ADVANCE: Both 120-game arms passed blind integrity audits. Candidate vs control W-D-L 57-2-61 vs 60-1-59; paired MP delta -0.0208 (95% cluster CI [-0.0625,+0.0208]), mean spread delta -2.192 (95% CI [-9.517,+5.142]). Mean SearchAgent game-total time 755.3 vs 797.9ms. Registered gate failed; no default change. Seeds 20303587-20303646 and smoke 20303647 consumed. Keep the rackout override opt-in only. Evidence experiments/M1420_results.md and M1420_summary.json.
