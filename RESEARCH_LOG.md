# Research log




| 2026-12-21 | Luna | M1253: audited current-default strength and clock use vs Macondo Zig v1.0.8 | 80 games / 40 fresh seat-swapped clusters; NWL23; 2,000 ms per decision; audited 1,950 completed decisions | W-D-L 35-0-45; MP rate 0.4375 (paired-cluster bootstrap 95% CI [0.3375,0.5375]); mean spread -8.91 ([-29.29,10.30]); game-total thinking 849 ms SearchAgent vs 17,275 ms Macondo; 972 SearchAgent turns mean 69.9 ms, p95 170.7 ms, max 1,818.2 ms; zero reached 1,900 ms | **BASELINE GATE NOT MET; TIME UNDERUSE OBSERVED.** Integrity audit passed; outcome timing from hashed turn telemetry after audit. No default change. `ai-vault-scrabble/AI_Vault/experiments/M1253_results.md`. |




| 2026-12-21 | Luna | M1277: Macondo value-net root transfer | Eight disjoint M1126 public views; six frozen production equity roots/view; 64 paired depth2 legacy worlds/view; exact Macondo 85/72 feature contract and CPU ONNX batch | Model changed 62.5% of roots but selected root was -2.818 points/view vs equity (8-cluster bootstrap 95% CI [-5.458,-0.508]); feature+inference mean 223.4 ms, max 298.0 ms | **TEACHER RANKING REJECTED.** Correct semantics and feasible latency did not transfer to better decisions; model remains GPL-3.0 and unintegrated. `AI_Vault/experiments/M1277_macondo_value_net_root_transfer_closeout.md`. |




| 2026-12-21 | Luna | M1278: paired depth1/depth2 action-gap and multi-fidelity feasibility | Eight M1277 fixed public root views; six roots/view; 96 fresh common worlds/view split 32 calibration/32 estimate/32 independent reference | Median gap correlation 0.314; correction/depth2 gap variance 0.902; depth2 cost 2.22x depth1; equal-budget selection regret pure depth1 2.370, pure depth2 2.945, beta=1 multi-fidelity 3.445 points | **MULTI-FIDELITY REJECTED.** Estimator did not lower selection regret; small/noisy empirical reference, no strength claim. `AI_Vault/experiments/M1278_multifidelity_gap_covariance_closeout.md`. |




| 2026-12-22 | Luna | M1279: model-selected vs equity-selected roots under paired terminal continuations | Eight frozen public views, 32 fresh common worlds/view; max-score and depth1 SearchAgent (6x12, 200ms cap); 1,024 terminal games | Primary depth1 SearchAgent MP delta -0.0332 (hierarchical cluster/world bootstrap 95% CI [-0.1133,+0.0430]); spread delta -2.30 [-14.91,+10.10]. Max-score MP delta -0.0156 [-0.0977,+0.0625]. Model changed 5/8; game-total thinking 949ms model vs 725ms equity. | **NO WDL ROOT TRANSFER.** 1,024/1,024 terminal/legal; independent audit PASS; registered positive mean/CI gate failed. Fixed-root local policy evidence only; model not integrated. Attempt 2 is invalid for a seed collision and excluded. `AI_Vault/experiments/M1279_teacher_root_terminal_transfer_closeout.md` and audit JSON. |




| 2026-12-22 | Luna | M1280: external-view root error decomposition | 12 M1272 raw public views; 16 repeated 6x4 choices and 32 common depth2 legacy worlds per root | No best reference root outside equity-six; mean modal share 0.578; static equity-top regret 4.196 points (cluster 95% CI [1.305,7.495]); actual logged action was 4.130 below best equity-six reference. Mean repeated search time 85.5ms, max 426.8ms. | **NO CANDIDATE-OMISSION SIGNAL; ROOT INSTABILITY.** Depth2 is policy proxy, so regret is not WDL. Separately, M1272 raw 6x4 mean was 80.6ms under a 2,000ms requested cap. No source/default change. `AI_Vault/experiments/M1280_external_view_root_error_diagnostic_closeout.md`. |




| 2026-12-22 | Luna | M1281: cross-fitted local afterstate teacher | 6,695 legal public afterstates from eight M1279 depth1-search clusters; leave-one-cluster-out ridge, lambda 10; M1279 paired root worlds reused for feasibility only | Held-out MSE 0.1201 vs fold-mean 0.2486; 2/8 root switches; selected-root MP delta 0.000 (hierarchical cluster/world 95% CI [-0.0586,+0.0547]); mean spread +2.21 | **NO ROOT VALUE ADVANCE.** Prediction loss improved but WDL root gate failed. All 512 games replayed legally to exact recorded terminal spread; independent aggregate audit passed. No model integration or strength inference. `AI_Vault/experiments/M1281_local_afterstate_teacher_closeout.md` and audit JSON. |




| 2026-12-22 | Luna | M1282: depth1 four-sample noise vs evaluator disagreement and override | 12 M1272 raw public views disjoint from M1280; 32 fresh common racks/root; independent-four emulation plus 16 actual raw/guarded choices | Four-trial D1 regret 2.536 (cluster 95% CI [1.742,3.381]); full-32 D1 winner vs D2 best regret 2.013 [0.220,4.877]; D1/D2 gap correlation 0.599; one D2 proxy-best outside equity-six. Guard modal D2-proxy regret shift -1.135 [-2.978,-0.024], exploratory. | **BOTH SAMPLING AND EVALUATOR/HORIZON DISAGREEMENT OBSERVED.** Proxy only; M1272 external guard WDL panel found no gain. No source/default change. Only M1272 raw turn telemetry; no M1272 or M1253 outcomes. `AI_Vault/experiments/M1282_depth1_sampling_bias_closeout.md`. |




| 2026-12-22 | Luna | M1283: common-rack pairing at current depth1 6x4 budget | 12 M1272 source clusters disjoint from M1280/M1282; 32 D1-reference worlds/view; 16 actual calls/arm | Simulated independent-minus-paired D1 regret reduction +0.534 (cluster 95% CI [-0.038,+1.036]); actual reduction +0.736 [-0.085,+1.588]; paired calls changed 43.8% of choices; mean time 54.0 vs 67.9ms | **INCONCLUSIVE / SCREEN GATE FAILED.** Same-work pairing did not meet preregistered positive-CI criterion; no default change. M1284 independently preregisters fresh terminal WDL confirmation. `AI_Vault/experiments/M1283_depth1_common_random_numbers_closeout.md`. |




| 2026-12-22 | Luna | M1284: paired sampling vs guarded champion, Macondo Zig | 40 paired seed clusters, 80 seat-swapped games/arm; NWL23/WESPA; 2,000ms requested/decision; both independent audits passed | Control 35-0-45; paired 25-0-55. Candidate MP delta -0.125 (95% cluster CI [-0.250,+0.0125]); spread delta -21.14 [-45.29,+3.25]; game-total SearchAgent time 1811 vs 1690ms. | **REGISTERED SIGNAL FAILED; PAIRING REJECTED FOR THIS PROFILE.** No default change. Seeds 20302867-20302906 consumed. M1284_results.md and summary/audits.




| 2026-12-22 | Luna | M1285: paired depth1/depth2 multi-fidelity correction feasibility | 12 M1272 public clusters disjoint from M1280/M1282/M1283; six equity roots; 32 common worlds/root; 64 nested schedules/view; four workers | Mean D1/D2 gap correlation 0.706; at equal measured cost pure D2 used mean 12.33 worlds and regret 1.455 vs fixed-beta correction 2.709; D2-minus-correction regret delta -1.254 (95% cluster CI [-1.782,-0.757]); gap-error variance 37.00 vs 88.93. Independent audit replayed 768 schedules; no outcome data. | **CORRECTION REJECTED.** Positive gap correlation did not translate into better decisions; no source/default change. One secondary action-change field in raw JSON is mislabeled; audit reports corrected 65.1% MF-vs-equal-cost choice change. Preregistration, result, audit, and M1285_multifidelity_gap_feasibility_closeout.md.




| 2026-12-22 | Luna | M1286: actual decision error stratified by audited game W/L | 12 M1284 control clusters (2 wins and 2 losses each phase); six equity roots plus score/actual roots; 32 fresh common worlds/root; 64 D1 four-world schedules | Loss-minus-win actual D2-reference regret +0.810 (95% stratified cluster CI [-4.154,+5.581]); full-D1-best regret +2.421 [-0.933,+5.682]; four-world sampling regret -0.217 [-0.609,+0.173]. Outside-equity D2 best occurred once, a late loss with +15.03 proxy points. Independent audit passed all 768 schedules. | **NO GENERAL LOSS-ERROR ASSOCIATION.** One late candidate-omission case motivates disjoint late-game recurrence check only; no causal or strength inference. M1284 outcomes used only after both audits; hidden tiles excluded. M1286 closeout and audit JSON.




| 2026-12-22 | Luna | M1287: late-game outside-equity-six candidate replication | 16 M1284 control views in clusters disjoint from M1286; eight W/eight L; six equity plus score/actual union; 32 common fresh worlds/root | D2 union-best outside equity-six 1/16, a loss; omission delta 4.45 points. None in wins. Mean omission 0.278/view; loss-minus-win +0.556 (95% cluster bootstrap CI [0.000,+1.669]); actual-root D2-reference regret 2.305 mean. Independent audit passed. | **RARE OMISSION REPLICATED; BOUNDED LATE-ONLY PROTOTYPE JUSTIFIED.** M1286+M1287: 2/20 late views, both losses; 0/10 wins. Proxy and exposed panel positions only; no production or strength inference. M1287 closeout/audit.




| 2026-12-22 | Luna | M1288/M1289: fixed-work late score-root replacement | M1288 balanced 6W/6L cohort infeasible (8W/4L available). M1289 used all 12 remaining clusters without outcome grouping; 16 matched choices/arm/view; exact 24 trials/choice; 32 common reference worlds/root. | Candidate-minus-control D2-reference regret +0.0365 (20,000-resample cluster 95% CI [-0.1828,+0.3286]); choice changes 2.60%; candidate/control decision time 64.03/58.12 ms. Separate deterministic matrix and gate replay passed. | **NO ADVANCE; RULE CLOSED, PROTOTYPE REVERTED.** Proxy-only M1284 development positions, no strength inference. Full Python suite 2,025 passed / 11 skipped / 13 failures; baseline replay not obtained, so no full-suite exception claim. `M1289_late_root_replacement_unstratified_closeout.md` and audit JSON.




| 2026-12-22 | Luna | M1288: fixed-work late score-root replacement feasibility | Registered 6W/6L cohort required; after excluding M1286/M1287, M1284 has 8 eligible wins and 4 eligible losses | **BLOCKED BEFORE VALUE SCREEN.** Candidate implementation compiled, passed 8 focused tests, and matched Python/Rust root order on one excluded smoke view. No D1/D2 matrix or arm choices; no value or strength inference. Cohort not altered post hoc. `AI_Vault/experiments/M1288_late_score_root_replacement_closeout.md` and preflight JSON.









| 2026-12-20 | Codex | M1177: immediate score regret across full M1126 Mitsake traces | 1,893 public decisions, 160 games; full legal play sets regenerated; outcome joined after measures | Depth-2 mean play score regret 2.30 wins vs 2.63 losses; Î” **âˆ’0.33** (cluster-bootstrap 95% CI [-1.06,+0.38]); max-score ties 65.3% vs58.1%; Î” **+7.2 pp** ([+0.7,+13.7]); runtime 193.78 s | **NO LARGE SCORE-REGRET SIGNAL.** Tie-rate association is small and retrospective; average sacrificed score is uncertain. No implementation/default/seed change. `AI_Vault/experiments/M1177_full_trace_score_opportunity_closeout.md`. |









| 2026-12-20 | Codex | M1176: first-turn immediate-score regret vs legal maximum | One first Mitsake decision per M1126 game; 160 games, all legal plays regenerated from public view | Depth-2 mean score regret 2.91 in wins vs 2.58 in losses; win-loss Î” **+0.33** (cluster-bootstrap 95% CI [-1.71,+2.38]); max-score selection 59.1% vs 61.1% (CI [-24.1,+21.3] pp). Max legal score 38.8 vs 28.1 | **NO OPENING SCORE DEFICIT SIGNAL.** Regret and tie-rate intervals cross zero; lower max legal score aligns with M1175's first-rack association. Retrospective/noncausal; no implementation/default/seed change. `AI_Vault/experiments/M1176_first_turn_score_opportunity_closeout.md`. |









| 2026-12-20 | Codex | M1175: measure bingoability on the first Mitsake turn | One first Mitsake turn per M1126 game; 160 games, 40 seed clusters/arm | Depth-2 empty-board rack-bingo rate 25.0% in wins vs 5.6% in losses; Î” **+19.4 pp** (cluster-bootstrap 95% CI [+3.5,+36.0]). Current-board Î” +18.4 pp ([+0.1,+37.5]); control showed same direction | **GAP PRESENT BEFORE MITSake PLAY/REFILL IN THIS SAMPLE.** Outcome-conditioned and noncausal; weakens later-leave-only explanation but identifies no fix. No source/default/seed change. `AI_Vault/experiments/M1175_first_mitsake_rack_bingoability_closeout.md`. |









| 2026-12-20 | Codex | M1174: separate empty-board rack bingoability from current-board opportunity | 1,893 public Mitsake decisions across 40 M1126 clusters per arm; empty-board probes on same rack, outcome joined after measurement | Depth-2 empty-board bingo rates 18.0% in wins vs 9.7% in losses; win-loss Î” **+8.27 pp** (cluster bootstrap 95% CI [+3.96,+12.91]). Current-board Î” +9.16 pp ([+5.68,+12.72]); board-suppression Î” âˆ’12.76 pp ([âˆ’29.23,+5.51]). Runtime 304.70 s | **RACK-INTRINSIC GAP PERSISTS, CAUSALITY UNRESOLVED.** Current board alone does not explain the observed opportunity gap. Retrospective/confounded; no implementation/default/seed change. M1175 found the gap already on first Mitsake turns. `AI_Vault/experiments/M1174_empty_board_bingoability_closeout.md`. |









| 2026-12-20 | Codex | M1173: correct exchange replacement draw order and rerun draw-aware exchange screen | Exact M1128 frozen public views/actions (12 distinct clusters, 4/phase); fresh M1173 worlds (16 discovery +32 held-out/view) | Corrected exchange selected 2/12 (early only); held-out proxy utility **-1.093 points/view** (two-level bootstrap 95% CI [-3.587,+0.662]); 384 held-out worlds; tile conservation pass; independent mean/CI replay exact; 31.08 s | **NO ADVANCE.** Unchanged M1128 gates failed. M1128's earlier result is invalid because it returned exchanged tiles before drawing; corrected rule draws first, then returns. No source/default/match-seed change; not a strength estimate. `AI_Vault/experiments/M1173_draw_exchange_rules_correction_closeout.md`. |









| 2026-12-20 | Codex | M1172: board-scored expected next-turn bingo value vs static KLV2 root | 12 early/middle views, M1126 depth2 clusters25â€“36; six roots/view; 32 discovery +64 held-out common worlds | Changed 5/12 roots (2 early/3 middle); held-out `root score + best legal bingo score` gain **+0.6328 points/view** (hierarchical 95% CI [-2.2122,+4.3411]); early -0.3203, middle +1.5859; 4,608 held-out root/world values; runtime 553.42 s | **NO ADVANCE.** Mean and CI gates failed. Close this expected-bingo-score policy; no engine/default/seed change. `AI_Vault/experiments/M1172_board_scored_bingo_value_closeout.md`. |









| 2026-12-20 | Codex | M1171: board-scored expected next-turn bingo value runner integrity | 12 frozen views; execution stopped after two completed views when cluster15 had four roots and the runner indexed six; partial rows retained | No aggregate; no inference. Root-count preflight was missing. No engine/game/seed change. Follow-up M1172 used disjoint clusters and variable-size root contract. `AI_Vault/experiments/M1171_board_scored_bingo_value_integrity_stop.md`. |









| 2026-12-20 | Codex | M1170: bag-conditioned expected KLV2 after refill vs static leave root | 16 early/mid views across M1126 control clusters37â€“40, both seat-swapped games; six legal roots/view; 32 discovery +64 held-out common worlds | Changed 4/16 roots (2/phase); held-out `score + KLV2(completed rack)` gain **+0.8125 points/view** (hierarchical 95% CI [0.00,+2.25]); early +0.75, middle +0.875; 9,216 transitions passed inventory checks; runtime 17.53 s | **NO ADVANCE.** Mean and strictly-positive CI gates failed. Close the static bag-conditioned leave candidate; no integration/default/seed change. `AI_Vault/experiments/M1170_bag_conditioned_leave_closeout.md`. |









| 2026-12-20 | Codex | M1169: transfer calibrated rank reply policy to root selection | 12 frozen views, six M1126 control clusters25â€“30; six early/six middle; 32 common public racks/view | Rank root changed 3/12; exact-rack modeled utility gain vs max-score root **-0.593 points/view** (cluster-bootstrap 95% CI [-1.422,-0.014]); early -0.318/middle -0.869; runtime 731.9 s | **ROOT TRANSFER FAILED.** Reply-score prediction gains did not improve restricted root decisions; no integration/default/seed change. `AI_Vault/experiments/M1169_rank_reply_model_root_transfer_closeout.md`. |









| 2026-12-20 | Codex | M1168: independent replication of calibrated-rank Quackle reply-score prediction | 12 disjoint M1126 control clusters1â€“12; six early/six middle; 64 public opponent racks/view | Public-score MAE 11.77 rank vs 18.97 max-score; reduction +7.19 (cluster-bootstrap 95% CI [+2.61,+11.03]); exact-rack MAE 3.84 vs 10.25; runtime 189.7 s | **REPLICATION PASSED.** Fixed model/gates; all registered bars passed. Advance to root transfer only. No source/default/seed change or strength inference. `AI_Vault/experiments/M1168_rank_model_reply_score_replication_closeout.md`. |









| 2026-12-20 | Codex | M1167: calibrated-rank policy vs max-score prediction of actual Quackle reply score | 12 M1126 control clusters13â€“24; six early/six middle; 64 public racks/view | Public MAE 13.41 rank vs 18.70 max-score; gain +5.29 (cluster-bootstrap 95% CI [-0.41,+10.41]); exact-rack MAE 5.88 vs 7.08; runtime 374.1 s | **PROMISING, CI GATE FAILED.** Registered independent M1168 replication unchanged and on disjoint clusters. No source/default/seed change. `AI_Vault/experiments/M1167_rank_model_reply_score_prediction_closeout.md`. |









| 2026-12-19 | Codex | M1166: calibrated rank likelihood in hidden-rack posterior root choice | 20 frozen views, 10 M1126 control clusters, 10 early/10 middle; 64 common proposal worlds per arm | Rank vs T=3 softmax: identical selected roots (0/20 changes), mean regret 0.536 vs 0.536, reduction 0.000 (cluster-bootstrap 95% CI [0,0]); Brier 0.2076 vs 0.2100 descriptively | **NO ADVANCE.** Calibration did not transfer to restricted-root decisions; no engine/default/seed change. `AI_Vault/experiments/M1166_rank_posterior_root_screen_closeout.md`. |









| 2026-12-19 | Codex | M1165: held-out geometric rank likelihood for Quackle actions | Fit on 467 decisions / M1126 clusters1â€“30; validate 150 decisions on distinct M1126 control traces / clusters31â€“40 | lambda=0.262; NLL 2.372 vs top-23 3.202 and uniform 6.349; gain vs better baseline +0.830 nats/action (cluster-bootstrap 95% CI [+0.610,+1.044]); top1/top5/top23 41.3/72.0/99.3% | **HELD-OUT GATE PASSED FOR POSTERIOR SCREEN.** No rack/root/strength inference or source/default/seed change. Next evaluate this calibrated action likelihood in a research-only hidden-rack posterior screen. `AI_Vault/experiments/M1165_rank_likelihood_validation_closeout.md`. |









| 2026-12-19 | Codex | M1164: fit of Quackle observed replies to Mitsake static score+KLV2 rank | 616 legal Quackle plays, M1126 / 80 games / 40 clusters; exact rack and board | Top-1 34.1% (CI [30.5,37.8]); top-5 71.8% ([68.0,75.4]); top-23 99.0% ([98.2,99.7]); mean rank 4.42 | **DETERMINISTIC TOP-1 ASSUMPTION REJECTED.** KLV2 differs from Quackle's internal static evaluator; this is policy-fit calibration, not hidden-rack predictive value. No engine/default/seed change. Next test held-out rank-calibrated action likelihood for rack prediction and root transfer; distinguish from existing softmax and hard top-three filters. `AI_Vault/experiments/M1164_quackle_static_policy_fit_closeout.md`. |









| 2026-12-19 | Codex | M1163: root sensitivity to actual Quackle opponent rack | 634 eligible Mitsake turns / 40 M1126 clusters; six legal roots; 16 frozen public-rack samples + exact rack from next Quackle decision | Public-selected vs exact-rack oracle root differed 38.5% (cluster CI [34.8,42.3]); oracle regret 3.05 points (CI [2.51,3.64]); actual Quackle reply max-score on 204/620 play replies (32.9%) | **HINDSIGHT SENSITIVITY, POLICY UNRESOLVED.** Exact rack changes restricted-root max-score proxy, but Quackle's actual reply is usually not max-score. Not causal/attainable strength. No source/default/seed change. Next held-out reply-policy calibration + root transfer; existing max-equity/phase-softmax routes failed. `AI_Vault/experiments/M1163_hindsight_root_rack_sensitivity_closeout.md`. |









| 2026-12-19 | Codex | M1162: equal-cost sequential halving vs fixed equal root allocation | 12 M1126 control public views across 12 clusters; same six-root depth-2 utility; 48 discovery calls/arm + 32 held-out worlds | Changed 5/12; held-out +0.177; hierarchical 95% CI [-3.362,+3.532]; early +1.866/middle -1.513; p90 wall ratio 0.965 | **NO ADVANCE.** Mean, CI, and middle no-harm gates failed. No implementation/default change. Next test retrospective hidden-rack root regret to determine whether opponent-rack inference has a plausible decision ceiling. `AI_Vault/experiments/M1162_root_racing_closeout.md`. |









| 2026-12-19 | Codex | M1161: independent replication of public-refill bingo leave proxy | 12 disjoint M1126 game0 views, clusters25â€“36; same 16 discovery/32 held-out worlds and formula as M1160 | Changed 7/12; mean +0.844; hierarchical 95% CI [-0.726,+3.134]; early +0.154, middle +1.534 | **REPLICATION FAILED / NO ADVANCE.** Registered +1 mean and positive-CI-lower gates failed. Do not pool or retune; no production change. Next test equal-cost sequential halving vs fixed allocation. `AI_Vault/experiments/M1161_refill_bingo_leave_replication_closeout.md`. |









| 2026-12-19 | Codex | M1160: public-refill bingo value for root leaves | 12 M1126 game0 views across 12 clusters; six early/six middle; 16 discovery and 32 held-out refill worlds; 9/9 disjoint detector parity | Changed 6/12; held-out +4.400; hierarchical 95% CI [0.000,+11.584]; early +1.353/middle +7.446 | **PROXY INCONCLUSIVE.** Strict CI lower>0 gate failed. M1161 preregistered unchanged independent replication. No source/default/seed change. `AI_Vault/experiments/M1160_refill_bingo_leave_closeout.md`. |









| 2026-12-19 | Codex | M1159: exact legal bingo availability and selection on Mitsake turns | 952 turns across 80 M1126 depth-2 games / 40 clusters; exact legal play reconstruction from recorded rack/board | Bingoes available 161 times; selected 159 (98.8%, cluster-bootstrap 95% CI [96.9,100]). Availability early: losses 26/176 (14.8%), wins 56/221 (25.3%); middle: losses 14/100 (14.0%), wins 32/142 (22.5%). | **DIRECT BINGO MISSES RARE; RACK-QUALITY LEAD.** Outcome-conditioned differences are confounded; only two available bingoes were declined. Points toward rack quality/leave retention, not immediate bingo selection. No code/default/seed change. Next compare chosen leaves with alternatives under matched public-information refill worlds; M1122 failed outcome model stays closed. `AI_Vault/experiments/M1159_mitsake_available_bingo_closeout.md` and result JSON. |









| 2026-12-19 | Codex | M1158: whether Quackle winning bingos were enabled by immediately preceding Mitsake play | 168 Quackle bingos in 80 M1126 games; exact legal-placement replay on the preceding board using Quackle own recorded rack | Losses: 32/96 newly legal (33.3%, cluster-bootstrap 95% CI [23.7,42.7]); wins: 24/66 (36.4%, [27.1,45.2]) | **NO LOSS ENRICHMENT.** Immediate board opening often precedes a Quackle bingo, but the rate is similar in wins. No board-opening penalty justified; exact rack is retrospective and not causal. Next inspect a genuinely distinct behavior-conditioned opponent-rack model. `AI_Vault/experiments/M1158_quackle_bingo_preceding_move_closeout.md`.









| 2026-12-19 | Codex | M1157: actual score contribution by phase and bingo vs ordinary play | 80 M1126 depth-2 games, 40 paired clusters; outcome-stratified retrospective trace analysis | In 36 losses, early score delta -44.8 (95% CI [-68.6,-21.9]); bingo points -64.1 ([-97.5,-33.1]), ordinary +19.3 ([+0.4,+39.7]); middle total -16.0, bingo -28.5, ordinary +12.6 | **BINGO-DRIVEN LOSS SIGNAL, DESCRIPTIVE.** Ordinary-play points were positive in losses; Quackle bingo points were lower for Mitsake early/mid. Causality unresolved. Next test if Quackle bingos were enabled by immediately preceding Mitsake plays. No source/default/seed change. `AI_Vault/experiments/M1157_score_contribution_closeout.md`.









| 2026-12-19 | Codex | M1156: independent replication of depth-3 response rollout vs depth-2 | 12 fresh M1126 game1 views (clusters25?36; 6 early/6 middle), 16 discovery +32 held-out common worlds/view | Changed 4/12; held-out depth-3 utility -0.412 (95% CI [-2.918,+1.936]); early +0.232/middle -1.056; p90 work 1.286x | **REPLICATION FAILED / NO ADVANCE.** Positive M1155 proxy did not replicate; middle no-harm gate also failed. No source/default change. Do not pool or retune. Next distinct lever from actual score/loss attribution; leave bingo and depth-3 variants. `AI_Vault/experiments/M1156_depth3_rollout_replication_closeout.md`.









| 2026-12-19 | Codex | M1155: depth-3 response rollout vs depth-2 root selection | 12 fresh M1126 game1 views (clusters13?24; 6 early/6 middle), 16 discovery +32 held-out common worlds/view | Changed 4/12; held-out depth-3 utility +1.93 (hierarchical 95% CI [-0.41,+5.22]); early +3.18/middle +0.68; p90 work 1.24x | **PROMISING / INCONCLUSIVE / NO ADVANCE.** Action and cost gates pass, strict CI lower-bound gate fails. No source policy/default change. Independent replication with identical gates on fresh game1 clusters25?36. `AI_Vault/experiments/M1155_depth3_rollout_closeout.md`.









| 2026-12-19 | Codex | M1154: immediate post-root bingo opportunity among near-equal roots using batched exact native bingo detector | 12 fresh M1126 game1 views (6 early/6 middle), 16 discovery +32 held-out common worlds/view; 384-pair detector smoke | Action change 1/12; utility +0.286 (95% CI [-0.135,+1.207]); bingo +0.0026 (CI [-0.0052,+0.0156]); p90 work 4.93x | **NO ADVANCE / GATES FAILED.** Action/effect/CI/work gates failed. Batched native predicate exact on 384/384 and 3.87x faster than full Python movegen; opt-in diagnostic utility only. No production policy/default change. Do not retune M1154. Longer-horizon root evaluation next. `AI_Vault/experiments/M1154_immediate_bingo_root_closeout.md`.









| 2026-12-19 | Codex | M1153: expected post-play bingo opportunity vs realized refill | 1,250 M1126 legal play decisions (634 Mitsake, 616 Quackle; 770 early/480 middle); 12 public-pool refill worlds each; 40 cluster bootstrap | Expected bingo opportunity 19.16% vs 23.08%, gap -3.91pp (95% CI [-6.04,-1.80]); Mitsake realized-minus-expected -0.71pp (CI [-3.57,+2.18]) | **DIAGNOSTIC COMPLETE.** Overall refill residual is compatible with zero; conditional expected gap follows different selected actions/states but does not isolate move choice or prove strength. Public hidden-rack uniformity and no opponent reply are limitations. No source/default/seed change. Fresh-view alternative-root common-world diagnostic next. `AI_Vault/experiments/M1153_refill_opportunity_closeout.md`.









| 2026-12-19 | Codex | M1152: board-conditioned next-turn bingo tiebreak among near-equal two-ply roots | 12 outcome-blind M1126 views (6 early, 6 middle), 16 discovery + 32 held-out common worlds/view | Action changed 1/12; held-out utility +1.882 (hierarchical 95% CI [0.000, 6.223]); bingo availability +0.0339 (CI [0.000, 0.112]); middle 0/6 changed; p90 selection work 12.409x | **CLOSED / NO ADVANCE.** Action, strict CI, bingo-effect and work gates failed; the observed gain is concentrated in one early view. No source/default/seed change. Next test a distinct early/middle rack-development diagnostic grounded in M1134 actor rack/bingo-opportunity gap. `AI_Vault/experiments/M1152_bingo_tiebreak_closeout.md`.









| 2026-12-19 | Codex | M1151: deficit onset by bag phase (actor-relative scores) | 80 M1126 depth-2 games; all Mitsake decision starts; score continuity audited on 1,839 adjacent nonterminal transitions | In 36 losses, mean lead -17.2 early, -70.7 middle, -74.4 late, -76.0 endgame. 32/36 (88.9%) nonpositive at first middle view; 26 never ahead. M1149 corrected entry-ahead count 5/36 (13.9%). | **EARLY/MIDDLE PLAY IS THE NEXT TARGET.** Deficit timing is not causal action attribution. M1149/M1150 earlier score-perspective outputs were invalid and are explicitly preserved. M1151's initial double-counted union field was corrected to 32/36. No source/default/seed change. `AI_Vault/experiments/M1151_deficit_onset_closeout.md`.









| 2026-12-19 | Codex | M1149 corrected: actor-relative endgame-entry lead | All 80 M1126 depth-2 games; trace view `scores[0]` is actor and `scores[1]` opponent | All reached bag<=7; only **5/36 losses (13.9%)** positive at entry, cluster-bootstrap 95% CI **[3.2%,25.0%]**. Mean lead losses **-76.0** vs wins **+104.3**. | **EARLIER-PHASE DIAGNOSIS.** Original seat-indexed M1149 and all M1150 outputs are invalid; M1150's 20-game cohort is inapplicable. Score perspective confirmed from paired actor traces. Next map deficit onset by bag phase. `AI_Vault/experiments/M1149_corrected_score_perspective_closeout.md`.









| 2026-12-19 | Codex | M1149: score lead at late-phase entry in M1126 | All 80 audited seat-swapped games; first Mitsake decision start at bag<=14 and <=7 | All reached bag<=7. 20/36 losses had positive entry lead (55.6%, cluster bootstrap 95% CI [40%,70%]); 23/44 wins (52.3%). Positive-entry loss leads +5..+198; final spreads -14..-194. | **LATE-PHASE FOLLOW-UP WARRANTED; CAUSE UNRESOLVED.** Losses often remained ahead at the first bag<=7 view. Next audit whether reversal comes from bingos, ordinary scoring or terminal rack adjustment. `AI_Vault/experiments/M1149_loss_endgame_entry_closeout.md` and artifacts.









| 2026-12-19 | Codex | M1148: near-score high-leave roots outside top-six equity admission | 764 legal Mitsake play turns from 80 M1126 depth-2 games; outcome joined only after frozen public-view/action cohort | Recorded move in top-six **764/764**; qualifying high-leave outsider in **23.8%**; losses **24.5%**, wins **23.3%**; difference **+1.2pp** (40-cluster bootstrap 95% CI **[-4.8,+7.1]pp**). | **NO FOLLOW-UP SCREEN.** Preregistered >=+5pp loss enrichment with CI lower>0 failed. No source/default/seed change. Next locate whether deficits are present on endgame entry or caused by late conversion. `AI_Vault/experiments/M1148_klv_root_admission_closeout.md` and artifacts.









| 2026-12-19 | Codex | M1147: KLV2 leave vs next-turn board-conditioned bingo opportunity | 12 outcome-blind views, 12 clusters, six roots/view, 128 common sampled opponent-rack/refill worlds/root; opponent maximum-score reply | 9/12 views had variable rates; mean within-view Spearman **0.578**, cluster bootstrap 95% CI **[0.405,0.746]**; strongest-leave root also highest bingo-rate root in 6/12; runtime 1,155.8s. Tile inventory and legal reply checks passed. | **KLV2 PREDICTOR SIGNAL; NO POLICY CHANGE.** Association passes preregistered threshold under the richer board process. It does not prove coefficient changes or strength gain. Next audit high-leave root admission outside the fixed six-root static-equity pool on replayable turns. `AI_Vault/experiments/M1147_board_conditioned_bingo_closeout.md` and artifacts.









| 2026-12-19 | Codex | M1146: public-inventory opponent bingo-exposure ranking | 12 outcome-blind M1126 public views; 32 discovery + 32 held-out common sampled opponent racks/view; six KLV roots plus recorded action | Candidate changed 3/12; held-out bingo-availability delta **-0.78pp** (hierarchical 95% CI **[-2.86,+0.52]pp**); mean immediate score delta **+0.67**. Inventory/legal-action checks passed. | **NO ADVANCE.** Registered -10pp and CI upper<0 gates failed. Retrospective exact-rack blockers did not translate into reliable public-information signal here. No engine/default/seed change; no retune. Next investigate a distinct rack-retention/refill mechanism. `AI_Vault/experiments/M1146_public_bingo_exposure_closeout.md` and artifacts.









| 2026-12-19 | Codex | M1145: actual-rack counterfactuals after Quackle bingos | 161 immediate Quackle bingo turns across all 80 M1126 depth-2 games; all replay checks passed | Affordable (within 5 immediate-score points) legal blocker of the exact observed bingo in 95/161 contexts (59.0%); losses 62.1% vs wins 54.5%; loss-win difference +7.6pp, cluster-bootstrap 95% CI [-7.8,+23.2]pp; median blocker score cost 0 in each stratum. | **NO ENGINE CHANGE; HINDSIGHT SIGNAL ONLY.** The comparison uses Quackle's subsequently revealed rack and does not estimate policy or win value. M1146 tests whether public-inventory samples predict reduced bingo availability on held-out worlds. Evidence `AI_Vault/experiments/M1145_actual_bingo_blocking_closeout.md` and artifacts.









| 2026-12-19 | Codex | M1144: four vs eight depth-2 discovery trials per root | 12 outcome-blind views, 12 distinct clusters; six roots/view; shared 8 discovery and 32 heldout worlds | Changed 6/12 actions; heldout mean delta **-1.300** (hierarchical 95% CI **[-4.233,+1.281]**); phase means +1.152/-2.124/-2.928; p90 work ratio 2.111. Inventory passed. | **NO ADVANCE.** Mean, CI, and no-harm phase gates failed. No source/default/seed/strength change; do not retune this cohort. Next analyze replayable M1126 competitive losses for a recurring decision error. `AI_Vault/experiments/M1144_depth2_eight_trial_screen_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1143: explicit native trie/KLV prewarm | Eight frozen historical-slow M1126 views; fresh cold/prewarm subprocess pair per view; same fixed 6x4 depth-2 config | 8/8 same legal actions and 24 full trials. Median cold decision **1,550ms**; prewarm **1,303ms** + decision **204ms**; decision reduction **1,347ms**, total wall difference **47ms**. | **CLOCK-BOUNDARY IMPROVEMENT; NO TOTAL-WORK OR STRENGTH GAIN.** Initialization moves earlier and must be separately reported under fair clock semantics. Next test 4 vs 8 depth-2 samples/root on heldout public-world utility. `AI_Vault/experiments/M1143_explicit_native_prewarm_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1142: exact cluster22 cold/warm legality diagnosis | Same frozen public view, 3 fresh subprocesses, 2 identical seeded SearchAgent calls/process | 6/6 actions legal and same (`H7 VAX 26`); 24 trials/call. Cold wall 1529ms median, warm 155ms; process CPU medians 1531/156ms. | **COLD-START PENALTY CONFIRMED ON ONE VIEW; M1141 ANOMALY NOT REPRODUCED.** Source shows Rust trie/KLV initialization occurs before native-search timer but inside decision wall. Next evaluate explicit prewarm while recording startup and decision costs separately. No source/default/seed/strength claim. `AI_Vault/experiments/M1142_cluster22_search_legality_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1141: cold/warm first depth-2 call replication | Eight frozen high-wall views planned; five complete pairs persisted before cluster22 subprocess failed legality on one call; three not invoked | **No complete result.** Integrity stop on unverified legal play. Partial timing rows excluded; no threshold inference. Exact failing hash and runner in `AI_Vault/experiments/M1141_integrity_stop.md`. Next isolate action kind/legality and cap telemetry on the same frozen public view. |









| 2026-12-19 | Codex | M1140: current SearchAgent stage telemetry on historical slow and ordinary views | 16 public views (8 high-wall across distinct clusters, 8 ordinary); fixed 6 roots, 4 trials, depth2, 2,000ms cap/deadline | 16/16 legal; 24 full trials each; no cap/fallback. After first call, slow/ordinary median current wall 193/202ms, root generation 1.1/1.8ms, native search 192/201ms. First call 1,928ms wall / 172ms CPU and 615ms remaining cap. Reply/counter counters unpopulated; binary hash captured post-run only. | **CURRENT STAGE PROFILE; COLD-FIRST-CALL LEAD UNCONFIRMED.** Historical wall is censored and source/native build may differ. Next replicate cold vs warm on identical positions in fresh processes. No source/default/seed/strength claim. `AI_Vault/experiments/M1140_current_depth2_telemetry_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1139: costly depth-2 decisions vs legal root count | Every Mitsake play in 40 M1126 depth-2 game0 traces; 482 plays, five exchange/pass decisions separately counted | Spearman log(root count) vs log(wall) **0.278** (40-cluster bootstrap 95% CI **[0.175,0.392]**); top wall decile/remainder median root ratio **0.746**; wall medians 1,786/193 ms. Legal and inventory checks passed. | **NO ROOT-COUNT SIGNAL; HISTORICAL WALL CENSORED.** Slow tail clustered near the 2,000ms cap, so wall does not show unconstrained cost. Next profile current SearchAgent telemetry on frozen slow/ordinary public views, with source and native identity recorded. `AI_Vault/experiments/M1139_depth2_cost_branching_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1138: KLV2 leave value vs post-refill intrinsic bingo availability | 12 outcome-blind public views from M1126 clusters 37-40; six legal roots/view; 128 common refill samples/root | 72 roots; 9/12 views had nonconstant bingo rates. Mean within-view Spearman **0.834**; four-cluster bootstrap 95% CI **[0.770,0.907]**; cluster means 0.741-0.912. Three early views undefined; only one valid early view. Inventory passed; runtime 416.3 s. | **EXPLORATORY PREDICTOR SIGNAL; NO ENGINE CHANGE.** Preregistered association threshold passed, but only four clusters and early-phase data are sparse. KLV2 already ranks bingo potential in this sample; no separate bingo bonus or strength claim follows. Next inspect costly replayable depth-2 decisions for concrete search failures. `AI_Vault/experiments/M1138_klv_bingo_predictiveness_closeout.md` and artifacts. |









| 2026-12-19 | Codex | M1137: fixed root-leave KLV2 bonus | 12 outcome-blind public views from 12 fresh M1126 clusters; six legal roots/view; 16 discovery + 32 heldout common worlds/view | Bonus changed 2/12 choices; heldout mean delta **-0.139** (hierarchical 95% CI **[-2.186,+1.536]**); phase means early 0.000, middle -1.818, late +1.402; p90 selector-work ratio 1.000; all inventory checks passed | **NO ADVANCE.** Full preregistered cohort preflight passed before utility evaluation. Action-change, gain, CI, and per-phase action-change gates failed. Negative evidence applies to this fixed coefficient and shallow legacy rollout proxy; no source/default/seed change or strength claim. Next test whether common KLV2 leave value predicts post-refill bingo availability on independently selected public views. `AI_Vault/experiments/M1137_root_leave_bonus_closeout.md` and associated artifacts. |









Automated cycle log for the unattended optimization loop. Newest entries go at the **top** of the table. Do not repeat hypotheses marked `FAIL`.




| 2026-12-19 | Codex | M1136: fixed root-leave bonus screen | New view cohort from clusters 13â€“40; pre-utility root set required six legal plays/view | **No utility inference.** Cohort contained a position with only four legal plays; runner stopped after two partial view rows before summary/gates. | **RETIRED / INTEGRITY STOP.** No outcome or gate inference; no source/default/seeds changed. Do not use the partial rows or retune this cohort. Fresh route must preflight all 12 root counts before any utility evaluation. `AI_Vault/experiments/M1136_root_leave_bonus_integrity_stop.md` and partial artifacts. |




| 2026-12-19 | Codex | M1135: selected leave profile vs common KLV2 static alternatives | 1,879 legal play decisions in M1126 depth2; local NWL23 KLV2; 0 regenerated-score mismatches | Quackle selected leave mean 3.097 vs Mitsake 1.679; Quackle static top 37.9% vs 81.8%, common-KLV static regret 4.660 vs 0.757; selected bingo rates 17.9% vs 16.9%. | **CONCRETE RACK-RETENTION DIFFERENCE; MODEL MISMATCH CAVEAT.** Quackle keeps much higher KLV leaves in early/mid/late turns, but the common KLV comparator is not Quackle's own evaluator and its high static regret is not a Quackle error. Next: test a fixed modest root-leave bonus on fresh outcome-blind dev views with held-out corrected-rollout utility. `AI_Vault/experiments/M1135_actor_leave_alternatives_closeout.md` and results. |




| 2026-12-19 | Codex | M1134: actor-specific rack and board bingo opportunities vs selected bingos | 1,919 decision views in M1126 depth2 arm; each actor's own recorded rack analyzed locally | Rack bingoability Mitsake 14.3%, Quackle 18.6%; board opportunities 16.9% vs 19.0%; conversion 98.8% (159/161) vs 91.3% (168/184). | **OPPORTUNITY/RACK GAP, NOT SIMPLE MOVE OVERSIGHT.** Quackle has more bingoable racks/opportunities but misses more visible bingos; selected bingo rates remain close (16.7% vs17.4%). Retrospective/private actor racks used only for diagnostics. Next compare both engines' selected KLV leaves to their legal static-equity alternatives. `AI_Vault/experiments/M1134_actor_bingo_opportunity_closeout.md` and results. |




| 2026-12-19 | Codex | M1133: corrected root-refill order before simulated reply | 12 frozen M1126 views; six roots/view; 16 discovery + 32 held-out common opponent racks/view; 576 inventory-checked samples | Changed action 10/12; held-out mean Î” **-0.616** (hierarchical 95% CI **[-3.035,+1.458]**); phase Î” early -0.915, middle +1.308, late -2.242; p90 wall ratio 0.978 | **NO ADVANCE / NO SOURCE INTEGRATION.** Registered gain, CI, and late-phase gates failed; timing gate passed. Temporary helper/test removed. Self-contained runner and all per-world results retained; no match seeds/default changes or strength inference. `AI_Vault/experiments/M1133_root_refill_order_closeout.md` and associated artifacts. |




| 2026-12-19 | Codex | M1132: selected depth-2 rack leave vs best legal static-equity alternative | 1,880 recorded play decisions; all legal root plays regenerated; local NWL23 KLV2; 40 matched clusters | Selected leave mean 2.384 control vs 1.679 depth2; paired Î” -0.735 (95% CI [-2.039,+0.613]). Static-equity top-action rate 85.3% vs 81.8%; mean static regret 0.537 vs 0.757. | **UNCERTAIN LEAVE GAP; SOURCE-BACKED SIMULATION APPROXIMATION FOUND.** EX-017 deliberately defers own root refill until after simulated opponent refill; actual `Game._play` refills immediately before turn handoff. This changes opponent refill inventory and our counter-rack. Next: register corrected refill-order local screen; no strength claim or default change from this posthoc diagnostic. `AI_Vault/experiments/M1132_selected_leave_closeout.md` and results. |




| 2026-12-19 | Codex | M1131: matched-cluster rack-intrinsic bingoability by bag phase | 1,893 public racks across M1126 control/depth2, 40 shared seed clusters; 10,000 paired-cluster bootstrap replicates | Early: control 17.0%, depth2 13.9%, paired Î” -3.47pp [95% CI -6.55,-0.44]. Overall: 15.7% vs 14.3%, Î” -1.45pp [-4.05,+1.24]. Middle/late intervals include zero. | **POSTHOC LEAD ONLY.** Early rack-bingoability association warrants checking whether selected plays leave weaker racks; not evidence of causal strength change or an adoption claim. Next: replay selected actions and legal alternatives to compare leave quality by phase. `AI_Vault/experiments/M1131_matched_rack_bingo_phase_closeout.md` and results. |




| 2026-12-19 | Codex | M1130: empty-board replay separates rack-intrinsic bingoability from board opportunity | 952 Mitsake public views in M1126 depth-2 arm; same rack tested on actual and empty board; no seeds | Win positions: rack bingoability 18.0%, actual-board opportunity 21.0%; loss positions: 9.7% and 11.8%. Board blocked 18.9% of rack-bingoable win views vs 31.7% of loss views. | **RACK + BOARD ASSOCIATIONS OBSERVED; CAUSALITY UNKNOWN.** Retrospective game-outcome strata. Rack-intrinsic rate has larger absolute gap; board constraints also correlate. Next: stratify by game phase and compare matched M1126 control/candidate clusters before selecting a tile-retention intervention. `AI_Vault/experiments/M1130_rack_vs_board_bingo_closeout.md` and results. |




| 2026-12-19 | Codex | M1129: legal bingo opportunity vs actual bingo selection in M1126 traces | 1,893 Mitsake decision-start views; legal plays regenerated from public rack/board, no games/seeds | Candidate wins: 111/529 positions with bingo (21.0%), selected 110; losses: 50/423 (11.8%), selected 49. Control conversion was 100% in both outcomes. In every position with a legal bingo it tied or beat top immediate score. | **SELECTION BOTTLENECK DISFAVORED.** Observed bingo gap primarily tracks how often positions offer a legal bingo, not repeated failure to take one. Outcome split is retrospective/confounded. Next diagnostic: empty-board replay of same racks to separate rack-intrinsic bingoability from board constraints. `AI_Vault/experiments/M1129_bingo_opportunity_closeout.md` and results JSON. |




| 2026-12-19 | Codex | M1128: draw-aware exchange action with sampled refill, intervening reply, and counter-play | 12 outcome-blind frozen public views from distinct M1126 clusters; 16 discovery + 32 held-out worlds/view | Exchange selected in 3/12, all early; reported held-out mean delta -0.978 (95% CI [-4.709,+2.519]); tile checks passed; 29.25 s | **RETIRED / RULE-INVALID.** Runner returned exchanged tiles before drawing replacements, contrary to `Game._exchange`. The original utility result has no decision-quality inference. Corrected screen M1173 retained the gates and used fresh worlds. `ai-vault-scrabble/AI_Vault/experiments/M1128_draw_aware_exchange_closeout.md`; correction `M1173_draw_exchange_rules_correction_closeout.md`. |




| 2026-12-19 | Codex | M1127: replay M1126 public states to measure current static exchange override coverage | 1,525 Mitsake bag>=7 play turns; 59 Quackle exchange contexts; no games/seeds | Existing static helper would exchange on 23/1,525 Mitsake plays (1.51%); on Quackle exchange racks, 21/59 counterfactual triggers | **DIAGNOSTIC COMPLETE / NO ENGINE CHANGE.** New M1126 traces provide exchange exposure absent from M1028 (0/12 fixtures), but static leave-only override remains sparse on Mitsake decisions and does not match exchange count consistently. No causal or strength claim. Next candidate: draw-aware exchange valuation including replacement-rack sampling and the opponent reply. `AI_Vault/experiments/M1127_static_exchange_opportunity_closeout.md`, results JSON and M1126 traces. |




| 2026-12-19 | Codex | M1126: uniform depth-2 rollout vs the six-root/four-trial depth-1 champion under equal Quackle cumulative clocks | 40 paired seed clusters; 80 games/arm; 3,818 legal replayed decisions; 60s/side/game | Candidate 44-0-36 vs control 43-0-37; paired MP delta **+0.0125** (cluster bootstrap 95% CI **[-0.1000,+0.1375]**); mean spread delta **+1.30** [-25.475,+28.4625] | **NO ADVANCE.** Integrity and independent paired audit passed. Candidate missed preregistered +0.025 MP and CI-lower>0 bars; spread uncertain. Depth 2 used 1.59x Mitsake charged wall (369.735s vs 232.129s); max decision 13.571s, max side-game 18.110s under 60s. Posthoc loss traces show Quackle 23.04 vs Mitsake 11.58 bingos/100 moves in candidate losses (not causal). No champion/default change. Seeds 20302171-20302210 consumed. `AI_Vault/experiments/M1126_quackle_depth2_closeout.md`, prereg, freeze, paired results, independent audit, posthoc action mix, progress and traces. |




| 2026-12-19 | Codex | M1125: one extra shared-rack trial per root under the fixed 1,200 ms decision clock | 8 archived public views; 512 paired worlds; 1,024 complete games | Paired match-point delta **+0.02246** (cluster bootstrap 95% CI **[+0.00195,+0.04980]**); spread **+3.58** [-1.17,+9.43]; search-wall geomean **0.8583x** | **NO ADVANCE / NO STRENGTH INFERENCE.** Integrity passed (512 unique pairs, 64/view, terminal games and trace digests). The positive W/D interval and nonnegative mean spread do not meet the preregistered +0.025 mean match-point bar; defaults stay unchanged and no external panel is authorized. No retuning on these clusters. Charged continuation wall was 1,503,303 ms control vs 1,520,913 ms treatment across 512 games/arm. Artifacts `AI_Vault/experiments/M1125_common_world_extra_trial_screen_closeout.md`, preregistration, frozen actions, result JSON, progress JSONL. |




| 2026-12-19 | Codex | M1124: direct native depth-one common opponent racks across roots | 8 M1115 public views; 6 roots Ã— 4 trials/arm; no holdout | n/a; bootstrap advancement gate impossible from action freeze | **STOP BEFORE HOLDOUT / NO STRENGTH INFERENCE.** Both arms completed 24 legal root evaluations/view. Common-world sampling changed 1/8 actions and reduced search wall geomean to 0.8104Ã— control (per-view range 0.354â€“1.325). Seven identical-action clusters must have zero paired outcome delta; with only one potentially changed cluster, bootstrap probability of an all-zero resample is (7/8)^8=0.3436, so the preregistered 95% lower CI cannot exceed zero. No full-game replay. Retain only as an uncommitted opt-in development candidate for a fresh equal-clock, extra-trial screen; default unchanged. Focused pytest 9 passed; Rust 177 passed, 4 ignored. `AI_Vault/experiments/M1124_depth1_native_common_racks_closeout.md`, preregistration, frozen actions, runner. |




| 2026-12-19 | Codex | M1123: common hidden racks across native depth-one root candidates reduce comparison noise at equal work | 8 archived M1099 views; 6 roots Ã— 4 trials/arm; no holdout worlds | n/a; sequential cost gate stopped before game rollouts | **NO ADVANCE / NO INTEGRATION.** Native paired-depth-one route was legal and completed all 24 evaluations/arm in every view; selected action changed 4/8. Search wall geometric mean ratio 1.3134 (maximum 3.3574), failing preregistered <=1.20 cost gate. Per protocol, no 64-world full-game holdout or strength inference. Reverted the generic depth2 dispatch/eligibility hunk; defaults unchanged. Focused repo-venv test set passed 8/8 before scoped revert. `AI_Vault/experiments/M1123_depth1_common_world_ranking_closeout.md`, preregistration, frozen actions, runner. |




| 2026-12-19 | Codex | M1107 timing-accounting correction: determine whether the recorded host overrun belongs to exact endgame search | n/a; source audit of four preserved positions | n/a; no new outcomes | **HOST TIMING INVALID FOR SOLVER ATTRIBUTION.** The M1107 timer encloses Python `deepcopy`/state application around native calls. Recorded 10.7â€“19.6s intervals include post-solver or pre-solver work; examples include 17.285s wall vs 0.86ms native and 15.995s vs 0.43ms. The closeout's host-overrun comparison is withdrawn; native solver telemetry and all frozen outcome results remain unchanged. No games, seeds, source changes, or promotion. Further latency claims need a clean production-path bracket. `AI_Vault/experiments/M1107_timing_accounting_correction.md`. |




| 2026-12-19 | Codex | M1122: schema aligned rollout leaf MLP using the actor's post-refill rack | 600 train games / 14,450 rows; 120 validation games / 2,902 rows; 200 held out games / 4,776 rows; local NWL23; fixed 1301-32-32-4 MLP | n/a; predictive screen only | **GATE FAILED / NO INTEGRATION.** Held out residual MAE 52.476 vs train-mean baseline 52.528 (0.10% gain; paired game bootstrap 95% CI for gain [-0.534,+0.646]); W/D/L log loss 0.7231 vs train class prior 0.7443 (2.86% gain; CI [-0.0066,+0.0436]). Both preregistered thresholds required >=5% gain and CI lower >0. 2,365 loss / 51 draw / 2,360 win rows; no strength inference or champion change. Artifacts `ai-vault-scrabble/AI_Vault/experiments/M1122_postrefill_leaf_value_closeout.md`, `M1122_postrefill_leaf_value_preregistration.md`, source freeze, partition data, model, fit and heldout result JSON. Stop this model family. |




| 2026-12-14 | Codex | M1102 / HO1: direct terminal W/D + spread model vs frozen linear baseline; paired action values on fresh independent worlds | M1102 train 1,464 rows / val 722; HO1 30 complete games, 15 seat-swapped clusters, 733 public decisions; six positions Ã—16 worlds; action-ranking latency median 1.001s, p95 2.039s | n/a; development holdout only | **SCREEN FAILED / NO INTEGRATION.** Fresh holdout MLP NLL improvement +0.0296 (cluster-bootstrap 95% CI [0.0040,0.0576]) passed; ECE 0.119, W/D Brier 0.3981 vs linear 0.3962, spread MAE 47.03 vs 40.50 failed. Counterfactual W/D delta -0.0260 (position-cluster CI [-0.1146,0.0521]); early -0.0469, mid -0.0313, late 0; failed positive W/D/no-negative phase gates. Action changed 4/6; holdout had no draws (370 wins/363 losses). Initial M1102 holdout remains opened/unusable; HO1 labels froze before analysis. A serialization recovery summarized the 96 already-complete paired rows without replay or tuning. No opt-in, matches, or default changes. `AI_Vault/experiments/M1102_local_outcome_value_closeout.md`, HO1 preregistration, integrity audit, analysis/recovery freezes and results. |




| 2026-12-14 | Codex | M1101: selective early depth-four challenger with an independent paired-W/D confidence guard vs champion | native release build passed; diagnostic pipeline 141.8s total, 7.7-15.4s/view (not production-turn latency) | n/a; no games | **SCREEN FAILED / BRANCH STOPPED.** On 12 M1094 cluster-disjoint public views, gate activated 0/12; held-out loss challenger gate means were -0.148/-0.391/-0.125, each lower CI <0. Champion retained all 6 held-out actions; W/D delta 0. No tuning, seeds, or match. Six-ply static-equity opponent reference is model-only. Focused M943 API compatibility test passed; full suite 1966 passed, 10 skipped, 3 unrelated failures (M1011, M1013, root seed lifecycle), no baseline replay. `AI_Vault/experiments/M1101_selective_early_depth4_closeout.md`. |




| 2026-12-14 | Codex | M1100: early-only native depth-four/W-D policy vs recorded M1099 early decisions using paired fresh public-unseen worlds | n/a; 18 views, 994.1 s total diagnostic; seedless route activation/fallback/parity passed | n/a; no games | **FROZEN SCREEN FAILED / NO GAME PANEL.** Held-out losses improved 0.0184 W/D points (cluster bootstrap 95% CI [0.0035,0.0332]), positive on 3/5; controls were -0.00156 ([-0.00938,0.00469]), missing the preregistered nonnegative gate. Action changed 11/18; no selected root was outside equity top six, suggesting admitted-root ranking rather than omission. Four-ply greedy outcomes are not calibrated full-game strength evidence. No seeds/default changes; M1099 and M1038 preserved. `AI_Vault/experiments/M1100_early_depth4_decision_reference_closeout.md` and prereg/freeze/preflight/progress/summary. |




| 2026-12-14 | Codex | M1089: stronger MAGPIE simulation depth/time improves playable strength against the current champion within the same cumulative clock | n/a; 7-ply/1.2s/3s exact, seedless early/mid/late/exact legality/provenance passed; panel charged wall 1488.300s vs 99.588s (14.945x) | 0.300 W/D (24-0-56), paired cluster bootstrap 95% CI [0.200,0.400], seed 1089; spread ?77.625 [?100.675,?54.687] | **NO PROMOTION / PROFILE STILL LOST.** 80/80 fresh games, 40 clusters; replay/privacy/clock audits passed, 0 forfeits, max side clock 25.414s. Raw reused runner summary?s M1088 label/seed1084 preserved; preregistered seed1089 recomputed from identical cluster records. Scope: tested profile only, not strongest available MAGPIE; CSW24 table on NWL23. `AI_Vault/experiments/M1089_magpie_deeper_search_closeout.md`, registered summary/audit/progress/prereg/profile preflight. |









| Timestamp | Agent | Hypothesis | Moves/Sec | Win Rate | Status |




| 2026-12-13 | Codex | M1071: distill native matched-world pairwise value gaps from replayable Mitsake decisions; compare learned ranking with static equity and archived budget96 on seed-cluster holdout | n/a; pairwise inference 0.162 ms mean / 0.201 ms p95 | n/a; no games | **RANKER REJECTED / TEACHER TOO NOISY.** Frozen 48 public roots over 24 clusters (14 development, 10 heldout); 355/800 development gaps remained significant after up to 64 worlds, and heldout gap signs agreed 391/528 (74.1%). On fresh 128-world heldout validation the model's utility delta was -3.07 vs equity (cluster CI [-5.54,-0.91]) and -3.00 vs budget96 ([-5.34,-1.07]); negative is worse. CPU inference is not the bottleneck; reliable labels/generalization are. No source integration, self-play or seeds. M1038 held. `M-1071_pairwise_distillation_closeout.md`, prereg/cohort/values/model/result/audit/preflight and runner. |




| 2026-12-13 | Codex | M1070: verify independent matched-world teacher reliability before local search distillation of replayed decisions | n/a; no trained inference path | n/a; no games | **TEACHER RELIABILITY GATE NOT MET / NO MODEL.** Split-half admitted-root winner agreed 3/7; pairwise preference agreed 223/295 (75.6%), median root-value correlation .796. M1069's disjoint six-view model changed 2 actions at 1.005 ms mean; paired checks conflicted (-5.40 loss, +2.10 control; both CIs cross zero). Existing outside-root sentinels lost 7/7, without exhaustive legal-move coverage. Available heldout teacher labels do not support a fair base-equity/budget96 model comparison, so no training, source change, self-play, or seed use. M1038 held. `M-1070_local_search_distillation_screen.md`. |




| 2026-12-13 | Codex | M1069: test whether board premium-frontier/bingo access explains M1062 action regret; fit a compact frontier reranker on M1062 and screen on disjoint M1065 views | n/a; feature cost 0.84-1.24 ms/decision | n/a; no clocked games | **NO REPEATABLE EXPOSURE SIGNAL / PROTOTYPE FAILED HOLDOUT GATE.** Existing adjacent-TW exposure has weak historical activation; EX-261 bingo extension already crushed and M-1036 gate invalid. M1062 matched worlds showed mixed premium/reply deltas; best M1062-only frontier coefficient -1.355. It changed 2/6 disjoint actions: mid-loss reference -5.40 [-14.43,3.37], mid-control +2.10 [-4.08,9.07]. No source change, seeds, or self-play. M1038 held. `M-1069_closeout.md`, legal counterfactual metrics, model freeze, disjoint screen/reference. |




| 2026-12-13 | Codex | M1068: compare existing spread and phase-conditioned `win_prob` on six fresh close-score M1062 views; check activation/calibration with paired terminal worlds | n/a (public decision screen) | 384 Greedy continuations: 243 W / 0 D / 141 L; policy action agreement 6/6, paired W/D delta 0 | **ACTIVATED / NO DECISION GAIN / NO CHANGE.** `win_prob` forecasts unsaturated on all 6 views; same legal action and same planned work (96/99 full trials, no fallbacks/cap hits). Forecast mean .653; decisive terminal win rate .633; Brier .185; mean per-position calibration gap .111. Outcome-stratified sample and Greedy continuation limit calibration interpretation; no draws, so tie behavior untested. No new seeds or clocked games; `empirical_win_prob` remains closed by EX-275/276 and M1019. M1038 held. `M-1068_closeout.md`, prereg/freeze, actions, terminal worlds/progress, profile/audit. |




| 2026-12-13 | Codex | M1066/1067: diagnose E4+S8 budget96 archived loss choices as root omission vs rollout ranking, then test fixed-work top-two reallocation on disjoint views | n/a (matched continuation diagnostics) | n/a (no games; model-based utility only) | **OMISSION UNSUPPORTED / RANKING NOISE LOCALIZED / REBALANCE NOT RETAINED.** Archived M1062 action admitted 7/7; outside-root equity/score sentinels lost to best admitted root on all 7 matched 32-world comparisons. One +183 clock-forfeit turn showed JAW over SAWING +13.7 utility (95% paired CI [4.26,23.45]); other candidate-loss regret intervals were inconclusive. On disjoint M1065 views, `depth2_trial_rebalance_top_k=2` changed 2/6 decisions at same planned work; reference improved one mid loss +14.23 [6.06,22.83] and regressed one late loss -9.07 [-17.83,-0.93], so prospective keep gate failed. No source/default change, no match seeds, M1038 held. `M-1066_closeout.md`, freezes, candidate manifest, matched-continuation JSONL, M1067 screen and paired-world artifact. |




| 2026-12-13 | Codex | M1063-1065: bound E4+S8 budget96 decisions to whole decision and remaining game-clock time after M1062 clock forfeit while ahead | n/a (7 frozen replay views; 2 action changes; no Moves/Sec court) | M1065 8-game candidate-vs-champion screen: 5-0-3, .625 points, 4 clusters; descriptive only, 0 forfeits | **CLOCK FEASIBILITY / CAUSAL EFFECT INCONCLUSIVE / NO DEFAULT CHANGE.** Static 1100 ms replay cap cut the M1062 forfeit-view call 3796?991 ms but reduced full/fallback trials 32/67?20/79; deadline action matched baseline there. Independent paired worlds showed one late alternative +10.96 units (18/24 higher) and one mid control -22.18 (18/24 lower), emphasizing quality cost. M1063 cold-opening pilot failed root activation; not invoked. M1064 one game completed but was not persisted due missing freeze git_head; seeds 20301571-74 retired/excluded. M1065 fresh 20301575-78: all 8 completed, 5-0-3, no forfeits, candidate deadline overrun 0, 86/86 multiroot, 8218 full/185 fallback trials, 9 cap hits; candidate charged wall 61.95 s vs champion 7.27 s. Four clusters do not establish gain, and M1065 lacked a direct budget96 baseline game arm. M1038 held. `M-1063_budget96_deadline_preregistration.md`, `M-1063_changed_action_matched_worlds.json`, `M-1065_closeout.md`, profile/audit/progress/prereg/freeze. |




| --- | --- | --- | --- | --- | --- |




| 2026-12-13 | Codex | M-1061/1062: equal cumulative game-clock local verification of E4+S8 budget96 vs production champion; M1061 stopped for telemetry overhead, M1062 reran on fresh seeds | M1061 stopped after 1 game (281.053 s wall, 10.203 s charged thinking); M1062 40 games, candidate/champion charged wall 290.628/49.663 s | **INTEGRITY PASS / LOCAL W/D INCONCLUSIVE / NO DEFAULT CHANGE.** M1061 20301527-20301546 retired; one row excluded. M1062 20 seat-swapped clusters 20301547-20301566: candidate 22-0-18, W/D rate .550, paired-cluster bootstrap 95% CI [.425,.675]; mean spread +3.41 (39 completed games), one candidate clock forfeit. Equal 15 s/side/game. Multi-root 452/452 eligible; 40/40 coverage, 948 legal applied actions, no hidden/future fields, 54 loss positions plus 3 ordinary non-loss controls. Candidate thinking wall 5.85x champion; serious-opponent advance not supported. M1038 held. `M-1061_closeout.md`, `M-1062_closeout.md`, audit/profile/progress/replay selection, prereg/freeze/pilot, runner. |




| 2026-12-13 | Codex | M-1058: broadened bounded win-first outcome screen on eight frozen disjoint M955 narrow-lead public views (empty bag, 7Ã¢â‚¬â€œ10 rack tiles) | n/a (prototype only; root proof 4/8 within 1.5 s; no match) | n/a (no strength evidence; 0 strict W/D action upgrades) | **FROZEN GATE FAILED / NO INTEGRATION / NO MATCH.** All 8 actions legal; fixed-action outcome proofs completed 7/8, with all seven comparable categories tied; 0 regressions. Root proofs completed 4/8 and agreed with action proof 4/4; four roots capped with legal fallback. Frozen gates required root 6/8, paired values 6/8, at least 2 strict upgrades, and no regressions. No seeds, defaults unchanged, M1038 held. `M-1058_closeout.md`, profile/progress, frozen positions, prereg, runner. |




| 2026-12-13 | Codex | M-1060: current native M595-style E4+S8 budget96 package vs production champion in five fresh seat-swapped NWL23 local self-play clusters | local only; 10 complete games; candidate search wall 62.739 s vs champion 8.835 s | candidate 9 W / 0 D / 1 L; 9/10 W/D points; mean spread +55.1; descriptive only | **LOCAL SCREEN COMPLETE / NO CLAIM OR SOURCE CHANGE.** All games legal/terminal; paired cluster spreads +80,+134,+3,+166,+168. Candidate used 10,520 full depth-2 trials, 46 fallback trials and 3 cap hits. Same 1200 ms per-decision maximum, but 7.10x realized search wall. The only loss (-143) lacks durable move/public-view trace, so no loss mechanism can be attributed. M1059's import-only launch failure retired its seeds 20301517-20301521; M1060 used fresh 20301522-20301526, no replacement/retry. M1038 held. `M-1059_closeout.md`, `M-1060_closeout.md`, prereg/freeze/profile/progress, runner. |




| 2026-12-13 | Codex | M-1057: bounded win-first bag-empty category proof (`spread>=1`, then `>=0`) vs exact spread and champion choices on six disjoint M951 public views | n/a (prototype only; proof median 38 ms, exact-root median among completions 936 ms; no match) | n/a (no strength evidence; no strict competitive W/D action upgrade) | **PROTOTYPE CORRECTNESS PASSED / NO CATEGORY ADVANCE / NO MATCH.** Win-first proof completed 5/6, all 3 competitive roots in 1.5Ã¢â‚¬â€œ38 ms; two controls proved loss in 625/3609 ms; one 10-tile losing control capped at 5029 ms with legal fallback. Completed exact-root categories agreed 3/3. Among comparable competitive actions, no W/D upgrade; regrets on two were 0/5 candidate vs 9/0 champion. Focused Rust W/D/L/pass/fallback/oracle tests, bridge pytest, release build passed. Defaults unchanged, no seeds; M1038 held. `M-1057_closeout.md`, profile/progress, frozen positions, prereg, runner. |




| 2026-12-13 | Codex | M-1056: shipped exact endgame threshold 10 vs champion threshold 6 on three untouched M951 public bag-empty states with 7Ã¢â‚¬â€œ10 combined rack tiles | n/a (bounded solver; no match) | n/a (position outcomes: first two remain win/loss; no strength inference) | **LOCAL DIAGNOSTIC COMPLETE / MATCH GATE FAILED.** Threshold-10 completed 2/3 within 5 s (125 ms/462 nodes; 1042 ms/7038 nodes), with exact margins +46 and -30; threshold-6 action margins +43 and -39 (regrets 3 and 9). At 9 tiles it hit the cap after 30,428 nodes / 5024 ms and returned a legal immediate-score fallback; candidate value unknown. Threshold-6 continuation exact in all 3 (third -74). No local match or seed reservation; M1038 untouched. No solver change. `M-1056_closeout.md`, profile/progress, frozen views, prereg, runner. |




| 2026-12-13 | Codex | M-1055: shipped exact endgame threshold 10 vs champion 6 on fresh reachable bag-empty states, after M-1054 paired-depth1 clock failure | n/a (fixture generation interrupted before selected positions) | n/a (no search comparison or match) | **INTERRUPTED / NO INFERENCE / NO MATCH.** Frozen NWL23 seed/turn cohort yielded no selected states before two fixture-generation attempts were stopped; the first used Greedy, then preregistration was amended before results to seeded RandomAgent. Existing synthetic threshold-10 regression passed, but real activation/clock remain unverified. No source change or seed reservation; M1038 untouched. `M-1055_closeout.md`, prereg, runner. |




| 2026-12-13 | Codex | M-1050Ã¢â‚¬â€œ1054: bounded depth-2 and paired depth-1 root work vs champion; separate paired-world action references | n/a (local public-position screen; no competitive metric) | n/a (depth-2 challenger reference deltas 0/-15.31/0; paired depth-1 after reserve 0/-2.97/0; intervals wide) | **DEPTH-2 NO QUALITY ADVANCE; PAIRED DEPTH-1 REVERTED.** Depth-2 worker package completed more trials but did not improve separate reference actions; mid cap overrun. Paired depth-1 candidate admitted six roots and completed equal rounds, but exceeded frozen 300 ms ceiling 1/3 positions; candidate removed. M1038 untouched. Next: profile existing higher-threshold exact endgame on fresh reachable public states before any local panel. `M-1050_profile.json`, `M-1052_profile.json`, `M-1053_profile.json`, `M-1054_profile.json`, `M-1054_closeout.md`. |




| 2026-12-13 | Codex | EX043: Trace M996 archived root-choice discrepancy to frozen M963 deadline path | n/a (archived-action replay; no competitive metric) | n/a (no strength inference) | **DIAGNOSTIC / HISTORICAL TREATMENT INVALIDATED.** Frozen M963 capped root collector returned stop after first legal play; caller ignored incomplete generation, reporting no interruption and treating one root as the complete list. Exact frozen source/config/chronology replay matched **98/98** archived actions; only **12/98** were in uncapped native top-six (**5/47** baseline, **7/51** candidate). The 4-vs-64 M996 outcomes do not test registered six-root treatment. Trace backend override metadata and regression test added to current checkout; focused tests **2 passed**. Current main search has no corresponding streaming callback path. Preserve consumed seeds and original outcomes; no rerun, match, clock work, or M1038 change. `EX043_m996_root_stream_discrepancy_closeout_20261213.md`, exact chronological replay and root admission audit. |




| 2026-12-13 | Codex | M-1036: opponent bingo-threat-max top-4 reply vs score | n/a (not executed; pre-refill rack predicate false for leaves <7; reversed comparator can select lower-score replies) | n/a (no valid profile or strength inference) | **RETIRED_STOP / NO INFERENCE / TREATMENT REMOVED.** Source audit found two correctness defects before execute; all fixtures **103610007Ã¢â‚¬â€œ103610117** retired. Liveness: stale `execute_started`, 0 positions; no runner process or logs. Removed only M-1036 engine opt-in/telemetry; unrelated dirty work preserved. Closeout `M-1036_closeout.md`; prereg and source selection retained; runner execute disabled. No official seeds/Macondo; **20301475** unchanged. |




| 2026-12-13 | Cursor | M-1035: opt-in `depth2_inner_eval=counter_score_min_top4` (min our score counter among opponent top-4 score replies) vs `score` on **fresh** serial **12Ãƒâ€”64 @ 6000 ms** court Ã¢â‚¬â€ M-1034 recovery cohort | n/a (wall geo **1.065**, worst **1.289**; CPU geo **1.063**; execute **~883 s**; cap-hit / unequal full trials on subset) | n/a (held-out spread regret reduction **0.0**; action change **0/12**; mechanism **12/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / SCOPED REVERT.** Fixtures **103510007Ã¢â‚¬â€œ103510117**; effect gates **fail**; work-integrity gate **fail**; cost gates **pass**. Scoped revert `counter_score_min_top4` hunks. `M-1035_profile.json`, closeout `M-1035_depth2_counter_score_min_top4_closeout.md`, prereg `M-1035_depth2_counter_score_min_top4_local_screen_preregistration.md`, logs `M-1035_execute_stdout.log`, runner `mitsake/scripts/m1035_depth2_counter_score_min_top4_local_screen.py`. pytest **3** pass (M-1035). **20301475** unchanged. No **103510xxx** / **103410xxx** retune. |




| 2026-12-13 | Cursor | M-1034: same `counter_score_min_top4` mechanism preregistered on **103410007Ã¢â‚¬â€œ103410117** | n/a (not valid; interrupted) | n/a (not valid; interrupted) | **CLOSED / INTERRUPTED_NO_INFERENCE / NO VALID PROFILE.** Execute interrupted after several minutes; **no** `M-1034_profile.json`; cohort **retired**; runner execute disabled. Closeout `M-1034_depth2_counter_score_min_top4_integrity_stop_closeout.md`. Not evidence for/against hypothesis; bounded completion **M-1035** only. |




| 2026-12-13 | Cursor | M-1033: existing `reply_eval=equity_softmax_phase_stream` (bag-phase softmax opponent replies) vs `max_score` on **fresh late-bag** serial **12Ãƒâ€”64 @ 6000 ms** court; not M-1029 `max_equity` / not inner/admission | n/a (wall geo **0.994**, worst **1.111**; CPU geo **0.997**; execute **~930 s**; cap-hit / unequal `depth2_trials_full` on subset) | n/a (held-out spread regret reduction **0.0**; action change **0/12**; mechanism **12/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE.** Fixtures **103310007Ã¢â‚¬â€œ103310117**; effect gates **fail**; work-integrity gate **fail**; cost gates **pass**. Phase-stream reply active but no root transfer. No engine revert (pre-existing opt-in). `M-1033_profile.json`, closeout `M-1033_depth2_phase_stream_reply_late_game_closeout.md`; prereg `M-1033_depth2_phase_stream_reply_late_game_local_screen_preregistration.md`; selection `M-1033_source_selection_analysis.md`. Runner `mitsake/scripts/m1033_depth2_phase_stream_reply_late_game_local_screen.py`; pytest **4** pass. **20301475** unchanged. No **103310xxx** retune. |




| 2026-12-13 | Cursor | M-1032: audit distinct root trial-allocation policies; if none, seedless root rank-error diagnostic (32-rack oracle, 8-sample bootstrap) on **12** truncated union roots | n/a (diagnostic wall **~49 s**; not Moves/Sec) | n/a (median bootstrap wrong-top-1 **0.7925**; first-8 wrong top-1 **9/12**; not games) | **CLOSED / AUDIT NO_DISTINCT_POLICY / DIAGNOSTIC GATES PASSED / NO ENGINE CHANGE.** Audit excludes EX-199, M-961 BAI, M-996, closed halving/UCB-V/PUCT, M-1030/31 admission. Fixtures **103210007Ã¢â‚¬â€œ103210117**; uncertainty activation **12/12**; margin-noise dominated **12/12**; disposition **AUTHORIZE_FUTURE_PREREG** (non-allocator mechanism only). `M-1032_source_allocation_audit.md`, `M-1032_diagnostic.json`, closeout `M-1032_closeout.md`. Runner `mitsake/scripts/m1032_root_trial_uncertainty_diagnostic.py`; pytest **1** pass. **20301475** unchanged. |




| 2026-12-13 | Cursor | M-1031: matched-cardinality near-score root admission `equity_score_union_near_score_top12` vs `equity_score_union_fixed12` (union truncated to 12) on fresh **12Ãƒâ€”64** court; fair work vs invalid M-1030 | n/a (wall geo **0.959**, worst **1.007**; **768** full trials/arm all positions; execute **~787 s**; root-id telemetry unwired) | n/a (held-out spread regret reduction **0.0**; action change **0/12**; support differs **4/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / REVERTED.** Fixtures **103110007Ã¢â‚¬â€œ103110117**; effect gates **fail**; support gate **fail**; cost gates **pass**. Near-score does not change actions vs fixed-12 control under equal work. Scoped revert ranking hunks; evidence `M-1031_profile.json`, closeout `M-1031_depth2_near_score_fixed12_cardinality_closeout.md`, prereg `M-1031_depth2_near_score_fixed12_cardinality_local_screen_preregistration.md`. Runner `mitsake/scripts/m1031_depth2_near_score_fixed12_cardinality_local_screen.py`. Pytest **1** pass validate-only. **20301475** unchanged. No **103110xxx** / **103010xxx** retune. |




| 2026-12-13 | Cursor | M-1030: root admission `equity_score_union_near_score_top12` (18-play score discovery, Ã‚Â±15 band, fixed 12 roots) vs `equity_score_union` on serial **12Ãƒâ€”64** spread court; not inner/reply/belief/clock | n/a (wall geo **0.734**, worst **1.010**; integrity: control union width **12Ã¢â‚¬â€œ18** vs treatment **12**; execute **~980 s**; unequal-work screen) | n/a (held-out spread regret reduction **0.0**; action change **0/12**; support activation **11/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / REVERTED.** Fixtures **103010007Ã¢â‚¬â€œ103010117**; effect gates **fail** (action **0/12**, regret **0.0**); support gate **pass**; equal-work gate **fail**. Diagnostic: tactical-band omissions present but no root transfer. Scoped revert ranking hunks; evidence `M-1030_profile.json`, closeout `M-1030_depth2_near_score_top12_closeout.md`, prereg `M-1030_depth2_near_score_top12_local_screen_preregistration.md`. Runner `mitsake/scripts/m1030_depth2_near_score_top12_local_screen.py`. **20301475** unchanged. No **103010xxx** retune. |




| 2026-12-13 | Cursor | M-1029: depth-2 opponent reply modeling Ã¢â‚¬â€ `reply_eval=max_equity` (KLV equity-best reply ply) vs true `max_score` reply (`opponent_reply_max_score` wiring) on serial **12Ãƒâ€”64** spread court; not `depth2_inner_eval` / exchange posterior | n/a (wall geo **0.991**, worst **1.292**; CPU geo **0.994**; execute **~1053 s**; not Moves/Sec) | n/a (held-out spread regret reduction **Ã¢Ë†â€™1.292**; action change **1/12**; mechanism **12/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / REVERTED.** Fixtures **102910007Ã¢â‚¬â€œ102910117**; **768** sims/arm; activation **12/12**; effect gates **fail** (action **1/12**, regret **Ã¢Ë†â€™1.292**); cost gates **pass**. Scoped revert of opt-in reply wiring. `M-1029_profile.json`, closeout `M-1029_depth2_reply_eval_max_equity_closeout.md`; prereg `M-1029_depth2_reply_eval_max_equity_local_screen_preregistration.md`. Pytest **3** pass, **1** skip. **20301475** unchanged. No **102910xxx** retune. |




| 2026-12-13 | Cursor | M-1028: fixed **12**-seed greedy **12**-ply warm-up feasibility for opponent **exchange-last** public states (bag/rack-delta classifier only; no SearchAgent) Ã¢â‚¬â€ gates whether `exchange_count_observed_play_posterior` cohort is viable | n/a (feasibility wall **~49 s**; `GreedyAgent` warm-up only; not Moves/Sec) | n/a (not games; not Macondo) | **CLOSED / FEASIBILITY_GATES_FAILED (G4) / NO ENGINE CHANGE.** Fixtures **102820007Ã¢â‚¬â€œ102820117**; final opponent transition exchange **0/12** (req **Ã¢â€°Â¥3**); warmup exchange **0/12**; integrity **12/12** classifiable; bag Ã¢â€°Â¥7 **12/12**. Prior unregistered broad seedÃƒâ€”warm-up scan **INTERRUPTED_INCOMPLETE** Ã¢â‚¬â€ preserved, not rerun. `M-1028_diagnostic.json`, `M-1028_closeout.md`, prereg `M-1028_exchange_cohort_feasibility_preregistration.md`. Pytest **4** pass. **20301475** unchanged. |




| 2026-12-13 | Cursor | M-1027: seedless audit of opponent play/exchange grounding for rack inference (reference `draw_conditioned` vs uniform root); no new treatment Ã¢â‚¬â€ exchange turns unmodeled in production posteriors | n/a (diagnostic wall **~188 s**; 12 positions Ãƒâ€” 2 root chooses; not Moves/Sec) | n/a (root action change **1/12** uniform vs draw-conditioned with belief wiring; not Macondo) | **CLOSED / DIAGNOSTIC GATES_FAILED (G4) / NO ENGINE CHANGE.** Fixtures **102710007Ã¢â‚¬â€œ102710117**; play-last **12/12**; warmup exchange **0/12** (G4 fail); offline posterior updated **12/12**. Follow-on M-1028 fixed-cohort feasibility also **failed** G4 Ã¢â‚¬â€ exchange posterior deferred. `M-1027_diagnostic.json`, `M-1027_closeout.md`, `M-1027_source_selection_analysis.md`. Pytest **4** pass. **20301475** unchanged. |




| 2026-12-13 | Cursor | M-1026: existing `search_clock_policy=move_stability` (EX-277 stability rounds) vs `flat` on fresh serial **12Ãƒâ€”64 @ 6000 ms** midbag court Ã¢â‚¬â€ root trial scheduler distinct from M-1022Ã¢â‚¬â€œM-1025 inner-eval family | n/a (wall geo **0.654**, worst **0.885**; CPU geo **0.652**; not Moves/Sec) | n/a (held-out spread proxy regret reduction **Ã¢Ë†â€™0.030**; action change **1/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE.** Fixtures **102610007Ã¢â‚¬â€œ102610117**; scheduling activation **12/12**; effect gates **fail** (action **1/12**, regret **Ã¢Ë†â€™0.030**); control work gate **fail** (3/12 cap_hit); cost gates **pass**. No engine hunks. `M-1026_profile.json`, closeout `M-1026_move_stability_local_screen_closeout.md`; prereg `M-1026_move_stability_local_screen_preregistration.md`; selection `M-1026_source_selection_analysis.md`. Focused pytest **4** pass. No official seeds (**20301475** unchanged). Do not retune **102610xxx**. |




| 2026-12-13 | Cursor | M-1025: existing `depth2_inner_eval=static_equity` (static-equity inner ply + opponent rack charge on both simulation plies) vs `score` on fresh serial **12Ãƒâ€”64** midbag court Ã¢â‚¬â€ full inner eval distinct from M-1018 reply-only, M-1023 charge-only, and closed top-4 reply family | n/a (wall geo **1.197**, worst **1.312**; CPU geo **1.192**; not Moves/Sec) | n/a (held-out spread proxy regret reduction **Ã¢Ë†â€™1.506**; action change **1/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE.** Fixtures **102510007Ã¢â‚¬â€œ102510117**; **768** sims/arm; mechanism means differ **12/12**; effect gates **fail** (action **1/12**, regret **Ã¢Ë†â€™1.506**); cost gates **pass**. No new engine hunks. `M-1025_profile.json`, closeout `M-1025_depth2_static_equity_closeout.md`; prereg `M-1025_depth2_static_equity_local_screen_preregistration.md`. Focused pytest **4** pass. No official seeds (**20301475** unchanged). Do not retune **102510xxx**. |




| 2026-12-13 | Cursor | M-1024: opt-in `depth2_inner_eval=own_leave_max_top4` (max KLV leave among own top-4 score response plies; opponent reply max-score) vs `score` on fresh serial **12Ãƒâ€”64** midbag court Ã¢â‚¬â€ own-ply rack conditioning distinct from M-1012 `opp_leave_min_top4` and closed opponent spread-min family | n/a (wall geo **0.987**, worst **1.022**; CPU geo **0.985**; not Moves/Sec) | n/a (held-out spread proxy regret reduction **+0.275**; action change **1/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / REVERTED.** Fixtures **102410007Ã¢â‚¬â€œ102410117**; **768** sims/arm; activation **12/12**; effect gate **fail** (action **1/12**, req **Ã¢â€°Â¥3**); regret gate **pass**; cost gates **pass**. Engine hunks scoped-reverted post-screen. `M-1024_profile.json`, closeout `M-1024_depth2_own_leave_max_top4_closeout.md`; prereg `M-1024_depth2_own_leave_max_top4_local_screen_preregistration.md`; selection `M-1024_source_selection_analysis.md`. Focused pytest **3** pass pre-execute. No official seeds (**20301475** unchanged). Do not retune **102410xxx**. |




| 2026-12-13 | Cursor | M-1023: existing `depth2_inner_eval=equity_charge` (opponent retained-leave in trial spread; max-score plies) vs `score` on fresh serial **12Ãƒâ€”64** midbag court Ã¢â‚¬â€ distinct from M-1018 static-equity reply and closed top-4 reply family | n/a (wall geo **0.989**, worst **1.080**; CPU geo **0.994**; not Moves/Sec) | n/a (held-out spread proxy regret reduction **0.0**; action change **0/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE.** Fixtures **102310007Ã¢â‚¬â€œ102310117**; **768** sims/arm; effect gates **fail** (action **0/12**, regret **0.0**); cost gates **pass**. No new engine hunks (production opt-in only). `M-1023_profile.json`, closeout `M-1023_depth2_equity_charge_closeout.md`; prereg `M-1023_depth2_equity_charge_local_screen_preregistration.md`. Focused pytest **3** pass. No official seeds (**20301475** unchanged). Do not retune **102310xxx**. |




| 2026-12-13 | Cursor | M-1022: opt-in `depth2_inner_eval=spread_min_top4` (top-4 score replies, min spread proxy w/ max-score counter) vs `score` on fresh 12Ãƒâ€”64 court after M-1021 authorization | n/a (wall geo **1.188**, worst **1.334**; CPU geo **1.185**; not Moves/Sec) | n/a (held-out spread proxy **+0.752** regret reduction; action change **1/12**; not Macondo) | **CLOSED / GATES_FAILED / NO ADVANCE / REVERTED.** Fixtures **102210007Ã¢â‚¬â€œ102210117**; **768** sims/arm; treatment activation **12/12**; preregistered effect gate **fail** (action **1/12**, req **Ã¢â€°Â¥3**); control-zero gate **fail** on first run (runner delta vs native per-choose reset Ã¢â‚¬â€ descriptive only). Engine hunks scoped-reverted. `M-1022_profile.json`, closeout `M-1022_depth2_spread_min_top4_closeout.md`; prereg `M-1022_depth2_spread_min_top4_local_screen_preregistration.md`. Focused pytest **3** pass. No official seeds (**20301475** unchanged). |




| 2026-12-13 | Cursor | M-1021: on midbag fixtures, pessimistic spread-min among opponent top-4 **score** replies differs often from max-score reply (bounds future `spread_min_top4` opt-in) | n/a (diagnostic enumerate **~1031 s**; not Moves/Sec) | n/a (spread proxy only; not games) | **CLOSED / DIAGNOSTIC GATES PASSED / NO ENGINE CHANGE.** No distinct opt-in authorized after exclusion audit (`M-1021_source_selection_analysis.md`). Fixtures **102110xxx**; reply-change potential **12/12** (req **Ã¢â€°Â¥6**); median proxy gap **5.343** (req **Ã¢â€°Â¥0.5**). **AUTHORIZE_FUTURE_OPT_IN_PREREG** Ã¢â‚¬â€ separate implementation screen; not M-1011 **101110xxx** rerun. Pytest **3** pass validate-only. `M-1021_diagnostic.json`, `M-1021_closeout.md`. |




| 2026-12-13 | Cursor | M-1020: existing `search_depth2_symmetric_root_support` transpose-orbit dedup on **new** serial **12Ãƒâ€”64 @ 1200 ms** court vs **M-951Ã¢â‚¬â€œM-959/EX-182** 12Ãƒâ€”8 @ 6000 ms; **zero-ply opening** fixtures | n/a (root wall geo **0.960**, worst **1.090**; not Moves/Sec) | n/a (held-out 32-rack spread proxy **0.0** regret reduction; not Macondo) | **NO ADVANCE / GATES_FAILED / REVERTED (M-1020 court wiring only).** Same dedup **primitive**, new clock court. Fixtures **102010007Ã¢â‚¬â€œ102010117** (prereg revision: empty board 12/12). Activation **12/12** symmetric + **12/12** orbits removed; action change **0/12** (req **Ã¢â€°Â¥3**); regret gate **fail**. Focused pytest **8** pass pre-execute (incl. activation smoke). Closeout `M-1020_depth2_symmetric_root_12x64_closeout.md`; profile `M-1020_profile.json`. No **102010xxx** retune. |




| 2026-12-13 | Cursor | M-1019: existing `depth2_objective=empirical_win_prob` vs `spread` on seedless 12Ãƒâ€”64 local spread court | n/a (not valid; interrupted) | n/a (not valid; interrupted) | **CLOSED / DUPLICATE / INTEGRITY STOP / NO INFERENCE.** Same mechanism as **EX-275** (12Ãƒâ€”64 confirm ambiguous, paired mean **+29.65**, CI **[Ã¢Ë†â€™25.21, +84.51]**, compute mismatch **+12.85%**, no promotion) and **EX-276** (empirical objective + bingo-stratified racks). Execute interrupted after duplicate audit; **no** `M-1019_profile.json`; fixtures **101910007Ã¢â‚¬â€œ101910117** retired; no official seeds; no engine change. Prereg/runner/tests retained. Closeout `M-1019_duplicate_integrity_stop_closeout.md`. Exclude `empirical_win_prob` retunes unless materially new prereg. |




| 2026-12-13 | Cursor | M-1018: opt-in `depth2_inner_eval=static_equity_reply` (static-equity opponent reply ply only; max-score own response; no horizon charge) vs `score` on fresh 12Ãƒâ€”64 local spread court | n/a (wall geo **1.080**, worst **1.166**; CPU geo **1.084**; not Moves/Sec) | n/a (held-out spread proxy **+0.415** regret reduction; not Macondo) | **NO ADVANCE / GATES_FAILED / REVERTED.** Fixtures **101810007Ã¢â‚¬â€œ101810117**; **768** sims/arm; mechanism active **2/12** (req **Ã¢â€°Â¥6**); action change **2/12** (req **Ã¢â€°Â¥3**); regret gate **pass**; cost gates **pass**. Scoped revert of `static_equity_reply` hunks. Artifacts `M-1018_depth2_static_equity_reply_local_screen_preregistration.md`, `M-1018_profile.json` / `.md`, closeout `M-1018_depth2_static_equity_reply_closeout.md`. No official seeds; no default/commit. |




| 2026-12-13 | Cursor | M-1017: retained M-1016 `search_depth2_parallel_inner_movegen` vs frozen baseline on Macondo v0.13.8 `macondo-level5-prob`, depth-2 12Ãƒâ€”64 @ 1200 ms | n/a (Mitsake game-total decision wall cluster means **13.80 s** control vs **14.40 s** treatment; paired ÃŽâ€ **+0.60 s**, 95% CI **[Ã¢Ë†â€™0.03, +1.22]** s; process-CPU **unavailable**) | n/a (80 games/arm W-D-L control **49-0-31**, treatment **56-0-24**; not confirmatory win rate) | **PRIMARY FAIL / INTEGRITY PASS / NO MACONDO COMPETITIVE-SUPPORT CLAIM.** Seeds **20301435Ã¢â‚¬â€œ20301474** **CONSUMED**; 80/80 games/arm; cap hits **839**/**892**. Cluster spread ÃŽâ€ **+11.91**, 95% CI **[Ã¢Ë†â€™13.75, +37.58]** (n=40); bar Ã¢â€°Â¥+8 with CI lower >0 **fail** (CI includes 0). Treatment absolute vs Macondo **+35.9**, CI lower **+16.96** (descriptive). Pre-invoke Rust eligibility extended to **1200 ms** cap for panel (not strength evidence). `M-1017_analysis.json`, closeout `M-1017_closeout.md`. M-1016 opt-in retain; no default/commit. |




| 2026-12-13 | Cursor | M-1016: parallel inner lane `generate_plays_best` in serial depth-2 trials (`search_depth2_parallel_inner_movegen`) | n/a (wall geo **0.6164**, 95% CI **[0.5816, 0.6588]**; CPU geo **1.6078**; not Moves/Sec) | n/a (held-out **101710xxx**; parity only) | **GATES_PASSED / RETAIN OPT-IN.** **12/12** action match; **768** sims/arm; worst wall **0.7903**. Focused pytest **4** pass. Mechanism **retained** in `movegen.rs` / `search.rs` / agents bridge. Closeout `M-1016_depth2_parallel_inner_movegen_closeout.md`; prereg `M-1016_depth2_parallel_inner_movegen_local_screen_preregistration.md`; `M-1016_performance.json`. External **M-1017** primary fail (see row above). Not default/commit. |




| 2025-10-30 | Cursor | **EX-232:** `search_incremental_cross_masks` vs full cross-mask rebuild in depth-2 Macondo court | n/a | Confirm mean spread **Ã¢Ë†â€™2.35** (95% CI **Ã¢Ë†â€™44.00, +39.30**); score rate **0.50** (10Ã¢â‚¬â€œ10) | **AMBIGUOUS CONFIRM; NO RUNG ADVANCEMENT** (`EX-232_incremental_crossmask_results.md`). **Closed for follow-on local performance routes** Ã¢â‚¬â€ not M-1016+ `incremental_cross_masks` retune. |




| 2026-12-13 | Cursor | M-1015: stage hotspot Ã¢â€ â€™ `search_depth2_reuse_cross_mask_buffer` on serial 12Ãƒâ€”64 depth-2 | n/a (wall geo **0.994**, 95% CI **[0.976, 1.008]**; CPU geo **0.996**) | n/a (held-out 12; parity only) | **GATES_FAILED / REVERTED.** Profile hotspot `trial_body` (median share **0.98**); **inner_movegen ~0.94**; cross_mask **0.01**. Held-out: **12/12** action match, **768** sims/arm; speed gates fail. Mechanism hunks scoped-reverted; artifacts `M-1015_profile.json`, `M-1015_performance.json`, closeout `M-1015_depth2_stage_hotspot_performance_closeout.md`. Not strength/Macondo. **Route note:** `incremental_cross_masks` excluded (**EX-232**). |




| 2026-12-13 | Cursor | M-1014: depth-2 KLV2 `leave_weighted_rack_sample=0.25` vs `0.0` on seedless 12Ãƒâ€”64 spread court | n/a (not invoked) | n/a | **CLOSED / DUPLICATE OF EX-200.** Same mechanism as **EX-200** (`search_leave_weighted_rack_sample=0.25`); confirm 10g mean spread **Ã¢Ë†â€™43.2**, **crushed** / no promotion; **EX-203** at 0.35 not confirmed. No profile, no official seeds, no `--execute`. Unrun runner/tests removed. `M-1014_depth2_leave_weighted_rack_sample_closeout.md`; prereg status appendix. |




| 2026-12-13 | Cursor | M-1013: depth-2 `static_equity` vs `score` local 12Ãƒâ€”64 spread court | n/a (not measured) | n/a | **INTEGRITY STOP / NO INFERENCE.** Unauthorized pre-execute `SearchAgent.choose` probe on fixtures **101310007Ã¢â‚¬â€œ101310117** before registered execute; no `M-1013_profile.json`; cohort **101310xxx** retired. No official seeds; no engine behavior change. Closeout `M-1013_depth2_static_equity_integrity_stop_closeout.md`; prereg/runner/tests provenance only. |




| 2026-12-13 | Cursor | M-1012: depth-2 inner `opp_leave_min_top4` vs `score` on fresh 12Ãƒâ€”64 spread court | n/a (wall geo **1.001**, worst **1.215**; not Moves/Sec) | n/a (12 local positions) | **NO ADVANCE / GATES_FAILED.** Fixed work **768**/arm; action change **1/12** (req **Ã¢â€°Â¥3**); mean held-out regret reduction **+0.831** (req **Ã¢â€°Â¥0.25**) **pass**; control activation gate **fail** (delta instrumentation; see closeout). Mechanism scoped-reverted. Artifacts `M-1012_depth2_opp_leave_min_top4_local_screen_preregistration.md`, `M-1012_profile.json`, closeout `M-1012_depth2_opp_leave_min_top4_closeout.md`. |




| 2026-12-13 | Cursor | M-1011: depth-2 inner `spread_min_top4` vs `score` on 12Ãƒâ€”64 spread court | n/a (profile metrics descriptive only) | n/a | **INTEGRITY FAIL / NO INFERENCE.** `M-1011_profile.json`: `control_spread_min_zero_all_positions=false` Ã¢â‚¬â€ cumulative `last_spread_min_top4_activation_count` not differenced per `choose()`; interrupted duplicate execute. Mechanism reverted; artifacts retained. Closeout `M-1011_depth2_spread_min_top4_closeout.md`. |




| 2026-12-13 | Cursor | M-1010: depth-2 `bingo_quiescence_extension` on seedless 12Ãƒâ€”64 local spread court vs control | n/a (not measured) | n/a (not measured) | **CLOSED / INTERRUPTED BEFORE RESULT / DUPLICATE OF EX-231.** Same existing `should_extend_bingo_line` mechanism as **EX-231** (confirm mean **Ã¢Ë†â€™34.35**, 95% CI **[Ã¢Ë†â€™78.40, +9.70]**, ambiguous / no promotion). No `M-1010_profile.json`; no official seeds; no outcome inference. Unrun runner/tests removed. `M-1010_depth2_bingo_quiescence_closeout.md`; prereg status appendix. |




| 2026-12-13 | Cursor | M-1009: depth-2 `depth2_trial_rebalance_top_k=4` vs uniform on 12Ãƒâ€”64 local spread court | n/a (not invoked) | n/a | **CLOSED / DUPLICATE BEFORE INVOCATION.** Repeats falsified **EX-199** top-4 inverse-gap trial reallocation (5g mean spread **Ã¢Ë†â€™59.6**, 95% CI **Ã¢Ë†â€™114.1, Ã¢Ë†â€™5.1**); historical plan forbids M-199/EX-199 repeat. No profile, no official seeds, no `--execute`. Unrun runner/tests removed. `M-1009_selection_stop_closeout.md`; prereg status appendix. |




| 2026-12-13 | Cursor | M-1008: retained M-1005 `pair_trial_samples` + `search_native_partial_opponent_rack` vs control on Macondo v0.13.8 `macondo-level5-prob`, depth-2 12Ãƒâ€”64 @ 1200 ms | n/a (Mitsake game-total decision wall cluster means **14.16 s** control vs **22.40 s** treatment; ÃŽâ€ **+8.24 s**, 95% CI **[Ã¢Ë†â€™7.87, +24.34]**; no process-CPU/Macondo wall in JSON) | n/a (80 games/arm W-D-L; not confirmatory win rate) | **PRIMARY FAIL / INTEGRITY PASS / NO MACONDO SUPPORT FOR M-1005 OVER CONTROL.** Seeds **20301395Ã¢â‚¬â€œ20301434** **CONSUMED**; 80/80 games/arm; **847**/**849** depth-2 cap hits. Cluster spread ÃŽâ€ **Ã¢Ë†â€™6.96**, 95% CI **[Ã¢Ë†â€™27.91, +13.98]** (n=40); bar Ã¢â€°Â¥+8 with CI lower >0 **fail**. Treatment absolute vs Macondo **+40.0**, CI lower **+21.25** (descriptive only). Control mean spread **+46.96**. `M-1008_analysis.json` / `.md`, closeout `M-1008_closeout.md`. No default/commit. |




| 2026-12-13 | Cursor | M-1007: depth-2 inner `threat_min_top4` (opponent picks min our-response-equity among top-4 score replies) vs `score` on fresh 12Ãƒâ€”64 spread court | n/a (wall geo **1.174**, worst **1.367**; CPU geo **1.174**; not Moves/Sec) | n/a (12 local positions; held-out spread proxy; no games) | **NO ADVANCE / GATES_FAILED.** Fixed work **768**/arm; activation **12/12**; action change **2/12** (req **Ã¢â€°Â¥3**) **fail**; mean held-out regret reduction **+1.170** (req **Ã¢â€°Â¥0.25**) **pass**; cost gates **pass**. Mechanism scoped-reverted; runner/tests/profile retained. Focused pytest **4** pass (profile artifact gate). Not Macondo/default. Artifacts `experiments/M-1007_depth2_threat_min_top4_local_screen_preregistration.md`, `M-1007_profile.json` / `.md`, closeout `M-1007_depth2_threat_min_top4_closeout.md`. |




| 2026-12-13 | Cursor | M-1006: depth-2 inner `score_exch` vs `score` on fresh 12Ãƒâ€”64 spread court with held-out spread regret | n/a (wall geo **1.019**, worst **1.142**; CPU geo **1.021**; not Moves/Sec) | n/a (12 local positions; held-out spread proxy; no games) | **NO ADVANCE / GATES_FAILED.** Fixed work **768**/arm; activation **12/12**; action change **3/12**; mean held-out regret reduction **Ã¢Ë†â€™0.951** (req **Ã¢â€°Â¥0.25**) **fail**; cost gates **pass**. M-1006 activation-counter hunks scoped-reverted; runner/tests/profile retained. Focused pytest **7** pass; Rust inner_exchange **3** pass. Not Macondo/default. Artifacts `experiments/M-1006_depth2_score_exch_local_screen_preregistration.md`, `M-1006_profile.json` / `.md`, closeout `M-1006_depth2_score_exch_closeout.md`. |




| 2026-12-13 | Codex/Cursor | M-1005: native partial opponent-rack draw + common random numbers vs independent full shuffle, serial 12x64 | n/a (wall geo 0.8734, worst 1.0322; CPU geo 0.8707) | n/a (12 local positions, held-out depth-2 spread regret; no games) | GATES_PASSED / RETAIN OPT-IN. Fixed work 768/arm, zero fallback/cap; action change 3/12; held-out regret reduction +0.535; full pytest retain gate 1856 passed, 3 skipped, 0 failed. First full run found two failures; fixed bridge positional ordering and consolidated stale TASK seed pointers, focused nodes passed, reran full suite green (836 s). Local screen only; no Macondo/champion claim. Artifacts `experiments/M-1005_native_partial_crn_rack_pairs_local_screen_preregistration.md`, `M-1005_profile.json` / `.md`, closeout `M-1005_native_partial_crn_rack_pairs_closeout.md`.




| 2026-12-13 | Cursor | M-1004: extend serial antithetic opponent-rack pairs to EX-256 12Ãƒâ€”64 vs independent rack sampling | n/a (wall geo **0.9813**, worst **1.0755**; CPU geo **0.9786**; not Moves/Sec) | n/a (12 local positions; held-out spread proxy; no games) | **NO ADVANCE / GATES_FAILED.** Fixed work **768** simulations/arm; no cap hit/fallback. Action change **3/12**; mean held-out spread regret reduction **Ã¢Ë†â€™2.35** (req **Ã¢â€°Â¥0.25**) **fail**. Wall gates **pass**. M-1004 eligibility hunks scoped-reverted; runner/tests/profile retained. Artifacts `experiments/M-1004_depth2_antithetic_rack_pairs_local_screen_preregistration.md`, `M-1004_profile.json` / `.md`, closeout `M-1004_depth2_antithetic_rack_pairs_closeout.md`. Focused pytest **5** pass. No strength/default. |




| 2026-12-13 | Codex/Cursor | M-1003: depth-2 `equity_select` own-response split vs `score`, fresh midbag fixtures | n/a (wall geo 0.9894, worst 1.1273; root CPU geo 0.9860) | n/a (12 local positions; no games) | NO ADVANCE / GATES FAILED. Focused M-1003/M-220 nodes passed; profile-only node skipped before profile existed; validate-only passed; legal/repeatable actions; 768 simulations per arm. Action change 1/12; regret reduction 0.00 (gate >=0.25); full-trial counts matched 3/12 only, limiting matched-work interpretation. Scoped-reverted source hunk. Prereg/profile/closeout: `experiments/M-1003_depth2_equity_select_local_screen_preregistration.md`, `M-1003_profile.json` / `.md`, `M-1003_depth2_equity_select_closeout.md`. No strength/default claim. |




| 2026-12-13 | Cursor | M-1002: per-worker movegen board-context cache on parallel EX-182 12Ãƒâ€”8 legacy depth-2 court | n/a (median-of-medians wall ratio **1.0099**; p90 rel **+4.07%**; not Moves/Sec) | n/a (96/96 local parity pairs; no games) | **NOT_SUPPORTED / GATES_FAILED.** Parity **pass**; speed median gate **fail**; p90 gate **pass**. Root actions unchanged all pairs. Opt-in wiring reverted post-screen. `experiments/M-1002_profile.json`; prereg `experiments/M-1002_parallel_trial_movegen_context_cache_preregistration.md`; closeout `experiments/M-1002_parallel_trial_movegen_cache_closeout.md`. Focused pytest **3** pass. |




| 2026-12-13 | Cursor | M-1001: depth-2 `depth2_objective=imm_backup` vs `spread` on fresh midbag fixtures (EX-256 court 12Ãƒâ€”64) after costly-game telemetry | n/a (root wall geo **1.2802**, worst **2.5019**; not Moves/Sec) | n/a (12 local positions; no Macondo) | **NO ADVANCE / GATES_FAILED.** Correctness/repeatability **pass**; `imm_backup_active` **12/12**; action change **2/12** (req **Ã¢â€°Â¥3**); wall geo **1.2802** (req **Ã¢â€°Â¤1.35**) **pass**; worst **2.5019** (req **Ã¢â€°Â¤2.0**) **fail**. No engine change retained (machinery pre-existing). Not strength/default. Artifacts `experiments/M-1001_profile.json` / `M-1001_profile.md`; prereg `experiments/M-1001_depth2_imm_backup_local_screen_preregistration.md`. Focused pytest **6** pass. |




| 2026-12-13 | Cursor | M-1000: paired Macondo depth-2 inner `score_exch` vs `score` at matched 10 s ceilings after M-999 integrity stop | n/a | n/a | **INTEGRITY STOP / NO STRENGTH INFERENCE.** Block **20301295Ã¢â‚¬â€œ20301394** **INVOKED_RETIRED**; baseline exit **1**; candidate not started; no `M-1000_results.json`. Wrapper: Macondo `context_error` at decision **0** = **`context deadline exceeded`**; helper trace **11** records all `returncode=0`, `timed_out=false`. Closeout `experiments/M-1000_phase2_integrity_stop.md`; audit `M-1000_integrity_audit.json` / `M-1000_process_status.json`. No retry. |




| 2026-12-13 | Cursor | M-999: repeat M-998 phase-2 paired Macondo depth-2 `score_exch` vs `score` (5 s court); corrected PYTHONPATH | n/a | n/a | **INTEGRITY STOP / NO STRENGTH INFERENCE.** Block **20301195Ã¢â‚¬â€œ20301294** **INVOKED_RETIRED**; baseline exit **1** during first game (nonempty Macondo `context_error` at decision 0); helper trace **11** rc=0; candidate not started; no results/analysis. Closeout `experiments/M-999_phase2_integrity_stop.md`. Not spread FAIL/PASS. |




| 2026-12-13 | Cursor | M-998 phase 2: paired Macondo depth-2 inner `score_exch` vs `score` (phase 1 local gates had passed) | n/a | n/a | **PHASE 2 INTEGRITY STOP / NO STRENGTH INFERENCE.** Block **20301095Ã¢â‚¬â€œ20301194** **INVOKED_RETIRED**; baseline arm exit **1** before first game (`PYTHONPATH` lacked `isolated_native_site`); candidate not started; audit `M-998_integrity_audit.json`; closeout `M-998_phase2_integrity_stop.md`. Phase 1 local screen remains eligibility-only evidence for M-999. |




| 2026-12-12 | Cursor | M-998: opt-in depth-2 `depth2_inner_eval=score_exch` (inner exchanges when keep-leave strictly beats max-score play equity; bag Ã¢â€°Â¥7) vs control `score` at local 12Ãƒâ€”8 midbag screen, then conditional Macondo SIMMING court | n/a (phase 1 local screen; root wall geo **0.9667768**, worst **1.4240562**; not Moves/Sec) | n/a (phase 1 only) | **PHASE 1 GATES_PASSED.** **12** fixtures **99810007Ã¢â‚¬â€œ99810117**; activation **12/12**; action change **4/12**; focused **3** Rust + **9** pytest **pass**. Local only Ã¢â‚¬â€ not Macondo strength. Phase 2 superseded by integrity stop row above. Artifacts `experiments/M-998_profile.json` / `M-998_profile.md`; prereg `experiments/M-998_depth2_inner_score_exch_local_screen_preregistration.md`. |




| 2026-12-12 | Cursor | M-997: opt-in depth-1 pessimistic immediate-backup trial evaluation improves held-out backup value vs score-minus-best-score reply at frozen 6Ãƒâ€”4 local screen | n/a (root wall geo ratio **5.47**, worst **11.20**; not Moves/Sec) | n/a (12 local positions; no Macondo/games) | **NO ADVANCE / SCOPED REVERT**. Correctness passed on **12** fixtures (legacy/treatment repeatable; opponent-rack digest parity). Held-out mean ÃŽâ€ **Ã¢Ë†â€™0.50** pts/action; position-bootstrap 95% CI **[Ã¢Ë†â€™1.49, 0.00]**; action change **1/12** (required **Ã¢â€°Â¥4**). Wall geo **5.47** (req **Ã¢â€°Â¤2.5**); worst **11.20** (req **Ã¢â€°Â¤4**). All effect/cost gates **failed**; M-997 depth-1 selector/diagnostics/runner reverted; depth-2 `imm_backup` retained. Not strength/default/promotion. Artifacts: `experiments/M-997_profile.json` / `M-997_profile.md`, closeout `experiments/M-997_depth1_imm_backup_closeout.md`; prereg `experiments/M-997_depth1_imm_backup_local_screen_preregistration.md`. |




| 2026-12-12 | Cursor | M-996: raising depth-1 root trials from 4 to 64 improves paired Macondo spread under the same 2500 ms ceiling vs frozen 6Ãƒâ€”4 baseline | n/a (not heuristic Moves/Sec; Mitsake full-decision wall geo ratio **9.7508**, one-sided 95% UB **10.9956**) | final-score W-D-L **0-0-40** both arms vs Macondo SIMMING (not Win Rate); paired match-points ÃŽâ€ **0**, CI **[0,0]**, n=20 exploratory | **NO ADVANCE / MORE-TRIALS HYPOTHESIS NOT SUPPORTED / EXPLORATORY / NO COMMIT**. Baseline and candidate integrity audits **passed**; **40** complete games/arm, **20** paired clusters; seeds **20301075Ã¢â‚¬â€œ20301094** shared; Macondo v0.13.9 SIMMING_BOT; one worker. Cluster-mean spread ÃŽâ€ **Ã¢Ë†â€™4.35**, SD **61.52**, SE **13.76**, two-sided 95% Student-t CI **[Ã¢Ë†â€™33.14, +24.44]**; all preregistered advance gates **failed**. Block **CONSUMED**. No Macondo hurdle, paper-grade claim, default, or promotion. Turn diagnostic top-25/arm extreme-value selected, descriptive only (**47/50** intervals already trailed before root moveÃ¢â‚¬â€not causal; do not use M-996 states for validation/tuning). Next route after M-997 closeout: **M-998** (opt-in depth-2 inner `score_exch` local screen; preregistered 2026-12-12). Artifacts: `experiments/M-996_analysis.md` / `M-996_analysis.json`, `M-996_turn_diagnostic.json`, baseline/candidate integrity audits, results/traces/turns, `mitsake/scripts/m996_*`. Prereg `experiments/M-996_search_budget_paired_screen_preregistration.md`. |




| 2026-12-12 | Cursor | M-993: incremental `update_cross_masks` in `parallel_legacy_trial_value` reduces parallel depth-two decision wall vs full `pack_cross_masks` | n/a (local whole-decision wall; pooled median ratio **1.0009**) | n/a (no games or strength measurement) | **NOT_SUPPORTED / REVERTED**. Rust parity test **1 passed**; focused pytest **6 passed**. **24/24** paired decisions matched notation and trial counters on fresh seeds 99310007/99310017/99310027. Per-position median ratios **1.0009**, **0.9764**, **1.0456**; pooled median of position medians **1.0009** vs gate **Ã¢â€°Â¤0.95**; p90 +1.49% relative (within 5%). Hunks removed from `search.rs`/`lib.rs`. No Macondo, official seeds, full suite, strength/game-total claim, or commit. Prereg `experiments/M-993_parallel_legacy_incremental_crossmask_preregistration.md`; closeout `experiments/M-993_parallel_legacy_incremental_crossmask_closeout.md`; profile `experiments/M-993_profile.json`. |




| 2026-12-12 | Codex | M-992: retain reusable per-worker cross-mask storage for parallel legacy depth-two trials | n/a (local decision-wall diagnostic) | n/a (no games or strength measurement) | **NOT_SUPPORTED / INTEGRITY-LIMITED / REVERTED**. Focused buffer test **1 passed**; fixed-world serial/parallel parity test **1 passed**; candidate release build succeeded. On 8 runs per position, actions and trial/fallback/cap counters matched. Paired median candidate/control ratios: opening **0.9750**, post-opening **1.0113**, empty-bag **1.3234**; median of position medians **1.0113** vs preregistered <=0.95. Empty-bag p90 **12.70 ms vs 11.25 ms** (+12.9%, gate limit +5%). Arms were collected in separate batches rather than alternating; control was installed extension SHA `29d457d2Ã¢â‚¬Â¦ec236`, candidate SHA `4cda8132Ã¢â‚¬Â¦b250a`, without source-identical freeze proof. Ratios are descriptive, not a valid performance claim. Scoped source rollback completed and extension rebuilt. No games, Macondo, official seeds, full suite, strength/game-total inference, or commit. Prereg `experiments/M-992_worker_crossmask_reuse_preregistration.md`; closeout `experiments/M-992_worker_crossmask_reuse_closeout.md`; raw profiles `M-992_control_profile_repeats.json` / `M-992_candidate_profile_repeats.json`. |









| 2026-12-12 | Codex | M-991: skip duplicate main/cross-word Trie checks during best-play scoring after GADDAG traversal and exact cross-mask validation | n/a (local response latency; no Moves/Sec game benchmark) | n/a (no games or strength measurement) | **FAIL / REVERTED**. Exact result/count parity held on **2** focused fixtures and **16/16** local states. Cohort median treatment/control ratios were **0.9812** development and **0.9116** held-out, both missing the <=0.90 gate. Median per-position ratios were 0.9487/0.9489. Held-out p90 nearest-rank latency regressed **9.624 ms -> 10.359 ms**. M-991 source/API removed; ordinary validated path and defaults preserved. Focused Rust tests **2 passed**. No match, strength or whole-game time inference; no commit. Prereg `experiments/M-991_generated_legality_scoring_preregistration.md`; closeout `experiments/M-991_trusted_crossmask_closeout.md`; profile `experiments/M-991_trusted_crossmask_profile.json`. |




| 2026-12-12 | Codex | M-990: in-memory rack-subset word-map retrieval reduces best-reply generation latency | n/a (local response latency; no Moves/Sec game benchmark) | n/a (no games or strength measurement) | **FAIL / REVERTED**. Exact result/count matched on 2 focused Rust fixtures and 10 local positions. With the 196,601-word local lexicon, paired release timings were slower on all sampled positions: median of position ratios **2.443x** development and **3.373x** held-out; cohort median latency ratios **3.723x** and **3.373x**. The preregistered gate required <=0.90x on both sets. Index build **0.121 s**; rough payload estimate **6,368,482 bytes** (excludes allocator/hash bucket overhead). Removed M-990-owned module/API; preserved unrelated `lib.rs` edits. Five-position cohorts are small and locally generated, not a strength or whole-decision court; p90 was not evaluated after median failure. Prereg `experiments/M-990_in_memory_wordmap_response_preregistration.md`; closeout `experiments/M-990_wordmap_response_closeout.md`; profile `experiments/M-990_wordmap_response_profile.json`. No commit. |




| 2026-12-12 | Codex | M-989: production rack sampling with partial `Random.sample` avoids shuffling irrelevant unseen tiles | n/a (not legal-play throughput) | n/a (no games or strength measurement) | **FAIL / REVERTED**. Five alternating 10,000-call pairs at rack size 7 gave median candidate/control wall ratios **0.79635** (pool 20), **0.55929** (pool 40), **0.34826** (pool 80). Preregistered gate required <0.75 at every pool size; pool 20 failed, so only the M-989 `_sample_tiles` edit was reverted. Targeted submultiset/blank/short-pool test passed after rollback; isolated sampling suite passed 20 tests with candidate active. Draw-only synthetic evidence; no full-decision, game-time, or strength inference. Prereg `experiments/M-989_production_rack_partial_draw_preregistration.md`; closeout `experiments/M-989_production_rack_draw_closeout.md`; profile `experiments/M-989_rack_draw_profile.json` (SHA-256 `0a516328bae46875df1ccc28af1cc5768c5975ad796ba9d858d0eb895fab1cb4`). No commit. |




| 2026-12-12 | Codex | M-988: instrumented rung-17 FAST_ML comparison at matched 10-second game-decision budgets | n/a (official results JSON absent; timing analysis prohibited) | n/a (official results JSON absent; outcome analysis prohibited) | **OFFICIAL INTEGRITY STOP / NO INFERENCE / NO COMMIT**. Smoke `98800001` passed corrected outcome-blind integrity audit. Official block `20300975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20301074` invoked once; panel exited **1** before results/status artifacts, with progress log reaching game **98/200** and **1,179** helper records. Macondo helper subprocess exited with raw Windows code **3221225794**. No game outcomes inspected; no strength or total-thinking-time inference. Block permanently `INVOKED_RETIRED`; no retry/default change. Closeout `experiments/M-988_official_integrity_stop.md`; evidence `M-988_official_launch.json`, `M-988_official_panel_stdout.log`, `M-988_official_panel_stderr.log`, `M-988_official_helper_trace.jsonl`, `M-988_freeze.json`, and `M-988_smoke_98800001_integrity.json`. |




| 2026-12-12 | Codex | M-987: static-equity depth-two vs rung-17 FAST_ML with complete frozen runtime data | n/a (no complete game or decision-wall aggregate) | n/a (no results JSON; outcome analysis prohibited) | **SMOKE INTEGRITY STOP / STRENGTH UNTESTED / NO COMMIT**. Fresh smoke `98700001` exited **1** after **15.32 s** before complete game; no results JSON. Helper returned 0 but reported `bestplay_elapsed_ns=6747153400`, `context_error=context deadline exceeded` under 5 s; M972 `METRICS_JSON` omitted required call ID, entered, and response fields, so the strict parser failed closed. No complete outcome inspection or strength inference; no official block reserved. Retire smoke seed; no retry/default change. Closeout `experiments/M-987_smoke_integrity_stop.md`; artifacts `M-987_smoke_98700001_process_status.json`, `M-987_smoke_98700001_helper_trace.jsonl`, `M-987_smoke_98700001_integrity.json`. |




| 2026-12-12 | Codex | M-986: static-equity depth-two beats Macondo rung-17 FAST_ML at matched 5000 ms with lower total game decision wall | n/a (no complete game or decision-wall aggregate) | n/a (no results JSON; outcome analysis prohibited) | **SMOKE INTEGRITY STOP / STRENGTH UNTESTED / NO COMMIT**. Fresh smoke `98600001` invoked once; exit **1** after **7.94 s** before BestPlay or complete game. One helper trace record: rc=1, no timeout/CPU cap, BestPlay not entered, no response/timing; no results JSON. Exact error: M-986 bundle lacked `data/letterdistributions/english`, required before CGP parse. No official block reserved/invoked, no outcomes inspected. Smoke seed permanently retired; no retry/default change. Closeout `experiments/M-986_smoke_integrity_stop.md`; artifacts `M-986_smoke_98600001_process_status.json`, `M-986_smoke_98600001_helper_trace.jsonl`, `M-986_smoke_98600001_integrity.json`. |




| 2026-12-12 | Codex | M-985: censored 100 ns BestPlay intervals permit a fair static-equity vs Macondo v0.13.9 SIMMING strength/time panel | n/a (no result JSON; decision-wall analysis prohibited) | n/a (no result JSON; outcome analysis prohibited) | **OFFICIAL INTEGRITY STOP / STRENGTH UNTESTED / NO COMMIT**. Smoke `98500001` passed the corrected outcome-blind audit. Initial block `20300575ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300674` retired at prelaunch freeze check before panel child/helper/game. Replacement `20300675ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300774` collision-scanned and invoked once. Panel exit **1** after **10,330.24 s**, **1,719** trace records, no results JSON; final helper call 1719 exited 2 before BestPlay entry/response. Pinned Macondo v0.13.9 reported context deadline exceeded then panicked in `ai/bot.endGameBest` at `elite.go:166` indexing an empty solver sequence. This is an opponent-side integrity failure, not a treatment strength result. No game outcomes inspected; no retry, seed reuse, or default change. Closeout `experiments/M-985_integrity_stop.md`; launch stop/amendment `experiments/M-985_launcher_freeze_stop.md`; artifacts `M-985_official_process_status.json`, `M-985_official_helper_trace.jsonl`, `M-985_official_integrity.json`. |




| 2026-12-12 | Codex | M-984: QPC can provide a reliable nonzero BestPlay clock for external strength panels | n/a (clock-only validation) | n/a (no game or strength measurement) | **CLOCK GATE FAILED / NO GAME / NO COMMIT**. Go 1.27.2 Windows `runtime.nanotime1` uses `_INTERRUPT_TIME ÃƒÆ’Ã¢â‚¬â€100`; host QPC was 10 MHz, same 100 ns tick. Across 100,000 no-op pairs, Go returned zero 99,999 times; QPC 6,467 times; QPC monotonic, minimum positive delta 100 ns. Registered Ãƒâ€šÃ‚Â±2 ms sleep-calibration gate failed: one fiveÃƒÆ’Ã¢â‚¬â€10 ms bracket was 51.4198 ms, a later focused Go check 53.12 ms (+3.12 ms). No M-984 smoke/official seed reserved or invoked. QPC timer/parser source changes scoped out. Artifacts `experiments/M-984_clock_probe.json`, `experiments/M-984_clock_validation_stop.md`; source `mitsake/scripts/m984_clock_probe.go`. M-983 remains closed separately.




| 2026-12-12 | Codex | M-983: existing opt-in depth-2 static-equity reply policy vs pinned Macondo SIMMING under matched 5000 ms ceilings | n/a (official panel integrity stop; no valid decision-time aggregate) | n/a (no result JSON; outcome analysis prohibited) | **OFFICIAL INTEGRITY STOP / STRENGTH UNTESTED / NO COMMIT**. Fresh smoke `98300001` passed. Official block `20300475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300574` invoked once; after 214.181s panel exited 1 with no results JSON. Helper trace has 39 records; call 39 had rc=0, no timeout/CPU limit, BestPlay entered, response present, empty BestPlay/context errors, but `bestplay_elapsed_ns=0`; strict parser failed closed. Other 38 elapsed values positive (min 20.7171ms, median 5.015588s, max 5.094545s). Cause unknown; no outcomes, strength, or time ratios inspected/analyzed. Block permanently `INVOKED_RETIRED`, no retry/reuse/default change. Prereg `experiments/M-983_static_equity_simming_preregistration.md`; closeout `experiments/M-983_integrity_stop.md`; artifacts `M-983_official_process_status.json`, `M-983_official_helper_trace.jsonl`, `M-983_official_integrity_v2.json`; source freeze from isolated `C:\GitHub\scrabble-wt-m967-depth2-deadline`.




| 2026-12-12 | Cursor | M-980: M-976 native fixed residual draw order yields meaningful whole SearchAgent decision-time saving vs old serial repeated shuffle on frozen development positions | n/a (not legal-play throughput; whole-decision wall ratio **0.9984163**, 95% position-bootstrap CI **[0.9569994, 1.0432005]**) | n/a (no game or strength measurement) | **NO_SUPPORT_FOR_MEANINGFUL_DECISION_TIME_GAIN / M-976 EXPLORATORY / NO COMMIT**. Pre-timing dispatch, exact source/binary/input freeze, focused Python **7 passed**, Rust control **1 passed**. All **60** AB/BA/AB pairs native, IDs/work matched; **8304** complete trials per arm, no fallback/cap. Registered point <=0.95 and CI upper <1 both fail. M-957 prior outcome/action/score fields unopened; reused public positions only, no independent confirmation. Mixed dirty Rust source not safely separable for rollback. Prereg `ai-vault-scrabble/AI_Vault/experiments/M-980_native_dispatch_draw_order_preregistration.md`; freeze `M-980_source_freeze.json` SHA-256 `473473574de76b7f38a9c53c13a8f2d82cba6202cd609e70302a1231edb5b34f`; raw `M-980_native_draw_order_profile.json`; closeout `M-980_native_draw_order_closeout.md`. No full suite, games, Macondo, official seeds, default, promotion, commit or push. |




| 2026-12-12 | Cursor | M-974 Python SearchAgent full unseen-pool shuffle can be replaced by uniform partial rack draw at lower draw cost | n/a (not legal-play throughput) | n/a (no game) | **EXPLORATORY DIRECT-DRAW SCREEN PASS / NOT RETAINED**: 100 synthetic unseen, rack 7, three paired 10,000-call batches per arm, median partial/full wall ratio **0.332420** (individual **0.324513/0.332861/0.332420**); focused tests **23 passed, 1 pre-existing skip**; no decision/strength measurement or CI from three pairs. Candidate left for independent evaluation; no official seeds, match, full suite, default or commit. Prereg/results `ai-vault-scrabble/AI_Vault/experiments/M-974_partial_rack_sampling_preregistration.md`; bench `mitsake/scripts/m974_partial_rack_draw_bench.py`. |




| 2026-12-12 | Cursor | M-973 FAST_ML path preflight permits an integrity-complete official comparison | n/a (integrity stop) | n/a (no strength analysis) | **OFFICIAL INTEGRITY STOP**: nonofficial smoke `97300002` passed integrity; panel invoked once, rc=1 in 1497.85s, no official results JSON. Actual BestPlay wall at decision 14 was zero, violating positive-wall gate; no outcomes inspected. Seeds 20300275ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300374 `INVOKED_RETIRED` permanently; no retry, commit or default change. Evidence `C:\GitHub\scrabble-wt-m972-fast-ml\ai-vault-scrabble\AI_Vault\experiments\M-973_official_integrity_stop.md` and `M-973_process_status.json`/stderr. |




| 2026-12-12 | Cursor | M-971: pinned Macondo v0.13.9 SIMMING supports a helper-configurable, cleanly finishing bounded main-search work cap while preserving a serious external opponent and matched whole-game budget | n/a (source feasibility only) | n/a (no game or strength inference) | **SOURCE STOP / NOT SMOKE-ELIGIBLE**. `BotConfig` has no main-sim iteration knob (`ai/bot/bot_player.go:33-92`); `elite.go:230-340` calls uncapped `Simulate(ctx)`, which treats deadline completion as normal (`montecarlo.go:730-810`). Stop99 2000+625ÃƒÆ’Ã¢â‚¬â€plies is not a wall guarantee; inference config does not apply; PEG/endgame separate. No defensible cap or equivalent serious patched opponent selected. Focused isolated helper `go test ./...` passed. No helper edit/build, smoke, official game, panel, or outcomes inspected. M-971 20300075ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300174 reserved not invoked after collision scan; M-970 20299975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300074 remains reserved not invoked. No commit/default change. Prereg `ai-vault-scrabble/AI_Vault/experiments/M-971_bounded_simming_source_preregistration.md`; checkpoint `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-12-m971-bounded-simming-source-stop.md`. Next unused 20300175; LOOP ACTIVE. |




| 2026-12-12 | Cursor | Opt-in serial Rust depth-2 **6ÃƒÆ’Ã¢â‚¬â€4 `equity`** with reviewed bagless opponent rack-out settlement vs pinned Macondo v0.13.9 `SIMMING_BOT` at matched 5000 ms ceilings is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo UB `< 1.00`) | n/a (not launched; not heuristic `Moves/Sec`) | n/a (not launched; not Macondo Win Rate) | **SMOKE BLOCK / NOT INVOKED / NO STRENGTH INFERENCE / NO COMMIT**. Freeze pins MATCH. Isolated focused tests **87 passed**. Unofficial complete-game smoke seed **97000001** (not official): 1 legal game; helper **12** records all `returncode=0`; no watchdog timeout; no illegal; **11/12** Macondo `context_error="context deadline exceeded"`. Owner gate requires empty context_error; wrapper-allowed cap is not pass. Official **20299975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20300074** remain `RESERVED_NOT_INVOKED`. Smoke `experiments/M-970_helper_contract_smoke.json` SHA-256 `394593c0ee695d3ac8566c1a895be8144e1a54b98a1ac07e656c468d5e3ecba4`. Do not inspect smoke-panel outcome fields. Champion defaults unchanged. Next unused **20300075**. LOOP **ACTIVE**. |




| 2026-12-12 | Cursor | Opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 with `depth2_inner_eval=score_exch` (inner-ply exchanges when keep-leave strictly beats max_score play equity; bag ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ 7) vs pinned Macondo v0.13.9 `SIMMING_BOT` at matched 5000 ms ceilings is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo UB `< 1.00`) | n/a (integrity stop; no results JSON; not heuristic `Moves/Sec`) | n/a (no Macondo Win Rate; strength analysis prohibited) | **INTEGRITY STOP / NO STRENGTH INFERENCE / NO RETRY / NO COMMIT**. Audit `experiments/M-969_integrity_audit.json` SHA-256 `6ab7978dab00df795cc1682f0660fa05b833880f77956b88969b5f40bfaede54` overall **fail**. `M-969_results.json` **absent**. Exit **1**. UTC **74** s. Stdout **0/200**. Wrapper `M962IntegrityError` nonempty `context_error` at decision 0. Helper **12** records all `returncode=0`; play/score fields not opened. Isolated pins MATCH. Seeds **20299875ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299974** `INVOKED_RETIRED` permanently. Not FAIL/INCONCLUSIVE on spread or wall. Prereg appendix: `experiments/M-969_score_exch_macondo_preregistration.md`. Next: distinct gap-matrix mechanism; **no candidate selected**. Next unused seed **20299975**. LOOP **ACTIVE**. |




| 2026-12-12 | Cursor | Opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 with `depth2_inner_eval=score_exch` (inner-ply exchanges when keep-leave strictly beats max_score play equity; bag ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ 7) vs pinned Macondo v0.13.9 `SIMMING_BOT` at matched 5000 ms ceilings is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo UB `< 1.00`) | n/a (not launched; not heuristic `Moves/Sec`) | n/a (not launched; not Macondo Win Rate) | **PREPARED / BLOCKED / MIXED DIRTY / NOT LAUNCHED / NO STRENGTH INFERENCE / NO COMMIT**. `score_exch` is **new versus HEAD** `cf6cd80f` (agents allow-list; `search.rs` `prefer_inner_exchange` on inner plies; ex043 choice). It is **not** cycle-owned in isolation: `search.rs` dirty **+1083** lines vs HEAD includes closed BAI/rack-out; `agents.py` also adds `serial_top_two_ids_gk16`; `native_bridge.py`/`lib.rs` dirty with no `score_exch`. Freeze path hashes matched that mixed snapshot (`.pyd` `ed46b73caa0e1a33d1370feb86e6f34d3afa5c8454e0cc77b928b468f089db6c`). Seeds **20299875ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299974** stay `RESERVED_NOT_INVOKED`. Focused pytest `test_m969_score_exch_inner.py` **3 passed**; `cargo test inner_exchange` **3 passed**. No panel, no full suite, no commit. Checkpoint `session_checkpoints/2026-12-12-m969-prepared-blocked-mixed-dirty.md`. Next: isolate `score_exch` only, then re-freeze. Next unused **20299975**. LOOP **ACTIVE**. |




| 2026-12-12 | Cursor | Opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 with `depth2_inner_eval=score_exch` (inner-ply exchanges when keep-leave strictly beats max_score play equity; bag ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ 7; Macondo `GenBestStaticTurn` `exchAllowed`) vs pinned Macondo v0.13.9 `SIMMING_BOT` at matched 5000 ms ceilings is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo UB `< 1.00`) | n/a (not launched; not heuristic `Moves/Sec`) | n/a (not launched; not Macondo Win Rate) | **PREPARED / SELECTED / NOT LAUNCHED / NO STRENGTH INFERENCE / NO COMMIT**. Distinct from closed M-968 `inner_eval=score`. Seeds **20299875ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299974** `RESERVED_NOT_INVOKED`. Collision scan: lifecycle none; word-boundary vault hits only next-unused pointers. Prereg `experiments/M-969_score_exch_macondo_preregistration.md`. Champion defaults unchanged. Next unused **20299975**. LOOP **ACTIVE**. |




| 2026-12-12 | Cursor | Same frozen M-967 opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 vs pinned Macondo v0.13.9 `SIMMING_BOT`, with matched per-decision ceilings raised to **5000 ms** on both arms (600 s helper watchdog not thinking time), is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo ratio one-sided 95% UB `< 1.00`) | n/a (not heuristic `Moves/Sec`; wall geo **0.19058352141263737**, one-sided 95% UB **0.2018741208741401**) | game W-D-L **90ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“110** vs Macondo SIMMING (not heuristic `score_rate`) | **FAIL / NO RETUNE / NO DEFAULT / NO COMMIT**. Integrity previously **pass** (76/76; 0 unverifiable). Pair-mean spread **4.315** (two-sided 95% CI **[-9.85671249279483, 18.48671249279483]**; one-sided 95% LB **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢7.543877664480644**) misses `dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and LB `> 0`. Wall efficiency **PASS** (UB < 1). Secondary CPU geo **0.19050933673516207** (UB **0.20162009973739178**) cannot pass efficiency. Both hurdles required. Seeds **20299775ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299874** `INVOKED_RETIRED` permanently. Did not open M-967/M-966/M-965 outcomes. Artifacts: `experiments/M-968_analysis.md` SHA-256 `557a9aa9d9432a51598a0168400a09dc1a6d280523dbb847b4ae73cdded520a9`; JSON `aeaaba9ce30f49326cf68280ba1abb7503c2cfb2ceb1969110ee95225be580a6`; results `fc87e73d2b7b6d97df7a4cea7357d709dcfa78faf245c11b012b22bf114a29d0`; audit `f4ab4e74e0460c4412d941cf2eb3e8375b9ff903af34d4640822ddd8563fc1f4`; prereg `f1ab1129e4ec1d0197a202500b7a134dc193e63f1cc314030643deb00605fa6d`. Next: distinct gap-matrix mechanism; **no candidate selected**. Next unused seed **20299875**. LOOP **ACTIVE**. |




| 2026-12-12 | Cursor | Same frozen M-967 opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 vs pinned Macondo v0.13.9 `SIMMING_BOT`, with matched per-decision ceilings raised to **5000 ms** on both arms (600 s helper watchdog not thinking time), is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo ratio one-sided 95% UB `< 1.00`) | n/a (panel launching; not heuristic `Moves/Sec`) | n/a (no strength peek; not Macondo Win Rate) | **INVOKED / PANEL LAUNCHING / NO STRENGTH INFERENCE / NO COMMIT**. Freeze-path re-hash **MATCH** (worktree HEAD `cf6cd80f`; `.pyd` `d24e24759954f70651f11b453747a0220e40afe7db9dffe68b84fd19b6147a46`; helper `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`; launcher `817d90f64f9c9598cf49a8a7c5a1b277bf169c205d6dd33514e4ee74e7602ae6`). Seeds **20299775ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299874** set `INVOKED_RETIRED` immediately before one hidden Start-Process of `experiments/M-968_launch.ps1` at **2026-12-12T07:13:50.086Z** (launcher PID **4436**; python PID **7068**). No retry. Result/trace/status were absent at +3s; stdout/stderr logs created by launcher and unread. Do not inspect interim outcomes. Champion defaults unchanged. Next unused **20299875**. |




| 2026-12-12 | Cursor | Same frozen M-967 opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 vs pinned Macondo v0.13.9 `SIMMING_BOT`, with matched per-decision ceilings raised to **5000 ms** on both arms (600 s helper watchdog not thinking time), is stronger (`dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and one-sided 95% t LB `> 0`) and cheaper in actual whole-game engine decision wall (geo ratio one-sided 95% UB `< 1.00`) | n/a (not launched; not heuristic `Moves/Sec`) | n/a (not launched; not Macondo Win Rate) | **PREPARED / PENDING AUTHORIZATION / NOT LAUNCHED / NO STRENGTH INFERENCE / NO COMMIT**. Ceiling change motivated **only** by audited M-967 opponent-helper deadline panic (`context deadline exceeded` ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ `endGameBest` `elite.go:166`); **no M-967 strength outcome was observed**. Seeds **20299775ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299874** `RESERVED_NOT_INVOKED` after collision scan (7341 listed JSON; 2 skipped unopened results; 1 zero-byte; 7338 objects; 0 parse failures; 0 JSON hits; ledger overlap none). Prereg `experiments/M-968_depth2_deadline_macondo_preregistration.md` SHA-256 `f1ab1129e4ec1d0197a202500b7a134dc193e63f1cc314030643deb00605fa6d`. Launcher `experiments/M-968_launch.ps1` SHA-256 `817d90f64f9c9598cf49a8a7c5a1b277bf169c205d6dd33514e4ee74e7602ae6` **not started**. Freeze `experiments/M-968_candidate_freeze_manifest.json` SHA-256 `9419be0b80d36917ac8cd58267c6f35f6773d6d8da329943cd1b70bb925df7f6`. Champion defaults unchanged. Next unused **20299875**. |




| 2026-12-12 | Cursor | After M-966 FAIL, opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 with HEAD `total_decision_deadline_ms=2500` (requires `rollout_depth=2`) is stronger and cheaper in actual engine decision wall than pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper; n=100 seat-swap pairs) | n/a (integrity stop; no results JSON; not heuristic `Moves/Sec`) | n/a (no Macondo Win Rate; strength analysis prohibited) | **INTEGRITY STOP / NO STRENGTH INFERENCE / NO RETRY / NO COMMIT**. Audit `experiments/M-967_integrity_audit.json` SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c` overall **fail**. `M-967_results.json` **absent**. Exit **1**. After **144/200** progress lines, helper record **1808** returned **2**; `context deadline exceeded` then v0.13.9 `endGameBest` panic at `elite.go:166`. Seeds **20299675ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299774** `INVOKED_RETIRED` permanently. Helper-trace play/score fields not opened. Not FAIL/INCONCLUSIVE on spread or wall. Prereg appendix: `experiments/M-967_depth2_deadline_macondo_preregistration.md`. |




| 2026-12-12 | Cursor | After M-966 FAIL, opt-in serial Rust depth-2 `equity_score_union` 12ÃƒÆ’Ã¢â‚¬â€8 with HEAD `total_decision_deadline_ms=2500` (requires `rollout_depth=2`) is stronger and cheaper in actual engine decision wall than pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper; n=100 seat-swap pairs) | n/a (not yet measured; not heuristic `Moves/Sec`) | n/a (panel running; not Macondo Win Rate) | **INVOKED / PANEL RUNNING / NO STRENGTH INFERENCE YET**. Distinct from closed M-966 depth-1. Distinct from M776 16-worker M752 and EX-283ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“286 width-24. Worktree `C:\GitHub\scrabble-wt-m967-depth2-deadline` at `cf6cd80f`. Native `.pyd` SHA-256 `d24e24759954f70651f11b453747a0220e40afe7db9dffe68b84fd19b6147a46`. Seeds **20299675ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299774** set `INVOKED_RETIRED` immediately before first arm after freeze-path re-hash MATCH. Prereg `experiments/M-967_depth2_deadline_macondo_preregistration.md` SHA-256 `2ac38ff614eb4286d2bd749621da6113af3422ff4f992af4f2f7c4e067bff501`. Champion defaults unchanged. Do not retune M-966. |




| 2026-12-12 | Cursor | M-966 opt-in `champion-guarded-legacy-depth1` + `total_decision_deadline_ms=2500` is stronger and cheaper in actual engine decision wall than pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper; n=100 seat-swap pairs) | n/a (not heuristic `Moves/Sec`; wall geo **0.004652634559601911**, one-sided 95% UB **0.004876686747933199**) | **0.0** vs Macondo SIMMING (0ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“200); not heuristic `score_rate` | **FAIL / NO RETUNE / NO DEFAULT / NO COMMIT**. Integrity previously **pass** (71/71). Pair-mean spread **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢393.4** (two-sided 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢406.91611653461496, ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢379.883883465385]**; one-sided 95% LB **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢404.7102754917132**) misses `dÃƒÅ’Ã¢â‚¬Å¾ ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥ +8` and LB `> 0`. Wall efficiency **PASS** (UB < 1). Secondary CPU geo **0.009023678209722379** (UB **0.009318484164130244**) cannot pass efficiency. Both hurdles required. Seeds **20299575ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299674** `INVOKED_RETIRED` permanently. Did not open M-965/M-963/M-964 outcomes. Artifacts: `experiments/M-966_analysis.md` SHA-256 `2054080fec09c10fc35b5c6789a35ca50166ed05dd7d260d1a9e435b900d0288`; JSON `ceac2366fe6a3e806ca7255cf6f80c0e72134eadc5286120359eec1224a0ee72`; results `5678cda1b32ef72394a71ab7165d95404c2a2b0e588cd50a25a59fe638ccee85`. Next: distinct gap-matrix mechanism; **no candidate selected**. Next unused seed **20299675**. |




| 2026-12-11 | Cursor | M-966 same M-965 capped candidate vs Macondo v0.13.9 `SIMMING_BOT` after `merge_external_scores` telemetry persistence (fresh seeds; same strength/efficiency gates) | n/a (integrity-only; no strength metrics; no `benchmark.py`) | n/a (no Macondo Win Rate; strength analysis not started; outcome fields not analyzed or reported) | **INTEGRITY PASS / NO STRENGTH INFERENCE / NO COMMIT**. Outcome-blind audit `experiments/M-966_integrity_audit.json` SHA-256 `8dca03565ccbcea6cb8ddc5422dd62ec2c4bbd6f4f97466b7c812a9d671e29f8` overall **pass**. Designated Cursor audit opened M-966 results/trace/status/logs **for integrity/protocol only**. Exit **0**; **200** legal games; **100** seat-swap pairs; exact seeds **20299575ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299674**; freeze/pins; helper trace **3247** rows = Macondo decisions; `games_detail` **200/200** required BestPlay/context/helper/CPU keys; M-965 unverifiable telemetry gates now pass; elapsed under cap; arm wall-sum caps pass (boolean). Strength/efficiency analysis **not started**. Seeds remain `INVOKED_RETIRED` permanently. M-963/M-964 traces unopened. Do not reopen M-965 for outcomes. Next: preregistered one-shot inferential analysis only. Prereg appendix: `experiments/M-966_telemetry_persistence_macondo_preregistration.md`. |




| 2026-12-11 | Cursor | M-965 unchanged M-964 freeze vs Macondo v0.13.9 `SIMMING_BOT` on 100 seat-swap clusters (same strength/efficiency gates) | n/a (no strength metrics; analysis not started; no `benchmark.py`) | n/a (no Macondo Win Rate; strength analysis not started; outcome fields not analyzed or reported) | **INTEGRITY STOP / INSTRUMENTATION ONLY / NO STRENGTH INFERENCE / NO COMMIT / NO RETRY**. Outcome-blind audit `experiments/M-965_integrity_audit.json` overall **fail**. A designated Cursor audit agent opened `M-965_results.json`, `M-965_helper_trace.jsonl`, and panel stdout/stderr **for integrity-only** structure/protocol/telemetry checks; it did not inspect, compute, report, or persist scores, winners, spreads, win rates, timing ratios, or strength statistics. Process exit **0**; **200** complete legal games; **100** adjacent seat-swap pairs; exact seeds **20299475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299574**; freeze/pins passed; helper trace **3343** rows structurally clean; panel elapsed under cap. Gate fail: `games_detail` **0/200** Macondo BestPlay/context/helper/CPU rows because `merge_external_scores` dropped wrapper-attached fields. Strength analysis **not started**. Future M-965 outcome analysis remains **prohibited** because the preregistered integrity gate failed. Do **not** reopen those artifacts for outcomes. M-963/M-964 traces/results remain **unopened**. **Not a candidate strength failure.** Seeds remain `INVOKED_RETIRED` permanently. Provenance: wrapper attaches fields in `m962_outcome_blind_panel.py`; merge whitelist `_SEARCH_DIAG_KEYS` in worktree `mitsake/scripts/run_bench_external.py`. Next: **M-966** on **20299575ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299674** `RESERVED_NOT_INVOKED` with telemetry persistence fixed and unchanged gates. Prereg appendix: `experiments/M-965_unchanged_m964_freeze_macondo_preregistration.md`. |




| 2026-12-11 | Cursor | M-964 Stage B panel of the frozen opt-in depth-1 `total_decision_deadline_ms=2500` candidate plus corrected helper vs Macondo v0.13.9 `SIMMING_BOT` | n/a (no result JSON; no `benchmark.py`) | n/a (no Macondo Win Rate; helper/result JSON not opened) | **INTEGRITY STOP / EXECUTION INTERRUPTED / NO INFERENCE / NO COMMIT / NO RETRY**. Session-boundary stop: no live M-964/helper/panel process; `M-964_results.json` **absent**; `M-964_helper_trace.jsonl` present **1045140** bytes (**unopened**); **no** exit code or result summary. Do **not** guess game count or cause. Freeze-path re-hash **MATCH** (manifest `b6d023fa66e89085f6614ce1aa0040e9332461e5473af71cd23de42277a7012a`; `.pyd` `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549`; helper `.exe` `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`). Seeds **20299375ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299474** remain `INVOKED_RETIRED` permanently. Stage A JSON retained as contract evidence only (not duplicated here). Next: **M-965** on **20299475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299574** `RESERVED_NOT_INVOKED`. Prereg appendix: `experiments/M-964_helper_fractional_deadline_macondo_preregistration.md`. |




| 2026-12-11 | Cursor | M-964 Stage A: corrected helper (`bestPlayTimeout` fractional 2.5s) plus adapter that accepts empty `context_error` or exactly `context deadline exceeded` returns a contract-valid seedless empty-board SIMMING BestPlay (`MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`) | n/a (helper contract diagnostic; no `benchmark.py`) | n/a (no Macondo Win Rate; no games; not Stage B) | **STAGE A PASS / HELPER HYPOTHESIS ONLY / NO MACONDO STRENGTH / NO STAGE B / NO SEED TRANSITION / NO COMMIT**. Sanitized stdout only; returncode **0**; classification `cap`; `bestplay_elapsed_ns` **2553094800** (2.5530948 s; raw, not clipped); `context_error_is_deadline` **true**; `play_accepted` **true**; `official_seed_used` **false**. Artifact `ai-vault-scrabble/AI_Vault/experiments/M-964_seedless_helper_diagnostic.json` (**333** bytes). Helper `.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` (manifest `experiments/M-964_candidate_freeze_manifest.json`). Native `.pyd` `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549`. Helper Go `main.go`/`main_test.go` and adapter `macondo_client.py` / `test_macondo_bestplay_wall.py` as frozen. Freeze-session focused tests: helper Go PASS; wrapper/adapter **46**. Official block **20299375ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299474** still `RESERVED_NOT_INVOKED`. M-963 trace unopened. Stage B eligible only after re-hash + `INVOKED_RETIRED` before first arm. Prereg `experiments/M-964_helper_fractional_deadline_macondo_preregistration.md`. |




| 2026-12-11 | Cursor | M-963: opt-in champion-guarded-legacy-depth1 plus `total_decision_deadline_ms=2500` vs Macondo v0.13.9 `SIMMING_BOT` on 100 seat-swap clusters | n/a (no `benchmark.py`; no result JSON) | n/a (no Macondo Win Rate; helper/result JSON not opened) | **INTEGRITY STOP / NO INFERENCE / NO COMMIT / NO RETRY**. Freeze-path re-hash matched. Block **20299275ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299374** set `INVOKED_RETIRED` before the frozen PowerShell command. One invocation; exit **1** in **36617** ms. Wrapper `M962IntegrityError: Macondo context_error is not empty at decision 0`. `M-963_results.json` absent. `M-963_helper_trace.jsonl` present **8491** bytes (not opened). Not FAIL/INCONCLUSIVE on spread or wall. Seeds remain `INVOKED_RETIRED` permanently. Prereg appendix: `experiments/M-963_depth1_total_decision_deadline_macondo_preregistration.md`. Next unused official seed **20299375**. |




| 2026-12-11 | Cursor | M-962: tracked champion defaults at `cf6cd80f` vs Macondo v0.13.9 `SIMMING_BOT` on 100 seat-swap clusters under matched 2500 ms per-decision ceilings | n/a (no games; no `benchmark.py`) | n/a (no Macondo Win Rate; no result JSON) | **INTEGRITY STOP / PRE-FIRST-GAME / NO INFERENCE / NO COMMIT**. Panel stopped before game 1: `--search-total-decision-deadline-ms 2500` is invalid with champion `rollout_depth=1`. `mitsake/scrabble_engine/agents.py` **538ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“541** raises `ValueError: total_decision_deadline_ms requires a positive deadline and rollout_depth=2`. No game, Macondo helper, `M-962_results.json`, or helper trace. Block **20299175ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299274** remains `INVOKED_RETIRED` permanently; never reuse; no outcome analysis. Not FAIL/INCONCLUSIVE on spread or wall. Not a champion-default change. Next: **M-963** opt-in depth-1 full-decision deadline (prereg `experiments/M-963_depth1_total_decision_deadline_macondo_preregistration.md`; seeds **20299275ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299374** `RESERVED_NOT_INVOKED`). M-962 prereg execution-stop appendix: `experiments/M-962_macondo_simming_champion_baseline_preregistration.md`. |




| 2026-12-11 | Cursor | Opt-in serial top-two IDS + GK16 BAI (`search_depth2_allocator="serial_top_two_ids_gk16"`) vs uniform on a seedless 12-position frozen court: retain noninferior selected-action regret while improving equal-work efficiency under the joint preregistered gates | n/a (frozen-position diagnostic; no `benchmark.py`) | n/a (no games; not Macondo Win Rate) | **NOT_SUPPORTED / NO RETUNE / NO DEFAULT / NO COMMIT**. Independent audit of raw JSONL + summary. Integrity: fixtures **12120101ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“12120112**; n=12; 120 timed calls (60/arm); **3072** complete trials every call; **no GK16 early stops**; no cap hits; wall **2088.61554** s of **21600**; official seed **20299175** unused; seed-registry hash unchanged. Mean regret delta **0.30449869196066476**. Runner-reported 95% nested-oracle CI **[-0.6089726525048414, 1.3837577973269315]** **cannot be independently reproduced** (JSONL omits the 12ÃƒÆ’Ã¢â‚¬â€64 oracle outcome matrix; do not overclaim Gate (a) CI verification). Gate (b) fails: full-trial geomean **1.0** [1,1]; wall **0.9889153694410877** [0.9436152944911322, 1.0408136190652642]; CPU **0.9887916027759405** [0.9432358272427311, 1.0412101137439982]; none meets point ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤0.95 and CI upper <1.00. No efficiency gain; **no SUPPORT** irrespective of Gate (a). Not Macondo/strength/paper-threshold. Champion stays `uniform`. JSONL SHA-256 `a6fb0ce39294b9e3d310e16dda890031033efe0f6465e52ff70eb58145fa5a55`; MD `b28efb2f9f73b6d2266dce3d96c3839764011fc8a4711a3a1b29ada4d0f2b306`; prereg `d0359a1e9042f4a5d439587819c4221acfdb447966fb86b97ed51daf5fa10604`; native `.pyd` `b6ffb606c7be9659ca2cd5e25755b53034dbaa4a954389ad2daec88d348efb48`. Macondo pin `38d54a2`; MAGPIE pin `39ac9b1bb0818aa910f2323bdcfbead1b8607223`. Artifacts: `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-11-serial-bai-top-two-ids-gk16-preregistration.md`, `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.jsonl`, `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md`. Next: distinct source-backed mechanism from the gap matrix; **no candidate selected**. |




| 2026-12-11 | Cursor | Independent audit of completed MAGPIE bag-cycle vs Mitsake IID equal-work diagnostic: averaging four whole bag-cycles estimates the frozen-residual oracle with lower MSE and selected-action regret than the same 8 rack evaluations of IID draws, at wall/CPU not materially worse | n/a (frozen-position diagnostic; no `benchmark.py`) | n/a (no games; not Macondo Win Rate) | **NOT_SUPPORTED / ROUTE CLOSED / NO RETUNE / NO PRODUCTION / NO COMMIT**. Independent recomputation from raw JSONL matched the Markdown summary. Integrity: first-12 fixtures **12110101ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“12110112** in order; 12 frozen, 12 oracle, 480 replicates, 12 position summaries; 240 blocks/arm; 120 timed blocks; 20 replicates/arm/position; every replicate 64 completed rack evaluations; timed `i=0..4` AB/BA as prereg; no missing/nonfinite timed clocks; cycle coverage **1.0**; elapsed wall **450.6186767000472** s (4 h limit **14400**); official seed **20299175** unused; no board/rack/action strings persisted. Primary MSE geomean **1.2326396879304549**, 95% position-bootstrap CI **[0.9583912932143805, 1.5778258284419377]** (point ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥1.10; CI lower not >1). Mean paired regret difference **0.08713290844543863**, CI **[-0.36888788861904426, 0.43536990700725475]** (misses ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥0.5 and CI lower >0). Mean rank of true-best: cycle **1.4666666666666668** vs IID **1.6375** (no rank regression). Wall geomean **1.0001361931969561**, CI **[0.9706061004172994, 1.0313586026875388]**; CPU (`process_time` only) **1.0340690103813597**, CI **[0.9975777630045656, 1.067957098189236]** (cost gates pass). Joint gates fail. HEAD **cf6cd80f7ba9545256b1a399a4bfde6c51121958** (dirty); native `.pyd` SHA-256 `e07026fdedd7a0985f61520556cd7a514ae615b4a564377dd3a4c387b48dbff4`; prereg SHA-256 `06956564292dc68f3916a603208b76c0e409d4a34829b569e4b883fdcb7e43f6`; MAGPIE pin `39ac9b1bb0818aa910f2323bdcfbead1b8607223`. Artifacts: `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-11-magpie-bag-cycle-equal-work-preregistration.md`, `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.jsonl`, `ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦-profile.md`. Next: return to the integration-efficiency gap matrix for a distinct source-backed mechanism; **no candidate selected**. |




| 2026-12-11 | Cursor | Serial legacy depth-two bagless opponent rack-out settlement is a retainable correctness fix under the CONSTRAINTS baseline-failure exception | n/a (correctness; no `benchmark.py`) | n/a (no games; not Macondo Win Rate; not a paper/rung hurdle) | **CORRECTNESS IMPROVEMENT / BASELINE EXCEPTION / NO COMMIT**. Reviewed normal pytest **1698 passed, 3 skipped**, exit 0, **809.87s**. Reviewed native pytest **1697 passed, 3 skipped, 1 failed**, exit 1, **651.22s**; sole failure `tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening` (`depth2_trials_full=0`; reply **1.3471s** / wall **1.4797s** vs 1.2s). ABBA same node: frozen and reviewed both exit 1; reply s frozen **1.3101**/**1.2924**, reviewed **1.3007**/**1.3151**; all zero full depth-two trials. Reviewed `cargo test` **151 passed, 4 ignored**, exit 0, **393.43s**. Frozen same-command native pytest **1691 passed, 4 skipped, 6 failed**, **39685.42s** (opening-cap; rack-out expected **-22.0** got **-7.2**; M664 trainer; M688 public-search budget; M943/M944 expected **-64** got **-38.8**). Candidate eliminates the five non-common failures; rack-out regression passes. Frozen SHA `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`; reviewed `58c649bc13580d762ec21ab0cde0380252ead612a8e1303beb528f79dffe1507`. Seed **20299175** unused; no match. Next: gap-matrix distinct source-backed mechanism; no candidate selected. Evidence: `session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-repair.md`. |




| 2026-12-10 | Cursor | Serial legacy depth-two should return WESPA-settled spread after a bagless opponent rack-out, before leave or own-response | n/a (rule fidelity; no `benchmark.py`) | n/a (no games; not Win Rate) | **FOCUSED REPAIR / FULL SUITE PENDING / NO COMMIT**. In `depth2_trial_value_with_terminal_mode`, after a legal opponent placement empties the in-trial opponent rack and the hypothetical bag is empty, return `value - 2 * remaining_root_face` with `complete=true`. `terminal_outplay_exact=false` still **-7.2**. Frozen wrapper diagnostic True **-22.0**. Mode 1 shares the apply-path branch; `counter_search_reply` selector unchanged. Isolated wheel site `C:\Users\abdul\AppData\Local\Temp\reply-rackout-20261210-191400\isolated_site` (native SHA-256 `c8da674ea8bbe2093b4e2e3771e8be624417d5829c2da524cf8e3ef39318959b`). Venv `.pyd` unchanged `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`. Focused pytest **9 passed**. Baseline diagnostic script/JSON not edited. Seed **20299175** unused. Checkpoint `session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-repair.md`. At this earlier entry the full correctness gate was still pending before retain; that status is historical only. Superseded by the 2026-12-11 full-gate closeout row above; the gate is now closed under the CONSTRAINTS baseline-failure exception. |




| 2026-12-10 | Codex + Cursor | Legacy serial depth-two scores a bagless opponent rack-out as a nonterminal continuation | n/a (one fixture) | n/a (no matches) | **CONFIRMED_MISMATCH**. In a frozen asset-free bagless position, the unique highest-scoring opponent reply emptied its rack. CATS scored 6, QI scored 12, and the remaining X was worth 8. The expected delta was 6 - 12 - 2*8 = -22.0. Python Game, native game_apply, and the legal-state trial returned -22.0. The serial legacy depth-two diagnostic returned -7.2, overstating the position by 14.8 points. The earlier M936 fix handles root rack-out. Fixed deterministic fixture; no sampling uncertainty. HEAD cf6cd80f, native pyd SHA-256 bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678. Premethod ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-preregistration.md, baseline ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-profile.json. No engine source change at diagnostic close. |




| 2026-12-10 | Cursor | Legacy depth-2 `terminal_outplay_exact=True` returns the WESPA-settled spread when a bagless non-outplay root is answered by an opponent rack-out | n/a (rule-fidelity diagnostic; no `benchmark.py`) | n/a (no games; not Win Rate) | **CONFIRMED_MISMATCH / NO ENGINE EDIT / NO COMMIT**. One synthetic Game-invariant bagless fixture (lexicon CAT/CATS/QI; root CATS 6, remaining X face 8; all 2 legal QI replies outplay; best QI 12). Analytic / Python Game / native `game_apply` / legal-state trial all **-22.0** (`6 - 12 - 2*8`). Native `diagnostic_legacy_depth2_trial_values(..., terminal_outplay_exact=True)` returned **-7.2** (matrix `[[-7.2]]`). Native `.pyd` SHA-256 `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`. HEAD cf6cd80f. No NWL23, official seed, match, or fixture change after the native call. Artifacts: `mitsake/scripts/legacy_depth2_reply_rackout_diagnostic.py`; `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-profile.json`. Preregistered follow-up remains a separate source cycle: settle bagless opponent outplays before own-response in the serial legacy trial. |




| 2026-12-10 | Codex | M-961: 16 workers reduce fixed-work decision wall vs 4 by the registered practical margin on a fresh cohort | n/a (position diagnostic) | n/a (no games) | **THROUGHPUT_NOT_SUPPORTED**. M-961 completed 200/200 timed calls on 20 fresh local NWL23 positions. All 100 pairs matched legal action, candidate visits, and total work, with 4/16 observed worker slots and no cap hits. Sixteen workers achieved a geometric mean wall speedup of 1.451x (95% position-bootstrap CI [1.398, 1.502], worst position 1.210x). This missed the preregistered 1.50x point-estimate gate. Process CPU took 1.157x as long (95% CI [1.138, 1.178]); both CPU clocks agreed. Verdict: THROUGHPUT_NOT_SUPPORTED. Local Windows, 16 logical CPUs, HEAD cf6cd80f, native pyd SHA-256 bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678. Artifacts: ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-m961-m752-16vs4-clone-memo-profile.json and ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-m961-m752-16vs4-clone-memo-profile.jsonl. Focused harness pytest: 9 passed. No official seed, no candidate or promotion. |




| 2026-12-10 | Cursor | M-960 M752 16-vs-4 broader frozen-cohort collection would complete 200 timed SearchAgent calls on local fixtures `96000101`ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“`96000120` | n/a (no performance verdict; partial JSONL not analyzed) | n/a (no game/Macondo panel; not Win Rate) | **INTERRUPTED_INCOMPLETE / NO PERFORMANCE VERDICT / NO COMMIT**: original command session **65587** unknown; Python worker gone (CIM: no `m960` process, PID **20532** not live); cause and exit status **unknown**. Untouched JSONL **55** rows (**2** warmup + **53** timed of **200**), **31117** bytes, SHA-256 `e4caaa0018fe99ebbda3bfff52cc466619894aed0e4ad4cd0ef8f515321d9388`; terminal profile JSON **absent**. Path: `session_checkpoints/2026-12-10-m752-16vs4-broader-cohort-profile.jsonl`. M-960 prereg/runner/tests/JSONL preserved byte-for-byte. No resume of M-960; no timing inference. Closeout `session_checkpoints/2026-12-10-m960-interrupted-incomplete.md`. Recovery is separately preregistered **M-961** (`session_checkpoints/2026-12-10-m961-m752-16vs4-clone-memo-preregistration.md`; runner `mitsake/scripts/m961_m752_16vs4_clone_memo_profile.py`; fixtures `96100101`ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“`96100120`; clone memo `{id(game.lexicon): game.lexicon}`). `--validate-only` integrity_ready **true** (lexicon **196601**, logical CPUs **16**, seed exclusions empty); `--execute` **not** run. Focused pytest **9 passed**. Native `.pyd` SHA-256 `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678` unchanged. Seed **20299175** unused. LOOP **ACTIVE**; no candidate selected. |




| 2026-12-07 | Cursor | Read-only Macondo v0.13.9 `elite.go` `simPliesFor` / unseen-count 9ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“14-ply continuation vs Mitsake default depth-2 and opt-in late-depth packages; remaining-gap rerank for a better-strength-per-thinking-time integration | n/a (docs audit only; no `benchmark.py`; no Moves/Sec) | n/a (no game/Macondo panel; not Win Rate) | **SOURCE VERIFIED / NOT A CREDIBLE NEXT INTEGRATION / NO CANDIDATE / NO COMMIT**: pinned v0.13.9 `simPliesFor` is verified. Unseen-valued 9ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“14-ply continuation is **not** a credible next integration: M794 fixed-depth4 was inconclusive (+6, 95% CI [-26.32,+38.32]); M916 fixed-depth6 was harmed (absolute mean -49/game, 95% CI [-160.8,+62.8]). Do not retune. Do not conflate with Stop99 sampling or exact/PEG dispatch. Broader rerank found **no** remaining source-backed integration with a credible better-strength-per-thinking-time path: WMP needs a derived NWL23 asset; movegen attribution is closed; last-ply KLV leftover is low-share and related to failed EX-206, not a candidate; PEG, winPct objectives, and allocators remain closed. Bag-empty ID exact stays **GO_FURTHER_DIAGNOSTIC** only (T* wall geomean **18.56x**, not a candidate). LOOP **ACTIVE**; **no candidate selected**. Next evidence (diagnostic only; not selected as a strength candidate): preregistered fixed-public-position throughput/CPU profile of already opt-in M752 16-worker vs 4 workers on a broader frozen cohort. Current evidence is 4 roots, **2.02x** median faster, action match, no whole-game/strength result. No games, Macondo panel, or official seed; must not violate matched hardware/work accounting. Seed **20299175** unused. No profile, tests, games, benchmarks, seed reservation, source change, or commit this closeout. |




| 2026-12-07 | Codex + Cursor | Opt-in bag-empty iterative-deepening exact (greedy leaves + PreventSlowroll, 5 s) vs current SearchAgent (exact on 8 R*; depth-2 SIM on 21 T*) on frozen M951 public states | n/a (diagnostic clocks only; no `benchmark.py`; no Moves/Sec) | n/a (no game/Macondo panel; T* has no oracle; not Win Rate) | **GO_FURTHER_DIAGNOSTIC / NOT STRENGTH / NOT AN EFFICIENCY CANDIDATE / NO COMMIT**: prereg `session_checkpoints/2026-12-07-bag-empty-id-exact-preregistration.md`. Isolated diagnostic-only API; production SearchAgent dispatch and defaults unchanged. 290/290 legal and timed. 8 reference states exact regret **0** on all 40 repeats. 21 target states no oracle. All six prereg integrity gates passed. Target wall treatment/control geomean **18.559334**, 95% CI **[12.144377, 27.182893]**, worst **63.267414**; target CPU ratio **18.475368**, CI **[12.093104, 26.960469]**. Deadline **76**/105, complete **29**, fallback **10**, incomplete incumbent **66**. Large descriptive cost regression; do not enable production dispatch/default or retune on these 29 states. Tests: `cargo test` **151 passed / 4 ignored** after `PYO3_PYTHON` = venv and `PYTHONHOME` = `sys.base_prefix`; focused Rust **9/9**; full pytest vs isolated wheel **1685 passed / 3 skipped**. No game, Macondo, benchmark, seed, or commit; `.venv` `.pyd` unchanged. Seed **20299175** unused. Next is a distinct matrix source audit, not residual movegen attribution and not a selected candidate. Results `session_checkpoints/2026-12-07-bag-empty-id-exact-profile.md` / `.jsonl`. |




| 2026-12-07 | Codex + Cursor | Timing every category operation with TSC (period 1) and pinning the diagnostic process to one CPU will remove 1/32 scale bias and migration loss enough for usable best-play traversal attribution | n/a (instrumentation diagnostic; no benchmark) | n/a (no game panel; no Win Rate claim) | **INSTRUMENTED SPLIT COHERENT / PRODUCTION ATTRIBUTION STILL NO-GO / NO CANDIDATE**: frozen M951 20-state replay, position-major, 1 ordinary warmup + 80 timed/counts-only pairs/state (**1,600 each**), AB/BA blocks, isolated release wheel, venv unchanged, process affinity restored. Best/count/warmup parity **1,600/1,600**; period **1**; sampled ops equal total ops in every category; stable op counts **20/20**; AUX rejects **0**; all calls kept/trustworthy; category sum never overshot. Exclusive category ticks / parent ticks **0.478971**, within-position bootstrap 95% CI **[0.478279, 0.479710]**; position-block CI **[0.462388, 0.503194]**. However timed `walk_elapsed_ns` / counts-only is **2.987420**, pair bootstrap 95% CI **[2.945892, 3.028094]**. Thus period-1 TSC produces a coherent split of the heavily instrumented execution, not a production-time share; do not optimize based on the 47.9% figure. Period-32 TSC is also invalid: full cohort ratio **2.116945**, with 190 parent intervals rejected while child buckets remained, and zero-reject ratio **1.478290** from scaling fence-dominated samples. Independent analysis verified scaling math and source boundaries are non-overlapping. Next measurement: coarse per-scan-line TSC intervals with per-line category operation counts and a preregistered regression/collinearity check; no per-operation scaled TSC and no candidate until overhead is small and attribution is validated. Artifacts: `session_checkpoints/2026-12-07-m951-tsc-replay.*`, `...-tsc-overlap-analysis.md`, `...-tsc-fullop-replay.*`. No engine optimization, benchmark, game, seed, or default change. |




| 2026-12-07 | Codex + Cursor | An opt-in, runtime-detected RDTSCP/TSC-tick clock can measure sampled best-play traversal categories against the whole walk without Instant calibration or ns conversion | n/a (diagnostic instrumentation only; no replay or Moves/Sec) | n/a (no game panel; no Win Rate claim) | **IMPLEMENTED / COMPILES / FULL RUST TESTS PASS / ATTRIBUTION NOT YET VALIDATED**: x86/x86_64 CPUID extended leaf `0x80000001` EDX bit 27 gates ordered RDTSCP reads; unsupported/non-x86 reports unavailable and falls back to Instant without executing RDTSCP. TSC_AUX mismatches discard intervals. TSC mode now skips nested Instant dedup/score timers; those detailed ns fields stay zero. Raw ticks are explicitly neither core cycles nor ns; the default Instant path remains. `cargo check --offline` and feature check passed; focused feature tests **10/10**, final full feature suite **152 passed, 4 ignored**, final default suite **142 passed, 4 ignored**. One intermediate full feature run failed **1/156** because its test asserted a positive whole-walk tick count even when the implementation correctly discarded a migrated TSC_AUX interval; the test now accepts rejection and requires rejected data to be marked untrustworthy. The focused TSC test and final full suites pass. A local Rust CPUID probe reports RDTSCP available on this host (`max_extended_leaf=0x80000027`, bit 27 set), and tests exercised the supported path. Fresh frozen M951 replay was attempted through Cursor three times but did not start: its API returned `resource_exhausted` after reconnect retries. Frozen-cohort category-sum integrity and measurement overhead remain unverified; do not use TSC shares or claim credible attribution until replay checks pass. No engine optimization, benchmark, game, seed, or default change. |




| 2026-12-07 | Codex + Cursor | Back-to-back `Instant` pair calibration predicts the actual in-walk overhead of sampled movegen timers closely enough to correct category estimates | n/a (diagnostic only; no Moves/Sec) | n/a (no game panel; no Win Rate claim) | **CALIBRATION TRANSFER FAILED / ATTRIBUTION NO-GO / NO CANDIDATE**: paired timed vs counts-only calls on the frozen M951 20-state cohort; position-major, 80 pairs/state (**1,600**); best/count parity **1,600/1,600**, all phases covered per state, op totals stable. Timed minus counts-only `remaining_traversal_ns` **471,849,700 ns**; predicted overhead from Instant calibration ÃƒÆ’Ã¢â‚¬â€ observed clock-pair count **289,092,525 ns**. Observed/predicted ratio **1.632**, paired bootstrap 95% CI **[1.457, 1.806]**; position-cluster CI **[1.525, 1.771]**, per-position ratios **0.930ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“2.991**. The calibration underpredicts actual instrumentation overhead and varies by position; do not use its category correction or prior calibrated shares. Isolated build; venv unchanged. No engine optimization, game, seed, benchmark, or performance claim. Artifact: `session_checkpoints/2026-12-07-m951-timer-overhead-validation.md` / `.json`. |




| 2026-12-07 | Cursor | Stratified uncertainty analysis of the count-only rack-timing M951 profile supports a diagnostic calibrated split | n/a (analysis only; no Moves/Sec) | n/a (no game panel; no Win Rate claim) | **PROVISIONAL BOUND / NOT ESTABLISHED ATTRIBUTION / NO CANDIDATE**: analyzed the saved 1,600-call position-major dataset only; no engine rerun. Stratified positionÃƒÆ’Ã¢â‚¬â€phase bootstrap, seed **20261207**, **5,000** replicates. Uncalibrated split **2.277ÃƒÆ’Ã¢â‚¬â€** parent, 95% CI **[2.262, 2.292]**. Aggregate-before-clamp calibrated split **0.468ÃƒÆ’Ã¢â‚¬â€**, CI **[0.442, 0.491]**; residual share **0.532**, CI **[0.509, 0.558]**. Category shares vs parent: empty **0.256** [0.240, 0.269], terminal **0.181** [0.171, 0.189], occupied **0.032** [0.030, 0.034]. Method 2 avoids per-call clamp bias, but still assumes the back-to-back Instant calibration transfers to in-walk intervals. Some positionÃƒÆ’Ã¢â‚¬â€phase strata exceed parent (max ratio **2.215**); calibration bias is unmeasured. This CI quantifies within-dataset timing variation only; it does not validate the correction. Keep as a diagnostic bound, not an established split. No tests, benchmark, game, seed, or engine change. Artifacts: `session_checkpoints/2026-12-07-m951-bestplay-walk-split-uncertainty.md` / `.json`. |




| 2026-12-07 | Codex + Cursor | Nested rack mutation timers and per-operation clock overhead cause the sampled best-play split overshoot; replacing nested clocks with sampled mutation counts will make the remaining split coherent | n/a (diagnostic only; no Moves/Sec) | n/a (no game panel; no Win Rate claim) | **PARTIAL SUPPORT / ATTRIBUTION STILL NO-GO / NO CANDIDATE / NO COMMIT**: frozen M951 20-state cohort, position-major, 1 ordinary warmup/state + 80 ordinary/profiled pairs/state (**1,600** calls); all 32 phases covered at least twice per position; best/count parity **1,600/1,600**. Isolated extension; venv unchanged. After removing nested rack clocks (rack mutation groups counted only), uncalibrated pooled exclusive split fell from prior **25.27 s** to **11.62 s**, but still exceeded parent `remaining_traversal_ns` **5.104 s** (**2.277ÃƒÆ’Ã¢â‚¬â€**); uncalibrated `split_trustworthy` **0/1,600**. Back-to-back `Instant` pair calibration (mean **48.044 ns**) reduced diagnostic-only calibrated pooled estimate to **2.539 s** (**0.498ÃƒÆ’Ã¢â‚¬â€** parent), with negative samples clamped: occupied 120, empty 36, terminal 47. This supports timer overhead as a contributor but does not validate the correction; calibrated results depend on subtraction/clamping and leave roughly half the parent bucket unclassified. Do not use category shares as established attribution. Full Rust suites: feature **148 passed, 0 failed, 4 ignored**; default **142 passed, 0 failed, 4 ignored**. No game, seed, benchmark, or performance claim. Raw artifact: `session_checkpoints/2026-12-07-m951-bestplay-walk-split-calibrated.md` / `.json`. |




| 2026-12-07 | Codex + Cursor | Rotating the every-32 sampling phase across repeated M951 best-play calls will remove fixed-ordinal bias enough for an exclusive traversal split | n/a (measurement diagnostic; not Moves/Sec) | n/a (no game panel; no Win Rate claim) | **HYPOTHESIS FAILED / ATTRIBUTION NO-GO / NO CANDIDATE / NO COMMIT**: isolated `maxscore-profile` wheel; frozen M951 20-state / 1,600-call workload; action-count sum **1,678,800**. Phase sequence matched call index mod 32 on **1,600/1,600**; all offsets appeared **50** times. Best/count parity **1,600/1,600**. Pooled raw-sample estimate (sum sampled ns / sum sampled ops ÃƒÆ’Ã¢â‚¬â€ total ops) was **25,269,949,345 ns**, versus parent `remaining_traversal_ns` **5,480,749,900 ns** (overshoot **19,789,199,445 ns**, ratio **4.611ÃƒÆ’Ã¢â‚¬â€**). Empty-cell estimate alone was **20,536,122,373 ns**. `split_trustworthy` **1/1,600**; overshoot **1,599/1,600**. Phase rotation did not resolve the discrepancy; suspect per-sample clock/pause overhead is being extrapolated, but that cause is not yet measured. Do not interpret category shares or repeat this estimator as attribution. Tests: feature suite **147 passed, 0 failed, 4 ignored**; default suite **142 passed, 0 failed, 4 ignored**. No game, seed, benchmark, or performance claim. Artifacts: `session_checkpoints/2026-12-07-m951-bestplay-walk-split-round-robin.md` / `.json`. |




| 2026-12-07 | Codex + Cursor | Every-32 sampled per-category timing can split best-play traversal into occupied lookup, empty-cell/rack-stack, and terminal callback costs on frozen M951 | n/a (instrumentation diagnostic; not Moves/Sec) | n/a (no game panel; no Win Rate claim) | **DIAGNOSTIC FAILED / NO CANDIDATE / NO COMMIT**: isolated `maxscore-profile` build; 20 frozen M951 mid-bag states, 1 warmup pass, 80 recorded passes, **1,600** calls; action-count sum **1,678,800**. Ordinary/profiled best move and count parity **1,600/1,600**; sample period **32**. But `split_trustworthy=false` and overshoot occurred on **all 1,600** calls: aggregate `walk_split_scaled_sum_ns` **25,562,190,160** vs parent `remaining_traversal_ns` **5,829,935,500**, overshoot **19,732,254,660 ns**. Empty-cell scaled estimate alone **20,681,601,465 ns**. Do not interpret category shares or repeat deterministic every-32 scaling as reliable attribution without fixing the estimator/measurement design. Full Rust suites passed: feature-enabled **146 passed, 0 failed, 4 ignored**; default **142 passed, 0 failed, 4 ignored**. No game, seed, benchmark, default change, or performance claim. Isolated wheel/site and 119,607-byte raw summary retained under `%TEMP%`; venv extension unchanged. Artifact: `session_checkpoints/2026-12-07-m951-bestplay-walk-split.md` / `.json`. |




| 2026-12-07 | Codex + Cursor | WPR CPU ETW + Samply source-line attribution for frozen M951 `generate_plays_best`, including a separate release-with-debuginfo build | n/a (diagnostic only; no Moves/Sec) | n/a (no game panel; no Win Rate claim) | **NO-GO / NO CANDIDATE / NO ENGINE CHANGE / NO COMMIT**: exact 20-state, 1 warmup, 80 recorded-pass workload; 1,600 calls and action-count sum **1,678,800**. WPR PID **29544** received 86 samples and PID **6172** received 88 samples. Samply 0.13.1 recognized the `.pyd`; both normal and isolated debug-build PDB identities matched. Yet each profile had **0** `.pyd` frames, Rust movegen symbols, or `movegen.rs` lines. The debug build used a temporary target/site and left repository Cargo files, venv, and release artifacts unchanged. This is ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œextension not sampled,ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â not a symbolication failure and not proof movegen was idle. Do not repeat Windows ETW/Samply for this attribution. Next: extend opt-in Rust best-play profiling to split traversal components. WPR stopped cleanly and is idle. Artifacts: `session_checkpoints/2026-12-07-m951-wpr-samply-debuginfo-source-feasibility.md`; ETLs/profiles remain under `%TEMP%`. No tests, game, seed, benchmark, or commit. |




| 2026-12-07 | Cursor | PerfView 4.0.2 ETW 1ms CPU-sample source-line attribution of frozen M951 native `generate_plays_best` | n/a (diagnostic pair only; not Moves/Sec; sampled/unsampled loop **5.800015200045891** / **5.650771399959922** s, ratio **1.0264112259234248**) | n/a (no game panel; no Win Rate claim) | **NO-GO / NO CANDIDATE / NO ENGINE CHANGE / NO COMMIT**: already-completed capture (temp `m951_perfview_etw_810xovq7`; ETL **23,544,175** bytes). 20 frozen M951 positions; 1 warmup; 80 recorded passes = **1,600** `best_play` calls; action-count sequence matched unsampled. Conversion log `[DONE 11:51:17 SUCCESS: ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦]`; CSV **2,322** bytes; process rc **1** is not conversion failure. Parser: 39 rows; exclusive sum **37.0**; 33 unresolved placeholders; **no** `scrabble_native` PDB/module frames, **no** Rust movegen symbols, **no** `movegen.rs` lines. Kernel/python frames only. Sample volume too low for exclusive source attribution. Exclusive movegen attribution remains prerequisite. Artifacts `session_checkpoints/2026-12-07-m951-perfview-etw-source-feasibility.md` / `.csv`; helper `...-m951-perfview-etw-smoke.py` (DONE-marker + SaveCPUStacksAsCsv rc). No capture/tests/benchmarks this closeout. |




| 2026-12-07 | Codex + Cursor | Sparse cross-mask bit iteration at sorted trie nodes with degree >=4 and fewer than half the edges accepted, on frozen M951 reply/own-response movegen states | n/a (local movegen profile; no `benchmark.py` run) | n/a (no game panel; no Win Rate claim) | **NO_CANDIDATE / SOURCE REVERTED / NO COMMIT**: 20 states, 120 paired stage observations, three AB/BA repeats, RNG 0. Best-play and count parity held on every timed pair and untimed counted replay. Treatment/control geomean of state-median reply+own total wall **0.992337**; paired bootstrap 95% CI **[0.956469, 1.032411]**; worst state **1.321183**. Reply-only geomean **1.005846** regressed; own-response geomean **0.974553** improved. Frozen gates failed (primary <=0.90; CI upper <1; worst <=1.25; reply <=1). Separate untimed counter replay: **2,373,064** eligible sparse nodes; **22,632,643** skipped edge checks; logical metadata **1,735,236 bytes**. Full `cargo test`: **143 passed, 4 ignored**. Full Mitsake pytest: **1689 passed, 3 skipped** in **801.04s**. Candidate Rust/native API and Python harness/test removed; do not retune this threshold. No game, Macondo, official seed, benchmark, default change, or commit. Artifacts: `session_checkpoints/2026-12-07-sparse-crossmask-edge-iteration-preregistration.md`, `...-profile.md`, `.jsonl`. |




| 2026-12-07 | Codex | Full validation of native pruned-trie diagnostic before scoped rollback | n/a (diagnostic only) | n/a (no game panel) | **TESTS PASS / CANDIDATE REVERTED**: `cargo test` **145 passed, 4 ignored** with configured embedded-Python paths; full Mitsake pytest **1688 passed, 3 skipped** in **789.38s**. The candidate was reverted because total-wall geomean was **1.524295** (95% CI **[1.020057, 2.399685]**, worst position **4.820992**) and failed every preregistered timing gate. Full validation does not change the NO_CANDIDATE decision. |




| 2026-12-07 | Cursor | Native per-solve endgame pruned trie on bounded exact diagnostic (construction included in total wall; frozen M951 bag-empty states) | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength claim) | **DIAGNOSTIC / NO_CANDIDATE / NO COMMIT**: prereg written first. Control `prune_endgame_trie=False` vs True; RNG **0**; threshold **6**; 5s; 5 paired AB/BA; `root_order=0`; `internal_order=0`; `streaming=false`; `tt_action_ordering=false`; `fallback_policy=0`. Integrity 80/80 complete, fallback 0, exact score and selected legal-action parity 100%. Primary total-wall geomean of 8 position-median ratios **1.524295**; paired bootstrap 95% CI **[1.020057, 2.399685]**; worst-position median **4.820992**. Frozen gates FAIL (geomean<=0.90; CI upper<1; worst<=1.25). Secondary solver elapsed geomean **0.700951**, CI **[0.584051, 0.803181]**; nodes geomean **1.0**; construction ratios undefined (control build 0). Focused pytest **12 passed** (bridge+screen+fallback). Do not retune. No production/default/global-trie change, game, Macondo, benchmark, or official seed. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-endgame-pruned-trie-native-preregistration.md`, `...-profile.md`, `.jsonl`. |




| 2026-12-07 | Cursor | Endgame pruned-word-graph local correctness/count diagnostic (independent overlay; frozen M951 bag-empty states) | n/a (word-set counts only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength claim) | **DIAGNOSTIC / COMPLETENESS PASS / NO ENGINE CHANGE / NO COMMIT**: prereg written first. Independent line-constrained Python-trie overlay; no GPL copy; no `init_trie`. Synthetic: empty board no-prune; occupied completeness OK (2 legal-play words ÃƒÂ¢Ã…Â Ã¢â‚¬Â  6 pruned of 6). M951 in-place: 8/8 positions, `missing_legal_play_word_count=0`; full lexicon **196601** words / **3036662** trie bytes; pruned words **131, 175, 190, 230, 500, 520, 569, 3582**; word-count ratio **0.000666ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0.018220**; pruned trie bytes **1371ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“36868**. Focused pytest **6 passed**. Checker exit 0. Not Macondo ~20% time, not keep/revert. Do not wire into engine. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-endgame-pruned-word-graph-preregistration.md`, `...-diagnostic.md`, `.json`. |




| 2026-12-07 | Cursor | Exact-endgame generator-order screen: bounded diagnostic `internal_order` 4 vs 0 on eight frozen M951 bag-empty eligible public states | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength/decision-quality claim) | **DIAGNOSTIC / NO_CANDIDATE / NO CODE CHANGE / NO COMMIT**: prereg written first. Same eight M951 bag-empty public positions; `native_solve_exact_bounded_diagnostic` only; control `internal_order=0` vs treatment `4`; `root_order=0`; `streaming=false`; `tt_action_ordering=false`; `fallback_policy=0`; 5 paired AB/BA repeats; 5s cap; diagnostic RNG **0**. Integrity 80/80 complete, fallback 0, exact score and selected legal-action parity 100%. Treatment/control elapsed geomean of 8 position-median ratios **1.461737**; paired bootstrap 95% CI **[0.963093, 3.064314]**; worst-position median **17.760092**. Nodes geomean **1.670984**, CI **[0.996253, 4.134087]**; `alpha_beta_cutoffs` geomean **1.623050**, CI **[1.031747, 3.566016]**. Frozen primary gates FAIL (geomean<=0.90; CI upper<1; worst-position <=1.25). **NO_CANDIDATE**. Bounded diagnostic path only, not unbounded-production evidence. Do not retune. No engine change, tests, game, benchmark, or official seed. Next: source audit of a distinct remaining integration gap after these exact-search screens (no game, no Macondo panel). Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-generator-order-preregistration.md`, `...-generator-order-profile.md`, `.jsonl`. |




| 2026-12-07 | Cursor | Exact-endgame streaming screen: bounded diagnostic `streaming` True vs False on eight frozen M951 bag-empty eligible public states | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength/decision-quality claim) | **DIAGNOSTIC / NO_CANDIDATE / NO CODE CHANGE / NO COMMIT**: prereg written first. Same eight M951 bag-empty public positions; `native_solve_exact_bounded_diagnostic` only; control `streaming=false` vs treatment `true`; `root_order=0`; `internal_order=0`; `tt_action_ordering=false`; `fallback_policy=0`; 5 paired AB/BA repeats; 5s cap; diagnostic RNG **0**. Integrity 80/80 complete, fallback 0, exact score and selected legal-action parity 100%. Treatment/control elapsed geomean of 8 position-median ratios **0.976530**; paired bootstrap 95% CI **[0.645075, 2.013240]**; worst-position median **10.986793**. Nodes geomean **1.670984**, CI **[0.996253, 4.134087]**; `generated_actions` geomean **0.333618**, CI **[0.203315, 0.653780]**; cutoff/interruption ratios undefined (control medians 0). Frozen primary gates FAIL (geomean<=0.90; CI upper<1; worst-position <=1.25). **NO_CANDIDATE**. Bounded diagnostic path only, not unbounded-production evidence. Do not retune. No engine change, tests, game, benchmark, or official seed. Next remaining distinct exact-search knob: bounded `internal_order=4` (preserve generator order instead of sorting history); screen separately. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-streaming-preregistration.md`, `...-streaming-profile.md`, `.jsonl`. |




| 2026-12-07 | Cursor | Exact-endgame MTD(f) screen: bounded diagnostic `root_order` 14 vs 0 on eight frozen M951 bag-empty eligible public states | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength/decision-quality claim) | **DIAGNOSTIC / NO_CANDIDATE / NO CODE CHANGE / NO COMMIT**: prereg written first. Same eight M951 bag-empty public positions; `native_solve_exact_bounded_diagnostic` only; control `root_order=0` vs treatment `14`; `internal_order=0`; `streaming=false`; `tt_action_ordering=false`; `fallback_policy=0`; 5 paired AB/BA repeats; 5s cap; diagnostic RNG **0**. Integrity 80/80 complete, fallback 0, exact score and selected legal-action parity 100%. Treatment/control elapsed geomean of 8 position-median ratios **0.745165**; paired bootstrap 95% CI **[0.417883, 1.161526]**; worst-position median **1.687382**. Nodes geomean **0.970321**, CI **[0.450662, 1.785578]**; `mtdf_passes` ratio undefined (control median 0; treatment medians 2ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“21). Frozen primary gates: geomean<=0.90 PASS; CI upper<1 FAIL; worst-position <=1.25 FAIL. **NO_CANDIDATE**. Bounded diagnostic path only, not unbounded-production evidence. Do not retune. No engine change, tests, game, benchmark, or official seed. Next remaining distinct exact-search knob: bounded `internal_order=4` (preserve generator order instead of sorting history); screen separately. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-mtdf-preregistration.md`, `...-mtdf-profile.md`, `.jsonl`. |




| 2026-12-07 | Cursor | Exact-endgame TT action-order screen: bounded diagnostic `tt_action_ordering` True vs False on eight frozen M951 bag-empty eligible public states | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength/decision-quality claim) | **DIAGNOSTIC / NO_CANDIDATE / NO CODE CHANGE / NO COMMIT**: prereg written first. Same eight M951 bag-empty public positions; `native_solve_exact_bounded_diagnostic` only; control `tt_action_ordering=false` vs treatment `true`; `root_order=0`; `internal_order=0`; `streaming=false`; 5 paired AB/BA repeats; 5s cap; diagnostic RNG **0**. Integrity 80/80 complete, fallback 0, exact score and selected legal-action parity 100%. Treatment/control elapsed geomean of 8 position-median ratios **1.012645**; paired bootstrap 95% CI **[0.974790, 1.052441]**; worst-position median **1.101336**. Nodes geomean **1.0**, CI **[1, 1]**; TT probes/hits/promotions ratios undefined (non-positive control values). Frozen primary gates FAIL (geomean<=0.90; CI upper<1); worst-position <=1.25 PASS. **NO_CANDIDATE**. Bounded diagnostic path only, not unbounded-production evidence. Do not retune. No engine change, tests, game, benchmark, or official seed. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-tt-action-order-preregistration.md`, `...-profile.md`, `.jsonl`. |




| 2026-12-07 | Cursor | Exact-endgame PVS screen: production SearchAgent root_order 13 vs 0 on eight frozen M951 bag-empty eligible public states | n/a (diagnostic clocks only; no engine benchmark; no Moves/Sec) | n/a (no Macondo panel; no Win Rate; no strength/decision-quality claim) | **DIAGNOSTIC / INCONCLUSIVE / NO_CANDIDATE / NO CODE CHANGE / NO COMMIT**: prereg written first. 80/80 timed solves complete, fallback 0, exact score-difference parity 100%, selected legal-action parity 100%; diagnostic RNG **0**, threshold **6**, 5s/solve, 5 paired AB/BA repeats. Geomean of 8 position-median `exact_seconds` treatment/control ratios **0.700263**; paired bootstrap 95% CI **[0.422309, 1.030368]**; worst-position median **1.086219**. Frozen gates: exact-time geomean<=0.90 PASS; CI upper<1 FAIL; worst-position ratio<=1.25 PASS. Secondary wall geomean **0.701650** CI **[0.425172, 1.031878]**; nodes geomean **0.629172** CI **[0.330683, 1.008454]**. Do not retune PVS. No engine change, tests, game, benchmark, or seed reservation. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-pvs-preregistration.md`, `...-pvs-profile.md` / `.jsonl`. |




| 2026-12-07 | Cursor | M-951 exact-endgame diagnostic: bag-empty combined-rack ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤6 public decisions on 20 `independent_sampling` control traces | n/a (diagnostic clocks only; no engine benchmark) | n/a (no Macondo panel; no strength/decision-quality claim) | **DIAGNOSTIC / NO COMMIT / NO ENGINE CHANGE**: 20 traces; 236 search-seat public decisions; **8** eligible (`bag_count_before==0` and combined public rack tiles ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤6); **21** bag-empty over threshold. All 8 selected solves completed (`exact_solves=1`, fallback=0); diagnostic RNG seed **0**. Warm wall ms min/median/mean/max **1.189 / 24.695 / 140.384 / 436.269**; Rust `exact_seconds` **0.00111 / 0.02461 / 0.14028 / 0.43615**; nodes **5 / 257.5 / 2695.1 / 9553**. Three combined-tile=6 cases **266ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“436** ms / **3194ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“9553** nodes. Wall-minus-solver median **~0.085** ms; does **not** support Python/GIL clone optimization. Solver runtime can matter in those three six-tile cases; **no** optimization candidate selected. Do not repeat compact-key prototype (full-solve ratio **1.0012**) or clone/GIL redesign. Artifacts omit rack/board/move/score data. No tests, game, benchmark, seed reservation, or outcome analysis. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-exact-endgame-profile.md` / `.json` / `.jsonl` / `.py`. |




| 2026-12-07 | Cursor | M-951 production-like 12ÃƒÆ’Ã¢â‚¬â€8 depth-2 stage attribution plus one-shot first-call `generate_plays_best` profile (same 20 mid-bag public positions) | n/a (diagnostic clocks only; no engine benchmark) | n/a (no Macondo panel; no strength/decision-quality claim) | **DIAGNOSTIC / NO COMMIT / NO ENGINE CHANGE**: 20 M951 `independent_sampling` control traces, one eligible mid-bag predecision public position each; existing 12 candidates ÃƒÆ’Ã¢â‚¬â€ 8 trials, depth 2, 6000 ms cap; 3 samples/position = 60; zero cap hits/overruns. Median wall **829.228** ms, mean **933.024**, max **2179.808**; median trial body **807.191** ms; median reply generation **282.221** ms (0.529 median share), own response **294.920** ms (0.423), cross masks **12.430** ms (0.015), refill/draw **7.099** ms, setup **0.556** ms; reply/response dominance varies by position. Separate one-shot first-call profile on the same 20 positions, diagnostic RNG seed **0**: 60 samples, both reply/own-response captures present, stage IDs correct, profiled best/count parity, no caps. Median opponent reply total/walk/dedup/scoring/residual = **1.781/1.735/0.253/0.314/1.140** ms, visits **16255**; own response = **1.804/1.755/0.331/0.482/1.034** ms, visits **15431**. Only first call per stage per sample is instrumented; those medians are diagnostic, not representative of all calls. Provides 12ÃƒÆ’Ã¢â‚¬â€8 production-like stage attribution; does **not** select an algorithm candidate. Prior compact dedup and shadow-bound optimizations remain closed after wall gates; do not revive them. No tests, benchmark, game, or seed reservation. Next unused official seed remains **20299175**. Artifacts `session_checkpoints/2026-12-07-m951-production-stage-profile.md` / `.jsonl` and `session_checkpoints/2026-12-07-m951-movegen-call-profile.md` / `.jsonl`. |




| 2026-12-07 | Cursor + Codex | Reusable root-census audit helper (scan-all-turns integrity; not a runner) | n/a (reliability/integrity-only; no engine benchmark) | n/a (no Macondo panel) | **PASS / WORKING TREE**: `mitsake/scrabble_engine/root_census_audit.py` plus `mitsake/tests/test_root_census_audit.py`. After integrity failures the helper still scans every turn, accumulates visits, and independently reports record shape, per-root quota, total reconciliation, and cap/fallback checks. Reusable audit code; **not** wired into a distinct future runner. Frozen M-958/M-959 scripts/artifacts unchanged. Focused census tests **6 passed**; full Mitsake pytest **1671 passed, 3 skipped** in **778.76s** (supersedes the prior latest full-suite figure **1665/3**). No engine algorithm change, no benchmark or seed panel, no Moves/Sec or Win Rate evidence, no commit, no promotion. Next unused official seed remains **20299175**. Checkpoint `session_checkpoints/2026-12-07-root-census-audit-helper.md`. |




| 2026-12-07 | Cursor + Codex | M-958 Windows helper UTF-8 capture reliability | n/a (helper-only reliability fix; no engine benchmark) | n/a (no Macondo panel) | **PASS / WORKING TREE**: explicit UTF-8 replacement decoding and None-safe output hashes/failure formatting across traced and subprocess helper paths. Focused helper tests **30 passed**; full Mitsake pytest **1665 passed, 3 skipped** in **856.99s** (then-current latest; later superseded by the root-census helper full suite **1671/3**). No Rust/Go engine or default changed. No benchmark or seed invocation because the helper change does not affect Moves/Sec or the frozen-heuristic root panel. No performance/strength claim and no commit. This supersedes the immediately preceding failed-run/reset row: stale route metadata caused two unrelated failures and was corrected while keeping the LOOP ACTIVE. |




| 2026-12-07 | Cursor + Codex | M-958 helper UTF-8 capture repair and M-959 route reconciliation | n/a (no algorithm change; benchmark not run) | n/a (no Macondo match) | **FULL TEST GATE FAIL / RESET**: focused helper tests passed **30/30**. Full pytest attempt 1: **1 failed, 1664 passed, 3 skipped**; `test_lifecycle_section_does_not_name_next_fresh_seed` found TASK's next-seed parser returning **20299015**, already present in the lifecycle table. After routing correction, focused lifecycle test passed **1/1**, but full pytest attempt 2 again had **1 failed, 1664 passed, 3 skipped**: `test_ops_dashboard_state::test_parse_tasks_active_loop_phase` failed (`assert None is not None`) because Cursor marked the current LOOP row `DONE`; the dashboard requires an active loop. Ran `git reset --hard HEAD` after each full-suite failure. Helper code/tests are reverted. No benchmark, game, or seed invocation. Do not mark this active loop DONE; keep seed routing and dashboard phase metadata consistent before another full gate. |




| 2026-12-07 | Cursor + Codex | LANE-ANCHOR-MASK ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â per-scan-line 15-bit anchor membership mask in `covers()` | paired baseline **211408.20** ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ candidate **238629.30** legal plays/s; geo ratio **1.12926**, 95% CI **[1.04714, 1.21781]**; arithmetic delta **+27221.10**, 95% CI **[+11643.59, +42798.61]** | Paired score-rate delta **0.000**, 95% CI **[0,0]**; both arms **0.725** (29-11-0), exact outcomes/spreads **40/40**; not Macondo. Supplemental root score_rate **0.425** (17-23-0), 95% CI **[0.26985, 0.58015]**, descriptive versus frozen heuristic only. | **KEEP** by preregistration: paired wall geo **0.98255**, 95% CI **[0.97402, 0.99116]**; mean wall delta **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.19934 s/game**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.29415, ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.10453]**. Full Rust **142 passed/4 ignored**, full pytest **1632 passed/3 skipped**, release maturin passed. Supplemental root `benchmark.py`: Moves/Sec **324784.41**, mean spread **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢8.875**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢37.9403, +20.1903]**; not a paired comparator or gate. Paired seeds **20299015ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299054 CONSUMED**; root seeds **20299055ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299094 CONSUMED**. Artifacts `BENCH-paired-prescreen-20299015.json`, `BENCH-root-harness-20299055.json`, `BENCH-champion_vs_heuristic_20299055_40games.json`; prereg `2026-12-07-lane-anchor-mask-preregistration.md`. Internal frozen-heuristic screen only; no champion/default promotion or Macondo claim. |




| 2026-12-07 | Cursor | LANE-ANCHOR-MASK ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â source-only review of replacing `covers()` HashSet membership with a per-lane 15-bit mask | n/a (not implemented or measured) | n/a (no game run) | SEMANTIC GO for a later isolated cycle, but not frozen or measured. A lane mask built from that line's sorted `lane_anchor_indexes` is equivalent to the global anchor HashSet; retain the explicit empty-board center predicate and test every placed tile. Candidate is distinct from start-reach and compact dedup, but expected throughput gain is modest and unmeasured. Existing paired ZIPs do not match current compile inputs: HEAD `e72ac1e0` is ahead 1 and the worktree is dirty across native, Python, tests and harness. First create a new baseline snapshot of the intended current default, then apply only this change and package its candidate; keep seed `20299015` unreserved until both bundles and prereg are reviewed. Full source audit: `2026-12-07-lane-anchor-mask-review.md`. |




| 2026-12-07 | Cursor + Codex | MAX-SCORE-PROFILE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â classify covers-false terminal origins by next-anchor tile reachability | n/a (count-only diagnostic; no benchmark) | n/a (no game run) | DIAGNOSTIC PASS; no algorithm change or promotion. Same after-one-greedy fixture, exact parity **29/406**. Reconciled `covers_eval_calls=2218=406 passing+1812 false`; `record_calls=2219` includes one empty short-circuit. All 1,812 false records had a next rightward anchor; **126** had fewer remaining rack tiles than empty squares needed to reach it, **1,686** had enough. Reachability is only a tile-count possibility, not proof of a legal extension. Since only 126/1812 are even tile-count-prunable and scan-line start-reach already failed its paired throughput gate, do not repeat that pruning family. Feature-gated counters, focused Rust **3 passed**, Python **2 passed/1 skipped**, exact seedless profile; default extension restored. No official seed or benchmark. Checkpoint `2026-12-06-maxscore-covers-false-reach.md`. |




| 2026-12-06 | Cursor + Codex | MAX-SCORE-PROFILE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â count covers-passing record origins on after-one-greedy fixture | n/a (count-only diagnostic; no benchmark) | n/a (no game run) | DIAGNOSTIC PASS; no algorithm change or promotion. Exact parity **29/406**. `record_calls=2219`, `covers_eval_calls=2218`, `covers_passing_records=406`; all **406** accepted keys unique (`hist={1:406}`), so no post-covers duplicate records on this fixture. The other **1812** covers evaluations fail `covers()` (plus one empty-record short circuit); this supersedes the earlier ambiguous ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ1813 covers/dedup dropÃƒÂ¢Ã¢â€šÂ¬Ã‚Â interpretation. Categories: opposite-orientation single-tile **0**, same-lane extra starts **0**, leftmost placed differs from leftmost covered anchor **162**, ambiguous **0**. A leftmost-covered-anchor-only emission rule would therefore be incomplete on this fixture. Feature-gated origin capture; default extension restored. Focused validation: feature Rust **3 passed**, Python **2 passed/1 skipped**, exact profile parity. No seed, benchmark, or full-suite run. Checkpoint `2026-12-06-maxscore-covers-origin.md`. Next diagnostic: classify the **1812 covers-false** origins; do not infer a safe skip from this fixture. |




| 2026-12-06 | Cursor + Codex | MAX-SCORE-PROFILE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â exact branch counts inside residual walk bucket (compile-time opt-in diagnostic) | n/a (no benchmark) | n/a (no game run) | COUNTERS ONLY; sampled time split rejected as untrustworthy. After-one-greedy parity **29/406**, 8,924 visits: empty-cell handling **7,667**, occupied child lookup **1,257**, terminal/record prologue **8,914**. Sampled category times overshot nested residual by **913,269 ns**; do not use them or their shares. Feature-gated only; default API absent. No seed. Checkpoint `2026-12-06-maxscore-walk-split-sample.md`. |




| 2026-12-06 | Cursor + Codex | MAX-SCORE-PROFILE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â seedless diagnostic on the official uncached legal-plays path; compile-time opt-in only | n/a (not a benchmark) | n/a (no game run) | DIAGNOSTIC PASS, no promotion claim. Default build excluded profiler: cargo **140 passed/4 ignored**, full pytest **1630 passed/1 skipped**; default API absent. Feature build: cargo profile tests **3 passed**; focused pytest **2 passed/1 skipped**; exact max-score/count parity on sample opening, after-one-greedy, and empty AEINRST. After-one-greedy warm call means: Python mask pack **114715 ns**, profiled PyO3 **1033405 ns**, native setup/walk **17270/986345 ns**; nested dedup/score/remainder **197515/188930/599900 ns**; **406** plays, max score **29**, cache disabled. First mask pack **720500 ns**. Instrumented-only; not Moves/Sec or a keep/revert court. Default extension restored; seed **20299015** remains unused/unreserved. Full bucket tables: `session_checkpoints/2026-12-06-maxscore-python-legal-plays-path.md`; feature gates and exact native path: `session_checkpoints/2026-12-06-maxscore-profile-feature-opt-in.md`. |




| 2026-12-06 | Cursor | MAX-SCORE-PROFILE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â seedless diagnostic-only timing on the official uncached path | n/a (full-suite gate failed before profile) | n/a (no game/benchmark run) | FAIL / REVERTED: cargo **142 passed, 4 ignored**; full pytest **1 failed, 1631 passed, 1 skipped**. Exact failure: `tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening`, `baseline.last_stats.depth2_trials_full` was 0 under the **1200 ms** cap; reply took **1.36638630006928 sec**. This is the known depth-2 opening cap assertion. Seedless diagnostic was not run; no profile metrics or seeds. Scoped rollback removed only the max-score PROFILE API, script, and focused test; existing best-play profile and unrelated work preserved. Prior final-source suite before this instrumentation passed (cargo 140/4 ignored; pytest 1630/1 skipped). Checkpoint `2026-12-06-maxscore-profile-uncached-path-correction.md`. No commit. |




| 2026-12-06 | Codex | Final-source verification after scoped rollback of SEARCH-ROOT-EXCHANGES | n/a (test run) | n/a (test run) | PASS: `cargo test` **140 passed, 4 ignored**; rebuilt native extension from reverted Rust source with `maturin develop --release`; full pytest **1630 passed, 1 skipped** in 800.35 sec. Exchange-root implementation and exchange-only control path absent from source. No commit. |




| 2026-12-06 | Cursor | SEARCH-ROOT-EXCHANGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â opt-in native depth-2 exchange roots vs v3 play-only native (NWL23/WESPA 6ÃƒÆ’Ã¢â‚¬â€4 max_score legacy depth 2, frozen heuristic) | 187448.06884874892 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 183560.0069432194 legal plays/s; ratio 0.9836761350, 95% CI [0.9177430937, 1.0543459768]; arithmetic delta mean -3888.0619055, 95% CI [-16680.3754666, +8904.2516556], n=20 batches; throughput point-estimate FAIL (<1) | n/a (not Macondo; not promotion; paired score_rate 0.475ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢0.500; score_rate_delta mean +0.025, SE 0.1213571757, 95% CI [-0.2204679731, +0.2704679731]) | FAIL / REVERTED: primary gate FAIL (CI lower bound not >0); throughput point estimate FAIL; wall geomean 0.9888564135, 95% CI [0.8223904201, 1.1890179930] PASS (point ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤1); aggregate panel wall 714.8188024 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 687.5015346 sec. Tests before measurement: cargo 143 passed/4 ignored; full pytest after harness update vs exact v3 candidate 1641 passed/1 skipped; focused harness 109 passed (do not override metric FAIL). Candidate search_root_exchanges impl and exchange-only CLI/env removed; general rollout-depth harness option remains. Seeds 20298895ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298934 and 20298975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299014 CONSUMED. Failed descriptive 20298935ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298974 remains INVOKED_RETIRED. Artifacts `BENCH-paired-prescreen-20298895.json`, `BENCH-paired-prescreen-20298895_40games_baseline.json`, `BENCH-paired-prescreen-20298895_40games_candidate.json`, `BENCH-root-harness-20298975.json`, `BENCH-champion_vs_heuristic_20298975_40games.json` (descriptive 19-0-21; score_rate 0.475, 95% CI [0.3182706890, 0.6317293110]; Moves/Sec 207983.2796; 439.8026 sec panel; not paired court). Bundles retained. No promotion. No commit. No hard reset. Do not repeat: exchange roots at depth 2 did not establish a reliable score-rate gain and reduced legal-plays/sec point estimate 1.63%. Next unused 20299015. |




| 2026-12-06 | Cursor | SEARCH-ROOT-EXCHANGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â descriptive `benchmark.py --base-seed 20298935 --games 40` with candidate PYTHONPATH and `MITSAKE_SEARCH_ROOT_EXCHANGES=1` (no paired arm) | n/a (no Moves/Sec; command failed before games) | n/a (not Macondo; not promotion; frozen-heuristic opponent unused; no score_rate) | HARNESS FAILURE (exact; no metric; no keep/revert inference): immediate `ValueError: search_root_exchanges requires rollout_depth=2`. Root row **20298935ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298974** `INVOKED_RETIRED`; never reuse. No panel or root JSON artifact. Paired **20298895ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298934** still `RESERVED_NOT_INVOKED` (no paired arm invoked). Original prereg depth 1 incompatible with candidate. Depth mismatch later fixed in harness (`--candidate-search-root-exchanges` sets both arms depth 2; env candidate-only; root `--search-rollout-depth`). Focused 109 tests passed; full pytest still due. Docs/ledger amended pre-measurement: paired court 6ÃƒÆ’Ã¢â‚¬â€4 max_score legacy WESPA uniform depth 2 both arms; replacement descriptive **20298975ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20299014** `RESERVED_NOT_INVOKED` (`benchmark.py --base-seed 20298975 --games 40 --search-rollout-depth 2`); next unused **20299015**. Scoring gates unchanged. v3 identities unchanged. No commit. |




| 2026-12-06 | Cursor | SEARCH-ROOT-EXCHANGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â exact v3 bundle cargo/pytest gates (docs only; no match) | n/a (no match; no official seed invocation; no metrics) | n/a (not Macondo; not promotion; no paired metrics) | PREMEASUREMENT GATES PASS: exact v3 candidate zip `c21443e6072ef73e046f7c809acec027515c5beb8216f784b11af5786af2503e` pyd `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046`; baseline zip `0e20efca8f5a807df95118fb92ef94c7632f589a9006b5aed6ec34eb34688871` pyd `76b1b37306858b43129bdb8cb36edddee7e976937c56ce6030bed332636779b8`. Cargo **143 passed, 4 ignored**. Pytest against that candidate `.pyd` **1634 passed, 1 skipped** (not v1 1630/4 or v2 1616/18). Seeds **20298895ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298974** still `RESERVED_NOT_INVOKED`; next unused **20298975**. Keep/revert score/wall/throughput still unmeasured. No commit. |




| 2026-12-06 | Cursor | SEARCH-ROOT-EXCHANGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â opt-in native depth-2 exchange roots vs source-matched play-only native (shared mode-0 refill, union deadline, M795 parallel refill) | n/a (no match; no official seed invocation; no metrics) | n/a (not Macondo; not promotion; no paired metrics) | PREREG AMENDMENT / V3 BUNDLES ONLY: v1 clean invalid (1630/4 fail/1 skip). v2 matched invalid (candidate 1616/18 fail/1 skip; rebuilt baseline same 18 M795 failures) because both omitted pre-reply root refill from `parallel_legacy_trial_value`; fused KEEP pyd passed those 18. v3 baseline zip `0e20efcaÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` pyd `76b1b373ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` digest `e2474b6aÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`; candidate zip `c21443e6ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` pyd `d9a0bc4bÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` digest `030bda60ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`; Python 146 identical; shared PDB `71b828a7ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`; 148 non-native identical; native `lib.rs`+`search.rs` only. Focused pyd: baseline 18 M795+5 parity/telemetry; candidate those+8 exchange. `--validate-only` 20298895/40 ok=true; rows still RESERVED_NOT_INVOKED; next unused 20298975. Full cargo/pytest still due. Gates unchanged. v1/v2 zips preserved. No commit. |




| 2026-12-06 | Cursor | SEARCH-ROOT-EXCHANGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â opt-in native depth-2 exchange roots vs source-matched play-only native (same two default-path Python-parity fixes) | n/a (no match; no official seed invocation) | n/a (not Macondo; not promotion; no paired metrics) | SUPERSEDED PREMEASUREMENT (v2 matched zips invalid): v1 clean candidate pytest 1630 passed / 4 failed / 1 skipped (parity TEA (7,5,T) vs (7,7,T); union fallback 4 vs 0). Fixed candidate cargo exchange 3 + union deadline 2; four pytest nodes 5 pass; exchange pytest 8 pass; pyd `1afeb754ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`. v1 zips never use. Matched baseline zip `7ff9fb10ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` pyd `bd2ecc1cÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` digest `545eff0aÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`; candidate zip `4e23147dÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` pyd `1afeb754ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` digest `fae4d6ccÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`; Python 146 files identical; 148 non-native members identical; native `lib.rs`+`search.rs` only. `--validate-only` 20298895/40 ok=true; rows still RESERVED_NOT_INVOKED; next unused 20298975. Later shown both v2 natives omitted M795 pre-reply root refill. Full cargo/pytest still due. Gates unchanged. No commit. |




| 2026-12-06 | Cursor | OPENING-2LS-VOWEL-PENALTY ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â opt-in empty-board ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.7 per nonblank AEIOU on axis 2/6/8/12 (`MITSAKE_OPENING_2LS_VOWEL_PENALTY=1` candidate workers only) | 210714.25133894134 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 219571.8325727131 legal plays/s; ratio 1.03823066267776, 95% CI [0.9569619430865184, 1.126401020136332]; arithmetic delta CI [-9846.933517475225, 27562.09598501878]; point gain, uncertainty includes regression | n/a (not Macondo; not promotion; paired score_rate_delta mean -0.0125, 95% CI [-0.10473394064050535, 0.07973394064050536]) | FAIL / REVERTED: primary score_rate mean slightly negative/inconclusive (need >0 and CI lower >0); wall geomean 1.0894729537793095, 95% CI [0.9821804407449493, 1.208486004991458] FAIL (need ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¤1); spread delta -4.1, 95% CI [-18.574606415916502, 10.374606415916503]. Tests before measurement: Rust 146 passed/4 ignored; release maturin passed; pytest 1625 passed/1 skipped (one stale seed-pointer assertion then rerun pass). Restored only opening-2LS symbols in `evaluate.rs` plus this cycle's env CLI in `paired_engine_benchmark.py`. Seeds 20298815ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298854 and 20298855ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298894 CONSUMED. Artifacts `BENCH-paired-prescreen-20298815.json`, `BENCH-root-harness-20298855.json` (descriptive 281680.3690797408 plays/s; 25-0-15; score_rate 0.625, CI [0.47305745012821965, 0.7769425498717804]; mean spread 13.475, CI [-18.590853392986638, 45.54085339298664]; not paired court). Candidate zip retained. No commit. No hard reset. |




| 2026-12-06 | Codex + Cursor | Remove Python attach/refcount work from exact-search child snapshots | n/a (read-only code audit) | n/a (no match) | DOES NOT CLEAR BAR: exact endgame PyO3 functions call Rust solvers without `py.detach`, so the GIL remains held. In installed PyO3 0.29.3, `Python::attach` returns the already-attached guard on that thread; `clone_ref` is a `Py_INCREF`, not a GIL reacquisition. Replacing it with `Arc` would trade refcount work for an atomic increment and would leave rack/bag/board copies intact. No implementation, test, profile, benchmark, match, or seed. Before any state-clone redesign, measure attach/refcount share against Vec/board cloning and movegen on full exact fixtures; the M-668 compact-key micro gain (2.08x) did not transfer to full solves (ratio 1.0012). Checkpoint `AI_Vault/session_checkpoints/2026-12-06-endgame-clone-gil-audit.md`. |




| 2026-12-06 | Codex + Cursor | Attribute the opening-cap time to the actual native depth-two move-generation calls | n/a (instrumented diagnostic) | n/a (no match) | NO MOVEGEN BOTTLENECK FOUND: exact Rust-test call-site capture (test RNG 11; no official seed) measured first opponent reply 2.006ms and first own response 0.826ms; captured best/count matched ordinary `best_play` for both. Instrumented search completed 8/8 trials without cap hit; native call 66.884ms, total reply generation 19.873ms, own response 37.926ms. A cold/warm split measured `_ensure_trie` at 1326.501ms and warm `choose` at 46.665ms (8/8, no cap). Component profile: Python `serialize_trie_for_native` 1246.718ms for 3,036,662 bytes; Rust `init_trie` 34.825ms; KLV2 sync 11.419ms; aggregate 1292.991ms. `benchmark.py` runs one multi-game `match_eval` process per arm, which reuses the process-global native trie; therefore this is panel startup, not a per-game search cost. Prioritize warm decision costs unless a production runner restarts per game. These results supersede the earlier 1.305614s attribution to a single native reply; do not optimize best-play generation from it. Full Rust tests 140 passed/4 ignored; pytest 1623 passed/1 skipped. Diagnostic only; no benchmark, match, official seed, algorithm change, or promotion. Checkpoint `AI_Vault/session_checkpoints/2026-12-06-native-depth2-callsite-profile.md`. |




| 2026-12-06 | Codex + Cursor | Post-M-957 target-selection audit: distinguish root sampling instability from an untried intervention | n/a (read-only; no engine change) | n/a (no match) | NO CANDIDATE / NO SEED: M-957 diagnosed unstable independent 8-trial choices (block agreement 0.417, 95% CI [0.269, 0.565]; cross-fit regret +3.68, [1.31, 6.05]). Cursor verified M-950/M-951 already tested shared opponent-rack worlds across roots at 12x8; M-951 failed preregistered Macondo advancement. Follow-up confirmed EX-225 legal-state transitions were already tested (ambiguous, default-off) and the apparently missing Macondo PR #531 six-tile imputation belongs to a RangeFinder route closed by M-548/M-552/M-553/M-783. No distinct currently supported target identified. Do not retune on consumed data or reserve 20298715. Next: find a new pinned-source mechanism with a concrete unclosed Mitsake gap. Cursor made no edits; routing files record this disposition. No source, tests, benchmark, match, seed, or default changed. |




| 2026-12-06 | Codex + Cursor | M-956 Macondo datapath and stock v0.13.9 helper compatibility | n/a (support validation; no engine change) | n/a (no match) | SUPPORT FIX / NO MATCH: launcher binds `MACONDO_DIR=<install-root>` and `MACONDO_DATA_PATH=<install-root>/data`; pinned helper builds against checksum-verified stock Macondo v0.13.9 after removing the invalid local `replace` and omitting only unavailable optional inference-diagnostics JSON. Go `go test ./...` passed; one seedless SIMMING_BOT CGP call resolved local NWL23 KWG and returned in 7.398s. Full pytest 1623 passed, 1 skipped. No match, seed, benchmark, NWL23 transfer, commit, or promotion. M-956 seeds remain retired. Checkpoint `AI_Vault/session_checkpoints/2026-12-06-m956-context-bound-stock-v0139.md`. |




| 2026-12-06 | Codex + Cursor | Recheck Python opening-cap diagnostic at exact test settings | n/a (diagnostic only) | n/a (no games) | Exact test passed once: root 318.7ms; reply 859.6ms; 6/8 full trials; cap hit; wall 1277.8ms. This contradicts treating root generation as the dominant cost; earlier 8-candidate/8-trial union profile was not comparable. Do not add root-native dispatch based on it. Timing remains variable; no engine change or seed use. |




| 2026-12-06 | Cursor | Audit current root benchmark harness | n/a (no live timing) | n/a (no live match) | Focused harness tests 31 passed. Worktree `benchmark.py` has real movegen timing and frozen-heuristic `score_rate`, but is not a matched engine baseline or Macondo comparison; paired pinned-bundle runner remains the keep/revert court. No match, seed, registry write, or source edit in audit. |




| 2026-12-06 | Cursor | M-957 ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â 8-trial root-value uncertainty / selection stability on 20 fresh ply-12 public states | n/a (diagnostic; no keep/revert) | n/a (not Macondo; not promotion) | COMPLETE_DIAGNOSTIC: seeds 20298795ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298814 CONSUMED. Primary pairwise 8-world-block agreement 0.417, 95% CI [0.269, 0.565]. All-six agree 2/20. Cross-fit regret +3.68 [1.31, 6.05]. Descriptive evidence of 8-trial sampling instability; no engine change, no threshold invented, no promotion. Artifacts `AI_Vault/experiments/M-957/`. Next keep/revert unused seed still 20298715. |




| 2026-12-06 | Codex + Cursor | MAXSCORE-DEFERRED-MATERIALIZATION ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â score legal candidates before building full move objects | n/a (full-suite gate failed; no benchmark) | n/a (no games) | FAIL / REVERTED: Rust 140 passed, 4 ignored; release maturin passed; full pytest 1,613 passed, 1 skipped, 1 failed in 673.72s. Sole failure: baseline Python opening-cap test, 0 full trials, 9 replies, 1.664747s reply, 1.841949s wall vs 1.2s cap. This test also failed on the committed baseline before the change (1.333043s reply, 1.467481s wall), so candidate regression is unproven; strict correctness gate still fails. Restored only `movegen.rs`, rebuilt baseline extension. No benchmark, metrics, seed reservation, or promotion. Proposed blocks 20298715ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298794 remain unused. |




| 2026-12-06 | Codex + Cursor | Baseline audit ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â Python opening depth-two cap | n/a (diagnostic only; no candidate benchmark) | n/a (no games) | Focused Python test fails on baseline: 0 full trials, 9 replies, 1.333043s reply time, 1.467481s wall; Rust sibling passes. A one-off wrapper measured one native `generate_plays_best` call at 1.305614s, eight fallback `generate_plays_max_score` calls totaling 0.013250s, and Python root generation at 0.448055s. The native reply call alone crosses the 1.2s cap. No code change or seed use. Avoid further local response-generator variants; M-347ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“M-349 best-only GADDAG approaches missed their speed gate. |




| 2026-12-06 | Codex + Cursor | SCORE-ORIGIN-NO-SPAN-VECTOR ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â return main-span origin directly instead of allocating coordinates | n/a (full-suite gate failed; no benchmark) | n/a (no games) | FAIL / REVERTED before reservation. Cargo 140 passed, 4 ignored; release maturin passed. Full pytest command set `SCRABBLE_NATIVE=1` and `SCRABBLE_ENGINE=rust`: 1,612 passed, 1 skipped, 2 failed. `test_ops_dashboard_state::test_parse_tasks_active_loop_phase` failed because the documented LOOP route had two segments while the modified test requires three; fixed route metadata and that focused test passed. `test_depth2_equity_gate::test_depth2_equity_gap_gate_skips_depth2_on_opening` expected `baseline.last_stats.depth2_trials_full > 0` but got 0; 8 simulations were scheduled, 9 opponent replies generated, reply time 1.337s and total wall 1.477s against the 1.2s cap. After restoring only `score.rs`, rebuilding the committed native baseline, and rerunning with `SCRABBLE_NATIVE=1` and `SCRABBLE_ENGINE` unset, the same test failed again: 0 full trials, reply time 1.928s, total wall 2.084s. The failure reproduces on baseline; it is not evidence against or for this allocation hypothesis. Restored only `mitsake/scrabble_native/src/score.rs`; no seed reservation, benchmark, metrics, or promotion. Current `search.rs` SHA matches the frozen previous-candidate input (`6b9f09c8ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`), although that earlier full suite passed. Diagnose the timing-sensitive baseline test; do not weaken or skip it. Proposed seeds 20298715ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298794 remain unused. |




| 2026-12-06 | Codex + Cursor | FUSED-WORD-SCORE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â combine occupant lookup, letter extraction, and premium scoring in one span walk while retaining heap `Vec` buffers | 175575.1284 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 187270.5525 legal plays/s; geometric ratio 1.0736827, 95% CI [1.0049573, 1.1471079] PASS (lower > 1.00); paired game-wall geometric ratio 0.8931620, 95% CI [0.8753449, 0.9113418] PASS (upper < 1.00) | n/a (not Macondo; not promotion; heuristic outcomes/spreads identical 40/40) | KEEP: full Rust 140 passed, 4 ignored; release maturin passed; full pytest 1614 passed, 1 skipped. Frozen-heuristic paired pre-screen n=40; outcome and spread deltas exactly zero. Supplemental root `benchmark.py` seeds 20298675ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298714: 223434.787 Moves/Sec, heuristic score_rate 0.45 (18-0-22; 95% CI [0.2938610, 0.6061390]), descriptive only. Baseline match identity vs four-game seed 20298311 remains unproven; no Macondo claim. Seeds 20298635ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298714 CONSUMED. Candidate bundle SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`; only declared native compile input `scrabble_native/src/score.rs` changed. No default or promotion change. |




| 2026-12-06 | Cursor | CONTIGUOUS-TRIE-EDGES ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â CSR packed `letters`/`children`/`offsets` in `trie.rs` instead of per-node edge `Vec`s | n/a (no match; no speed inference) | n/a (no match; not Macondo; not promotion) | FAIL / REVERTED: full pytest 1605 passed, 1 skipped, 1 failed (`test_lifecycle_section_does_not_name_next_fresh_seed`; TASK still named next unused 20298555 after reservation). Cargo 138 passed, 4 ignored; release built. No benchmark invoked. Restored only `mitsake/scrabble_native/src/trie.rs` (LF SHA-256 `594c59fdÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`). Venv `.pyd` candidate `af64c724ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦` restored from baseline zip member `fb7d856fÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¦`. Seeds 20298555ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298594 and 20298595ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298634 RETIRED. Lesson: advance TASK next-unused pointer immediately on reserve, or reserve after the suite. No commit. No hard reset. |




| 2026-12-06 | Cursor | STACK-SCORE-SPANS ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â stack `[T; BOARD_SIZE]` span/face/cross buffers in `score.rs` instead of heap `Vec` | 169786.9722 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 181037.4221 legal plays/s; geo ratio 1.0685684 CI [0.9720569, 1.1746622] FAIL (need lower > 1.00; CI includes 1); game-wall geo 0.9891409 CI [0.9797852, 0.9985859] PASS (upper < 1.00); throughput not confirmed, not a measured throughput regression | n/a (not Macondo; not promotion; heuristic score_rate 0.50 both, 20-0-20) | FAIL / REVERTED: 40 paired heuristic games; outcomes/spreads identical 40/40; mean spread +16.575 CI [ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢19.2484, +52.3984]. Restored only `mitsake/scrabble_native/src/score.rs` from HEAD. Seeds 20298475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298514 CONSUMED. Supplemental root 20298515ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298554 CONSUMED (Moves/Sec 247339.2753; score_rate 0.525; not gate). Artifacts `BENCH-paired-prescreen-20298475.json`, `BENCH-root-harness-20298515.json`. No commit. No hard reset. |




| 2026-12-06 | Cursor | STACK-SCORE-SPANS freeze ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â snapshot candidate zip vs scan-line baseline; no match | n/a (no match) | n/a (no match) | SNAPSHOT / NO COMMIT / NO SEED INVOKE: zip `BENCH-stack-score-spans-candidate.zip` SHA-256 `9b2cf028d086ea12c1519dd2800ac5410955579eb2363d97d054ce441c0d06c3`; `.pyd` `5f6e2c6d7c046173c2feb61da81dd45fd9d95d9ab29662bde80552a6c5750d95` ABI `cp313-win_amd64`; PDB substituted `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495`; `changed_source_inputs=["scrabble_native/src/score.rs"]`. Identity unproven vs 20298311 arm. Ledger unedited. Dirty tree preserved. |




| 2026-12-06 | Cursor | COMPACT-MAXSCORE-DEDUP ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â HashSet<u128> compact_placement_key on max-score scan_line record instead of sorted Vec keys | 210480.4028 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 225942.6372 legal plays/s; geo ratio 1.0726034 CI [1.0336313, 1.1130448] PASS (lower > 1.00); game-wall geo 0.9965065 CI [0.9895547, 1.0035072] FAIL (need upper < 1.00; CI includes 1); wall improvement not confirmed, not a measured wall regression | n/a (not Macondo; not promotion; heuristic score_rate 0.40 both, 16-0-24) | FAIL / REVERTED: 40 paired heuristic games; outcomes/spreads identical 40/40; mean spread ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢15.75 CI [ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢48.61, +17.11]. Restored only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seeds 20298395ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298434 CONSUMED. Supplemental root 20298435ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298474 CONSUMED (Moves/Sec 319955.8682; score_rate 0.55; not gate). Artifacts `BENCH-paired-prescreen-20298395.json`, `BENCH-root-harness-20298435.json`. No commit. No hard reset. |




| 2026-12-06 | Cursor | SCAN-LINE START-REACH ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â skip scan_line trie walks whose next anchor needs more empty placements than the rack | 210233.77 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 217014.09 legal plays/s; geo ratio 1.03365 CI [0.98416, 1.08563] FAIL (need lower > 1.00); hypothesis not confirmed, not a measured regression | n/a (not Macondo; not promotion; heuristic score_rate 0.60 both, 24-0-16, CI [0.446, 0.754]) | FAIL / REVERTED: 40 paired heuristic games; outcomes/spreads identical 40/40; mean spread +6.7 CI [ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢21.3, +34.7]. Game-wall geo ratio 0.99008 CI [0.98170, 0.99853] PASS (wall improved). Restored only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seeds 20298355ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298394 CONSUMED. Artifact `BENCH-paired-prescreen-20298355.json`. No commit. No hard reset. |




| 2026-12-06 | Cursor | LAST-BOARD MOVEGEN CONTEXT ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â reuse one exact-board MovegenBoardContext in generate_plays_max_score | 209550.38 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 213492.03 legal plays/s; geo ratio 1.02015 CI [0.98867, 1.05262] inconclusive | n/a (not Macondo; not promotion; heuristic score_rate 0.55 both, CI [0.394, 0.706]) | FAIL / REVERTED: 40 paired heuristic games; outcomes/spreads identical 40/40 (22-0-18 both; spread +15.725 CI [ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢17.805, +49.255]). Game-wall geo ratio 1.00755 CI [1.00091, 1.01424] regressed. Restored only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seeds 20298315ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298354 CONSUMED. Tests before benchmark: full Mitsake pytest 1592 passed / 1 skipped; focused Rust 2+2 passed; supplemental `cargo test` failed (Python embedded runtime missing encodings ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â environment, not attributed to candidate). Artifact `BENCH-paired-prescreen-20298315.json`. No commit. No hard reset. POST-RUN PROVENANCE: both bundles have identical 148 non-native members and differ only in native .pyd; both recorded the same pre-existing dirty search.rs hash 6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d; candidate engine porcelain additionally lists movegen.rs; but candidate inner MANIFEST.json is byte-identical to baseline and still names baseline native SHA 5a90e815..., with no compile-input hash for movegen.rs, so causal attribution to last-board-only is UNPROVEN. Keep FAIL / REVERTED; all metrics remain descriptive for binary pair 5a90... vs 2f69.... No seed reuse. |




| 2026-12-06 | Cursor | PAIRED PRE-SCREEN RUNNER ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â isolated baseline/candidate bundles, same-seed pairing, no live match | n/a (no match) | n/a (not Macondo) | TOOLING ONLY / NO COMMIT / NO SEED CONSUME: `benchmarks/paired_engine_benchmark.py` plus focused tests **19 passed**. Keep/revert now requires this paired runner (`games>=40`). Freeze zip identity remains unproven vs 20298311-20298314. Dirty tree preserved. |




| 2026-12-06 | Cursor | FREEZE ENGINE BUNDLE for later A/B ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â snapshot current tested engine+native; no match | n/a (no match) | n/a (no match) | SNAPSHOT / NO COMMIT / IDENTITY UNPROVEN: zip `AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.zip` SHA256 `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc`. Label **current tested correctness-gate snapshot; baseline match identity unproven**. HEAD matches baseline; whole-tree `patch_sha256` does not. Extract/hash/import-path check only. No full suite. Dirty tree preserved. |




| 2026-12-06 | Cursor | REPLACE STUB HARNESS ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â real legal-play gens/s + matched search-vs-heuristic score_rate; baseline only | 243327.23 | 50.0% vs frozen heuristic | BASELINE ONLY / NO COMMIT / NOT AN IMPROVEMENT: pytest **1519 passed, 1 skipped, 783.62s**. `python3 benchmarks/benchmark.py` exit 0. Opponent **frozen heuristic** (not Macondo). Seeds **20298311ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298314**. score_rate 0.5 (SE 0.289, 95% CI ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.066 to 1.066); mean spread **+62.0** (95% CI **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢74.6** to **+198.6**). Artifact `AI_Vault/experiments/BENCH-root-harness-20298311.json`. Dirty tree preserved. |




| 2026-12-06 | Cursor | BASELINE GATE REPAIR ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â restore full Mitsake pytest correctness; not an improvement or strength experiment | 0 | 0.0% | GATE PASS / NO COMMIT / NOT AN IMPROVEMENT: `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ **1514 passed, 1 skipped, 814.16s**. Root `python3 benchmarks/benchmark.py` still hard-coded stub: **Moves/Sec 0**, **Win Rate 0.0%**, **Win Rate vs Baseline/Macondo 0.0%**. Dirty worktree preserved; no commit, reset, or default change. Focused M795 family 18 passed and related 4 passed; Rust telemetry targeted 10 pytest + 2 cargo tests passed (prior session evidence, not re-run here). |




| 2026-12-06 | Codex + Cursor | Correct M952 exact-transpose support fixture and exercise interrupted-ranking legal fallback | unavailable (stub) | unavailable (stub) | FAIL GATE / REVERTED: focused M952 tests passed, but full pytest had 18 unrelated failures and benchmark is stub zeros; reset per strict gate. M952 seeds remain retired. |




| 2026-12-05 | Codex + Cursor | Default-off cache of board-only M-346 shadow interval geometry for serial depth-2 score-best | unavailable (stub) | unavailable (stub) | FAIL / REVERTED: full pytest gate failed (19 failed, 1490 passed, 1 skipped); benchmark is stub zeros. No promotion or metric evidence. |




| 2026-12-05 | Codex + Cursor | Reuse M-346 shadow score-bound geometry across depth-two sampled racks | N/A | N/A | REJECTED: production depth-two did not call the diagnostic generator; M-346 total-wall gate failed. A separate default-off treatment was tried, then reverted after the full gate failed. |




| 2026-12-05 | Codex + Cursor | Bind `MACONDO_DATA_PATH` in the shared Macondo helper to prevent stale lexicon paths | unavailable (stub) | unavailable (stub) | FAIL: full Mitsake gate 19 failed; benchmark emits only zeros |




| 2026-12-05T20:15:00-06:00 | setup | Workspace baseline (stub benchmark only) | 0 | 0.0% | BASELINE |









Failed-cycle detail (2026-12-06, contiguous-trie-edges): full correctness gate failed before any match. Recorded this cycle: Rust **138 passed, 4 ignored**; release `maturin develop --release` built; Mitsake pytest **1605 passed, 1 skipped, 1 failed** in **1056.28s**. The failure is `tests/test_root_benchmark_harness.py::test_lifecycle_section_does_not_name_next_fresh_seed` at the assertion that TASKÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢s next unused official seed must not appear in the ledger lifecycle section: TASK still named **20298555** after that block was reserved. Director introduced the stale pointer. **No** paired or root benchmark was invoked. **No** Moves/Sec, score-rate, or spread inference. **No retry this cycle.** Keep FAIL; restored only `mitsake/scrabble_native/src/trie.rs` to LF baseline SHA-256 `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` (candidate raw SHA-256 `d422bab99266df144595beabe1e0c7811cc6812f468fb89a5203fc8ef7d45127`; index blob `a810cc0473eed10ba312dc9af268d4baa38a1675`). Installed venv `.pyd` matched candidate SHA-256 `af64c7244857884bdc65bc0afac9ec83be6ada5c261d94ba5d03be939ecbac95` and was replaced from the one `.pyd` member of `BENCH-scan-line-start-reach-baseline.zip` (SHA-256 `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` before and after). Seed blocks **20298555ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298594** and **20298595ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298634** were confirmed `RESERVED_NOT_INVOKED` then marked **RETIRED** (metadata gate; no invocation). Next unused official seed **20298635**. Lesson: advance the TASK next-unused pointer immediately when reserving, or reserve only after the suite. No `git reset --hard`. No commit. No champion/default change. Bundles and prereg retained.









Failed-cycle detail (2026-12-06, stack-score-spans): paired pre-screen `benchmarks/paired_engine_benchmark.py --base-seed 20298475 --games 40` exit **0**. Baseline legal plays/s **169786.9722**, candidate **181037.4221**; geometric ratio **1.0685684**, 95% CI **[0.9720569, 1.1746622]** (primary throughput **FAIL**; CI includes 1). Game-wall geometric ratio **0.9891409**, 95% CI **[0.9797852, 0.9985859]** (prereg upper **< 1.00** **PASS**). Throughput improvement was **not confirmed**; **do not** misstate as a measured throughput regression. Outcomes/spreads identical **40/40**; both `score_rate` **0.50** (20-0-20); mean spread **+16.575**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢19.2484, +52.3984]**. Not Macondo; not promotion. Tests this cycle: Rust **139 passed, 4 ignored**; Mitsake pytest **1606 passed, 1 skipped**; release maturin passed. Keep FAIL; reverted only `mitsake/scrabble_native/src/score.rs` from HEAD. Seed block **20298475ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298514 CONSUMED**. Supplemental standalone `benchmarks/benchmark.py --base-seed 20298515 --games 40` exit **0**: Moves/Sec **247339.2753**, `score_rate` **0.525** (21-0-19), 95% CI **[0.3682707, 0.6817293]**, mean spread **+0.175**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢32.7560, +33.1060]**; descriptive frozen-heuristic only; **not** comparable to the paired native ratio; **not** a gate override. Seed block **20298515ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298554 CONSUMED**. Next unused official seed **20298555**. No `git reset --hard`. No commit. No champion/default change. Bundles and JSON retained (`BENCH-paired-prescreen-20298475.json` plus both arm JSON; `BENCH-root-harness-20298515.json`; `BENCH-champion_vs_heuristic_20298515_40games.json`; candidate zip/manifest; baseline zip; prereg).









Failed-cycle detail (2026-12-06, compact-maxscore-dedup): paired pre-screen `benchmarks/paired_engine_benchmark.py --base-seed 20298395 --games 40` exit **0**. Baseline legal plays/s **210480.4028**, candidate **225942.6372**; geometric ratio **1.0726034**, 95% CI **[1.0336313, 1.1130448]** (primary throughput **PASS**). Game-wall geometric ratio **0.9965065**, 95% CI **[0.9895547, 1.0035072]** (prereg upper **< 1.00** **FAIL**; CI includes 1). Wall-time improvement was **not confirmed**; **do not** misstate as a measured wall regression. Outcomes/spreads identical **40/40**; both `score_rate` **0.40** (16-0-24); mean spread **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢15.75**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢48.61, +17.11]**. Not Macondo; not promotion. Tests this cycle: Rust **135 passed, 4 ignored**; Mitsake pytest **1606 passed, 1 skipped**; release maturin passed. Keep FAIL; reverted only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seed block **20298395ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298434 CONSUMED**. Supplemental standalone `benchmarks/benchmark.py --base-seed 20298435 --games 40` exit **0**: Moves/Sec **319955.8682**, `score_rate` **0.55** (22-0-18), 95% CI **[0.3938610, 0.7061390]**, mean spread **+2.425**, 95% CI **[ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢26.3767, +31.2267]**; descriptive frozen-heuristic only; **not** comparable to the paired native ratio; **not** a gate override. Seed block **20298435ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298474 CONSUMED**. Next unused official seed **20298475**. No `git reset --hard`. No commit. No champion/default change. Bundles and JSON retained (`BENCH-paired-prescreen-20298395.json` plus both arm JSON; `BENCH-root-harness-20298435.json`; `BENCH-champion_vs_heuristic_20298435_40games.json`).









Failed-cycle detail (2026-12-06, scan-line start-reach): paired pre-screen `benchmarks/paired_engine_benchmark.py --base-seed 20298355 --games 40`. Baseline and candidate outcomes and spreads identical **40/40** (both 24-0-16; score_rate 0.60, 95% CI [0.446, 0.754]; mean spread **+6.7**, 95% CI **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢21.3** to **+34.7**). Movegen 210233.77 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 217014.09 legal plays/s; geometric ratio **1.03365**, 95% CI **[0.98416, 1.08563]** (fails prereg lower bound **> 1.00**). Geometric game-wall ratio **0.99008**, 95% CI **[0.98170, 0.99853]** (passes; wall improved). Not Macondo; not promotion. The throughput hypothesis was **not confirmed** at the required confidence; **do not** treat this as a measured legal-play regression. Keep FAIL; reverted only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seed block **20298355ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298394 CONSUMED**. Next unused official seed **20298395**. No `git reset --hard`. No commit. No champion/default change. Bundles and JSON retained.









Failed-cycle detail (2026-12-06, last-board movegen context): paired pre-screen `benchmarks/paired_engine_benchmark.py --base-seed 20298315 --games 40` exit 0. Baseline/candidate identical outcomes and spreads 40/40 (both 22-0-18; score_rate 0.55, 95% CI [0.394, 0.706]; mean spread **+15.725**, 95% CI **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢17.805** to **+49.255**). Movegen 209550.38 ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ 213492.03 legal plays/s; geometric ratio **1.02015**, 95% CI **[0.98867, 1.05262]** (inconclusive; prereg needed lower > 1). Geometric game-wall ratio **1.00755**, 95% CI **[1.00091, 1.01424]** (regressed; prereg needed upper < 1). Not Macondo; not promotion. Full Mitsake pytest before the match: **1592 passed, 1 skipped**. Focused Rust **2+2 passed**. Supplemental `cargo test` failed because the Python embedded runtime lacked encodings (environment; not attributed to the candidate). Keep FAIL; reverted only `mitsake/scrabble_native/src/movegen.rs` from HEAD. Seed block **20298315ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“20298354 CONSUMED**. No `git reset --hard`. No commit. No champion/default change.









Post-run provenance correction (2026-12-06, 20298315): both bundles have identical 148 non-native members and differ only in native .pyd; both recorded the same pre-existing dirty search.rs hash 6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d; candidate engine porcelain additionally lists movegen.rs; but candidate inner MANIFEST.json is byte-identical to baseline and still names baseline native SHA 5a90e815..., with no compile-input hash for movegen.rs, so causal attribution to last-board-only is UNPROVEN. Keep FAIL / REVERTED and retain all metrics as descriptive for binary pair 5a90... vs 2f69.... No seed reuse.









Baseline gate repair (2026-12-06): This is **not** an improvement cycle and **not** a strength experiment. The full Mitsake correctness gate is green at **1514 passed, 1 skipped** in **814.16s**. The AGENTS.md unattended loop still calls root `benchmarks/benchmark.py`, which remains a stub returning zeros, so Moves/Sec and win-rate cannot be used for keep/revert. No commit. Next work is inspect/replace that stub with a real Moves/Sec plus matched win-rate harness before any performance cycle.









Failed-cycle detail (2026-12-05): Cursor's focused helper suite passed (24 tests), but the full Mitsake suite failed after rebuilding the stale native extension: **19 failed, 1,491 passed, 1 skipped**. Failures were in EX-223 error-message assertions; M387 bridge fixtures missing `endgame_mode`; M745 oracle expected -3 but got -1; M842/M862 exact floating-point assertions; M863 work count 80 vs 240; dashboard UTF-8 decode failures; Rust depth-two parity and telemetry; and the M952 test expecting more than 12 roots but receiving 12. The requested benchmark returned `Moves/Sec: 0` and `Win Rate: 0.0%` from the existing stub, so no improvement can be established. Per the strict gate, the `macondo_client.py` and test changes were reverted. Do not infer that the environment-binding hypothesis was disproven; the focused regression passed, but the full test gate blocked retaining it and no real benchmark was available.









Failed-cycle detail (2026-12-05, shadow interval geometry cache): the focused Rust cache tests passed **7/7**, but the full Mitsake gate failed: **19 failed, 1490 passed, 1 skipped** after a successful release native rebuild. The same known failure categories recurred: EX-223 validation-message mismatches; six M387 bridge fixture failures from missing `endgame_mode`; M745 expected -3, got -1; M842 preflight expected PASS, got FAIL; M862 floating-point reference mismatch; M863 work count 80 vs 240; three dashboard UTF-8 decode failures; Rust depth-two opening parity mismatch; two Rust depth-two telemetry fallback-count mismatches; and M952 expected more than 12 roots but got 12. The full test command exited 1. `python3 benchmarks/benchmark.py` exited 0 but emitted only stub values (`Moves/Sec: 0`, `Win Rate: 0.0%`), so no performance comparison is available. Reverted this cycle's five code files; no commit or promotion. The test failure signature matches the prior recorded gate, so the cache hypothesis is unmeasured rather than disproven.









Preimplementation source audit (2026-12-05): Rejected the proposed M-346 shadow-geometry reuse before coding. Depth-two search calls exhaustive `generate_plays_best` / static-equity generators and does not call `generate_plays_best_shadow_audit`. The board-only `MovegenBoardContext` already caches anchors and lane indexes across racks when enabled. M-346 shadow bounds are rack-specific, and M-346's held-out total-wall result was only +0.17% (development -7.22%), below its preregistered ÃƒÂ¢Ã¢â‚¬Â°Ã‚Â¥10% gate. Do not wire shadow bounds into production or count the reply/counterplay stage share as evidence that this will be faster. See `ai-vault-scrabble/AI_Vault/experiments/M-346_gaddag_shadow_bound_results.md` and the source audit.









Failed-cycle detail (2026-12-06, M952 local correctness): Cursor's focused M952 coverage passed (9 Python tests; Rust symmetric-root tests 5/5; root-ranking deadline tests 4/4). The release native rebuild passed via `python -m maturin develop --release`. Full pytest still failed **18 tests** (1493 passed, 1 skipped): two EX-223 message assertions; six M387 bridge fixtures lacking `endgame_mode`; M745 oracle result; M842 preflight; M862 float tuple; M863 work count; three dashboard UTF-8 decodes; Rust depth-two parity; and two Rust depth-two telemetry fallback counts. `python3 benchmarks/benchmark.py` emitted only stub zeros (`Moves/Sec: 0`, `Win Rate: 0.0%`). No performance result. Per strict gate, reset the cycle's tracked test/helper changes; prior repo instructions and research history were restored. This does not revive M952: seed 20298111 failed before a game/helper call and seeds 20298111-20298150 are retired.









2026-12-07 M951 coarse scan-line TSC attribution replay ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â **ATTRIBUTION_NO_GO**. Frozen preregistration: `session_checkpoints/2026-12-07-m951-tsc-lines-preregistration.md`; evidence: `...-tsc-lines-replay.md` / `.json` / `.py`. Isolated release `maxscore-profile` wheel, fixed 20-state cohort, 1 warmup + 80 AB/BA pairs/state. Protocol passed: 1,600/1,600 pairs, best/count parity in both arms, stable operation counts and line identities (20/20), 0 TSC_AUX rejects, and parent/line tick sum ratio **0.998824**. Attribution gates failed: timed/counts-only parent `walk_elapsed_ns` ratio **0.886586**, paired 95% CI **[0.881616, 0.891694]** (required within [0.95, 1.05]); 541 position ÃƒÆ’Ã¢â‚¬â€ orientation ÃƒÆ’Ã¢â‚¬â€ lane regression means had max VIF **8181.27** (required <10), standardized condition number **190.387** (required <30), and negative occupied/empty slopes. LOO RÃƒâ€šÃ‚Â² **0.770262** and RMSE improvement **53.6%** passed but do not override failed gates. Independent Cursor audit recomputed the raw-data values and confirmed the no-go. Report clarification: timed-minus-counts-only was **ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢740,309,000 ns** (timed arm faster); preregistered cluster-bootstrap prediction intervals were not reported, now disclosed as a limitation. Do not tune or reuse this model or choose an optimization from these data. All diagnostic artifacts retained; no engine optimization, game, Macondo, official seed, or default change.




| 2026-12-13 | Codex | M-1039: cooperative absolute deadlines for parallel inner movegen; interrupted replies/responses must not become passes or folded trial values | n/a (local 3-fixture bounded diagnostic; treatment interruption 3/3, <=1320 ms) | n/a (action parity 3/3; no strength claim) | **CLOSED / DIAGNOSTIC_GATE_FAILED / NO COMMIT.** Full pytest 1936 passed, 10 skipped, 5 failed; baseline replay absent. Registered gate failed due metric-unit mismatch: full-trial counts 960 to 1536 vs expected 768. Release build and focused Rust tests passed. `M-1039_profile.json`, `M-1039_closeout.md`, prereg and runner listed there. M-1038 remains held/not invoked. Follow-up requires fresh fixtures and prospective metric correction. |














## 2026-12-13 ? M-1042 retained opt-in; M-1043 polling cadence reverted









M-1042 aligned the cooperative inner-movegen absolute deadline with depth-2 cap start and preserved incomplete-trial rejection. Fresh local early/mid/late profile passed its registered integrity/clock gates: matched root support, legal choices, no-deadline parity, 12/12 bounded interruptions, max treatment wall 1200.22 ms (limit 1320). C1185 vs T1200 full-trial means were 200.8 vs 175.0 early, 377.2 vs 323.8 mid, 554.2 vs 532.5 late; this is an opt-in clock-correctness result, not a strength claim.









M-1043 prospectively tested 64-node amortized deadline polling on fresh local fixtures 10405007/17/27 (four randomized pairs per phase). Integrity and no-deadline parity passed; work floor (>=98% completed trials in each phase) failed: early 686/689 = 99.56%, mid 549/596 = 92.11%, late 1328/1365 = 97.29%. Reverted only the polling cadence and retained the M-1042 package; no criteria changed. Max treatment wall 1237.877 ms; all treatment actions legal and interrupted in 12/12. Evidence: `ai-vault-scrabble/AI_Vault/experiments/M-1042_closeout.md`, `M-1043_closeout.md`, profile/progress artifacts and preregistration. M-1038 official block remains reserved, not invoked.














M1072 (2026-12-13): STOP before seeds. Pinned Macondo v0.13.9 SIMMING ordinary public-view probes hit context deadline exceeded at 2.5 s, 10 s, and 30 s, although each emitted a legal provisional action; bag-empty play and pass completed. In M996, 611/672 BestPlay calls also ended with context deadline exceeded. One-shot helper overhead was 75.53 ms/call median (M996 external outer choose wall remains the charged clock), so residency does not address the larger policy cap. No fair bounded cumulative-clock panel is validated. Evidence: i-vault-scrabble/AI_Vault/experiments/M1072_simming_panel_preflight_stop.json. No seeds reserved; M1038 unchanged.














M1072 correction (2026-12-13): The pinned v0.13.9 Simmer treats context.DeadlineExceeded as a normal stop, sorts completed simulations, and returns the best-so-far. Helper source emits PLAY only when BestPlay returned nil error. Seedless ordinary probe: 37 completed iterations; emitted action matched rank 1 (58.7%) in telemetry and was legal (426 legal moves); context deadline is cap provenance, not a static fallback. macondo_client.py preserves that action and the deadline metric, so no adapter fix. Evidence: i-vault-scrabble/AI_Vault/experiments/M1072_simming_cancellation_contract.json. Game-total clock runner remains a separate panel gate.









M1072 validator closeout (2026-12-13): The one invoked panel stopped before any outcome. Captured seed 20301582 SIMMING decision had 29 completed iterations and legal rank-1 `6F JA(R)L`; emitted `PLAY 6F JA.L` is the same placement (same parsed placement key and score 27). Runner incorrectly compared notation literally. Updated only the runner's action check to semantic placement identity. Re-ran seedless ordinary, exact bag-empty, and pass probes: all legal; ordinary deadline result had 36 iterations. `py_compile` passed; focused pytest 11 passed. Seeds 20301579Ã¢â‚¬â€œ20301590 remain INVOKED_RETIRED and are not reused. No game result or strength inference. M1038 remains held. Evidence: `ai-vault-scrabble/AI_Vault/experiments/M1072_validator_stop_closeout.json` and `M1072_simming_cancellation_contract.json`.




M1073 (2026-12-13): Fresh v0.13.9 SIMMING panel integrity-stopped before exact paired coverage; no strength inference. Seedless semantic preflight passed ordinary 42-iteration capped play, 136-iteration blank-through play, 37-iteration exchange, archived pass/exact, and candidate/champion legality. One helper decision at seed 20301598 turn 20 had 120 completed iterations and `illegal_candidate_count=0`; rank-1 `M13 (WO)K` and emitted `M13 ..K` encode the same two through tiles. `macondo_paren_word_to_dots` reduced the parenthesized run to one dot, causing validator rejection. No opponent contract failure. Seeds 20301591Ã¢â‚¬â€œ20301602 remain INVOKED_RETIRED; no retry. Frozen runner unchanged after invocation. M1038 and M1072 dispositions preserved. Evidence `M1073_integrity_stop_closeout.json`, durable turn/game progress, source freeze.









M1074/M1075 closeout (2026-12-13): Central Macondo through-run normalization now expands each parenthesized letter to one board-through dot and preserves blank identity; the captured M1072/M1073 corpus audit matched **70/70** rank/emitted pairs and canonical round-trips, with **65/65** completed board transitions. M1074 stopped at exact-endgame seed 20301608 turn 20 before applying a move because required helper metrics were absent. The durable failure omitted the acting Macondo rack and helper process diagnostics, so exact replay is unavailable. Added bounded path-scrubbed stdout/stderr tails, hashes, and helper return code to future telemetry-error provenance; focused parser/helper tests **16 passed**. Two exact bag-empty seedless probes returned legal metrics but hit the context cap, so both remain no-proofs under the frozen rule. M1074 seeds 20301603Ã¢â‚¬â€œ20301614 remain INVOKED_RETIRED; M1038 remains RESERVED_NOT_INVOKED. Installed Macondo v0.13.9 `LEVEL5_PROBABILISTIC` seedless preflight passed four archived views (two bag-empty): one metric, uncapped, legal move per view. Fresh seed 20301615 feasibility pair completed both seats versus current Mitsake champion: 1Ã¢â‚¬â€œ1, spreads Ã¢Ë†â€™14/+72, per-game charged search/opponent choose-wall 2204.8/774.6 ms and 1372.1/758.2 ms; **49/49** turns passed trace, privacy, metric, and clock reconciliation checks. Feasibility only, no strength inference. Seed CONSUMED after successful summary; frozen runner had a terminal-status helper bug, so ledger transition was applied after verifying both game records and summary. Evidence: `M1074_macondo_notation_corpus_audit.json`, `M1074_integrity_stop_closeout.json`, `M1075_exact_endgame_seedless_diagnostic.json`, `M1075_level5_seedless_preflight.json`, `M1075_level5_feasibility_summary.json` and its durable JSONL traces.









M1075 gate replay: The four full-gate failures were reproduced before helper diagnostic edits; stale TASK next-seed pointers and an outdated serial bridge positional assertion were fixed and their nodes pass. M1011 still lacks its expected native telemetry API and M1013 still fails its activation-choice assertion; both were unchanged by this cycle and reproduced with identical signatures. Full gate is not green; details and commands are in `M1075_baseline_gate_replay.json`. TASK now points to 20301616. No tests were skipped or deleted.









M1076 (2026-12-14): Fresh 20-cluster/80-game seat-swapped panel vs pinned Macondo v0.13.9 LEVEL5_PROBABILISTIC completed on 60 s per-side cumulative clocks. Champion 31Ã¢â‚¬â€œ0Ã¢â‚¬â€œ9 (W/D points 0.775); budget96 26Ã¢â‚¬â€œ0Ã¢â‚¬â€œ14 (0.650); paired cluster delta Ã¢Ë†â€™0.125, bootstrap 95% CI [Ã¢Ë†â€™0.300, +0.050]. No forfeits; bilateral clocks and 1,896 completed-turn events reconciled; all public-view/privacy/legality checks passed. Frozen runner crashed only during summary formatting on `forfeit: null`; summary was recovered from the durable records after independent integrity audit, with no rerun or runner edit; block 20301616Ã¢â‚¬â€œ20301635 is CONSUMED. Preregistered 5-loss + W/D-control matched-world replay found one admitted-root misranking with positive gap CI, but not across three distinct loss clusters; no high-confidence actionable cause and no engine change justified. Exploratory only; champion unchanged; M1038 remains RESERVED_NOT_INVOKED. Evidence: `ai-vault-scrabble/AI_Vault/experiments/M1076_panel_summary.json`, `M1076_game_progress.jsonl`, `M1076_turn_progress.jsonl`, `M1076_loss_reference.json`.









M1077?M1081 external route check (2026-12-14): Seedless pinned v0.13.9 SIMMING ordinary cap returned legal rank-1 after 32 completed iterations; bag-empty/pass probes completed legally. Fresh M1078 stopped after one exact no-proof adjudication due frozen runner over-classification; block 20301636 remains INVOKED_RETIRED. Corrected fresh M1079 completed both seats/45 turn events with all trace, metric, legality, and bilateral-clock checks, but both exact decisions exhausted the 2.5 s cap (2.606/2.615 s); feasibility failed, no strength inference; seed 20301637 CONSUMED after summary/audit. Current FAST_ML helper fails local ONNX inference without cgo/Triton; existing M988 bridge does not satisfy current adapter metric contract and its prior official run stopped after 98 games. No local Quackle/MAGPIE binary; known Quackle profile failed clock gate. No further game route ready; M1038 remains RESERVED_NOT_INVOKED. Artifacts: `M1077-M1081_opponent_route_closeout.md` and linked JSONL/JSON evidence.









M1082 MAGPIE local route preflight (2026-12-14): Official v0.2.0 Windows x64 binary checksum matched; pinned GPL-3.0 source tag `ee66d1627a30082281916c3d7d90c05f67689d8f`; all files and locally derived assets are in ignored `.tools/`. Reused local NWL23 KWG/KLV2 and English distribution only. Ordinary opening choice matched legal Mitsake NWL23 generation; late through play `11K B(O)RT` parsed as legal (12 points, three new tiles), with 1,614 iterations at a 0.50 s cap. Simulator plumbing produced a pass on an altered synthetic fixture only; it does not qualify as a reachable pass check. The 20-game locally generated win% table is sparse and diagnostic only. No per-turn game adapter, public-view audit, cumulative clocks, or seat-swapped game verified; therefore seed 20301638 was not reserved and no strength inference is available. M1038 remains held. Evidence: `M1082_magpie_local_preflight_closeout.md`.









M1083 MAGPIE feasibility pair (2026-12-14): Retained a local pinned v0.2.0 adapter using native random unseen-rack simulation for nonempty bags and exact opponent rack only when public empty-bag deductions make it known. Fresh seed 20301638 completed both seat swaps (1-1) under equal 60,000 ms cumulative caps; charged MAGPIE/champion decision wall totals were 18,136.417/2,657.107 ms. Independent audit passed 49 public turns, zero hidden fields, three exact completions, ten through plays, four blanks and no forfeits. Seed consumed after successful summary/audit. Sparse 20-game local win table remains feasibility-only; no strength inference or promotion. Focused tests 5 passed; py_compile passed. Evidence `M1083_magpie_closeout.md`, preregistration, summary and durable JSONL replay. M1038 unchanged and held.









M1084 pre-invocation table and runner gate (2026-12-14): Replaced the active ignored MAGPIE English table with official MAGPIE-DATA 20260925 `winpct_english.csv`, pinned to data commit `130416c41b961a4b31550d5796867517630aae16` (10M CSW24 self-play), SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`; prior 20-game table preserved in ignored tools data and excluded. Pinned v0.2.0 loaded it on a legal NWL23 opening probe (616 completed iterations, native unseen-rack sampling). The 744208 seedless one-cluster runner smoke passed both public replay/privacy/search audits (51 turns, 4 exact searches); its 0-2 result is excluded. New panel analysis tests 8 passed. Full unit suite: 1960 passed, 10 skipped, 2 failed; both are the already recorded M1011 telemetry API and M1013 activation baseline failures, unchanged. Frozen prereg `M1084_magpie_official_table_panel_preregistration.md`, table pin `M1084_magpie_table_pin.json`, runner `mitsake/scripts/m1084_magpie_strength_panel.py`. NWL23 data remained local; M1038 unchanged.









M1084 official-table panel stopped at its frozen clock/integrity gate (2026-12-14): In the sole invocation, seed 20301665 second seat swap, current Mitsake champion player 1 spent 65,130.157 ms on one decision and reached 65,667.239 ms cumulative, over the 60,000 ms cap. MAGPIE had used 9,719.375 ms. One clock forfeit; no result inference. Entire 20301639Ã¢â‚¬â€œ20301678 block remains INVOKED_RETIRED; no retry. Independent audit passed the durable prefix (54 games, 53 playouts + one forfeit; 1,406 legal turns, 710 MAGPIE choices, 103 finished exact calls, zero hidden fields). No pre-move view/search telemetry was emitted for the failed champion decision, so root-cause replay is unavailable. See `M1084_magpie_clock_integrity_stop.md`, progress JSONL and cluster progress JSONL. Next: fix bounded champion decision timing and timeout-start trace capture, then preregister fresh only after a disjoint seedless feasibility check. M1038 remains held.









| 2026-12-14 | Codex | M1095: M1094 loss/control paired public-view continuation identifies a repeatable W/D choice mechanism | n/a (no full-game oracle; model-based paired W/D sign) | n/a (no games/seeds) | **NO REPEATABLE MECHANISM / NO ENGINE CHANGE**. Frozen six loss + four control positions across ten distinct clusters; 128 discovery + 256 held-out common unseen-rack worlds; 10/10 historical choices legal and in champion equity-6 pool. Held-out W/D-policy match-point delta positive on 2/6 loss views; loss mean +0.028, seed-cluster bootstrap 95% CI [-0.001,+0.059]; controls +0.033 [0.000,+0.100]. Shallow native legacy depth-2 continuation is not a calibrated full-game oracle. No source/default change. Full evidence `M1095_m1094_loss_reference_closeout.md`; next use pinned Macondo v0.13.9 LEVEL5_PROBABILISTIC, fresh registered clusters; M1038 held. |




| 2026-12-14 | Codex | M1097/M1098: phase-aware pinned Macondo SIMMING exact slice and legal no-proof fallback | 2-game feasibility only; not a strength screen | 1 exact proof; 2 exact cap fallbacks; 1 reserve-triggered static fallback | M1097 seed 20301825 retired after frozen runner layering bug kept 2.5s caps active; two no-proof forfeits, integrity stop/no inference. M1098 seed 20301826 corrected wrapper unwrapping: 2 seat-swapped complete games, 0-0-2 Mitsake W/D/L, all full replays/legal/privacy/clock checks pass; Macondo actor wall 45.341/43.785s, champion 1.997/0.693s, no forfeits. A distinct 14-tile close-score seedless view proved exact in 18.807s (18.985s helper outer); 20s cap probes also showed legal NO_EG static fallback. Feasibility pass only; no strength inference/default change. One call's outer overhead reduced planned 15s headroom by 0.28s, so any future panel must freeze an added outer-wall reserve. M1038 held. Evidence `M1097_M1098_simming_phase_reserve_closeout.md`, both pair traces/summaries, stage probes and frozen preregistrations. |




| 2026-12-14 | Codex | M1099: phase-aware Macondo v0.13.9 SIMMING vs champion, 20 paired clusters | Fresh local external exploratory panel; not an adoption court | 40/40 integrity pass; 19-0-21 W/D/L, W/D points 0.475, paired cluster-bootstrap 95% CI [0.325, 0.625], mean spread +17.05; zero forfeits | Same 60s per-game cumulative clock limits; full outer wall charged. Actual use: Mitsake 39.300s total vs SIMMING 1510.827s over 40 games. 36 exact proofs, 33 exact static legal fallbacks, 6 preendgame static legal fallbacks. In 21 losses, first score deficit was early in 19, midgame in 1, empty-bag in 1; loss phase localization points next review to early/midgame, not causal regret. Preendgame NO_EG seedless output had no rollout details; prospective rule records it as a legal static fallback. Seeds 20301827-20301846 consumed; M1038 held; no default change/strength inference. | `AI_Vault/experiments/M1099_simming_competitive_panel_preregistration.md`; `M1099_seedless_preflight.json`; `M1099_source_freeze.json`; `M1099_game_progress.jsonl`; `M1099_turn_progress.jsonl`; `M1099_panel_summary.json`; `M1099_loss_phase_profile.json`; `M1099_simming_competitive_panel_closeout.md` |



















M1103 (2026-12-14): Diversified six-root early-game admission (top-three equity plus score-ranked roots) was not supported on 12 frozen public views from M1094 Quackle/M1099 SIMMING (3 loss + 3 win controls/opponent; M1095 Quackle clusters excluded). Matched two-ply trials used 32 discovery + 64 held-out worlds per root and equal six-root work per portfolio; complete legal rankings were retained. Portfolio selection switched only once, on a Quackle loss view, and held-out W/D points fell 0.03125 (spread -1.1); all 11 other selected actions and all SIMMING choices were unchanged. Mean held-out W/D delta across loss views: Quackle -0.0104, SIMMING 0; controls 0. No root-admission change. Small two-ply estimate is not full-game strength evidence. M1099 had early score deficit in 19/21 losses and measured actor wall 39.3s Mitsake vs 1510.8s SIMMING under shared 60s caps; next investigate early rollout/value ranking and effective clock use. No seeds/games/default changes. Evidence: `ai-vault-scrabble/AI_Vault/experiments/M1103_early_admission_closeout.md`, `M1103_frozen_early_views.json`, `M1103_candidate_admission_results.json`, `mitsake/scripts/m1103_candidate_admission.py`.









M1104?M1105 clock-allocation diagnostic (2026-12-14): Traced M1099 underuse to the depth-1 champion running four fixed trials with `total_decision_deadline_ms=None`; its 1.2 s rollout cap applies on the depth-2 path and did not allocate depth-1 work. Added an opt-in wrapper allocator; default unchanged. M1104 12-view screen had equal 64-world independent public continuations; loss-view W/D-point aggregate was 0, so its frozen panel gate failed. M1105 repeated on 12 disjoint archived views with 40-trials/usable-second scaling: all legal, zero fallback, zero >250 ms overrun; mean target wall increased 98?379 ms (Quackle losses) and 60?252 ms (SIMMING losses), ~22 assigned trials/loss view. Two actions changed; one loss change was negative (-0.0469 W/D points, paired interval [-1,0]); combined six-loss delta -0.0078, controls 0. Frozen gate failed: no SIMMING match/seeds or default change. Actual cap smoke: requested 128 trials, completed 27 in 92.8 ms under 100 ms cap, legal action. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1104?M1105_allocator_clock_closeout.md`, both prereg/results, cancellation smoke; opt-in source `mitsake/scrabble_engine/ambiguity_clock.py`, focused tests 27 passed.









M1106 paired full-game fixed-action diagnostic (2026-12-14): On four fresh early public views (Quackle loss/control and SIMMING loss/control), compared frozen native equity-rank-1 vs maximum-score-rank-1 plays. Eight independent legal hidden worlds per view; same rack/bag assignment shared across both root actions and both continuations, max-score/leave greedy or six-root 12-trial depth-1 SearchAgent (200ms decision cap, both seats). Preflight all 4 cells and repeated search cell deterministically. Integrity 128/128 terminal/legal, 32 paired world groups, 2,003 public action rows, no hidden rack/bag persisted. Mean sim wall 81ms greedy / 1.81s search game. Score-root minus equity-root W/D points: Quackle loss -0.25 [?0.75,+0.25] greedy, +0.25 [0,+0.50] search; SIMMING loss +0.125 [?0.25,+0.50] greedy, ?0.25 [?0.625,0] search. Combined across views: ?0.094 [?0.313,+0.125] greedy and +0.031 [?0.156,+0.219] search. Effects vary by continuation policy and intervals are wide; no repeatable costly error/source correction or strength claim. No match seeds. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1106_full_game_fixed_action_closeout.md`, frozen actions, preflight, integrity audit, progress/results; runner `mitsake/scripts/m1106_full_game_fixed_action_rollouts.py`.














M1107 bag-empty competitive proof audit (2026-12-14): Four frozen Quackle/SIMMING bag-empty views (two losses, two controls; 7?10 tiles) had legal historical actions. Two completed root WDL proofs agreed with completed exact-spread search. The Quackle loss root proof found a win and its recorded move was exactly losing, but the independently required exact-spread root cross-check censored; SIMMING loss root WDL was incomplete. One Quackle control had a verified alternative win despite the recorded move losing W/D, but the game was already won. Strict preregistered missed-loss count: 0/4. Native 5 s bounds did not bound observed host call wall (10.7?19.6 s on several calls vs historical 8.4?10.4 ms), with native elapsed telemetry disagreeing; no clock-safe integration or strength inference. No source change retained, no seeds/games. Focused endgame 5 passed; native release endgame 33 passed; full suite 1,974 passed, 10 skipped, 3 unrelated failures (M1011 missing activation API, M1013 activation mismatch, root benchmark test finds pre-existing seed in dirty AGENTS.md). Evidence `ai-vault-scrabble/AI_Vault/experiments/M1107_bagempty_champion_proof_closeout.md`, frozen views, results/progress and runner scripts.









2026-12-17 M1115 budget96 vs current champion against pinned Macondo v0.13.9 SIMMING phase-aware â€” **NO RELATIVE GAIN**. Fresh 12 paired four-game clusters, 48/48 games and 1,174 turns audited, zero forfeits; both arms 15â€“0â€“9 (62.5%). Paired candidate-minus-champion W/D delta 0.000, 95% cluster interval [âˆ’0.1667,+0.1667]; spread +53.50 vs +56.25, actual Mitsake wall 211.314 s vs 31.095 s (6.80x); 25,008 completed depth-two trials. Equal 60 s cumulative clocks and one worker. The exploratory positive-delta gate failed; superiority remains unresolved and defaults unchanged. Seeds 20301847â€“20301858 consumed, M1038 held. Evidence ai-vault-scrabble/AI_Vault/experiments/M1115_budget96_simming_closeout.md, formal progress/summary, smoke, source freeze, prereg, and runner mitsake/scripts/m1115_budget96_simming_panel.py.









Research continuity: isolated branch m1108-proof-clock carries M1108â€“M1114. Commit 00e76706 invalidated the M1111 target reference values; 6977eba2 reproduced the swapped-score discrepancy, and 8cc6b55c closed paired terminal-outcome root racing with one switch in 12 and no W/D benefit. No verified competitive improvement from these cycles.




2026-12-20 M835/M840 exchange-transition audit correction: Found the posterior implementations, M840 synthetic generator, and their ï¿½independentï¿½ physical oracles all returned exchanged tiles before drawing, unlike live `Game._exchange` (draw, then return). Corrected research-only transition code and oracles; M835 and M840 focused suites pass (12 tests), including a forced-tile no-redraw regression and exact multi-exchange parity. Historical exact-parity and synthetic predictive results remain valid only for their originally coded return-before-draw process; no live-Scrabble inference or strength claim follows. Historical protocols, results, and consumed episodes preserved. Evidence/correction: `AI_Vault/experiments/M-835_disposition.md`, `M-840_disposition.md`; source: `mitsake/scrabble_engine/m835_exchange_belief.py`, `m840_latent_exchange_policy.py`, `m840_physical_oracle.py`, `mitsake/scripts/m840_persistent_exchange_type.py`.




2026-12-20 M1178 invalidated before advancement: the exact exchanged face multiset in M1126 Quackle traces is private, while tournament opponents announce only the exchange count and place tiles face down. M1178's +0.422 nats/exchange (95% cluster CI [+0.199,+0.716]) conditions on hidden tile identities; independent arithmetic/hash audit passed only for that invalid conditional event. No public inference, root transfer, strength claim, or integration follows. Preserve the prereg/result/audit as invalid. Exact evidence and limitation: `ai-vault-scrabble/AI_Vault/experiments/M1178_exchange_conditioned_rack_logscore_closeout.md` and `M-835_disposition.md`.









2026-12-20 M1181-M1184: M1181 action changes (20/40; early 17/20) were integrity-limited because seeded sequential candidate sampling did not nest worlds; M1182 stopped with 20 durable rows when a selected no-play view returned forced exchange. Corrected M1183 on 40 playable views with common samples and independent 128-rack holdouts: 32-vs-4 delta +0.789 points/view, cluster CI [+0.105,+1.719], below preregistered +1.0 floor; early +0.168, mid +1.410. Disjoint midgame M1184 did not replicate: 2/10 actions changed, delta +0.092, cluster CI [0,+0.227]. No engine change or strength inference. Evidence: M1181/M1182 integrity closeouts and M1183/M1184 preregistrations, runners, results, progress artifacts under `ai-vault-scrabble/AI_Vault/experiments/`.




2026-12-20 M1185 CPU data-generation feasibility: 120 complete native-top-k NWL23 self-play games (40 each greedy top-2, stochastic top-4, stochastic top-8), four workers, seeds 118500000ï¿½118500119. All games terminated under the 180-ply cap; legal engine actions were applied and terminal tile invariants passed. Preserved 2,891 post-move rows. End-to-end 14.046 s = 30,756 games/hour, below preregistered 100k; 27M games extrapolates to 36.6 days. Large-corpus local reproduction is not the next investment. Feasibility only, no strength claim or engine/default change. Evidence: `ai-vault-scrabble/AI_Vault/experiments/M1185_cpu_selfplay_throughput_preregistration.md`, `M1185_cpu_selfplay_throughput_closeout.md`, results and JSONL; runner `mitsake/scripts/m1185_cpu_selfplay_throughput_probe.py`.









2026-12-20 M1186-M1193 Macondo v1.0.8 custom bridge: corrected GCG serialization; unpaired seat swap passed with 13/13 p1 and 10/10 p2 actions, all correct player indices and zero errors. Paired mode remains unresolved after earlier actor mismatch. M1191/M1192 stopped before play on config defects. Endpoint process+lexicon startup ~3.0 s/action, a practical barrier to fair clocks. Plumbing only, no strength or outcome analysis and no official seeds. Evidence: M1186-M1193 experiment records and .tools/macondo-v1.0.8/m1193-seat{1,2}; implementation mitsake/scripts/m1186_macondo_v1_custom_bot.py.




2026-12-20 M1194-M1196 persistent Macondo bridge: added an opt-in loopback worker that loads NWL23 once. M1194/M1195 stopped before actions on path/argument routing defects. M1196 passed one unpaired p2 game: 12/12 custom turns, correct player index, zero errors; worker decision time mean 116.58 ms (max 1,284 ms), vs M1193 fresh-process 3,009.2 ms mean (descriptive, different game/profile). No outcomes analyzed, no strength inference, no official seed. Code: mitsake/scripts/m1194_macondo_persistent_bridge.py; tests and M1196 evidence in experiment records.




2026-12-20 M1197 current-source 4-vs-32 root-budget replication: ten legal midgame views from disjoint M1126 clusters 21-30. Treatment changed 0/10 roots; common heldout one-reply utility delta 0.000 points/view, cluster bootstrap 95% CI [0,0], so both +1.0 and positive-lower-CI gates failed. Mean choose wall 236ms vs 777ms (arm-order/warmup confounded, descriptive); projected 25-turn means 5.90s vs 19.43s. Independent audit verified 10/10 nested samples, 20/20 legal roots, all hashes and bootstrap. No strength/default change; do not retune this cohort. Evidence M1197 closeout/results/progress and mitsake/scripts/m1197_current_search_budget_replication.py.




2026-12-20 M1198 equal-work score-diverse root admission: on ten legal public midgame views from disjoint M1126 clusters 31-40, top-3 equity + top-3 score roots changed 0/10 actions vs six equity roots and improved common heldout one-reply utility by 0.000 points/view (cluster-bootstrap 95% CI [0,0]); +1.0 and positive-lower-CI gates failed. Pool size 3-6, no greater than control; score-only new roots entered on 3/10 views. Independent audit passed hashes, legality, common search samples, 1,280 holdouts and bootstrap. No strength/default change. Do not retune these clusters. Evidence M1198 closeout/results/progress and mitsake/scripts/m1198_score_diverse_root_admission.py.




2026-12-20 M1201 Macondo v1 SIMMING clock feasibility: one unpaired seedless NWL23 game completed with instrumentation-only source tag v1.0.8 (commit 47c8c952). SIMMING p1 used 18.916s across 12 decisions; Mitsake p2 used 5.988s across 11 Macondo BestPlay calls, including client overhead; persistent worker computation summed 2.024s, 11/11 actions, zero errors. Both totals <=60s. Feasibility only, unequal actual use, no outcome analysis or strength inference; stock Macondo has no cumulative 60s cap. M1199/M1200 remain integrity stops. Evidence M1201 prereg/closeout and .tools/macondo-v1.0.8/m1201-simming-clock-p2; instrumented binary SHA in closeout.




2026-12-20 M1202 Macondo v1 cumulative clock preflight: one preregistered seedless game completed with independent 60s cumulative decision-wall banks. All 27 timing records passed remaining-time continuity and per-turn caps; SIMMING p1 28.895s/14 turns, Mitsake p2 6.715s/13 turns; 13/13 worker actions matched p2 records, zero bridge errors. No outcomes inspected; no strength inference. Go build passed; automatic tests hit missing data-path config, Windows symlink privilege, and Windows path expectation failures. Evidence M1202 prereg/closeout and .tools/macondo-v1.0.8/m1202-cumulative-clock-p2. Binary SHA-256 83D537502A05945D050DE8D85196DB2676E108EA40E5C0C894B2504BC90E49C3.









2026-12-20 M1203/M1204 seedless preflight setup stops: no games or worker actions. M1203 bridge arguments were malformed; M1204 config JSON had a UTF-8 BOM. Development seeds 118500615/616 retired. M1205 used corrected launch and BOM-free JSON: one p1 game completed, 23 valid timing rows, continuous 60s banks, 6.808s Mitsake p1 over 12 turns, 12/12 worker actions, zero errors. No outcome read; no strength inference. Evidence M1203/M1204 stop notes and M1205 prereg/closeout plus .tools/macondo-v1.0.8/m1205-cumulative-clock-p1.









2026-12-20 M1206â€“M1208 paired Macondo v1 seedless preflights: M1206 found first-actor assumption; M1207 found GCG player-name/seat mismatch; both stopped without outcome analysis. M1208 parser follows nonempty GCG actor order and passed focused adapter tests (7/7), but Macondo SIMMING stalled inside BestPlay at 21 clock rows/11 worker actions; wrapper could not enforce a hard deadline. Pair terminated incomplete, development seed 118500620 retired. No strength inference. v1 paired route is not validated; existing M1099 pinned v0.13.9 panel remains the valid SIMMING evidence. Evidence M1206â€“M1208 prereg/closeouts and .tools/macondo-v1.0.8/*paired-clock-preflight.









2026-12-20 M1209/M1210 opponent-policy calibration: M1099 is insufficient (496 Macondo decision records, zero actor-private views), so no Macondo rank model was fit. On 616 legal Quackle plays in 40 M1126 clusters, five-fold cluster-held-out percentile-bin rank likelihood was worse than current temperature-6 equity softmax by 0.1608 nats/action (baseline minus candidate), cluster-bootstrap 95% CI [-0.2939,-0.0348]; all folds favored softmax. Reject rank-bin policy; no engine changes. Outcomes were not read. Evidence M1209/M1210 prereg/closeouts/results and mitsake/scripts/m1209_...,m1210_....









2026-12-20 M1211 early-game Pareto root admission: on ten legal public M1126 views from disjoint clusters 11â€“20, Pareto score/leave/exposure vs six-equity roots changed 1/10 actions; candidate used no more roots. Held-out one-reply utility +0.5594 points/view (treatment-control), cluster-bootstrap 95% CI [0.0000,+1.6781]. Registered >=3 changes, +1.0 mean and strict positive-CI gates failed. Independent audit passed 152 source/asset hashes, legality/root counts, 1,280 common worlds and exact bootstrap. No game outcomes read; no strength/default change. Do not retune these clusters. Evidence M1211 prereg/results/audit/closeout and mitsake/scripts/m1211_pareto_root_admission_screen.py.









2026-12-20 M1213 M1099 win-probability cross-fit: on 486 public search states from 20 complete seat-swap clusters, leave-one-cluster-out fitting of the fixed M743 probit surface worsened log loss by 0.02255 (95% cluster-bootstrap CI [+0.00590,+0.04321]) and Brier by 0.00798 ([+0.00269,+0.01374]). Every fold hit the minimum alpha bound. Reject calibration for integration; retrospective predictive development only, no strength claim. Independent metric/bootstrap replay matched exactly. Evidence M1213 prereg/results/closeout and mitsake/scripts/m1213_m1099_winprob_crossfit.py.









2026-12-20 M1214 M742 reply-cache feasibility: new development fixture 12140001 built in 4.269s (39 board tiles, bag 47, 457 legal roots), but the first uncached tree build exceeded the 120s parent cap. The worker was killed after durable fixture-ready progress; no paired cache run, solver output, hidden-state result, or strength inference. Retire this fixture; use a new root for any architecture change. Evidence M1214 prereg/closeout/progress and mitsake/scripts/m1214_m742_information_set_reply_cache_profile.py.









2026-12-20 M1215 M742 exact public reply cache: development fixture 12150001 built in 3.397s (40 board tiles, bag 46, 705 legal roots), but cached tree construction exceeded the 120s parent cap. Only fixture-ready progress persisted; no tree, cache counts, solver result, or strength inference. Scoped-reverted cache source/tests and retired the fixture. Combined with M1214's uncached timeout, stop this M742 implementation path pending a materially different algorithm. Evidence M1215 prereg/closeout/progress and mitsake/scripts/m1215_m742_cached_reply_feasibility.py.









2026-12-20 M1216 M742 native exact-reply probe: harness constructed fixture 12160001 but failed to open progress because the experiment path resolved above the repository. No parity or candidate tree ran; seed retired at invocation. Correct harness path before any fresh-seed retry. No strength inference. Evidence M1216 prereg/closeout/progress and mitsake/scripts/m1216_m742_native_reply_movegen.py.









2026-12-20 M1217 M742 native exact-reply probe: fixture 12170001 set up (43 tiles, bag 43, 133 legal roots), then runner failed on nonexistent Game.copy() before parity/tree. Seed retired; no candidate result. M1218 fixes clone via deepcopy and uses a fresh seed. Evidence M1217 prereg/closeout/progress and runner.









2026-12-20 M1218 M742 native exact-reply feasibility: fresh fixture 12180001 built in 2.900s (41 tiles, bag 45, 95 roots). Python/native legal move lists matched exactly on a 501-move reply state. The native-backed M742 tree still exceeded 120s before completion; no compiled game or solver result. Retire seed; no engine integration or strength inference. Evidence M1218 prereg/closeout/progress and mitsake/scripts/m1218_m742_native_reply_feasibility.py.









2026-12-20 M1219 endgame outcome development screen stopped before candidate execution: the fixed clusters01-12 cohort contained eight eligible bag-empty positions vs preregistered 12. No solver calls or game-outcome reads. M1220 prospectively uses every eligible state in the fixed block with no minimum count. Evidence M1219 prereg/closeout/progress and runner.









2026-12-20 M1220 bounded outcome solver: on eight eligible M1126 bag-empty states (clusters01-12), 250ms native budget completed 3 proofs and changed 3 actions; only one changed action was proven. End-to-end elapsed averaged 392.5ms, max 2.035s due generation/setup overhead. No proof categories/game outcomes persisted. Not integrated; require exact action-category comparison and wall-bound fix. Evidence M1220 prereg/closeout/results/progress and runner.









2026-12-20 M1221 bounded endgame outcome action-value: on ten eligible positions from disjoint clusters13-24, five candidate moves differed; five candidate/recorded action WDL proof pairs completed and all five tied. One extra candidate proof was unpaired. Native search cap 250ms but root API wall reached 5.49s. No game outcomes read; no integration or strength inference. Close this outcome-only path absent a materially different bounded algorithm. Evidence M1221 prereg/closeout/results/progress and runner.









2026-12-20 M1222 coupled depth-2 throughput preflight stopped before the 12-position screen. The smoke action was repeatable/legal and treatment flags activated, but work was inconsistent/incomplete (first run 732 control vs 1,536 treatment full trials; diagnostic 775/1,425 with 1/15 fallbacks), both arms hit the cap, and root shortlist had 16 candidates against the registered 12. Observed walls reached 5.96ï¿½7.58s around a 6s cap. No held-out regret evaluation, strength inference, or source/default change; reverted guard edits. Follow-up requires a new prospective route covering 16 roots and clock behavior. Evidence: M1222 preregistration, preflight closeout, smoke JSON, diagnostics JSON, runner under ai-vault-scrabble/AI_Vault/experiments and mitsake/scripts.









2026-12-20 M1223/M1224 coupled throughput follow-ups: M1223 equal-work smoke on fresh fixture 12230001 produced a 20-root union, hit 6s caps in both arms, and completed 410 vs 1080 full trials; stopped before heldout evaluation. M1224 clocked smoke on fresh 12240001 had 12 roots and repeatable legal actions/flags, but failed the registered 6.25s end-to-end wall guard on at least one repeated call; serial control hit cap at 555 full trials while treatment finished 768 in 4.153s. Neither screen evaluated heldout quality. M1224's wall criterion unchanged; M1225 explores a prospectively registered whole-decision deadline with M1042's finalization reserve applied to both arms. Evidence in M1223/M1224 prereg, smoke and closeouts.









M1225 cause correction before M1226 invocation: source review of M1042 shows its 15ms reserve is internal to cooperative inner movegen under a fixed 1200ms cap; it does not set total_decision_deadline_ms. M1225's total deadline created a dynamic native cap rejected by the fixed parallel eligibility guard. M1226 preregistration was corrected before any M1226 fixture run to use the M1042 configuration (6000ms cap + cooperative flag, no total deadline); gates and fresh fixtures unchanged.









2026-12-20 M1227 equal-whole-decision clock screen (M1226 fresh route after M1225 configuration stop): 12 positions, 12-17 matched union roots, all actions legal/repeatable, all cap-wall calls <=6.25s; treatment flags active. Independent replay exact. Treatment completed 21,888 full depth-2 trials vs 17,531 control (1.841x trials/wall-second); control 18 cap hits/fallbacks, treatment 0. Decision quality regressed: only 1/12 action changed, heldout spread-regret reduction -0.641/view, position-bootstrap 95% CI [-1.922,0.000], early -1.281, middle 0.000. Gate failed; coupled eligibility/native guard changes reverted, no default or strength inference. Evidence M1227 prereg/smoke/positions/summary/closeout and runner.









2026-12-20 M1228 MAGPIE loss diagnostic on M1089 public actor views: corrected game identity is (source_seed, MAGPIE seat), covering 80 games/40 clusters; an initial seed-only join was invalid and its result is preserved with no inference. Across 147 MAGPIE bingos following a Mitsake play, immediate enablement was 34.8% in MAGPIE wins vs 32.1% in losses (cluster-bootstrap CIs [25.7,43.7]% and [22.2,42.1]%; broad overlap). Bingo production was outcome-associated early (+14.3pp MAGPIE win-loss, 95% cluster CI [+5.9,+23.9]) and middle (+17.6pp [+4.7,+31.5]); Mitsake showed the opposite rates (-11.9pp [-19.0,-4.4], -11.0pp [-19.0,-2.5]). Descriptive and confounded: rack luck vs controllable leave decisions unresolved. No board-opening penalty, source/default change or strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1228_magpie_bingo_enablement_closeout.md`, runner/results and preserved invalid-join output.









2026-12-20 M1229 MAGPIE bingo opportunity diagnostic on M1089: exact legal reconstruction covered all 1,995 completed decisions (1,935 plays plus 60 passes/exchanges), 80 games/40 seed clusters; selected early/middle bingo counts independently match M1228. Conditional MAGPIE bingo conversion was 92.7% vs 73.1% in MAGPIE wins/losses early (delta +19.5pp, cluster-bootstrap 95% CI [+7.3,+30.6]) and 85.0% vs 45.2% middle (+39.8pp, [+14.9,+63.6]); opportunity-rate deltas were +9.2pp ([-0.0,+19.8]) and +11.9pp ([-3.9,+27.9]), intervals include zero. Mitsake converted 98-100% of available bingoes but had fewer opportunities in MAGPIE-win games. Outcome-stratified/confounded; no causal or action-quality inference, no source change. Initial play-only denominator preserved/excluded. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1229_magpie_bingo_opportunity_closeout.md` and runner/results.









2026-12-20 M1230 MAGPIE bingo score tradeoff diagnostic on M1089: same 80 games/40 clusters/1995 decisions; all legal-play reconstruction and early/middle available/selected bingo counts cross-check M1229. Among MAGPIE non-bingo play skips with a legal bingo, 0/3 early win, 0/18 early loss, 0/3 middle win, and 1/16 middle loss scored at least as much as the best bingo; mean chosen-minus-best-bingo raw scores were -61.3, -55.5, -69.0, and -59.3. One pass/exchange in middle losses. Outcome associations do not value leave, board exposure, or replies; no causal/action-quality conclusion or engine change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1230_magpie_bingo_score_tradeoff_closeout.md`.









2026-12-20 M1231 matched-world MAGPIE skipped-bingo diagnostic: preregistered 40 early/middle logged non-bingo plays vs best-score bingo, 64 common hidden-rack worlds/position; 2,560 paired worlds/5,120 action values. Existing one-reply `score - max-score reply + local leave` proxy: logged play minus bingo mean -39.63 points (40-seed-cluster bootstrap 95% CI [-47.80,-31.98]); early -32.94 [-38.65,-27.73], middle -47.04 [-61.56,-33.97]. All 604 early/middle MAGPIE plays legal; all 40 positions complete; independent replay reproduced aggregates/bootstrap. Retrospective, selected positions, one-reply proxy only; no production/source/strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1231_magpie_skipped_bingo_common_world_closeout.md`.









2026-12-20 M1232 MAGPIE public-state bingo-selection predictor: five-fold CV grouped by 40 source-seed clusters; 651 decisions (118 selected bingoes), phase-only baseline vs fixed ridge logistic using public board/score/bag, scoreless state and Mitsake own rack; no MAGPIE rack, outcome or unseen features. Held-out logloss reduction +0.00063 (cluster 95% CI [-0.01010,+0.01171]); Brier reduction +0.00011 [-0.00316,+0.00337]. Both gates failed; reject public-state-only predictor. Independent replay passed. No source/strength inference. Distinct follow-up: sampled-hidden-rack conditional policy model for belief-world reply testing. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1232_magpie_public_state_bingo_policy_prediction_closeout.md`.









2026-12-20 M1233 rack-conditioned MAGPIE bingo policy prediction: held out 159 legal-bingo decisions (118 selected) across five grouped folds/40 seed clusters. Fixed logistic rack/action-set model vs phase-only: logloss reduction +0.13743 nats/decision, cluster-bootstrap 95% CI [+0.03025,+0.25517]; Brier reduction +0.06043 [+0.02707,+0.10089]; preregistered prediction gate passed. Actual MAGPIE racks are used in heldout features; sampled-rack runtime calibration and root transfer remain untested. A first-run summary KeyError emitted no metrics and is preserved; corrected unchanged rerun independently replayed. No source/strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1233_magpie_sampled_rack_policy_prediction_closeout.md`.









2026-12-20 M1234 sampled-rack policy root-transfer screen: 12 frozen Mitsake roots across 12 distinct M1089 clusters (6 early/6 middle), four local-equity actions/root, 16 discovery and 64 held-out matched worlds/root using the cluster-excluded M1233 model. The modeled-policy candidate root changed only once and was worse: candidate-minus-control one-reply utility -0.37370 points/root, 95% cluster-bootstrap CI [-1.12109,0.00000]; max-score-policy difference -0.32422 [-0.97266,0.00000]. Registered positive-mean/positive-lower-CI gate failed. Independent replay reproduced arrays, means, and bootstrap intervals; 720.072s total (701.480s position evaluation). One pre-persistence aggregation error is preserved and the corrected deterministic run completed. No source/default or strength inference. Evidence ai-vault-scrabble/AI_Vault/experiments/M1234_sampled_rack_policy_root_transfer_closeout.md and runner/results/progress.









2026-12-20 M1235 MAGPIE full-action choice prediction: exact logged-play choices across 604 legal-play decisions/40 clusters, five grouped folds. Conditional logistic score+KLV2 leave+tiles+bingo model vs score-only: held-out NLL gain +0.42812 nats/action, 95% cluster-bootstrap CI [+0.28556,+0.59238]; top-1 19.70%->20.70%, early/middle gains +0.46810/+0.36621. Gate passed; all actions legally replayed, folds converged, independent bootstrap replay exact. Exact Python extraction took 5068.318s; follow-up must use native/cached generation with parity checks. No sampled-rack/root-transfer/strength or source inference. Evidence ai-vault-scrabble/AI_Vault/experiments/M1235_magpie_full_action_policy_prediction_closeout.md.









2026-12-20 M1236 full-action MAGPIE policy root transfer: on 12 frozen M1089 roots (6 early/6 middle), four local-equity actions/root, 16 discovery and 64 held-out matched worlds/root, M1235 cluster-excluded choice policy vs max-score reply. Candidate-minus-control under learned policy -0.02604 points/root (cluster-bootstrap 95% CI [-0.79557,+0.54297]); max-score policy -0.49219 [-1.35807,0.00000]; 4/12 roots switched. Registered positive mean/positive lower-CI gate failed. Independent replay exact; native/Python root legal parity 12/12. 6877.821s total. Despite strong M1235 action NLL prediction, no root transfer; stop this policy-model line, no source/default/strength claim. Evidence ai-vault-scrabble/AI_Vault/experiments/M1236_magpie_full_policy_root_transfer_closeout.md.









2026-12-20 M1237 M1099 first-rack opportunity audit: all 40 games/20 seat-swapped clusters, native/Python legal sets and logged first moves matched 40/40. First-turn bingo availability 1/19 wins vs 5/21 losses (win-loss -18.55pp, cluster-bootstrap 95% CI [-40.91,0.00]); max legal score 29.74 vs 37.24 (difference -7.50, CI [-19.05,+2.76]); chosen-score regret 2.42 vs1.05 (difference +1.37, CI [-0.79,+3.90]). Broad intervals/sparse bingoes; no causal or engine inference. First-rack scoring does not explain the early-deficit pattern in this cohort; continue to later early/mid decision mechanisms. Evidence ai-vault-scrabble/AI_Vault/experiments/M1237_m1099_opening_rack_opportunity_closeout.md.









2026-12-20 M1238 M1099 phase bingo audit: 961 legal plays across 40 complete games/20 clusters; score/terminal settlement replay and all-phase coverage passed. Macondo early bingos/game were 0.737 wins vs1.286 losses (win-loss -0.549, 95% cluster CI [-1.000,-0.100]); mid 0.474 vs0.810 (-0.336, [-0.720,+0.050]). Mitsake early bingoes 1.158 vs0.667 (+0.491, [+0.095,+0.917]); mid0.842 vs0.238 (+0.604, [+0.200,+1.015]). Early/mid score deficits align with bingo counts but rack opportunity/conversion/exposure remain confounded. Independent bootstrap replay exact. Evidence ai-vault-scrabble/AI_Vault/experiments/M1238_m1099_opponent_bingo_phase_audit_closeout.md.









| 2026-12-20 | Codex | M1244: Macondo v1.0.8 contemporary opponent feasibility | Official Windows release checksum-verified locally; macondo-zig answered SIU 0.3 with siuok and gen/sim/infer/endgame/PEG/auto capabilities | Upstream documents the v1.0 Zig engine and CPU value nets; v0.14 notes report an NWL23 Transformer at 58.42% vs HastyBot, not a v1.0.8 head-to-head result | **NEW EXTERNAL TARGET.** One-position local generation smoke, zero games, and no strength inference. Next use locally built word data from the existing NWL23 source and isolated explicit data paths; no cloud lexicon transfer. Evidence: i-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json. |









M1244 follow-up (2026-12-20): built a 4,719,596-byte NWL23.kwg from the already-local NWL23 word list with pinned MIT Wolges commit d4c31eff9b3aad86df2ab7bea7305dad0e150e7b. Macondo-Zig, explicitly pointed at its local DataPath and NWL23, returned 8B.ANESTRI for an empty-board AEINRST generation smoke; the word is present in the local source. One position, no game, and no strength inference; model-weight acquisition is detailed in the M1244 follow-up below; no NWL23 cloud transfer. Full artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.









2026-12-20 M1244 follow-up: Macondo v1.0.8 loaded the official locally cached macondo-tf v1 ONNX value net (38,548,945 bytes; SHA-256 14e9dc41f2f5a245409d8e222569747d5b9db0f7a1dd329b3dfd423aa56cee52; upstream snapshot f3748d3c1289b7fa9ab6090c7bddb4063a90c3df) through the explicitly configured local ONNX Runtime CPU DLL. On the empty NWL23 opening position, `mleval 8B.ANESTRI` returned value/spread/opponent-bingo/opponent-score outputs; local NWL23 word map was read. This closes model-load/inference feasibility only: one position, zero games, no strength inference, no NWL23 transfer. Model is GPL-3.0 and remains in ignored local tools. Artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.









2026-12-20 M1244 SIU deterministic-search follow-up: extended the persistent local client to pass SIU per-search `seed`; Macondo v1.0.8 accepted `go gen movetime 100 seed 124400001` and returned 8B.ANESTRI in 58.33 ms on the empty NWL23 opening position. The client unit suite passed (4 tests). This is protocol/correctness evidence, zero games and no strength inference. Artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.









2026-12-20 M1244 SIU match-adapter smoke: the existing Mitsake match adapter now supports a persistent Macondo-Zig SIU session with explicit local DataPath, optional local model/runtime, deterministic per-turn seed, and matched SearchAgent/SIU per-move deadlines; it requires per-side game-total decision-wall collection and exposes opponent move/seed/time provenance to the turn stream. An actual v1.0.8 + local macondo-tf + local NWL23 one-decision smoke parsed SIU `8H.RUMINA` as a legal Mitsake play scored 18 (250 ms configured, 324.68 ms measured wall, seed 124400777, one search and one ONNX thread). No complete game or match seed was run. Focused SIU/move-notation/decision-wall tests passed; `test_bench_external.py` had 33 passes and one existing environment failure because the pinned v0.13.8 executable is absent. M1244 artifact records exact model and runtime provenance.









2026-12-21 M1244 source clarification: the prior one-decision match-adapter smoke sent `Model=macondo-tf`, but Macondo v1.0.8 `go auto` selects elite sim/pre-endgame/endgame and does not consume the Model option. The separate `mleval` command did load and evaluate macondo-tf. Corrected the M1244 artifact: actual match target is `go auto` elite, with model inference reported only as a separate capability. Future ML-bot comparisons must configure SIU `autoplayer ... ml` / `go turn` as a distinct opponent. No game was run. Upstream sources: zigcore/src/siu/autoplay.zig and zigcore/SIU.md in v1.0.8.









2026-12-21 M1244 opponent-clock preflight: added an untimed SIU position-preload barrier so the locally built NWL23 word map loads before the game decision clock; actual auto-mode smoke now measured 265.34 ms on a 250 ms budget (one-thread CPU, seed 124400777) and parsed 8H.RUMINA as legal for 18 points. The `go auto` path was run without Model/ONNX inference; separate `mleval` remains the only net use. Still one decision, zero games. Artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.









2026-12-21 M1244 fairness/incomplete-run safeguard: the v1 SIU panel route now refuses to run unless SearchAgent and Macondo have the same per-decision time limit, SearchAgent move generation is cooperatively deadline-bounded, and both game-total decision-wall sums are collected. The panel writes fsynced JSONL records for start, seed schedule, each game start/completion/error so incomplete runs remain auditable; this route has not been invoked. Artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.









2026-12-21 M1244 worker-budget integrity: added an explicit `--search-workers` panel setting, set the native worker environment before search initialization, and reject SIU match calls where Mitsake and Macondo thread counts differ. Per-game progress records now include clocked move provenance and can identify interrupted seeds without resumption. All values remain preflight only; no M1245 seed has been invoked.









2026-12-21 M1244 one-second clock smoke: after preloading the locally generated NWL23 word map, MacondoZig v1.0.8 `go auto movetime 1000 seed 124400779` returned legal SIU `8G.FIR`; Mitsake rescored 12 points; end-to-end decision wall was 1,027.25 ms (27.25 ms over the configured budget, within the prospectively planned 100 ms tolerance). One position, zero games. Artifact: ai-vault-scrabble/AI_Vault/experiments/M1244_macondo_v1_0_8_siu_feasibility.json.














M1246 CLOSED / INFRASTRUCTURE FAILURE / NO STRENGTH INFERENCE: Retry02 control completed 200 games and passed audit. The 24-trial candidate failed after 142 completed games on an SIU response timeout at game_index 142 / seed 20302582; its audit and paired summary were not produced. All 192 frozen source/dependency hashes matched after termination. Failure diagnosis exposed candidate per-game spread lines in stdout; no comparative analysis was performed and all retry02 outcomes are excluded. Seeds 20302511â€“20302610 remain INVOKED_RETIRED. Future clocked comparison needs prospective protocol and fresh seeds. Evidence experiments/M1246_protocol_amendment_03.md, experiments/M1246_retry02_runner_status.json.









2026-12-21 / M1248 closed / stop before holdout: The outcome-excluding generation audit passed 48/48 games, 24 clusters, 1,171 turns, zero errors. Action freeze changed 12/24 actions, but search-wall geometric mean 1.09023 exceeded the preregistered 1.05 cap; no worlds or strength inference. Seeds 20302635-20302658 remain INVOKED_RETIRED. Protocol deviation: one game_complete progress row with one game's score/spread was accidentally printed before audit; it did not inform decisions. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1248_common_world_extra_trial_closeout.md.




2026-12-21 / M1249 micro-screen: Lazily reusing post-move reply cross masks reduced median wall from 115.502 ms to 113.170 ms (-2.02%) across 12 repetitions/arm on one deterministic M1241 smoke position; all arms completed 40 full trials and returned legal moves. One-position diagnostic only; no strength or champion claim. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1249_reply_crossmask_hoist_microscreen.json.









2026-12-21 / M1249 closed / optimization reverted: The full no-hoist baseline had 2,022 passed, 11 skipped, 6 failed; the candidate had 2,021 passed, 11 skipped, 7 failed. The extra M1026 cap failure passed isolated reruns with both variants but remains unresolved under the full-suite rule. Reverted the cross-mask change. The one-position 2.02% timing gain is retained only as negative/limited evidence, not an adopted improvement. See ai-vault-scrabble/AI_Vault/experiments/M1249_reply_crossmask_hoist_closeout.md.









2026-12-21 / M1250 closed at seedless preflight: One control fixture exceeded the 1,200 ms budget (1,313.7 ms), completed zero trials, and used fallback; the preregistered 12/12 gate failed. No official games or outcomes. Seeds 20302659-20302682 remain RESERVED_NOT_INVOKED. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1250_selective_common_world_preflight_closeout.md.




2026-12-21 / M1251 seedless smoke: At the matched 2,000 ms budget, 12/12 positions were legal with exact 24/27 work and no fallback; treatment/control wall geomean 0.5188. Action changes 0/12 are descriptive, not strength evidence. Focused checks 12 passed. Fresh official seeds 20302683-20302706 remain RESERVED_NOT_INVOKED pending freeze. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1251_smoke.json.




| 2026-12-21 | Luna | M1254: development root-error decomposition with Python trace path | 12 M1126 positions, early/middle/late; 16 repeated 6x4 choices; independent 32-world depth-2 root reference | Unstable repeated roots; depth1/depth2 best roots disagreed 6/12; equity/score union selected outside equity top6 1/12, held-out delta -1.11 points/view (position bootstrap 95% CI [-3.33,0.00]) | **NO WIDER-POOL SIGNAL.** Guard effect uncertain. Trace mode changed the backend, so M1255 repeated guard choices through native production path. `AI_Vault/experiments/M1254_M1255_root_error_findings.md`. |




| 2026-12-21 | Luna | M1255: native 6x4 guard/no-guard development choice pairs | Same 12 outcome-blind M1126 positions; 16 paired seeds/view; Rust backend; 4-worker env; independent M1254 depth-2 root reference | Guard changed 78/192 choices; independent reference gain +1.32 points/view (position bootstrap 95% CI [-0.63,+3.77]); guard-off modal choice share 42.2%, on 75.5% | **GUARD LEANS HELPFUL, CI CROSSES ZERO.** Sampling instability is substantial; no candidate-omission gain. Current clock slack motivates a 6x64 equal-clock development falsifier, not a default change. `AI_Vault/experiments/M1254_M1255_root_error_findings.md`. |




| 2026-12-21 | Luna | M1256: native clock-budget root sampling, 6x64 vs 6x4 | 12 outcome-blind M1126 views; 4 paired seeds/view; 2,000 ms decision cap; 4 workers | First independent depth-2 reference: +0.977 points/view (position-bootstrap 95% CI [+0.305,+1.784]); 6x64 used 844 ms mean, p95 1,987 ms; 4/48 decisions partial | **PROMISING SCREEN, AWAITING INDEPENDENT VALUE CHECK.** Candidate used up to the fair clock; no strength/default claim. `AI_Vault/experiments/M1256_M1257_closeout.md`. |




| 2026-12-21 | Luna | M1257: independent common-world value check of fixed M1256 choices | Same 12 positions and choices; 32 fresh common racks/view, new seed independent from M1254/M1256 | 6x64 minus 6x4: +0.346 points/view; hierarchical position/world bootstrap 95% CI [-0.847,+1.535] | **NO DEVELOPMENT CONFIRMATION.** The initial value estimate was too optimistic to support a gain claim; proceed only to fresh matched external strength comparison. `AI_Vault/experiments/M1256_M1257_closeout.md`. |




| 2026-12-21 | Luna | M1258: equal-clock native 6x64 vs 6x4 against Macondo Zig v1.0.8 | 40 paired seed clusters / 80 seat-swapped games per arm; NWL23; four workers; 2,000 ms/decision; both replay audits PASS | W-D-L 38-0-42 each; paired MP delta 0.0000 (cluster bootstrap 95% CI [-0.1375,+0.1250]); spread delta -3.40 ([-28.98,+21.78]); SearchAgent game time 0.962 s vs 11.621 s | **NO ADVANCE.** 6x64 fails registered paired-MP gate and costs ~12x time without more wins; keep current default. New mechanisms need separate evidence. `AI_Vault/experiments/M1258_closeout.md`. |




| 2026-12-21 | Luna | M1259: common-world adaptive root allocation | 12 outcome-blind M1126 positions; 16 paired choices/view; 32 fresh reference worlds/view; native 6x4 control vs four shared trials plus one shared top-three trial; exact 24/27 work | Treatment-minus-control reference value +0.530 points/view; hierarchical position/choice/world bootstrap 95% CI [-0.365,+1.624]; changed 59/192 choices; wall geometric mean ratio 0.928 (max decision 508 ms) | **INCONCLUSIVE / NO ADVANCE.** Registered CI lower bound >0 failed despite lower observed wall time; no strength or champion inference. Evidence `AI_Vault/experiments/M1259_common_world_adaptive_root_screen.json`, `AI_Vault/experiments/M1259_common_world_adaptive_root_screen_closeout.md`. |




| 2026-12-21 | Luna | M1260: retrospective M1253 loss-turn reference audit | 24 frozen actor turns; four per win/loss x early/middle/late; union of top-12 equity and top-12 score plays (actual pool 12-24), 32 discovery + 32 held-out common worlds | Played action in wider union at 24/24 positions; alternative-minus-played held-out value +0.52 on sampled losses (stratified bootstrap 95% CI [-0.29,+0.32]), +2.70 on wins ([-0.35,+4.46]); loss-minus-win [-4.14,+0.05] | **NO ROOT-REGRET SIGNAL IN THIS WIDER-POOL SAMPLE.** Outcome-stratified retrospective evidence only; too small and not causal. Does not establish behavior of a capped 12-root pool. `AI_Vault/experiments/M1260_M1253_loss_turn_reference_audit_closeout.md`. |




| 2026-12-21 | Luna | M1261: paired opening/reply audit, invalid protocol | 40 M1253 same-deal start/reply pairs frozen before reference work; implementation used candidates=12 from each union source, producing 12-24 roots | All 80 positions completed, but the pool exceeded the preregistered maximum of 12 | **INVALID / NO INFERENCE.** Preserve output as a protocol deviation; reran the same frozen pair positions with fresh reference seeds and six roots/source in M1262. `AI_Vault/experiments/M1261_M1253_opening_reply_choice_audit_closeout.md`. |




| 2026-12-21 | Luna | M1262: corrected paired opening/reply audit | Same 40 frozen M1253 initial-deal pairs; 80 public positions; six equity + six score roots at most; 32 discovery + 32 held-out worlds | Opening alternative-minus-played -0.17 (paired cluster/world CI [-1.96,+1.55]); reply -0.52 ([-2.58,+1.49]); reply-minus-opening -0.35 ([-2.70,+2.10]); played action in pool 80/80 | **NO REPLY-SPECIFIC ROOT-CHOICE SIGNAL.** Exploratory retrospective result only. Start-minus-reply spread difference was +28.40 after SearchAgent's first action and +28.525 at game end, with wide uncertainty; no causal seat inference. `AI_Vault/experiments/M1262_M1253_opening_reply_choice_audit_closeout.md`. |









| 2026-12-21 | Luna | M1263: draw-aware own-exchange action screen | 59 frozen outcome-blind M1126 Quackle exchange contexts; 8 paired choice replicates/context; 32 held-out joint worlds; native 6x4 requested cap | Exchange selected 74/472 (15.68%); held-out treatment-minus-control +0.302 points/decision (source-game cluster bootstrap 95% CI [-0.318,+0.954]); baseline 66.84 ms vs candidate exchange evaluation 135.35 ms mean | **NO ADVANCE.** Registered lower CI bound >0 failed. Development proxy only, exchange-conditioned cohort; no strength/default inference. Protocol amendments retired all failed seed blocks; final run complete and legal. `AI_Vault/experiments/M1263_draw_aware_exchange_action_screen_closeout.md`. |









2026-12-21 / M1264 diagnosis: the M1253 outcome-excluding clock fields show the configured 2,000 ms depth-1 deadline is seldom binding: 961/972 charged SearchAgent decisions <250 ms, p95 170.66 ms, max 1,818.16 ms, none >=1,900 ms. Separate M1126 evidence (M1254/M1255) shows unstable 6x4 choices (42.2% guard-off modal share), depth-1/depth-2 best-root disagreement 6/12, weak candidate-omission signal (1/12; held-out -1.11 points/view), and inconclusive score-guard value (+1.32, 95% CI [-0.63,+3.77]). M1257/M1258 reject a simple uniform 6x64 gain. Depth-1 native substage telemetry is zero because the bridge does not fill `native_search_call_ms`. No M1253 outcomes inspected. Next hypothesis: a compact pairwise move-value predictor, split by source game and gated on held-out regret/inference cost. Evidence `AI_Vault/experiments/M1264_clock_and_root_error_findings.md`. |




2026-12-21 / M1265 pairwise move-value model screen: 20 train and 20 held-out source clusters; six equity roots/view; 16 common-world teacher values per train view and 32 independent held-out worlds/view. Model-minus-native-6x4 held-out value +0.668 points/decision (cluster bootstrap 95% CI [-0.757,+2.645]); inference p95 2.80 ms vs registered <1 ms. **NO ADVANCE.** Both uncertainty and latency gates failed. No fit integration or strength inference. `AI_Vault/experiments/M1265_pairwise_move_value_screen_closeout.md`.




2026-12-21 / M1266 native transition fidelity screen: 40 M1126 control game-1 public states, six equity roots/state, 16 discovery and 32 fresh held-out common worlds under legacy vs legal_state depth-2 transitions. Transition-selected roots differed 15/40; held-out legal_state value gain +0.178 points/decision (source-cluster bootstrap 95% CI [-1.004,+1.368]). **INCONCLUSIVE / NO ADVANCE.** Choice sensitivity is present without demonstrated value gain; no transition replacement. `AI_Vault/experiments/M1266_native_transition_fidelity_screen_closeout.md`.




2026-12-21 / M1267 bag-empty exact-score screen: 40 M1126 public states with empty bag and 7-10 combined rack tiles; current 6x4 choice vs bounded exact score at 1,980 ms/solve. Exact root proofs completed 7/40; current-action continuations 32/40; paired 7. Exact root changed 4/7 actions and gained +7.29 spread, but W/D/L categories matched in all seven (5 wins, 2 losses); zero confirmed category misses. **NO THRESHOLD CHANGE.** Exact full-spread solver was censored too often; no strength inference. `AI_Vault/experiments/M1267_bagempty_exact_score_screen_closeout.md`.









2026-12-21 / Luna | M1269 fixed-work common rack pairing | 40 outcome-blind M1126 game-0 public views; 16 paired native 6x4 choices/view; 32 fresh common depth-2 reference worlds/view | Common-minus-independent mean +0.344 points/decision; hierarchical cluster/choice/world bootstrap 95% CI [-0.086,+0.839]; 20.94% changed choices; exact 24 evaluations in all choices; wall geometric mean ratio 0.870; max 821.74 ms | **NO ADVANCE.** Value interval crosses zero. Speed gain is descriptive only; no strength/default inference. AI_Vault/experiments/M1269_common_rack_pairing_screen_closeout.md.




2026-12-21 / Luna | M1270 score-sacrifice guard held-out screen | 40 disjoint M1269 public views; 16 paired native 6x4 choices/view; 32 fresh common legacy depth-2 reference worlds/view | Guard minus raw +1.238 points/decision; 40-cluster bootstrap 95% CI [+0.575,+1.933]; 37.66% choices overridden; exact 24 work, max decision 582.92 ms, wall geo ratio 1.0035 | **DEVELOPMENT GATE PASSED.** Supports one separately preregistered external Macondo comparison; no strength/default inference. Evidence `AI_Vault/experiments/M1270_score_guard_heldout_screen.json` and closeout.









2026-12-21 / Luna | M1271 guarded vs guard-disabled external Macondo panel | 40 shared NWL23/WESPA seed clusters; 80 games/arm completed; Macondo Zig v1.0.8 go-auto, 2,000 ms requested decision clocks | **INTEGRITY STOP / NO STRENGTH INFERENCE.** Outcome-excluding audits found 5 raw and 6 guarded decision-clock violations, all Macondo; maxima 2,007.155 ms and 2,006.271 ms respectively. Both arms completed but both audits failed; no W/D/L, spread, paired comparison, or outcome-based game-time metric was opened. Seeds 20302787-20302826 remain INVOKED_RETIRED. Evidence `AI_Vault/experiments/M1271_integrity_closeout.md` and `M1271_integrity_closeout.json`.









2026-12-21 / Luna | M1272 score-sacrifice guard vs raw 6x4, Macondo v1.0.8 | 40 fresh NWL23/WESPA seed clusters; 80 games/arm; 2,000 ms requested per decision; both audits PASS under common 2,050 ms elapsed cap | Guarded-minus-raw MP -0.00625, 95% paired-cluster CI [-0.1250,+0.10625]; spread delta -0.1125 [-22.0625,+21.8000]; neither registered gate passed. **NO DEMONSTRATED EXTERNAL GAIN.** Game-total SearchAgent time averaged 1,014.6 ms raw / 932.1 ms guarded vs Macondo 17,558.0 ms; per-decision median 55.756/54.885 ms and p95 189.991/203.452 ms. The per-move cap matched, realized total thinking time did not. No default change. Evidence `AI_Vault/experiments/M1272_score_guard_macondo_closeout.md`, summary, audits, and `M1272_clock_usage_diagnostic.json`.









2026-12-21 / Luna | M1273 native depth1 root error decomposition | 12 outcome-blind M1126 views disjoint from M1254; 16 paired native 6x4 streams/view; 64 independent common depth2 legacy worlds split 32/32 | Raw/guard modal share 0.490/0.880; guard overrode 42.7%; guard-minus-raw heldout value +1.759, cluster bootstrap 95% CI [+0.061,+2.432] on seven source clusters. Raw and guarded choices scored -2.483/-0.724 vs discovery-best production-six root. Broader union discovery winner outside production six on 2/12 views, heldout +4.585/+1.873. M1272 external guard panel showed no gain, so no guard strength inference. Candidate-admission signal conflicted with M1254; follow up prospectively. No code/default/seed change. Evidence `AI_Vault/experiments/M1273_native_root_error_decomposition_closeout.md` and JSON.









2026-12-21 / Luna | M1274 candidate-pool confirmation | 12 new M1126 middle-game views from clusters disjoint from M1254/M1273; eight paired native searches/view; 32 independent common holdout worlds | Union-minus-equity heldout value -0.113 points/view, 95% cluster bootstrap CI [-0.340,0.000]; outside-equity6 selections 3/96; call-time ratio 1.437x. **NO ADVANCE:** preregistered positive-mean and positive-lower-CI gate failed. M1273's two-view omission signal did not replicate. No source/default/external inference. Evidence `AI_Vault/experiments/M1274_candidate_pool_confirmation_closeout.md` and JSON.









2026-12-21 / Luna | M1275 clocked depth2 development screen | 12 source-cluster-disjoint M1126 views, 8 paired native streams/view, six equity roots/four trials, 1,800 ms depth2 cap in 2,000 ms decision deadline | Depth2-minus-depth1 independent reference holdout value -0.201 points/view; 20,000-resample cluster-bootstrap 95% CI [-1.240,+0.542]. **NO ADVANCE:** both preregistered positive-value gates failed. Zero cap hits, fallback trials, or calls over 2,050 ms; mean elapsed 87.2 / 278.5 ms (depth1/depth2). Per-call times were not persisted, disclosed as a limitation. No source/default/external inference. Evidence `AI_Vault/experiments/M1275_depth2_clocked_development_closeout.md` and JSON.









2026-12-21 / Luna | M1276 pinned transformer CPU feasibility | Public Macondo `macondo-tf` ONNX revision b8ccb8a, synthetic zero inputs, Ryzen 7 PRO 8840HS / Python 3.13.14 / ORT 1.29 CPU; 6 timed calls per batch/thread after 2 warmups, plus 20-call batch-7 check | Batch-7 median 364.4 ms at 4 threads and 203.6 ms at 8; 20-call p95 369.8 / 203.1 ms; 50-row batch 2,529 / 1,428 ms. Batch-vs-single outputs exactly equal on identical inputs. | **FEASIBLE FOR LOCAL ROOT-BATCH LATENCY ONLY.** Synthetic inputs, no feature encoder, decision quality, match, or strength inference. GPL-3.0 weights not integrated. `AI_Vault/experiments/M1276_model_cpu_feasibility_closeout.md` and JSON.









2026-12-21 / Luna | M1290-M1291 bag-empty exact actual-action audit | All 50 eligible public M1284 bag-empty SearchAgent plays / 35 clusters; exact solver 1,980 ms/call, max combined rack 10; fresh M1291 seed namespace; same frozen public cohort after M1290 terminal-transition invalid run | Independent M1291 audit passed; roots 7/50, continuations 34/50 incl. one direct terminal, paired exact 7, W/D/L misses 0, mean exact spread loss +4.0 on seven pairs. Registered follow-up gate failed. **CLOSE ENDGAME ROUTE; NO THRESHOLD CHANGE.** Not an independent cohort replication and not strength evidence. `AI_Vault/experiments/M1290_bag_empty_actual_action_exact_audit_closeout.md`, `M1291_bag_empty_terminal_safe_exact_rerun_closeout.md`.









2026-12-21 / Luna | M1292 complete-game public phase policy substitution | 8 fresh NWL23/WESPA seed clusters, 16 seat-swapped games/arm; champion 6x4 vs same champion with Macondo Zig v1.0.8 `go auto` in challenger bag-count phase 14-35; same Macondo `go auto` fixed opponent; four workers, 2,000 ms clocks | Outcome-blind audit passed 32/32 legal terminal games, phase routing, matched deals, clock totals. Both arms 4-0-12 W-D-L; hybrid-minus-control match-point delta 0.000 (cluster bootstrap 95% CI [-0.3125,+0.3125]); spread +24.0 [-15.94,+66.94], 3/8 positive clusters. 45 teacher calls; only 10/16 hybrid games reached >=3 calls. Challenger game-total thinking 1.381s control / 5.457s hybrid. **REGISTERED GATE FAILED; CLOSE PHASE ROUTE.** No strength/default claim. `AI_Vault/experiments/M1292_phase_policy_substitution_closeout.md`.









2026-12-21 / Luna | M1293 E4+S8 budget96 clock feasibility | Seedless full-game smoke, control 6x4 vs current pinned Macondo Zig v1.0.8; registered SearchAgent maximum 2,050 ms | Stopped on first control decision at 2,060.824 ms; candidate never invoked. **NO PACKAGE INFERENCE.** No official seeds, outcomes, or strength claim; no retry/gate change. `AI_Vault/experiments/M1293_budget96_clock_feasibility_closeout.md`.









2026-12-21 / Luna | M1294 E4+S8 budget96 warmed decision feasibility | Eight fresh NWL23 opening views, paired 6x4 vs 12-root/8-trial depth2 budget96; 4 workers, production native-trie warm-up, tracing off, 2,000 ms cooperative deadline | Independent support/legal audit passed. Candidate mean 511.1 ms, max 680.7; 96 full trials on 5 views, 100 on 3 via ceiling-rounded allocation; zero caps/fallbacks; 8-12 roots. **FEASIBILITY PASS, no strength evidence.** M1293 omitted native warm-up and enabled tracing; no same-seed retry. Fresh 20-cluster current-Macondo comparison selected. `AI_Vault/experiments/M1294_budget96_untraced_clock_screen_closeout.md`.









2026-12-22 / Luna | M1295 exact E4+S8 budget96 vs current Macondo Zig v1.0.8 `go auto` | 20 fresh NWL23/WESPA seat-swapped clusters; 40 games/arm; four workers; requested 2,000 ms per-decision clocks; both independent outcome-excluding audits passed 40/40 legal terminal replays, matched deals, and <=2,050 ms decision checks | Candidate W-D-L 12-1-27 vs champion 16-0-24; paired MP delta -0.0875, 20-cluster bootstrap 95% CI [-0.225,+0.050]; spread delta +4.75 [-25.525,+34.650]. SearchAgent game-total wall 7.822s candidate / 0.838s control (9.34x); Macondo 17.486s / 18.054s. Candidate 43,261 full depth-2 trials, 1,716 fallbacks, 70 caps. **NO ADVANCE:** MP threshold and no-cap/no-fallback gate failed; interval does not establish inferiority. Seeds 20302915-20302934 consumed. No default change. Close exact package on current Macondo. Next M1296 fresh on-policy counterfactual label-stability/cost pilot; no M1295 data reuse. Evidence `AI_Vault/experiments/M1295_budget96_current_macondo_results.md`, `M1295_summary.json`, both independent audits and source freeze.









2026-12-22 / Luna | M1296 fresh on-policy counterfactual label-feasibility pilot | First eligible public state per fresh SearchAgent 6x4 self-play seed, bag 20-40 and chosen move != legal max-score move; 8 views from seeds 12960001-12960009; 4 independent shared hidden worlds/view; max-score and depth1-6x12-200ms continuations for both candidate roots | 128/128 terminal rollouts passed independent legal trace replay; same-world replay deterministic; separate artifact scan found 32 complete paired world groups, no hidden fields, and all seven frozen-input hashes matched. Five views had nonzero mean W/D preference under both policies, signs agreed 5/5; 3 tied under at least one. Max-score alternative was better on one stable view and worse on four. Collection 9.73s; rollout wall sum 74.91s. **LABEL-FEASIBILITY PASS ONLY; no strength claim/model fit.** Supports disjoint M1297 pairwise train/holdout pilot. Evidence `AI_Vault/experiments/M1296_on_policy_counterfactual_advantage_results.md`, summary, views, progress, source freeze.




2026-12-22 / Luna | M1297 fixed pairwise learner on fresh on-policy counterfactuals | Frozen cohort 32 train / 12 heldout; four matched hidden worlds/state; max-score and depth1-search continuation policies | Recovery completed all 352 view/world/policy cells and 704 terminal traces; runner replay and deterministic repeat passed. Training stable-label gate failed: 5/32 (4 champion, 1 max-score) vs required 20 total / 6 per class; no model fit, held-out evaluation, or strength claim. A post-gate audit exposed held-out stable-label summaries; quarantine all heldout outcomes and retire those seeds from further inference. Exact frozen views preserved; source feature bug fixed before recovery. Evidence `AI_Vault/experiments/M1297_pairwise_counterfactual_policy_results.md`, closeout, recovery audit/summary/progress/source freeze.




2026-12-22 / Luna | M1298/M1299 M1295 changed-root diagnosis | M1295 exact shared public-state prefixes: 100 SearchAgent decisions across 40 games; first changed root per each of 20 seed clusters evaluated on 4 matched hidden worlds under max-score and depth1-search continuations (160 paired root/policy cells) | Budget96 changed 35/100 shared actions; 27 word-set, 17 score, 19 tiles-played differences. Same-state median cost 63.46 vs 710.78ms. Terminal W/D deltas for budget96 root: max-score continuation +0.0125 (20-cluster 95% CI [-0.100,+0.125]); depth1-search +0.05625 [-0.03125,+0.1375]. Neither lower CI >0; no fresh follow-up, default, or strength claim. M1299 recovery was analysis-only after a spread-bootstrap bug; all 160 rollouts retained. Artifacts `AI_Vault/experiments/M1298_M1299_closeout.md`, M1298 diagnostics, M1299 prereg/freeze/views/progress/recovery summary.




2026-12-22 / Luna | M1300-M1303 terminal-rollout throughput investigation | 24-game stage profile, 128-state native top-K attribution, then two 96-game/four-worker same-seed performance screens | M1300 attributed 96.5% of measured worker CPU to native top-K (Python transition 0.73%). M1302 single-move native result API preserved all traces but delivered 0.9980x throughput; M1303 small-K ordered insertion passed stable-order equivalence and delivered 0.9985x. Both preregistered speed gates failed; source changes reverted and release extension rebuilt from baseline. Hash addendum corrects package-wrapper vs compiled-pyd identity. No strength or default inference. Evidence `AI_Vault/experiments/M1300_M1303_closeout.md` plus linked JSON artifacts.









2026-12-22 / Luna | M1304 M1295 outcome postmortem and route selection | Descriptive scan of 40 completed control games, plus review of the already registered M1292 phase-substitution result | Macondo made at least one 50+ point play in all 40 games (89 total); losses averaged 2.50 such plays and wins 1.81. This threshold is not a verified bingo classification and the overlap is not actionable. M1292 already tested the Macondo midgame teacher phase and failed activation and W/D gates (paired MP delta 0.000, 95% CI [-0.3125,+0.3125]); no widening or retuning. Next route: a fresh, low-dimensional direct terminal-outcome policy pilot only if its original parameterization activates decisions and paired-world W/D directions agree. No source/default change. M1295 seeds remain unavailable for new matches; M1297 holdout remains quarantined. Evidence `AI_Vault/experiments/M1304_M1295_postmortem_and_route_selection.md`.









2026-12-22 / Luna | M1305 late-only KLV2 leave bonus against terminal outcomes | Eight fresh current-policy public roots at fixed bag count 8â€“14; fixed `+0.5 Ã— KLV2(leave)` among the same six static roots | Treatment changed 1/8 SearchAgent actions, below the prospective 4/8 minimum. Terminal worlds were not run. Separate smoke passed 64 legal trace replays and deterministic repeat; two earlier adapter/repeat failures were preserved and excluded. **CLOSED / INACTIVE / NO TERMINAL INFERENCE.** No retuning, source/default change, or strength claim. Next: fresh marginal-value test of production shallow Monte Carlo vs static rank one on current Macondo (M1306). M1295 seeds and M1297 holdout remain excluded. Evidence `AI_Vault/experiments/M1305_late_leave_terminal_policy_closeout.md` and linked artifacts.









2026-12-22 / Luna | M1306 current Monte Carlo marginal-value action preflight | 12 fresh public current-policy states across distinct seeds, bag 15â€“60; production 6Ã—4 vs opt-in native static root rank one | Exact candidate ordering matched all 12; production did 24 simulations/call, static did zero; action changed 1/12 (advance required 3/12). Mean measured decision time 79.9 ms vs 9.8 ms. **STAGE A ACTION GATE FAILED; NO OFFICIAL SEEDS/PANEL.** Remove unused ablation after measurement; no strength or non-inferiority inference. Next M1307: instrument repeated rack-local KLV leave lookups in native top-K and implement a bounded cache only if savings are credible. M1295 seed blocks/M1297 holdout remain excluded. Evidence `AI_Vault/experiments/M1306_static_root_ablation_closeout.md`.









2026-12-22 / Luna | M1307 rack-local leave lookup attribution | 12 fresh current-policy public positions, four each early/middle/late; exact legal play set and retained-rack multisets; warmed interleaved Rust score-only/static-equity calls | Mean 533 legal plays / 55 unique leaves; 88.2% repeated leaves, 12/12 states over 50%. Static-equity best median was 13.4% slower, but absolute median delta only 0.232ms vs registered 0.5ms minimum. **CACHE NOT JUSTIFIED; NO SOURCE CHANGE.** Difference includes all static-equity work, not isolated KLV CPU. Next: M1308 paired terminal test of action-length/refill tempo across comparable admitted roots. Evidence `AI_Vault/experiments/M1307_rack_local_leave_profile_closeout.md`.








2026-12-22 / Luna | M1308 action-length/refill-tempo terminal pilot | 8 fresh public roots, 12 shared hidden worlds/root, max-score and depth1-search continuation (192 matched root/world/policy pairs) | All 384 traces replayed; deterministic repeat passed. Only 5/8 root clusters had a nonzero W/D sign consistent across continuations (gate 6/8). Mean cluster W/D delta -0.0625 [-0.2083,+0.0469] max-score and +0.0156 [-0.1042,+0.1406] depth1; spread deltas -9.06 [-21.80,+3.94] and +2.70 [-10.26,+14.43]. **NO ACTIONABLE TIMING SIGNAL; continuation directions conflict.** No source/default change or strength inference. Do not retune a fixed tile-turnover bonus. Evidence `AI_Vault/experiments/M1308_action_length_terminal_pilot_closeout.md`, summary, progress and source freeze.








2026-12-22 / Luna | M1309 fresh terminal root-error decomposition | 8 fresh public roots, 8 paired guard-on/off production 6x4 replicates/root; equity-six plus equity/score-union and selected-root support; 8 shared hidden worlds/root, 4 discovery/4 held-out; two continuation policies | Integrity PASS: 128 complete world/policy records, 1,152 replayed traces, deterministic repeat PASS. Mean raw modal share 0.453, guarded 0.875, guard override 46.9%; discovery winner outside equity-six on 1/8 roots and appeared in raw/guarded samples on 5/8 and 3/8. Held-out W/D delta vs modal guarded production: +0.03125 [-0.15625,+0.21875], 3/8 positive (max-score); 0.000 [-0.28125,+0.3125], 2/8 positive (depth1-search). **REGISTERED ADVANCE GATE FAILED.** Sampling instability/guard overrides are present but no held-out W/D benefit; one omission signal is not replicated. No source/default change or strength inference. Evidence `AI_Vault/experiments/M1309_terminal_root_error_decomposition_closeout.md`, summary and frozen artifacts.




2026-12-22 / Luna | M1310 rollout-vs-static action ablation (integrity stop) | Fresh 8-cluster NWL23/WESPA Macondo Zig v1.0.8 panel; both 16-game arms completed, seat-swapped, 4 workers, equal 2,000ms clock | Rollout arm passed blind audit. Forced-static arm failed the 2,050ms clock gate on three decisions: 2,202.798, 2,300.583, 2,311.729ms. Cause verified in source: `equity_lead_floor` disabled native Rust routing, so the static arm used Python. **No official outcomes analyzed.** Seeds 20302936-20302943 remain INVOKED_RETIRED. Add the existing floor semantics to the native chooser and rerun only on fresh seeds. Evidence `AI_Vault/experiments/M1310_rollout_action_ablation_integrity_closeout.md`, arm audits and panel traces.




2026-12-22 / Luna | M1311 native-path rollout action value vs forced static rank one | Eight fresh paired seat-swapped NWL23/WESPA clusters vs Macondo Zig v1.0.8 `go auto`, 16 games/arm, four matched workers, 2,000 ms clocks; both independent blind audits passed all 379/389 turn events under the 2,050 ms ceiling | Rollout W-D-L 6-0-10 vs static 2-0-14. Rollout-minus-static MP +0.25/cluster, paired-bootstrap 95% CI [-0.0625,+0.5625]; spread +26.44, CI [-36.13,+96.81]. Actions differed on 16/43 exact shared public states (37.2%). SearchAgent game-total decision time averaged 598.6 vs 621.8 ms. **INCONCLUSIVE: registered positive-CI gate failed; no default change or superiority claim.** All 186/193 SearchAgent search events used native calls. Disclosed stale seed-block string in freeze metadata; prereg, pre-invocation ledger, panel records, audits and analysis confirm executed seeds 20302948-20302955. Seeds consumed. Evidence `AI_Vault/experiments/M1311_rollout_action_ablation_closeout.md` and linked artifacts.




2026-12-22 / Luna | M1312 bounded score/leave/reply coefficient response | Eight distinct fresh SearchAgent-vs-Greedy public roots; fixed native equity-six candidate set; four shared public-distribution opponent racks/root; frozen 3x3 weights 0.8/1.0/1.2, score fixed at 1, existing score guard | Baseline utility/index parity passed 8/8. One raw candidate changed under higher leave weight, but the guard vetoed it. Maximum post-guard change for any leave-only or reply-only factor was 0/8 against the prospective 2/8 screen gate. **STOP / NO USEFUL ACTIVATION.** No terminal worlds or strength inference, no code/default change. Evidence `AI_Vault/experiments/M1312_component_response_closeout.md` and JSON.




2026-12-22 / Luna | M1313 fast self-play / production static-rank contract | Eight fresh actual public roots plus eight duplicate/blank-rack synthetic cases; K=6; loaded NWL23 KLV2 and compiled Rust extension; compared native fast top-K, production ranking and an independent full legal-play sort | Production full-sort parity 16/16. Fast values matched declared static equity and were nonincreasing 16/16. Seven sequence differences, all equal-value order; two synthetic tied-boundary support differences. Actual top action agreed 8/8; zero non-tie mismatches. No source/training/default change or strength inference. Corrected compiled-extension provenance in linked JSON because original result hashed package initializer. Evidence `AI_Vault/experiments/M1313_fast_policy_contract_closeout.md` and artifacts.




2026-12-22 / Luna | M1314 tie-aware paired terminal-value feasibility | Eight fresh current-policy public roots, static equity rank one vs actual rollout, four hidden rack/bag worlds/root, two fixed continuation policies; every world shared by both root actions | All 128 terminal records and replay checks passed. Seven roots had identical actions; the single changed-action root produced equal W/D/L in all eight world/policy pairs. **64/64 paired match-point deltas were zero; 0.0 nonzero fraction vs 10% gate.** Mean spread delta -2.30, root-cluster CI [-6.17,+0.80]. **STOP / LOW TERMINAL INFORMATION**, no fit or strength inference. M1297 holdout untouched. Evidence `AI_Vault/experiments/M1314_tie_aware_terminal_value_pilot_closeout.md` and linked files.









2026-12-22 / Luna | M1315 native rollout marginal-value fresh replication | 32 fresh paired NWL23/WESPA clusters vs Macondo Zig v1.0.8 `go auto`, 64 games/arm, same native depth1 6x4 search and 2,000ms actor clock; rollout vs forced static rank one | Both outcome-blind audits passed (64/64 games/arm, zero integrity errors, no decision >2,050ms). Rollout-minus-static MP -0.015625/cluster, registered paired-cluster 95% CI [-0.15625,+0.12500]; spread +3.203, CI [-21.703,+29.516]; 52/217 shared-state action changes. MP and spread gates did not pass; **NO ADVANCE**, no default change. SearchAgent game-total wall time 54,944.686ms vs 49,762.631ms (858.510/777.541ms per game). Seeds 20302957-20302988 consumed; smoke seeds remain invoked-retired. Evidence `AI_Vault/experiments/M1315_rollout_marginal_value_replication_closeout.md` and linked audit/panel/summary artifacts.









2026-12-22 / Luna | M1316 constrained-score rollout choice | 207 rollout-eligible public states shared by audited M1315 arms; exact endgame states excluded; candidate chose highest 4-trial rollout estimate among already-sampled roots meeting static rank one's score | 17/207 actions changed (8.21%), all candidate scores met the floor. Independent 256-rack common-sample holdout utility was -0.150 per eligible state, 32-cluster bootstrap 95% CI [-0.419,-0.017]; changed-state mean -1.824, with 13/17 changes favoring current, 2 ties, 2 candidate wins. **REJECT / NO PANEL**: held-out one-ply utility is negative. No source/default or official-seed change. Focused Python 9/9, Rust 5/5, release build passed; compiled prototype and reproducible patch archived. This is proxy decision evidence, not terminal W/D or external strength. Evidence `AI_Vault/experiments/M1316_constrained_score_guard_closeout.md` and linked JSON/scripts/patch.









2026-12-22 / Luna | M1317 first rollout/static disagreement suffixes | M1315 audited paired panel; first exact shared public SearchAgent state per game with different recorded action selected before attaching terminal results | First disagreement appeared in 52/64 games / all 32 clusters: early 42, middle 7, late 3. After continued arm policies, rollout and static each won 21 selected suffixes; cluster deltas 7 positive / 18 equal / 7 negative, mean MP 0.000, 95% bootstrap CI [-0.171,+0.171]; mean spread +10.96 rollout. **DESCRIPTIVE / NO W-D SIGNAL**; later divergences remain in each suffix and this reuses M1315. No source/default change or new strength claim. Evidence `AI_Vault/experiments/M1317_first_disagreement_suffix_closeout.md` and linked output/script.









2026-12-22 / Luna | M1318 portable leave census preflight | Physical tile multiset census for rack sizes 0-7, plus 2,048 deterministic legal leave lookups against locally configured NWL23 KLV2 | 27 tile types; 4,114,349 reachable leave multisets (3,199,724 size 7). Local table exists, 3,663,488 bytes; sample lookup coverage 100%. **PREFLIGHT ONLY**, no value or strength inference; no KLV2 values/path/hash exported. Evidence `AI_Vault/experiments/M1318_leave_census_preflight.json` and `mitsake/scripts/m1318_leave_census_preflight.py`.









2026-12-22 / Luna | M1318 KLV2-vs-portable leave terminal pilot | 16 fresh NWL23 public roots; same complete legal placement set; four shared hidden rack/bag assignments per changed root; native max-score and depth1-search continuations | Root actions differed on 8/16. All 128 terminal games passed independent replay. KLV2-minus-portable W/D was -0.125/root (root-cluster 95% bootstrap CI [-0.21875, 0.00000]) max-score and +0.15625 ([-0.09375,+0.40625]) depth1; equal-policy combined +0.015625 ([-0.140625,+0.171875]); spread -10.65625. **PROSPECTIVE CONSISTENCY GATE FAILED** because max-score mean was negative; stop, no panel/default change or strength inference. No KLV2 values/path/hash exported. Evidence `AI_Vault/experiments/M1318_leave_value_terminal_pilot_closeout.md` and linked frozen outputs/scripts.









2026-12-22 / Luna | M1319 sole-feasible guarded-rollout preflight | 16 fresh outcome-blind public NWL23 states, native depth1 6x4, normal hard score guard and 2,000ms cap | Static rank one was the only score-feasible root on 8/16 states; all eight ordinary decisions returned static rank one after 24 simulations, averaging 94.14ms rollout time. Other states retained multiple feasible roots. **IMPLEMENTATION PREFLIGHT PASS ONLY**; no source/default change or strength inference. Binary extension was used but not included in the original freeze hash. Evidence `AI_Vault/experiments/M1319_sole_feasible_root_skip_preflight_results.json` and frozen views.









2026-12-22 / Luna | M1320 sole-feasible guarded-rollout skip prototype | Candidate skipped reply move generation only when rank one was sole score-feasible, supported 6x4 settings and >=500ms deadline slack; preserved 24 rack draws | Focused Rust eligibility test passed. On 8 sole-feasible roots Ã— 8 repeats, candidate returned static rank one, 0 simulations, and RNG state equal to 24 native-equivalent shuffles. Four of eight non-sole roots differed from M1319's saved historical action because pre-decision RNG state was absent; all still did 24 simulations. **WHOLE-MATRIX PARITY NOT VERIFIED / INTEGRITY STOP**. Candidate reverted and baseline release extension rebuilt; no default or strength claim. Next must freeze exact pre-decision RNG state with each fresh public view. Evidence `AI_Vault/experiments/M1320_sole_feasible_skip_integrity_closeout.md` and linked patch/results.




\n2026-12-22 / Luna | M1321 paired sole-feasible skip RNG contract preflight | 16 fresh public roots with exact pre-decision SearchAgent RNG state; 8 same-state baseline/opt-in pairs/root, randomized order, 2,000ms cap | Sole-feasible on 11/16. All 128 pairs matched action, RNG state and deadline-overrun status. Baseline 24 simulations/call; candidate 0 on sole-feasible and 24 elsewhere. Mean decision wall 116.00ms baseline vs 33.81ms opt-in (-82.19ms). **CONTRACT PREFLIGHT PASS ONLY**; repeated same-cohort descriptive timing, not game-total or strength evidence. Full Rust passed 178/4 ignored; focused Python native surface passed 23; full pytest repeated the same 16 missing scipy/psutil collection errors on frozen HEAD. Opt-in remains false by default pending fresh fair-clock game-total evaluation. Evidence AI_Vault/experiments/M1321_sole_feasible_skip_rng_paired_preflight_closeout.md and linked frozen artifacts.



2026-12-22 / Luna | M1322 sole-feasible rollout skip fair-clock screen | 16 fresh NWL23/WESPA clusters, 32 seat-swapped games/arm vs Macondo Zig v1.0.8 go auto; four workers, matched 2,000ms decision clocks | Both independent blind audits passed. Candidate-minus-control SearchAgent game-total time -306.66ms/cluster, 95% paired bootstrap CI [-666.41,+46.24]; aggregate time -20.37%. Registered time CI upper-bound gate failed. MP +0.03125 (CI [-0.0625,+0.125]), spread +11.531 (CI [-4.25,+28.156]); WDL 15-0-17 vs 14-0-18. Zero action changes/268 shared states; 113 paired candidate-zero/control-24-simulation states. Candidate source scoped-reverted per gate; default unchanged. Native 177/0/4 ignored; maturin release and 17 focused Python tests passed; full pytest reproduced same 16 scipy/psutil errors as frozen baseline. Seeds 20302993-20303008 consumed. Evidence `AI_Vault/experiments/M1322_sole_feasible_skip_macondo_panel_closeout.md` and linked JSON/raw streams.




2026-12-22 / Luna | M1323 independent complete move-set parity | Fresh confirmation: 19 states from four Wolges development games; native and independent Wolges each enumerated 8,221 actions, with 0 missing, 0 extra, 0 score mismatches. Transpose-union handled Wolges' horizontal-only export. Eight boards had played blanks; a separate blank-rack fixture also matched all 20,755 actions and scores. No source change or strength claim. Private lexicon and word-bearing artifacts stayed local. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1323_movegen_parity_confirmation_closeout.md` and JSON.



2026-12-22 / Luna | M1324 conditional leave census preflight | Physical-subrack multiplicity matched exact conditional means in 63 finite-bag cases. Twelve fresh boards ? 500 full racks completed 6,000 native max-score calls and 714,000 subrack visits in 22.61s (265 calls/s, including board collection). Support ?20: 27/27 singletons, 364/372 pairs, 1,829/3,423 triples, 1,906/18,412 four-tile leaves, 206/40,583 five-tile leaves. No table values or word-bearing data persisted; no KLV2 read, engine change, or strength claim. Preflight supports a bounded disjoint terminal-value pilot, with fixed minimum support and portable fallback. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1324_conditional_leave_census_preflight_closeout.md`.


2026-12-22 / Luna | M1325 original conditional leave census | 60,000 training racks across 12 disjoint max-score boards yielded 28,712 leave estimates at support ?20. On 16 fresh roots, candidate changed 2 (12.5%), below the preregistered 4/16 activation gate. No terminal worlds/outcomes were generated; no value/strength inference. No KLV2 read, model values persisted, or source integration. Runtime 250.76 s. Reject this estimator as currently specified; do not retune on these roots. `AI_Vault/experiments/M1325_conditional_leave_terminal_pilot_closeout.md`.

2026-12-22 / Luna | M1326 shared super-rack max-score preflight | 16 fresh post-root boards, 64 independent rack pairs; exact legal counts and ?15-tile eligibility. Shared superset expansion 2.28? median / 5.20? p90 vs summed independent legal counts; M679 shared-likelihood cost proxy 2.84? / 6.74? vs optimized max-score batch. Registered gates failed; no score-only implementation or strength inference. `AI_Vault/experiments/M1326_shared_superrack_maxscore_preflight_closeout.md`.


2026-12-22 / Luna | M1327 outcome-blind policy disagreement pilot | Paired terminal replays completed, but the runner failed while assembling runtime summary due to an incorrect nested-record index. No summary artifact was written and no values were inspected; because outcome fields had been computed in memory, retire the cohort and make no inference. Fix is runner-only; no criteria changed. Closeout `AI_Vault/experiments/M1327_disagreement_macondo_terminal_pilot_closeout.md`. Next M1328 uses a fresh seed namespace under an unchanged prospectively registered protocol.

2026-12-22 / Luna | M1328 fresh policy-disagreement terminal pilot | Preregistered fresh root/world cohort with unchanged M1327 question and gates; runner fixes the summary record path. In progress; no result inference. Preregistration `AI_Vault/experiments/M1328_disagreement_macondo_terminal_pilot_preregistration.md`.

2026-12-22 / Luna | M1328 outcome-blind policy disagreement terminal pilot | On 16 fresh public roots, current SearchAgent 6x4 disagreed with static score-rank one on 9 (56.25%). Across four fresh public unseen worlds per changed root, all 72 terminal games replayed cleanly against Macondo v1.0.8. Paired W/D/L transitions: 4/30/2. All-root MP delta +0.03125, root-cluster bootstrap 95% CI [-0.03125,+0.09375]; spread +8.03125. Activation passed, local-value gate failed. **CLOSED / NO VALUE SIGNAL / NO STRENGTH CLAIM.** Mean full game elapsed 8.883s; runner 644.36s. Evidence `AI_Vault/experiments/M1328_disagreement_macondo_terminal_pilot_closeout.md` and summary JSON. Next: M1329 constrained score-guard selector activation preflight.

2026-12-22 / Luna | M1329 constrained score-guard selector activation | 40 fresh native 6x4 roots, all completed 24/24 independent trials. Static rank one was the only score-feasible root on 24/40 (60%); raw winner vetoes 16/40; a nonstatic feasible estimate winner appeared on 9/40, but constrained selection changed the current action on only 2/40, below the 4/40 gate. Python/Rust selector parity and exact current-control reconstruction passed. **CLOSED / NO USEFUL ACTIVATION; NO TERMINAL VALUE INFERENCE.** Do not integrate the constrained selector. Retain diagnostics. Next M1330 tests the distinct provably redundant rollout-skip route on sole-feasible roots. Evidence `AI_Vault/experiments/M1329_constrained_guard_selector_activation_closeout.md` and JSON.

2026-12-22 / Luna | M1330 sole-feasible rollout skip | On 40 fresh public roots, 22 were sole-feasible under the hard immediate-score guard. All 40 paired control/treatment choices and post-decision RNG states matched exactly; all controls completed 24 independent trials, eligible treatments completed 0, and noneligible treatments fell through to 24. Eligible native-call mean savings 75.79ms wall / 68.18ms process CPU; mean full-decision saving 75.41ms. **EXACT PARITY / OPT-IN PERFORMANCE GATE PASSED.** Default remains off; no strength claim. Evidence `AI_Vault/experiments/M1330_sole_feasible_rollout_skip_closeout.md` and results JSON. Next M1331 fair-clock full-game action/RNG parity and game-total-time screen.


2026-12-22 / Luna | M1331 fair-clock parity and game-total time | 40 fresh paired seat-swapped clusters; 80 games per arm; pinned Macondo Zig 1.0.8+NWL23; identical 2,000 ms requested clocks. Both blind audits passed (80/80, zero errors, 2,050 ms max); 0/770 shared-state action changes. Candidate-minus-control Mitsake game-total search time -662.57 ms/cluster (95% cluster-bootstrap CI [-785.40,-551.09]); total ratio reduction 39.02%. MP delta +0.0125 (CI [-0.05,+0.0875]); spread +4.125 (CI [-4.5,+13.2375]). **OPT-IN EFFICIENCY GATE PASSED; NO STRENGTH INFERENCE OR DEFAULT CHANGE.** Seeds 20303010-20303049 consumed; smoke 20303050 invoked-retired. Closeout and full summary: `AI_Vault/experiments/M1331_fair_clock_game_total_time_closeout.md`, `M1331_summary.json`.


M1332 CLOSED / NO LOCAL VALUE SIGNAL: On 120 outcome-blind public roots from 40 M1331 clusters, current 6x4 changed 56 actions (opening/middle/late 15/16/25). Six fresh paired hidden worlds per changed root yielded 336 pairs / 672 terminal games; replay checks passed. Current-minus-static MP +0.020833/root, 40-cluster bootstrap 95% CI [-0.004167,+0.048611]; transitions 34 current wins / 283 ties / 19 static wins; mean spread +2.747/root. Registered lower-CI gate failed; no strength panel, default or source change. Independent hashes, row pairing, transition totals and exact bootstrap replay passed. Runtime 6.662s mean / 24.198s max terminal game, 4478.4s total. Evidence `experiments/M1332_competitive_state_disagreement_terminal_closeout.md` and `M1332_summary.json`.

2026-12-22 / Luna | M1333 late-game extra rollout trials | Fresh 6Ã—16 vs 6Ã—4 activation changed 8/32 bag-0â€“19 roots; native call mean 270.78 vs 74.42 ms. On 8 changed roots Ã—12 fresh worlds, 96 pairs/192 terminal games all independently replayed. Across all 32 roots (24 exact zeros), candidate MP +0.0078125, cluster bootstrap 95% CI [-0.0104167,+0.0286458]; W/D transitions 8/83/5; mean spread +2.997. Registered positive lower-CI gate failed. **CLOSED / NO LOCAL VALUE SIGNAL**; no Macondo match or default change. Audit `ai-vault-scrabble/AI_Vault/experiments/M1333_terminal_audit.json`; closeout `.../M1333_late_rollout_terminal_closeout.md`.

2026-12-22 / Luna | M1334 late-game depth-two activation | Fresh 6Ã—4 depth1 vs depth2 on 32 bag-0â€“19 roots. All 32 pairs completed; depth2 changed 5/32, below the 8/32 gate; no fallback, mean native time 221.84 vs 69.33 ms. No terminal worlds or outcome inference. **CLOSED / LOW ACTIVATION**. `ai-vault-scrabble/AI_Vault/experiments/M1334_late_depth2_activation_closeout.md`.

2026-12-22 / Luna | M1335 bagless exact threshold-8 activation | Preregistered cohort required 32 fresh self-play bag-empty roots with 7â€“8 total rack tiles; only 8/32 seeds produced an eligible state. On those eight, threshold-8 exact completed 5 decisions and changed 5 actions; mean decision wall 1,082 ms. The cohort-size gate failed, so no forced-action exact values were run and no inference follows. Next use outcome-blind competitive public bagless states not selected in M1332. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1335_bagless_exact_extension_closeout.md`.

2026-12-22 / Luna | M1336 competitive bagless exact activation | Outcome-blind 20 roots / 20 clusters, excluding all 120 M1332 roots; threshold-8 exact completed 7/20 and changed 14/20. Completion gate (12/20) failed, so no exact terminal action values ran and no inference follows. Incomplete bounded exact calls used ~1,979 ms of the 2,000 ms decision clock and returned legal fallbacks; their value was not tested. No default change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1336_competitive_bagless_exact_value_closeout.md`.

2026-12-22 / Luna | M1337 completed exact incumbent diagnostic | Reused 20 M1336 public roots; M1336 threshold-8 action relation/completion reproduced 20/20, and preserve-completed-root-action changed 9/20. Exact forced continuation completed 57/60 distinct actions within the preregistered 10s bound; all-actions-complete gate failed. Individual values were recorded but no aggregate was computed/interpreted. No value or strength inference; option remains opt-in. Evidence ai-vault-scrabble/AI_Vault/experiments/M1337_completed_exact_incumbent_value_closeout.md.

2026-12-22 / Luna | M1338 cross-implementation movegen parity | 40 outcome-blind M1331 public roots / 40 clusters; complete Python and Rust legal play identities and exact scores matched on 40/40, zero one-sided moves and zero duplicate identities. M1332/M1336 source positions excluded. **CLOSED / PARITY PASS / NO STRENGTH INFERENCE.** No source/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1338_cross_implementation_movegen_parity_closeout.md.

2026-12-22 / Luna | M1339 leading-position reply-tail risk | Outcome-blind 20 roots / 20 M1315 clusters; fixed 0.75 mean plus 0.25 lower-tail CVaR10 selector changed 3/20 (gate 4). Independent rack holdout mean one-ply utility +0.531/root (95% cluster CI [0.000,1.148]); CVaR10 +0.669 ([-0.032,1.916]); reply-score >=50 rate 18.48% to 18.01%. **CLOSED / NO TERMINAL OR STRENGTH INFERENCE**; no source/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1339_lead_defense_reply_tail_closeout.md.
2026-12-22 / Luna | M1340 threshold-8 completed incumbent with fixed-action W/D/L censor bounds | 24 fresh bag-empty roots, 7â€“8 combined rack tiles; 17/24 actions changed, 12/24 threshold-8 exact root solves completed. All changed-action terminal categories proved within 10 s; zero proof timeouts, one strictly positive MP transition and zero negative. Mean all-root MP +0.0417; conservative seed-cluster bootstrap 95% interval [0.000,+0.125]. Candidate mean decision wall 1,391.6 ms vs champion 9.7 ms. **CLOSED / POSITIVE BUT INCONCLUSIVE; no strength panel or default change.** Evidence `AI_Vault/experiments/M1340_completed_incumbent_wdl_closeout.md` and JSON.
2026-12-22 / Luna | M1341 immediate winning rack-out threat at bag 1â€“6 | Passing outcome-excluding M1331 audit; 77 eligible public decisions/39 clusters, excluding M1332 roots left 70 decisions/37 clusters. Fixed hash selected 20 roots; 32 public-consistent fresh physical assignments Ã— full equity-top-six support (3,840 evaluations). Current-action immediate opponent winning-rack-out rate 4.375% (cluster-bootstrap 95% CI [1.09%,8.44%]); best admissible alternative reduced risk 1.875pp on average, with only 1/20 roots reducing â‰¥12.5pp under â‰¤5 equity points sacrifice. **CLOSED / MECHANISM GATE FAILED; no continuation or strength inference.** Evidence `AI_Vault/experiments/M1341_last_bag_forced_loss_preflight_closeout.md` and JSON.

2026-12-22 / Luna | M1342 DFPN bagless outcome policy | Fresh 24-root cohort: 8 action changes, 22/24 DFPN root proofs complete; 0 strictly positive and 0 negative fixed-action W/D/L transitions; conservative all-root delta and cluster interval [0,0]. Mean decision wall 426.5ms vs champion 10.8ms. Gate failed; no strength claim/default change. Native full suite 178 passed, 4 ignored; focused Python test passed. Evidence ai-vault-scrabble/AI_Vault/experiments/M1342_dfpn_bagless_root_policy_closeout.md and JSON.

2026-12-22 / Luna | M1343 sibling exact lane reuse preflight | 12 M1273/M1126 public roots; six supported actions × eight common public-consistent reply racks. 7,800/14,544 exact cross-sibling lane signature hits (53.63%); anchor-weighted 32,456/63,728 (50.93%). Reverse sibling order reproduced hit counts. Python signature construction 519.0ms, not native cache cost; no speed/strength inference. Advance to bounded native prototype and AB/BA measurement. Evidence ai-vault-scrabble/AI_Vault/experiments/M1343_sibling_lane_reuse_preflight_closeout.md and JSON.

2026-12-22 / Luna | M1344 native max-score sibling cache activation | 12 public roots, 24 depth-two simulations/arm/root; actions matched 12/12. Lane cache 0 hits/0 misses/0 peak entries on all roots, showing the max-score generator is not on this ordinary live 6x4 path. Paired wall candidate/control median ratio 1.120 (7/12 >5% slower); arm medians 126.4/129.9ms with no candidate work, so no timing gain. **CLOSED / NO PERFORMANCE OR STRENGTH INFERENCE.** Evidence ai-vault-scrabble/AI_Vault/experiments/M1344_native_sibling_lane_cache_screen_closeout.md and JSON.

2026-12-22 / Luna | M1345 native best-play sibling lane cache | 12 public depth-two roots; same action 12/12, 24/24 trials complete. Cache hits on 3/12 roots (36 hits, 14,751 misses; peak 1,440), below registered 8/12 activation gate. Paired median wall ratio 1.054 (5.37% slower), 7 roots >5% slower; separate medians 104.4/96.2ms. Exact best/count parity fixture passed. **CLOSED / REJECTED AND REMOVED FROM PLAYING TREE; no strength inference.** Candidate patch retained. Evidence ai-vault-scrabble/AI_Vault/experiments/M1345_native_best_lane_cache_screen_closeout.md and JSON.

2026-12-22 / Luna | M1346 scoreless termination exposure | Scanned only 941 public decision-start views from 80 M1126 control traces; zero views at four or five consecutive zeros. Registered five-zero exposure gate failed; no terminal-value screen, strength inference, or source/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1346_scoreless_termination_exposure_census_closeout.md and JSON.

2026-12-22 / Luna | M1347 supported-action opponent bingo exposure | M1315's descriptive loss association motivated a fresh outcome-blind 20-root screen across 20 seed clusters. Six supported actions × 32 common physical opponent racks; mean current legal-bingo exposure 11.41%, best admissible alternative 8.91%, mean reduction 2.50pp. Zero roots passed the preregistered >=12.5% exposure and >=12.5pp reduction gate (required 4). **CLOSED / NO TERMINAL OR STRENGTH INFERENCE.** 3,840 complete legal-generation checks took 321.2s. Evidence ai-vault-scrabble/AI_Vault/experiments/M1347_opponent_bingo_exposure_preflight_closeout.md and JSON.
2026-12-22 / Luna | M1348 completed-incumbent W/D/L follow-up | 24 fresh bag-empty roots, 19 action changes, no fixed-action W/D/L transitions and no proof timeouts; candidate mean decision wall 1,343.5ms vs control 7.8ms. **INTEGRITY INCOMPLETE / NO INFERENCE** because the pre-run freeze hashed the Python package initializer but omitted the loaded `.pyd`; this cohort is excluded. M1349 reran with a disjoint cohort and explicit extension hash. Evidence `AI_Vault/experiments/M1348_integrity_closeout.md` and audit JSON.
2026-12-22 / Luna | M1349 frozen-extension independent W/D/L confirmation | 24 unique roots, threshold-8 preservation changed 17 actions; all 34 changed-action fixed-policy proofs completed. Zero positive and one negative W/D/L transition; mean MP delta -0.02083/root, conservative cluster bootstrap 95% CI [-0.0625,0.0000]. Mean decision wall candidate/control 1,264.2/7.75ms; exact search completed 13/24 and fell back 11/24. Gate failed; no panel or default change. Independent arithmetic/bootstrap replay passed and native `.pyd` hash was frozen. Evidence `AI_Vault/experiments/M1349_frozen_extension_wdl_confirmation_closeout.md` and JSON.
2026-12-22 / Luna | M1350 Macondo v1.0.8 capfill panel | New 32-cluster main invoked only after independent smoke audits passed. Smoke seed 20303084 consumed; main block 20303052-20303083 permanently invoked before control. Both arm outcomes remain unopened until dual blind integrity passes. A logged smoke-only score-field exposure is excluded from strength inference; details in M1350_smoke02_integrity_closeout.md.

2026-12-22 / Luna | M1350 Macondo v1.0.8 cap-fill confirmation | 64 paired games/arm across 32 fresh seat-swapped clusters; both blind audits passed 64/64 with no integrity errors and <=2,050ms. Treatment equity4_score8_capfill vs equity_score_union: W-D-L 26-0-38 vs 23-0-41; candidate absolute mean spread -5.921875 (cluster bootstrap 95% CI [-28.0,+17.71875]); paired MP +0.046875/cluster ([-0.109375,+0.21875]); paired spread +8.953125 ([-22.046875,+41.1875]). All registered lower-CI gates failed and MP point bar +0.05 was narrowly missed. Search decision time 878,375ms vs 686,360ms (+28.0%); actor clocks matched but realized total time differed. CLOSED / NO ADVANCE; no default change and no external-superiority claim. Independent audit-hash and bootstrap replay passed. Seeds 20303052-20303083 consumed. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1350_macondo_v108_capfill_confirmation_closeout.md, M1350_summary.json.

2026-12-23 / Luna | M1351 bag-emptying rack-out exposure | Outcome-blind scan of audited M1350 public turns only: 121 Mitsake states with bag 1-6, 89 visible actions emptied the bag; fixed rule selected 28 roots across 28 seed clusters. 128 public-consistent opponent-rack/bag partitions/root found six clusters with a terminal losing rack-out opportunity; mean sampled loss exposure 1.81%, median static safe-score cost 9.5. Preregistered 5% mean-risk gate failed; no terminal-value or strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1351_bag_empty_boundary_preflight_closeout.md` and JSON.

2026-12-23 / Luna | M1352 post-hoc M1350 terminal loss diagnosis | All but one control game ended by rackout; control 23-0-41, capfill 26-0-38. SearchAgent made the terminal move in 15 control games (4 W, 10 L by rackout, 1 six-zeros loss) and 19 capfill games (10 W, 9 L). Opponent immediate rackout after bag-emptying SearchAgent turns: 5/48 control (all losses), 4/41 capfill (3 losses, 1 win). Five of nine cases had no legal non-emptying action; available alternatives cost 9-28 static points. Exact shared public-state action differences were 47/149 at bag>=20, 1/3 at bag 7-19, 0/2 bag-empty, with none matched at bag 1-6. Descriptive and post hoc only; no causality/strength inference and M1350 gate unchanged. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1352_m1350_loss_archetype_diagnostic_closeout.md` and JSON.

2026-12-22 / Luna | M1353 completed depth-two round checkpoint | An outcome-blind, hash-selected 16-cluster cap-hit cohort per M1350 mode; cap-hit fallback markers matched audited aggregate counts 382/382 and 732/732. Checkpoint changed 3/16 union actions and 0/16 capfill actions. Six fresh hidden worlds for each changed union action produced 18 paired terminal continuations/36 games, all replay-verified: checkpoint W/D/L transition 0/14/4, all-root MP delta -0.0417 (95% seed-cluster bootstrap CI [-0.1042,0.0000]), spread -12.91. Registered positive lower-CI gate failed; candidate implementation removed, no external panel/default change. No official seeds. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1353_complete_depth2_round_checkpoint_closeout.md`, screen and terminal JSON.

2026-12-22 / Luna | M1354 support/capfill factorial | On 16 fresh public roots across four arms, allocator action changes were 2/16 (union support) and 3/16 (4+8 support); support changes 2/16 under each allocator; full package 1/16. Only score8 allocator contrast met activation. Preregistered same-root replay reproduced uniform action and counters but capfill changed 280 to 281 full trials and shifted one visit under the same 1,200ms cap; exact parity failed, so no terminal evaluation or strength inference. No source change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1354_support_capfill_factorial_closeout.md` and JSON.

2026-12-22 / Luna | M1355 E4+S8 leave-family census | On 20 fresh outcome-blind public roots, actual support width was 8â€“12 (mean 1.90 duplicate-family slots; mean max-family share 24.7%). Eleven roots had >=2 duplicate slots and 16 had an omitted distinct-family alternative within 2 static-equity points, passing both prospective mechanism thresholds. Proceed to separately frozen fixed-width action screen only; no strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1355_leave_family_census_closeout.md` and v02 JSON.

2026-12-22 / Luna | M1356 fixed-width leave-family support | M1355 census showed repeated leave families in 11/20 supports and feasible near-value alternatives in 16/20. On 20 fresh roots, support substitution activated in 15; mean width stayed 9.45. Search actions changed 2/20, with 0/20 changed actions selecting an introduced family; registered 4-change/3-selected-family terminal gate failed. No terminal outcomes or strength inference. Full calls 71.90/72.25; mean wall 646.7/610.4ms (baseline/diverse). No source change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1356_leave_family_support_action_closeout.md`.

2026-12-23 / Luna | M1361 Macondo level-1 common ladder | Preflight failed: local v0.13.8 assets lack executable and NWL23 KWG; v1.0.8 helper rejects `commonwords`. No game started and no outcomes were analyzed. Main block 20303086â€“20303105 remains RESERVED_NOT_INVOKED; smoke 20303085 remains INVOKED_RETIRED. Direct helper probe caused an automatic NWL23 KWG download; received artifact was hash-verified and removed immediately, with no local lexicon content sent. No engine change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1361_macondo_level1_common_ladder_closeout.md`.

2026-12-23 / Luna | M1362 local SIMMING preflight | Pinned v0.13.8 CGP helper could not activate SIMMING: local strategy tables are absent. Existing helper is incompatible with cached v1.0.8 API; no matched v1.0.8 call, games, seeds, or strength inference. Exact local NWL23 KWG copied to v1.0.8 package and hash recorded. Evidence ai-vault-scrabble/AI_Vault/experiments/M1362_local_simming_preflight_closeout.md.

2026-12-23 / Luna | M1363 production D1 reply-policy transfer | T=6 full-support softmax was legal on the Python reference path but took 8,408.7ms/24 trials vs native max-score 131.4ms and changed no action on the first screen root; the clock gate failed and the screen stopped before terminal evaluation. A one-root activation smoke was legal and under cap. No value/strength inference. Evidence ai-vault-scrabble/AI_Vault/experiments/M1363_depth1_reply_policy_closeout.md.

2026-12-23 / Luna | M1364 native D1 T6 reply sampler | Full-support native softmax completed 24/24 trials on 20 fresh roots, legal, max wall 253ms; changed 2/20 vs max-score 6x4 (gate >=4/20 failed). Median 61.0ms vs 58.0ms; p95 154.4 vs 180.6ms. No terminal outcome or strength inference; prototype removed. Evidence ai-vault-scrabble/AI_Vault/experiments/M1364_native_depth1_reply_policy_closeout.md and summary JSON.

2026-12-23 / Luna | M1365 native Rao–Blackwellized T6 reply expectation | Exact expected reply score was legal/native and 24/24 trials on 20 fresh roots; changed 2/20 (gate >=4/20 failed). Median 94.76ms vs 75.83ms; max 228ms. Focused Rust correctness test passed 1/1. No terminal outcomes or strength inference; prototype removed. Evidence ai-vault-scrabble/AI_Vault/experiments/M1365_rao_blackwell_reply_expectation_closeout.md and summary JSON.

2026-12-23 / Luna | M1366 frozen symbolic endgame ordering | On eight six-tile synthetic exact-search fixtures, both arms completed with exact score/action parity 8/8. Median candidate/control node ratio was 0.914975, missing the <=0.90 gate; worst ratio 2.388, failing <=1.20 per fixture. Earlier inactive/invalid smoke attempts are excluded and documented in five prospective protocol amendments. Prototype removed; no reachable-state transfer, time, or strength inference. Evidence ai-vault-scrabble/AI_Vault/experiments/M1366_symbolic_endgame_ordering_closeout.md and screen JSON.

2026-12-23 / Luna | M1367 local Macondo v1.0.8 SIMMING activation | The version-matched public automatic.GameRunner accepted SIMMING_BOT and local NWL23/strategy assets and emitted legal 8H EDIFY for 32 from BDEFIUY. First-turn wall 3,347ms includes lazy startup and is not steady-state time. No match or strength inference; local data remained local. Evidence ai-vault-scrabble/AI_Vault/experiments/M1367_simming_v108_activation_closeout.md and JSON.

M1368 CLOSED / SMOKE CLOCK INTEGRITY STOP: Macondo v1.0.8 SIMMING was configured with SimStopCap=2000, which the pinned source defines as a rollout-count cap, not milliseconds. In the registered 2-game blind smoke, 10/23 Macondo decisions exceeded 2,050ms (max 129,314.007ms); Mitsake exceeded 0/23 (max 1,287.322ms). Outcomes/spreads were not analyzed. Smoke seed 20303106 is INVOKED_RETIRED; main block 20303107-20303126 remains RESERVED_NOT_INVOKED. Any SIMMING rerun needs a real enforceable clock and fresh preregistration/seeds. Evidence experiments/M1368_smoke_integrity_closeout.md and JSON.

M1369 CLOSED / 100-ROLLOUT CLOCK FEASIBILITY FAILED: Direct v1.0.8 SIU screen with fresh development seed 13690002 returned 19 legal moves; decision 20 timed out at 2,000.918ms without a move. No outcomes/spreads or official seeds. M1368 standard SIMMING rung remains untested. M1370 now prospectively tests cap 10 under the same <=2,050ms wall gate on fresh seed 13690003. See experiments/M1369_simming_clock_probe/M1369_closeout.md.


M1370 CLOSED / BUDGETED SIMMING CLOCK FEASIBILITY FAILED: Pinned Macondo v1.0.8 with a 10-rollout cap returned 24 legal decisions then timed out on decision 25 at 2,001.555ms; source hash matched freeze. No final score/W-D-L or official seeds. Standard SIMMING remains untested. See experiments/M1370_simming_clock_probe_closeout.md.
NEXT M1371: Test the unchanged champion against the existing hard-clock Macondo v1.0.8 SIU go auto path, explicitly reported as go auto rather than BotRequest SIMMING_BOT. Fresh smoke/main blocks 20303127 and 20303128-20303147 are RESERVED_NOT_INVOKED; clear bar +8 spread and paired 95% lower bound >0. Prereg experiments/M1371_macondo_auto_current_preregistration.md.


M1371 CLOSED / POSITIVE BUT INCONCLUSIVE: After an outcome-excluding replay/configuration/clock audit passed, the current champion scored 23-0-17 vs Macondo Zig v1.0.8 SIU go auto; mean spread +23.225, 20-cluster 95% CI [-16.725,+62.650]. Gate failed on uncertainty. Max clock 2,007.726ms, both engines one worker; actual mean game-total was 0.828s Mitsake vs 21.239s Macondo. No ladder-clear claim. Results experiments/M1371_results.md.
M1372 preregistered 231-cluster independent WDL confirmation against the same go auto config, primary cluster match-point CI lower >0.5, spread supporting. Smoke/main seeds 20303148 and 20303149-20303379 are reserved. The larger n follows the observed cluster variance, not a changed M1371 criterion.


M1372 CLOSED / FAILED: 228-0-234 vs pinned Macondo v1.0.8 SIU go auto; mean cluster match points 0.4935 with 95% CI [0.4481, 0.5411]; mean spread 14.251 with CI [4.063, 24.771]. Audit passed. Although per-decision caps were both 2,000 ms, realized thinking time was 0.934 s/game for Mitsake vs 21.570 s/game for Macondo (5,686 Mitsake decisions; median 53.6 ms, p95 178.9 ms, p99 369.5 ms, max 1,987.97 ms). This is a large clock-use gap, not equal realized computation; it motivates studying targeted use of spare time, but does not alter M1372's failed registered gate. See experiments/M1372_results.md and experiments/M1372_summary.json.
2026-12-24 / Luna | M1373 CLOSED / ACTION-TRANSFER ONLY | On 1,000 fresh held-out game clusters (24,562 states), the outcome-conditioned four-head candidate achieved WDL log-loss 0.480685 vs 0.488778 for the unconditional two-head baseline: mean per-game reduction 0.008080, relative improvement 1.649%, paired game-bootstrap 95% CI [0.002201,0.013965]. Candidate accuracy 0.76333 vs 0.75658; classes 12,249 loss / 101 draw / 12,212 win. Registered >=1% and CI-lower>0 gate passed. This is predictive value only and permits a separately registered action-transfer test; no play-strength or production inference. Model files 363,983-364,238 bytes; supplemental validation-only batch-1 CPU inference (4 threads, 5 warmups, 50 calls) candidate median 2.356ms, p95 2.608ms. Fit plus validation scoring wall time 34h28m08s; train/validation/heldout generation: 8,000/1,000/1,000 games. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1373_outcome_spatial_replication_preregistration.md, M1373_models/fit.json, M1373_heldout_results.json, M1373_resource_closeout.py/.json.

2026-12-24 / Luna | M1374 CLOSED / PILOT LATENCY GATE FAILED: On 24/24 eligible outcome-blind roots, the M1373 WDL policy changed 15 actions (62.5%), but decision latency p50/p95/max was 55,081.9/123,983.6/124,546.9 ms against 2,000/2,050 ms limits. Registered pilot stopped; no terminal outcomes were opened and the 96-root block was not invoked. This is an implementation-feasibility failure, not evidence for or against play strength. M1375 tests memo-seeded deepcopy of the shared lexicon on fresh seeds. Evidence: ai-vault-scrabble/AI_Vault/experiments/M1374_pilot.json and M1374_root_action_transfer_preregistration.md.

2026-12-24 / Luna | M1375 CLOSED / FEASIBLE, NO STRENGTH ADVANCE: Memo-seeded deepcopy matched normal deepcopy state/RNG and preserved source/sibling isolation while sharing the runtime read-only lexicon. Pilot 24/24 roots, 6 changed, latency p50/p95/max 81.1/160.3/163.0 ms. Confirmation 96/96 roots, 55 changed; baseline W/D/L 52/0/44, candidate 54/1/41; paired MP +0.0260/root (95% bootstrap CI [-0.0469,+0.0990]), spread +12.33 ([-94.25,+139.625]). Registered +0.05 and CI-lower>0 external-advance gates both failed. p95 improved ~886x vs M1374 after lexicon-copy fix, but no play-strength inference, external panel, or production change. Evidence: AI_Vault/experiments/M1375_root_action_transfer_closeout.md and M1375_results.json.

2026-12-24 / Luna | M1376 CLOSED / CHECKPOINT ACTIVATES, VALUE UNKNOWN: Opt-in uniform-union and capfill depth-2 round checkpoint variants passed focused Rust interruption tests (3/3) and the affected Python depth-2 file. On 16 fresh public roots at a 1,200 ms cap, union activated 6/16 and changed 2 actions; capfill activated 16/16 and changed 1. Whole-decision p95 was 1,291.5/1,237.3 ms (union control/checkpoint) and 1,299.8/1,301.2 ms (capfill). Pooled 3/22 activated roots changed. No terminal outcomes opened; no strength inference/default change. Broad pytest collection remains blocked by missing scipy/psutil. Evidence: AI_Vault/experiments/M1376_round_checkpoint_closeout.md and M1376_pilot.json.

2026-12-24 / Luna | M1377 CLOSED / NO PLAY VALUE: 96/96 fresh roots completed, 0 errors. Uniform checkpoint changed 3 actions; all preserved W/D/L (winâ†’win, lossâ†’loss, lossâ†’loss). Mean paired MP delta 0.000 (95% bootstrap [0,0]); mean spread +0.115/root (95% CI [-1.406,+1.490]). Root latency p50/p95/max 986.7/1,279.4/1,338.3 ms; simulated game-total chooser time averaged 1,106/1,086 ms control/checkpoint with static M1122 continuations. Registered >=8 changes and >=+0.05 MP gates failed. No external match/default change. Rejected and removed M1376 opt-in production changes; evidence retained. See AI_Vault/experiments/M1377_uniform_checkpoint_terminal_closeout.md and M1377_results.json.

2026-12-24 / Luna | M1378 CLOSED BEFORE TERMINAL WORLDS / ACTIVATION GATE FAILED: On 32 outcome-blind public M1350 source-seed roots balanced by bag phase, production depth1 6x4 changed 6 actions (required >=7). Root latency mean/p50/p95 was 120.8/104.0/218.1 ms. No hidden worlds or terminal results were generated/read. Integrity review found the preregistered 2.419s/game projection double-counted baseline time; corrected rough replacement cost is 12.3 x 120.8ms = 1.49s, but not a matched full-game measurement. Cost inference is invalid; the independent activation miss still stops the route. No source/default change. Evidence AI_Vault/experiments/M1378_depth1_marginal_terminal_closeout.md and M1378_actions_locked.json.


2026-12-24 / Luna | M1379 CLOSED / FROZEN WDL TRANSFER REJECTED: The unchanged M1373 model completed 1,344 fresh seed clusters, changed 754/1,344 actions (56.1%), and produced baseline/candidate 759-8-577 / 759-10-575 W-D-L. Paired MP +0.000744/root (95% cluster bootstrap CI [-0.01972,+0.02158]); spread -0.411/root ([-142.125,+131.275]). CI upper is below the unchanged +0.05 gate. p50/p95/max root latency 74.73/135.91/245.30ms; one-root substitution game chooser totals averaged 145.6/217.4ms. Pilot passed; zero root hash overlap with M1375 eval and zero board overlap across 242,236 M1373 train/validation/heldout public boards. No production or default change. Evidence AI_Vault/experiments/M1379_spatial_transfer_confirmation_closeout.md and M1379_results.json.



2026-12-24 / Luna | M1380 CLOSED / PAIRWISE OUTCOME GATE REJECTED: A fixed 90-feature ridge gate trained on 1,344 M1379 terminal pairs changed 370/1,344 fresh actions (27.53%). Baseline/gate W-D-L 755-4-585 / 762-2-580; gate-minus-baseline +0.00446 MP/root (95% cluster bootstrap CI [-0.01079,+0.02009]), mean spread +1.476. The registered +0.02 and CI-lower>0 gates failed; the ungated teacher diagnostic was +0.01190. Mean one-root chooser time rose 175.8→255.9ms. Root/action locks, independent recomputation, frozen hashes, and zero training-root/242,236-board overlap audits passed. No production/default change or external strength claim. Evidence AI_Vault/experiments/M1380_pairwise_outcome_gate_closeout.md and M1380_confirm.json.

2026-12-24 / Luna | M1381 CLOSED / EMPIRICAL-WDL OBJECTIVE FAILED ACTIVATION: On 24 outcome-blind actual Macondo public roots, depth-2 empirical-WDL selected the same action as matched depth-2 spread on 0/24 (registered gate >=4). No terminal outcomes opened. Both stayed under cap (p95/max 348.5/484.4ms WDL; 328.9/599.0ms spread). Depth-2 spread differed from current depth-1 on 9/24, descriptive only, motivating a separate disjoint depth comparison. The first telemetry row accidentally exposed to OpenCode is excluded by source cluster; the launcher was fixed and its resolved deny-all permissions checked. Evidence AI_Vault/experiments/M1381_empirical_wdl_objective_closeout.md.


2026-12-24 / Luna | M1382 CLOSED / DEPTH-2 TERMINAL GATE FAILED: On 96 fresh outcome-blind Macondo roots, depth2 spread changed 29 actions; 384 paired worlds gave +0.015625 MP/root (cluster 95% CI [-0.0078125,+0.0416667]) and +3.0599 spread ([-0.5547,+6.9818]). Both registered MP advance requirements failed. Root latency p95/max 639.2/898.9ms; projected chooser work 2.570s/game vs 1.077s depth1. Independent bootstrap replay, action legality, frozen hashes, and unique-world audit passed. M1378 continuation helper import fault was amended before outcomes; first seed retired. No source/default strength change. Evidence: AI_Vault/experiments/M1382_depth2_marginal_terminal_closeout.md and M1382_terminal_results.json.


2026-12-24 / Luna | M1383 CLOSED / CONDITIONAL DEPTH-2 MP GATE FAILED: Fixed depth2 iff bag<=14 or actor trailing, on 100 fresh unique roots/400 paired worlds, changed 21 actions. Candidate-minus-D1 +0.0125 MP/root (cluster 95% CI [-0.0025,+0.0325]); spread +2.3275 (CI [+0.145,+4.963]); W-D-L 237-2-161 vs 232-2-166. Registered +0.02 and positive-CI gates failed. Projected chooser time 2.439s/game vs 1.146s. Independent replay and source/seed audits passed. Initial cohort overlap was fixed prospectively by max-flow assignment at 25/stratum before actions. No default change. Evidence: AI_Vault/experiments/M1383_conditional_depth2_closeout.md and M1383_terminal_results.json.


2026-12-24 / Luna | M1384 CLOSED / TRANSPOSE SCREEN FOUND NO POLICY CHANGES: 40 outcome-blind unique roots (32 M1350, 8 unused M1372) included five exact rank6/7 ties. Mapped top-six support differed on 1/40, exactly at a tie boundary; selected actions mapped identically on 40/40, below the >4 mismatch advance gate. No terminal outcomes opened. Composite source hashes independently verified; M1350 file hash matches unchanged HEAD blob. No engine/default change. Evidence: AI_Vault/experiments/M1384_transpose_equivariance_closeout.md and M1384_screen.json.


2026-12-24 / Luna | M1384 CLOSED / TRANSPOSE SCREEN FOUND NO POLICY CHANGES: 40 outcome-blind unique roots (32 M1350, 8 unused M1372) included five exact rank6/7 ties. Mapped top-six support differed on 1/40, exactly at a tied boundary; selected actions mapped identically on 40/40, below the >4 mismatch advance gate. No terminal outcomes opened. Composite source hashes independently verified; M1350 file hash matches unchanged HEAD blob. No engine/default change. Evidence: AI_Vault/experiments/M1384_transpose_equivariance_closeout.md and M1384_screen.json.


2026-12-24 / Luna | M1385 CLOSED / OPPONENT CHOICE DATA INFEASIBLE: Existing M1350/M1372 telemetry has thousands of Macondo decision rows but omits both the Macondo public decision view/rack and structured chosen move; only SearchAgent rows include those fields. Rack-conditioned max-score/equity/LEVEL5 likelihood could not be tested without missing information. Stopped before move generation/scoring; no outcomes or hidden rack fingerprints read; no seeds used. Next data acquisition needs explicit local Macondo actor-view capture. Evidence AI_Vault/experiments/M1385_macondo_reply_choice_prediction_closeout.md.

2026-12-25 / Luna | M1389 CLOSED / DUPLICATE CHECKPOINT: The proposed last-complete-depth-2-round checkpoint duplicates M1353 and M1376/M1377. M1353 was negative in terminal match points; the later same implementation changed 3/96 choices with zero MP. M1389 was never frozen or invoked. No code/default or outcomes changed. Evidence AI_Vault/experiments/M1389_duplicate_closeout.md.

2026-12-25 / Luna | M1390 CLOSED / RETAINED-RACK POSTERIOR FAILED: On 20 heldout M1372 clusters / 131 ordinary plays, LEVEL5 marginal tile-count Brier 0.3552 was worse than physical prior 0.3180 and T=3 0.3355; baseline-minus-LEVEL5 deltas were −0.03518 [−0.04751,−0.02318] and −0.01781 [−0.02926,−0.00714] (cluster bootstrap). LEVEL5 median ESS 13.72 (<16); full inference p95 3.266s vs T3 0.922s (>2x). Replay integrity 20 games / 246 public views / 496 moves passed. M1386 choice likelihood gain did not transfer to rack posterior calibration. No production change. Next distinct route: correct bagless terminal training labels. Evidence AI_Vault/experiments/M1390_retained_rack_posterior_closeout.md and M1390_posterior_screen_results.json.

2026-12-25 / Luna | M1391 CLOSED / LABEL SCREEN INFEASIBLE: All 100 fresh M1122-policy games reached unfinished bag-empty states, but 90/100 exceeded the exact W/D/L solver's 10 combined-rack limit. Only 4/10 eligible proofs completed within 100 ms; none changed the static game outcome or 89 prefix labels (including 0/28 close-margin labels). Independent static settlement matched all 100 games. Below the preregistered 20-proof minimum; no value-head fit or strength inference. M1392 then stopped before worlds because 11/40 fresh action pairs missed its 12-root activation quota. Next: M1393 timed SIU command feasibility. Evidence AI_Vault/experiments/M1391_bagless_label_quality_closeout.md and M1391_results.json.

2026-12-25 / Luna | M1392 CLOSED / ACTIVATION BELOW QUOTA: The fixed outcome-blind root scan found 11 static-vs-SearchAgent action disagreements among 40 fresh M1122-style trajectories, below the preregistered 12-root minimum. Stopped before hidden-world sampling; no terminal outcomes or estimator metrics were generated. No seed range extension, engine/default change, or strength inference. Evidence AI_Vault/experiments/M1392_stratified_terminal_estimator_closeout.md and M1392_stratified_terminal_estimator_preregistration.md.

2026-12-25 / Luna | M1393 CLOSED / FIXTURE PHASE MISSING: The fixed fresh trajectory reached middle and bag-empty states but never bag=1; stopped before any SIU search. No opponent move or game result was read. Evidence AI_Vault/experiments/M1393_timed_siu_profile_closeout.md.

2026-12-25 / Luna | M1394 CLOSED / EXECUTABLE INTEGRITY STOP: Launcher targeted the Go macondo.exe rather than pinned Zig SIU macondo-zig.exe. Stopped during fixture generation before handshake/search; no opponent decision or outcome. Seeds not reused. Evidence AI_Vault/experiments/M1394_timed_siu_profile_closeout.md.

2026-12-25 / Luna | M1395 CLOSED / FIXTURE ACTIVATION FAILED: Fresh seed 13950001 yielded middle and bag-empty states but no legal one-tile branch at bag=2. Stopped before SIU calls; no outcome or timing inference. Evidence AI_Vault/experiments/M1395_timed_siu_profile_closeout.md. M1396 preregisters a fixed five-seed fixture-availability screen and pins the Zig executable/hash.

2026-12-25 / Luna | M1396 CLOSED / PRE-ENDGAME FIXTURE GATE FAILED: The frozen five-seed local block produced all required phases for 1/5 trajectories; the other four had no legal one-tile move in any bag=2 state. Stopped before SIU calls; no seed extension, opponent move, clock, or outcome. Timed no-inference profile feasibility remains untested. Evidence AI_Vault/experiments/M1396_timed_siu_profile_closeout.md and M1396_timed_siu_profile_results.json.

2026-12-25 / Luna | M1397 CLOSED / NO-INFERENCE AUTO ACTIVATION MISSED CLOCK: Pinned Zig explicit profile (inferbudget=0, candidates=100, Stop99, caps=1000/10000, cycle/leaves enabled) did not return a move within the 2,080ms host bound; an 8s native-movetime grammar diagnostic also returned none. Separate default synthetic opening control returned legal 8H OURARI in 2,074ms wrapper time, but was not paired and is descriptive only. Profile clock feasibility and option acceptance unresolved; no strength/default claim. Evidence AI_Vault/experiments/M1397_siu_auto_options_activation_closeout.md.

2026-12-25 / Luna | M1398 CLOSED / REPLAY INTEGRITY STOP: First paired-world replay failed because static continuation and replay used different game RNG seed domains (M1328 vs M1398). No world progress/summary was written and no aggregate outcomes were analyzed. Root/world namespace retired. M1399 fixes the common seed mapping prospectively on a fresh cohort. Evidence AI_Vault/experiments/M1398_cheap_serious_suffix_calibration_closeout.md.

2026-12-25 / Luna | M1399 CLOSED / CALIBRATION ACTIVATION BELOW FLOOR: Current 6×4 depth one and static score rank one differed on 3/12 fresh eligible roots, below 4. Stopped before worlds; no terminal outcomes, proxy values or strength inference. Fresh disagreement prevalence was 25%, vs M1328's 56%; no calibration conclusion. Evidence AI_Vault/experiments/M1399_cheap_serious_suffix_calibration_closeout.md and M1399_cheap_serious_suffix_calibration_results.json. Next: test M1373's frozen spatial proposal heads as a distinct candidate-generation mechanism.


2026-12-25 / Luna | M1400 CLOSED / SPATIAL PROPOSAL ACTIVATION PASSED: Frozen M1373 self-win square head on 120 fresh local games / 2,805 transitions achieved AP 0.07983 (game-cluster 95% CI [0.07661,0.08318]); paired delta vs premium +0.03420 [0.03043,0.03806], vs random +0.04089 [0.03764,0.04422]. Top-20 legal-placement coverage 0.44334 [0.42730,0.45930], +0.23697 [0.22691,0.24703] vs premium; 0.530 s/game. Proposal feasibility only: legal action ordering and terminal value remain untested; no engine/default change. Next M1401 tests action-ordering on fresh public roots. Evidence AI_Vault/experiments/M1400_frozen_spatial_proposal_activation_closeout.md and M1400_frozen_spatial_proposal_activation_results.json.


2026-12-25 / Luna | M1401 STOPPED AFTER SMOKE / ADDITIVE ACTION RANKING UNPROMISING: The initial 120-seed invocation hit a summary bookkeeping exception before emitting or writing metrics; seeds 14010001?14010120 retired. Corrected counter passed a separate 3-game/69-transition smoke. Frozen spatial sum-score MRR 0.197 vs static 0.758 (paired ?0.561); top-8 0.294 vs 1.000. Descriptive only (3 clusters), and M1122 action generation is structurally favorable to static top-2/4/8. The fresh registered 120-game block was not invoked. Reject simple sum-score replacement as low-potential; M1400 square proposal result remains feasible but has no action-value or strength evidence. No engine/default change. Evidence AI_Vault/experiments/M1401_spatial_legal_action_order_closeout.md and M1401_smoke_results.json.


2026-12-25 / Luna | M1402 CLOSED / LEVEL5 REPLY ACTIVATION FAILED: 20 fresh outcome-blind roots, 24/24 trials/arm; LEVEL5 changed 1/20 actions (<4 gate), all legal and <2,050ms. Control median/p95/max 75.3/171.0/230.0ms (native); LEVEL5 553.1/745.2/788.8ms (Python). M1386 held-out likelihood gain did not yield frequent root changes; terminal-value test not justified. No strength inference or default change. OpenCode manager call failed on free-tier quota; Luna completed locally. Evidence experiments/M1402_macondo_level5_reply_policy_closeout.md and M1402_activation_screen.json.


2026-12-25 / Luna | M1402 CLOSED / LEVEL5 REPLY ACTIVATION FAILED: 20 fresh outcome-blind roots, 24/24 trials/arm; LEVEL5 changed 1/20 actions (<4 gate), all legal and <2,050ms. Control median/p95/max 75.3/171.0/230.0ms (native); LEVEL5 553.1/745.2/788.8ms (Python). M1386 held-out likelihood gain did not yield frequent root changes; terminal-value test not justified. No strength inference/default change. OpenCode manager call failed on free-tier quota; Luna completed locally. Evidence experiments/M1402_macondo_level5_reply_policy_closeout.md and M1402_activation_screen.json.


2026-12-25 / Luna | M1403 CLOSED / LATE ROOT OMISSION DID NOT RECUR: On 26 disjoint M1284 control clusters (11 losses/15 wins), only one loss had a depth2 union-best outside equity-six (+1.73 points); no loss reached the registered +5 threshold (0/11). Outside-six also occurred once in a win at +0.03. Loss-minus-win prevalence 0.00; continuous omission delta +0.156 [cluster bootstrap 95% CI -0.003,+0.472]. Independently recomputed all 26 D1/D2 matrices and matched every stored aggregate; hidden racks/draws excluded. Exposed development data and shallow proxy only; no causal/strength inference or source/default change. Close late-only wider-admission lead. Runner wrote results then exited on final-print key typo; audit passed. Evidence experiments/M1403_late_root_omission_recurrence_closeout.md and M1403_matrix_recomputation_audit.json.

2026-12-25 / Luna | M1404 CLOSED / DFPN DID NOT IMPROVE PROOF COVERAGE: On 300 fresh local M1122-style games, 53 first bag-empty states had <=10 combined rack tiles. Under matched 100 ms caps, alpha-beta completed 20/53 (37.7%) and DFPN 18/53 (34.0%); all 18 shared completions agreed and no call exceeded cap tolerance. The +0.15 DFPN completion gate failed. All rows were preserved; the runner final summarizer raised a post-run KeyError, and a deterministic analyzer produced the preregistered summary without rerunning games. No engine/default change. Evidence AI_Vault/experiments/M1404_results.json, M1404_main_progress.jsonl, M1404_source_freeze03.json, M1404_dfpn_endgame_completion_closeout.md.

2026-12-25 / Luna | M1405 ADVANCES TO LABEL SCREEN ONLY: On 300 fresh local games, 253 first bag-empty roots had 11–14 combined rack tiles and 47 had 1–10. With matched 100 ms caps, alpha-beta completed 62/253 high-rack proofs (24.5%) and DFPN 52/253 (20.6%); DFPN-minus-alpha-beta paired completion difference -0.0395. All 51 shared proofs agreed; no cap violations. Registered feasibility gate passed. No label correction, strength inference, or engine/default change. Evidence AI_Vault/experiments/M1405_results.json and M1405_analysis.json.

2026-12-25 / Luna | M1406 CLOSED / LABEL REFIT GATE FAILED: On 300 fresh local games, native alpha-beta proved 65 bag-empty W/D/L states under 100 ms with <=14 combined rack tiles (21.7% coverage). Exact categories changed static game outcomes in 5/65 proofs and 127/1,566 prefix labels. Game-equal close-margin prefix flip rate 0.0806 (cluster bootstrap 95% CI [0.0161,0.1613]); fixed 0.10 point gate failed. Median/p95 proof 24.59/75.34 ms, 8,366 nodes; settlement verified 300/300. No value-head fit, strength claim, or default change. Evidence AI_Vault/experiments/M1406_results.json and closeout.

2026-12-25 / Luna | M1407 CLOSED / EXACT ENDGAME INTEGRATION GATE FAILED: On 300 fresh 7–14-tile bag-empty roots, production SearchAgent decision median/p95 23.56/203.71 ms, zero >2050 ms. Bounded root solver completed 90; fixed production-action proof 107; both exact on 62. Production was strictly worse in 3/62 (all exact win vs production loss, category gap 2), with zero contradictions. Registered gate required 5; no integration or default change. Rare decisive endgame regret is established on this local diagnostic; order/completion remains the next bottleneck. Evidence AI_Vault/experiments/M1407_results.json and closeout.

2026-12-25 / Luna | M1408 CLOSED / PREFERRED-FIRST ORDER HURT PROOF COMPLETION: On 300 fresh roots, ordinary mode-2 completed 77/300 bounded W/D/L proofs (25.7%); promoting the production 6x4 action first completed 31/300 (10.3%), delta -15.3 percentage points. All 30 shared proofs agreed; no cap violations. The production move is often good, but proving it first spends time rejecting it before other roots. Opt-in API rejected/reverted; frozen patch kept for reproducibility. Focused native action-ordering test passed. Evidence AI_Vault/experiments/M1408_results.json and M1408_preferred_pv_order_closeout.md.

2026-12-25 / Luna | M1408 CLOSED / PRODUCTION-PREFERRED ROOT ORDER REJECTED: On 300 fresh local roots, ordinary exact alpha-beta completed 77 proofs (25.7%), while the production 6x4 move moved to the front completed 31 (10.3%), a -15.3 percentage-point paired completion difference. All 30 shared proofs agreed; no clock violations. The preferred-first opt-in API was reverted; `M1408_source_patch.diff` preserves reproducibility. No default/source behavior change. Evidence AI_Vault/experiments/M1408_results.json and closeout.

2026-12-25 / Luna | M1409 CLOSED / SCORE-FIRST ORDER REJECTED: On 300 fresh local bag-empty roots (7–14 combined tiles), bounded W/D/L completion under matched 100 ms caps was 61/300 score-first (20.3%) vs 90/300 rack-out-first (30.0%), score-minus-rackout −9.67 percentage points; all 60 shared proofs agreed, zero cap violations. Candidate gate failed in the opposite direction. Diagnostic API removed; production remains rack-out-first. Evidence AI_Vault/experiments/M1409_results.json, M1409_progress.jsonl, M1409_score_vs_rackout_endgame_order_closeout.md.

2026-12-25 / Luna | M1410 CLOSED / STRATIFICATION DID NOT HELP: On 24 fresh public roots, 15 changed actions had 16 paired worlds each (480 terminal continuations, replay integrity passed). Six-world proxy-stratified estimator RMSE 0.14668 vs uniform 0.14574 (−0.65% relative reduction); root-bootstrap 95% interval for uniform-minus-stratified RMSE [−0.00575,+0.00483]. Registered 25% reduction gate failed. Proxy process CPU timer was below reported resolution (zero); cost gate is unestablished, not passed. No production change. Evidence AI_Vault/experiments/M1410_results.json and closeout.

2026-12-25 / Luna | M1410 COST SUMMARY CORRECTION: Runner summary accidentally summed an empty comprehension and reported proxy CPU zero. Independent arithmetic on all 15 saved per-root progress rows gives proxy CPU 0.26771 s/root, six-world terminal CPU 0.48398 s/root, ratio 0.553; registered 0.25 cost gate fails. RMSE gate already failed, so NO_ADVANCE is unchanged. No rerun. Audit AI_Vault/experiments/M1410_summary_audit.json; closeout corrected.

2026-12-25 / Luna | M1411 CLOSED / MORE PROOF BUDGET DID NOT HELP: On 300 fresh bag-empty roots, rack-out-first root solver completed 78 and fixed production action proof 116 at 250 ms each; paired exact coverage 45, strict regrets 1, ties 44, contradictions 0. Production decision median/p95 19.91/152.73 ms, zero >2,050 ms. Five-regret gate failed; no integration. Evidence AI_Vault/experiments/M1411_results.json and closeout.

2026-12-25 / Luna | M1412 CLOSED / LOW-SCORE-FIRST ROOT ORDER REJECTED: On 300 fresh local roots, low-score-first completed 5/300 W/D/L proofs (1.7%) vs rack-out-first 72/300 (24.0%), −22.3 points; all 5 shared proofs agreed and no cap violations. Candidate gate failed decisively. Opt-in API removed, default retained; source patch preserved. Evidence AI_Vault/experiments/M1412_results.json and closeout.
2026-12-25 / OpenCode | M1413 CLOSED / SPATIAL PROPOSAL TERMINAL GATE FAILED: Frozen M1373 spatial heads proposed one legal root from static equity ranks 7-32 on 60 fresh local roots, changing all 60 production 6x4 choices. Across 8 shared physical worlds/root (960 terminal branches), proposal-minus-production mean paired match-point delta was -0.053125 (root-cluster bootstrap 95% CI [-0.10625, +0.00104]); mean spread delta -21.29; 17 positive / 27 negative / 16 tied roots. Advance gate failed; median proposal rank 17.5, production chooser median 75.63 ms. No source/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1413_spatial_candidate_proposal_closeout.md, M1413_results.json and progress.
2026-12-25 / OpenCode | M1414 CLOSED / SCREEN GATE FAILED (PAIRED MP +0.025, SPREAD -3.275): On 20 fresh seat-swapped clusters (40 games/arm) vs pinned Macondo Zig v1.0.8 SIU go auto, opt-in bag-empty endgame-aware static evaluation (outplay +2*opp rack face; non-outplay -2*leave face-10; no phantom reply after root outplay) scored candidate 19-0-21 vs control 18-0-22. Paired MP delta +0.025 (95% cluster CI [-0.075,+0.125]); mean spread delta -3.275 ([-15.20,+9.05]); both arms passed blind legality/clock audits. Registered gate (+0.02 MP and positive spread) failed on spread; no default change. Mean game-total SearchAgent time 1034.3 vs 949.9 ms; Macondo 18431 vs 18416 ms. Evidence ai-vault-scrabble/AI_Vault/experiments/M1414_endgame_aware_eval_macondo_screen_closeout.md, M1414_results.md, summary and audits.
2026-12-25 / OpenCode | M1416 CLOSED / PRE-ENDGAME TABLE REGRESSED: On 20 fresh seat-swapped clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto under prospective 2,100 ms audit ceiling, opt-in bag-1-12 pre-endgame static adjustment (independently fitted from M1373 logs) scored 16-0-24 vs champion 17-0-23. Paired MP delta -0.025 (95% CI [-0.075,0.000]); mean spread delta -9.675 ([-18.65,-1.325]); both arms passed audits, zero decisions >2050 ms (Macondo max 2004.5/2035.1 ms; Mitsake 1984.7/1693.1 ms). Registered screen gate failed; no default change; table not retuned. Evidence ai-vault-scrabble/AI_Vault/experiments/M1416_preendgame_aware_eval_macondo_screen_closeout.md, M1416_results.md, summary, audits and clock audit.
2026-12-25 / OpenCode | M1417 SCREEN PASSED / CONFIRMATION NEXT: On 20 fresh seat-swapped clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, top-12 x 4-trial depth-1 candidate scored 17-0-23 vs champion 14-0-26; paired MP delta +0.075 (95% CI [-0.125,+0.250]); mean spread delta +9.125 ([-33.425,+50.250]); both audits passed; candidate SearchAgent mean 119.8 ms/decision vs 74.5 control, game totals 1.438s vs 0.932s, Macondo 18.0/18.2s, zero >2050 ms. Registered screen gate (+0.02 MP and positive spread) passed; no default/adoption change; advance to independent fresh-seed confirmation M1418. Evidence ai-vault-scrabble/AI_Vault/experiments/M1417_top12_depth1_macondo_screen_result.md, M1417_results.md, summary and audits.
2026-12-25 / OpenCode | M1418 CLOSED / TOP-12 WIDTH NOT CONFIRMED: On 60 fresh seat-swapped clusters (120 games/arm) vs Macondo Zig v1.0.8 go auto, top-12 x 4-trial depth-1 candidate scored 42-2-76 vs champion 44-0-76; paired MP delta -0.0083 (95% CI [-0.1292,+0.1125]); mean spread delta +11.250 ([-6.683,+29.392]); both audits passed under 2,100 ms ceiling (zero >2050; Macondo max 2025.96/2008.87; Mitsake 1988.15/1992.52). Confirmation gate failed; no default/adoption; M1417 screen not replicated. Evidence ai-vault-scrabble/AI_Vault/experiments/M1418_top12_depth1_confirmation_closeout.md, M1418_results.md, summary and audits.
2026-12-26 / OpenCode | M1419 CLOSED / FLOOR 5.0 DID NOT HELP: On 20 fresh seat-swapped clusters (40 games/arm) vs Macondo go auto, equity_lead_floor=5.0 candidate scored 14-0-26 vs control 17-0-23; paired MP delta -0.075 (95% CI [-0.175,+0.025]), spread -2.8 ([-21.05,+17.375]); both audits passed under 2,100 ms ceiling. Screen gate failed; no default change; no retune. Evidence ai-vault-scrabble/AI_Vault/experiments/M1419_equity_lead_floor_macondo_screen_closeout.md, M1419_results.md, summary, audits.

2026-12-26 / OpenCode | M1420 REGISTERED: M1419 closed no-advance. In 48 disjoint outcome-blind bag-empty public roots, the opt-in strict full-rack WESPA-double win override changed 3 actions; all three independently replayed to positive terminal spreads. Counterbalanced timing mean candidate-control +1.762ms, median -0.099ms; no speed claim. Focused tests pass. Full pytest collection exits with 15 missing scipy/psutil imports in the local dev environment. Main seeds 20303587-20303646 and smoke 20303647 are RESERVED_NOT_INVOKED; prior duplicate smoke 20303586 is INVOKED_RETIRED and not reused. No strength inference or default change. Evidence: experiments/M1420_development_preflight.md, M1420_bagless_activation_*.json, and preregistration.

2026-12-26 / Luna | M1420 CLOSED / NO ADVANCE: Both 120-game arms passed blind integrity audits. Candidate vs control W-D-L 57-2-61 vs 60-1-59; paired MP delta -0.0208 (95% cluster CI [-0.0625,+0.0208]), mean spread delta -2.192 (95% CI [-9.517,+5.142]). Mean SearchAgent game-total time candidate/control 755.3/797.9ms. Registered gate failed; no default change. Main seeds 20303587-20303646 and smoke 20303647 consumed. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1420_results.md` and summary.
2026-12-26 / Luna | M1421 CLOSED / NO ADVANCE: On 24 M1372 clusters disjoint from M1386 validation, 384 preselected actions yielded 41 eligible transitions / 21 clusters. LEVEL5 tile-presence Brier 0.10438 vs T=3 0.09875 and uniform 0.10064; Brier reduction vs T=3 -0.00563 (cluster CI [-0.01096,-0.00077]), vs uniform -0.00374 ([-0.00979,+0.00193]). Minimum sample and accuracy gates failed. No integration, strength claim, or official seeds. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1421_closeout.md`.
2026-12-26 / Luna | M1422 SELECTED: Next test corrects M1373 static training labels at bag-empty states using legal bounded outcome proofs for both actors, same prefixes and preserved unknowns. First screen: 100-200 fresh local self-play games; quantify label flips, proof coverage, cost, and margin association before any short head fit.
2026-12-26 / Luna | M1422 CLOSED / NO TRAINING FOLLOW-UP: 200 fresh first bag-empty roots; bounded exact proof completed 55 (27.5%), with 4 realized-outcome disagreements (7.27%), below the preregistered 10% follow-up bar. None of 20 completed roots with absolute pre-root margin <=20 flipped. Median proof time 21.60 ms; no cap tolerance violations; 145 incomplete proofs retained as unknown. All four disagreements were full-information exact wins vs realized losses; because the solver sees both racks, this is not a valid replacement target for M1373 imperfect-information states. No training, model, official-seed, or strength change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1422_results.md`, JSON, progress, smoke, and source freeze.
2026-12-26 / Luna | M1422 INTERPRETATION CORRECTION: The prior closeout incorrectly called bag-empty exact W/D/L privileged information. At bag zero, public board plus acting rack and standard tile inventory uniquely determine the opponent rack; M1373 unseen-count inputs expose that multiset. Replay audit on all 200 M1422 roots matched the hidden rack exactly (0 mismatches). The 4/55 exact-vs-realized disagreements are genuine policy-dependent label errors, but the registered 10% training continuation bar failed (7.27%) and proof coverage was 27.5%; no model change. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1422_public_rack_reconstruction_audit.json` and revised results.
2026-12-26 / Luna | M1423 CLOSED / SCORE-SHIFT INVARIANCE PASSED: On 12 fixed M1379 development roots, 19 distinct paired action branches retained identical static suffix sequences across five score shifts; residual terminal margins were exactly invariant. Root hashes and locked actions replayed. This allows a separate margin-indexed model preregistration, not independent-game claims or strength inference. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1423_results.md`, result JSON, progress, smoke, and source freeze.
2026-12-26 / Luna | M1424 CLOSED / LOCAL GATE PASS: Frozen grouped margin-indexed pair gate changed 412/1,344 fresh roots; selected-minus-static MP +0.02902/root (20k bootstrap 95% CI [+0.01339,+0.04464]), spread +4.293. Zero root/board overlap; corrected chooser p95/max 142.85/281.83ms, mean game-total chooser 241.4 vs 166.0ms. This is static-rank-one with static suffixes, not production champion or serious-opponent strength. Next M1425 tests transfer to production SearchAgent action pairs. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1424_results.md`.
2026-12-26 / Luna | M1425 CLOSED / PRODUCTION TRANSFER REJECTED: On 1,344 fresh roots, the frozen M1424 gate changed 436 choices; selected-vs-production MP -0.007440/root (20k cluster-bootstrap 95% CI [-0.024182,+0.008929]), W/D/L 750-4-590 vs 759-6-579, spread -1.563. Combined decision p95/max 286.59/679.81ms; game-total chooser mean 278.43 vs 200.37ms. Zero root/board overlap. No integration or strength claim. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1425_results.md`.
2026-12-26 / Luna | M1426 CLOSED / PRODUCTION-PAIR GATE REJECTED: Direct production-vs-teacher refit changed 431/1,344 fresh choices; selected-minus-production MP -0.004092/root (20k cluster-bootstrap 95% CI [-0.018601,+0.010789]), W/D/L 776-7-561 vs 781-8-555, spread -0.562. Combined decision p95/max 279.78/606.38ms; zero overlap. Upper CI below preregistered +0.02. Stop M1424-M1426 margin-gate line. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1426_results.md`.
2026-12-26 / Luna | M1427 CLOSED / ENDGAME-ONLY HYPOTHESIS NOT SUPPORTED: In audited M1372 (462 games), 41 losses were within 20 points; 36/41 had a Search turn after bag-empty, but exact solves occurred in 14/41 close losses vs 112/228 wins and close-loss game-total Search time averaged 990 ms vs 936 ms in wins. Retrospective only; no strength inference. M1428 then enumerated every Search legal move on 924 public bag-1..14 turns with NWL23/native movegen: all chosen moves matched; seven-tile plays existed on 3/84 close-loss turns vs 66/458 wins, and Search selected 3/3 vs 65/66. Fewer opportunities, not a broad missed-bingo chooser error. Next: outcome-blind common-refill afterstate test of pre-endgame leave effects. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1427_loss_census_closeout.md`, M1427/M1428 JSON.
2026-12-26 / Luna | M1429/M1430 CLOSED / BINGO-AFTERSTATE PROXY FAILED TERMINAL SCREEN: M1429 used 116 outcome-blind bag-1..14 public roots and 128 common public-compatible rack/refill worlds. A train-selected static-equity-nonregressing alternative improved native board-legal bingo probability +0.0174/root (64 heldout worlds; seed-cluster CI [+0.0035,+0.0370]); this proxy did not predict terminal value. M1430 on 80 fresh local self-play roots changed 19 actions; WDL 40-1-39 vs 41-0-39 baseline, paired MP delta -0.00625/root (95% CI [-0.0375,+0.01875]), spread -2.1. Registered gate failed. One W→L candidate exposed an opponent 86-point closing bingo despite +0.219 static equity and +0.203 estimated anagram chance. No engine change or serious-opponent claim. New direction: opponent reply and bag/turn tempo exposure. Evidence `ai-vault-scrabble/AI_Vault/experiments/M1427_loss_census_closeout.md`, `M1428_results.json`, `M1429_results.json`, `M1430_results.md`.
2026-12-26 / Luna | M1431 CLOSED / ONE-REPLY MAX-SCORE INSUFFICIENT: On the 19 M1430 changed roots, 64 public-unseen opponent rack samples/root gave candidate-minus-baseline mean immediate maximum reply score +0.695 points (95% root-seed bootstrap CI [-0.706,+2.008]); 13 roots higher, 5 lower, 1 equal. The large W→L root's one-reply estimate was only +0.75 despite a later opponent rackout bingo. This does not explain multi-turn terminal harm. No engine change. Stop the bingo-afterstate route; next work should address full multi-turn tile tempo or return to serious-opponent loss evidence. See ai-vault-scrabble/AI_Vault/experiments/M1431_results.md and JSON.
2026-12-26 / Luna | M1432 CLOSED / NO SIMPLE TEMPO RULE: Verified all 80 M1430 locked roots/actions. Nineteen changed roots; all branch endings were playout. Candidate root plays used 0.47 fewer tiles and candidate branches ended 0.68 turns sooner on average; changed-root mean actor spread delta -8.84. Relative rackout identity flipped self→opponent on 5 and opponent→self on 4, so a one-direction bag-tempo correction is unsupported. See ai-vault-scrabble/AI_Vault/experiments/M1432_results.md.
2026-12-26 / Luna | M1433/M1434 REPLY-THREAT PREDICTOR VALIDATED: On M1372 development sample (231 Search→Macondo pairs, 64 public-rack samples/root), public unseen rack + native max-score probability for reply >=50 achieved AUC 0.788 (pairing CI [0.717,0.853]); Brier improvement +0.0171 (CI [-0.0029,+0.0378]). Frozen independent M1350 validation (131 pairs/32 clusters, disjoint keys) achieved AUC 0.952 [0.916,0.985] and Brier improvement +0.0331 [+0.0083,+0.0594]. Predictor gate passed; this is reply-opportunity prediction, not move strength. Next: test a reply-threat-aware selector under paired terminal outcomes. Evidence experiments/M1433_results.md and M1434_results.md.
2026-12-26 / Luna | M1435 CLOSED / PRACTICAL GATE FAILED: 116 outcome-blind M1372 bag-1–14 roots, 32 common public-rack worlds/root; 6/116 actions changed. Heldout >=50 reply-threat probability delta -0.00539 (pairing-cluster 95% CI [-0.01401,-0.00054]), below required -0.03; mean max-reply score delta -0.144, static equity +0.067. Predictor has small decision-level effect, not demonstrated strength. Stop this chooser; no integration or serious-opponent inference. Evidence ai-vault-scrabble/AI_Vault/experiments/M1435_results.md and M1435_results.json.
2026-12-26 / Luna | M1436 CLOSED / SIMMING PROFILE IDENTITY VERIFIED: Macondo v1.0.8 SIU docs define `go auto` as the elite search and `autoplayer ... auto` as the same search. M1367 maps SIMMING_BOT to `auto sim 1 endgame 1 peg 1 cap 1000 bestcap 10000`; M1372 used timed `go auto movetime 2000` with the pinned binary/assets and one thread. Preserve M1372 literal protocol label; its 462-game result 228-0-234, MP 0.4935 [0.4481,0.5411], spread +14.251 [4.063,24.771] is no win advantage. No new match. Evidence ai-vault-scrabble/AI_Vault/experiments/M1436_simming_profile_equivalence_audit.md.
2026-12-26 / Luna | M1438 CLOSED / THREAT PREVALENCE PASS, DISTINCT RESCUE UNSUPPORTED: 160 M1372 public bag-zero roots from 160 pairing clusters; 40 (25.0%) logged actions allowed an exact immediate opponent rackout win. Root proofs completed 10/40; two independently fixed-action-proven non-loss alternatives were both immediate self-rackout wins (0 search nodes), already covered by M1420. No nonterminal win/draw rescue. Numerical preregistered gate passed, but no distinct integration or strength claim. Mean detection 3.43ms/root on existing build. Initial runner replay-score integrity error was amended and rerun before any outcomes; no criteria changed. No engine source/build/official seed touched. See ai-vault-scrabble/AI_Vault/experiments/M1438_results.md and M1438_results_v2.json.
2026-12-26 / Luna | M1439 CLOSED / FIXED-WITNESS GATE FAILED: On 20 hash-selected M1438 threat roots, same rackout witness across every opponent reply found 0 nonterminal win certificates; 79 root actions, 2,089 witnesses, 3,186 replies checked, 2,696 witness applications, 0/20 timeouts at 250ms/root, median/p95 23.46/123.12ms. M1438 standard 100ms root proof completed 7/20 in this disjoint subset. Sound mechanism found no certificate; different witness per reply was outside scope. No engine/build/seeds touched. See experiments/M1439_results.md and M1439_results.json.
2026-12-26 / Luna | M1440 CLOSED / BRANCH-ADAPTIVE WITNESS GATE FAILED: 15 M1438 threat roots disjoint from M1439 main/smoke; 55 root actions, 788 own rackout candidates, 243 opponent replies checked and 189 branch replies had a winning immediate rackout response. Zero universal nonterminal win certificates; 2/15 roots timed out at 250ms, median/p95 22.23/250.37ms. This does not support witness integration. No game outcomes, official seeds, shared source/build. Evidence experiments/M1440_results.md and M1440_results.json.
2026-12-26 / Luna | M1441 CLOSED AFTER SEEDLESS FEASIBILITY SMOKE: 2 outcome-blind M1372 public roots, 8 shared physical worlds/root; all 32 branches reached terminal or bag-empty exact solving, but only 6/16 pairs completed at 250ms and all six were W/D/L ties between baseline and alternative. Zero resolved action differences; conservative all-pair MP bounds [-0.625,+0.625]. About 342 CPU seconds for the smoke; stopped before main as low paired-proof coverage and no decision separation failed the cheap-falsification intent. No registered main gate or strength result; no source/build/seeds/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1441_closeout.md.
2026-12-26 / Luna | M1442 SPATIAL PROPOSAL ACTIVATION PASSED: Frozen M1373 contrastive log-likelihood ratio (self-win spatial vs unconditional own-placement head) on 120 fresh local games/2,822 roots proposed outside static-six on 2,077 roots (73.6%). 768 proposals (27.2%) were within 10 static-equity points of the displaced unprotected sixth move (game-cluster bootstrap 95% CI [25.4%,28.8%]); within 20 points 52.8%. Mean/median equity gap among outside-six proposals 15.63/13.51. Raw additive M1401 head produced 1,783 outside-six proposals. Candidate-support feasibility only, no value/strength inference. M1443 tests matched terminal value. See ai-vault-scrabble/AI_Vault/experiments/M1442_closeout.md.
2026-12-26 / Luna | M1444 CLOSED / SHARED-PREFIX CORRECTNESS SMOKE PASSED: On fresh development seed 14449101, identical independent default SearchAgents shared 23 plies and 11 Macondo HASTY-CGP calls, producing identical action sequences and terminal result 371-489; shared Macondo logical-clock charges matched at 3696.4 ms/arm. A forced legal-action divergence at ply 0 continued independently to two terminal branches (22 independent opponent turns), confirming branch isolation. Wall values are load-contaminated because M1443 was concurrently active; no performance claim. Attempts 01/02 stopped before moves due missing v0.13.8 winpct.csv and v1.0.8 shell command incompatibility; attempt 03 used the local v1.0.8 helper. No engine source/default, official seeds, strength result, or adoption. Evidence AI_Vault/experiments/M1444_closeout.md, M1444_smoke.json, freeze v4 and attempt notes.
2026-12-26 / Luna | M1445 CLOSED / RLAMC ACTIVATION GATE FAILED: On 12 distinct public bag-4–7 states, MAGPIE v0.2.0 rsimulate changed 10/12 legal choices but ran at median/minimum only 130/14 iterations and exceeded the registered 2,000ms choice ceiling (median/p95/max 1,472/4,108/4,108ms). Control simulate median/minimum 24,784/12,144 iterations and max wall 1,627ms. No terminal-value or game inference. Stop this exact profile. Evidence AI_Vault/experiments/M1445_closeout.md and M1445_results.json.
2026-12-26 / Luna | M1443 CLOSED / NO ADVANCE: Frozen M1373 contrastive spatial proposals on 24 fresh root clusters ×16 matched physical worlds (384 branches) yielded terminal MP delta −0.00911/root (root-cluster bootstrap 95% CI [−0.05469,+0.04818]) and spread −1.964 (95% CI [−10.641,+7.167]); proposal/victim branch W-D-L 150-17-217 / 161-2-221. Registered gate (+0.03 and lower CI >0) failed. Independent audit passed all 13 source hashes, exact 384-pair coverage and exact aggregate/CI replay; static-continuation only, no strength claim. Stop proposal route. Evidence AI_Vault/experiments/M1443_closeout.md and M1443_completion_audit.json.
2026-12-26 / Luna | M1446 INTERRUPTED / NO CONFIRMATION: The owner stopped serial terminal continuations for excessive wall time before the registered grid completed; this is not a policy failure. Action gate passed on 6/24 roots (chooser p95/max 442.821/1062.641 ms). Integrity audit matched all 10 source/build hashes and action-lock hashes; 24 frozen roots contain 96 policy outputs/32 distinct action hashes; disjoint smoke applied all 8 branches. Partial grid: 82 unique action/world keys, 0 duplicates, 61/192 complete root/world pairs, 131 unstarted, 174/256 action/world rows missing. Outcome fields were not read or aggregated. All 192 confirmation pairs are retired; no resume/reuse. No confirmation or strength inference. Evidence AI_Vault/experiments/M1446_interrupted_closeout.md and M1446_interrupted_audit.json.
2026-12-26 / OpenCode | M1451 SCREEN PASSED / CONFIRMATION ONLY: On 20 fresh seat-swapped clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, opt-in opponent-leave depth-1 rollout utility (our_score - reply_score + our_leave - opponent_leave) scored candidate 14-0-26 vs control 11-0-29; paired MP delta +0.075 (95% CI [-0.075,+0.225]), mean spread delta +9.900 (95% CI [-15.475,+34.825]); both arms passed blind legality/deal/config/KLV2/clock audits (Search max 1990.534/1987.607 ms; Macondo 2001.190/2004.067 ms; zero >2050 or >2100 ms). Mean Search game-total 1329.8 vs 970.6 ms; Macondo 17017 vs 17180 ms. Screen gate passed; no adoption/default change; wide CI requires fresh independent confirmation. M1450 accelerator-defect block 20303648-20303668 remains retired; M1451 seeds 20303669-20303688 CONSUMED (smoke 20303689 retired). Amendment 01 documents scoped freeze/native-module verification and KLV2 ledger. Evidence ai-vault-scrabble/AI_Vault/experiments/M1451_results.md, M1451_summary.json, audits, and scoped integrity audit.
2026-12-26 / Luna | M1452 CLOSED / NO ADVANCE: one-root depth2 shared-prefix screen did not launch. Smoke seed 20303690 hit the 2,050 ms root guard; fresh clock diagnostic 20303703 found independently instantiated identical D1 controls diverged at ply 0. No terminal outcomes or policy-value analysis; main 20303691–20303702 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1452_closeout.md, M1452_initial_smoke_clock_failure.json, and M1452_smoke.json. New shared-prefix design requires one common D1 decision then treatment-root branching under a fresh preregistration.
2026-12-26 / Luna | M1453 CLOSED / CLOCK GATE FAILED: single-call shared-prefix smoke on seed 20303704 reached the eligible root; depth1 control took 102.465 ms and bounded depth2 candidate took 3,874.171 ms (1,800 ms cap, 2,000 ms total deadline). Root not continued; no terminal outcomes or policy-value inference. Main 20303705–20303716 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1453_closeout.md and M1453_smoke.json. Next: fresh outcome-blind native cap/fallback telemetry diagnostic.
2026-12-26 / Luna | M1454 CLOSED / SINGLE-ROOT OUTLIER NOT REPRODUCED: on fresh root 20303717 (bag=12), D1 took 37.854 ms and D2 took 122.200 ms; native telemetry reported cap 1800 ms, no cap hit, 24 full trials, zero fallback and zero deadline overrun. This is insufficient to explain M1453's 3874.171 ms call or bound the tail. No move-quality or terminal outcome analysis. Evidence ai-vault-scrabble/AI_Vault/experiments/M1454_closeout.md and M1454_depth2_clock_attribution.json.
2026-12-26 / OpenCode | M1460 CLOSED / CONFIRMATION FAILED / NO ADVANCE: On 60 fresh seat-swapped clusters (120 games/arm) vs Macondo Zig v1.0.8 go auto, opt-in opponent-leave depth-1 rollout candidate scored 53-0-67 vs control 56-1-63; paired MP delta -0.02917 (95% CI [-0.09583,+0.03750]), mean spread delta -11.850 ([-26.842,+3.467]); both blind audits and explicit source/pyd/KLV2 freeze passed; clock max Search 1985.660/1990.079 ms, Macondo 2041.490/2006.683 ms, zero >2050/2100 ms. M1451 screen (+0.075 MP) did not replicate; confirmation gate (+0.03 and CI lower>0 and spread>0) failed; no default/adoption change, no retune. Seeds 20304001-20304060 CONSUMED, smoke 20304061 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1460_results.md and M1460_summary.json.
2026-12-26 / OpenCode | M1461 CLOSED / INTEGRITY DEFECT DEMONSTRATED / NO STRENGTH INFERENCE: On 60 M1372 public views, permuting only unseen Counter key insertion order changed default champion action on 41/60 (68.3%) for sorted vs reversed and sorted vs descending; on 60 fresh local games live Game.public_view order vs sorted order changed action on 10/60 (16.7%). Native search and Python sampling use insertion order derived from hidden rack/bag order; equivalent public states are not deterministic. Overlap probe showed no simple sample/rack correlation; no outcome or hidden field read. No default change; redirect: canonicalize unseen order with invariance tests and a separately preregistered correctness/strength comparison. Evidence ai-vault-scrabble/AI_Vault/experiments/M1461_unseen_order_diagnostic_closeout.md, M1461_unseen_order_diagnostic.json.
2026-12-26 / OpenCode | M1463 CLOSED / SCREEN GATE FAILED / NO ADVANCE: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, explicit M1462 canonical sorted unseen ordering candidate scored 19-0-21 vs control 20-0-20; paired MP delta -0.0250 (95% CI [-0.2000,+0.1750]), mean spread delta -10.575 ([-43.725,+20.100]); both blind audits and source freeze passed; Search max 904.677/1374.852 ms, Macondo max 1999.131/1999.339 ms, zero >2000/2050/2100 ms; Search game-total 745.8 vs790.9 ms; 39/40 game sequences differed. Gate failed; no default/adoption change, no retune. Seeds 20304062-20304081 CONSUMED, smoke 20304082 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1463_results.md and M1463_summary.json.
2026-12-26 / OpenCode | M1464 CLOSED / RETROSPECTIVE POSTMORTEM / NO STRENGTH INFERENCE: 160 audited M1460+M1463 control games (76-1-83). In losses early bag31+ net was -63.2 pts/game vs +55.2 in wins; first-turn max score 32.9 vs 43.7; raw max-score regret small (2.59 vs 2.04; missed bingo 2 vs 9) and endgame bag0 net -20.2 in losses. Decision-stability probe on 36 stratified retrospective roots: 6x4 champion changed action across 4 seeds on 7/36 roots (5/18 loss-time vs 2/18 win-time), and 6x16 differed from 4-trial modal on 3/36 (all loss-time); 6x16 mean 233-258 ms max 564.6 ms zero >2000 ms. Actionable failure: 4-trial Monte Carlo selection variance while ~96% of decision clock is idle. No source/default change; M1465 preregistered 6x16 fresh-seed Macondo screen. Evidence ai-vault-scrabble/AI_Vault/experiments/M1464_postmortem.md, M1464_postmortem.json.\n2026-12-26 / OpenCode | M1465 CLOSED / SCREEN GATE FAILED / NO ADVANCE: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, 6x16 trial-budget candidate scored 16-0-24 vs control 17-1-22; paired MP delta -0.0375 (95% CI [-0.2375,+0.1625]), mean spread delta +8.250 ([-17.675,+35.875]); both blind audits and source freeze passed; Search max 1082.406/1934.239 ms zero >2000, Macondo max 2010.202/2003.090 zero >2050/2100; Search game-total 1019.2 vs 3769.5 ms; 38/40 game sequences differed. Gate failed; no default/adoption/retune. Main seeds 20304083-20304102 CONSUMED; smoke 20304105 and pre-main retired 20304103/20304104 documented in amendments 01/02. Evidence ai-vault-scrabble/AI_Vault/experiments/M1465_results.md and M1465_summary.json.\n2026-12-26 / OpenCode | M1466 SCREEN PASSED / CONFIRMATION REQUIRED / NO ADOPTION: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, common-rack paired trial sampling candidate scored 21-1-18 vs control 17-0-23; paired MP delta +0.1125 (95% CI [-0.0625,+0.3000]), mean spread delta +21.700 ([-9.475,+52.525]); both blind audits and source freeze passed; Search max 1989.466/1086.417 ms zero >2000, Macondo max 2023.733/2007.687 zero >2050/2100; Search game-total 1005.8 vs 838.0 ms; 40/40 sequences differed. Screen gate true; CI crosses zero; no default/adoption change. Main seeds 20304106-20304125 CONSUMED; smoke 20304126 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1466_results.md, M1466_summary.json. Fresh confirmation preregistered as M1467.\n2026-12-26 / OpenCode | M1467 CLOSED / INFRASTRUCTURE FAILURE / NO STRENGTH INFERENCE: freeze and smoke audits passed; control completed 120 games but candidate main stopped at game index 83 / seed 20304168 with TimeoutError waiting for SIU engine (83 candidate games completed, 1 game_error). No paired summary or gate evaluation; main seeds 20304127-20304186 and smoke 20304187 remain INVOKED_RETIRED. Protocol deviation: candidate stdout tail during diagnosis showed games 74-83 spreads; not used for comparative analysis and excluded from strength evidence. Evidence ai-vault-scrabble/AI_Vault/experiments/M1467_closeout.md and M1467_main_candidate_progress.jsonl.
2026-12-26 / OpenCode | M1468 CLOSED / CONFIRMATION GATE FAILED / NO ADVANCE: On 60 fresh clusters (120 games/arm) vs Macondo Zig v1.0.8 go auto, common-rack paired trial sampling candidate scored 39-0-81 vs control 42-0-78; paired MP delta -0.0250 (95% CI [-0.1417,+0.0833]), mean spread delta -5.417 (95% CI [-24.292,+12.783]); both blind audits and source freeze passed; Search max 1987.000/1984.949 ms zero >2000; Macondo max 2032.033/2004.436 ms zero >2050/2100; Search game-total 1250.8 vs 1141.0 ms; 113/120 sequences differed. M1466 screen did not replicate; confirmation gate false; no default/adoption/retune. Main seeds 20304188-20304247 CONSUMED; smoke 20304248 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1468_results.md, M1468_summary.json.
2026-12-26 / OpenCode | M1469 CLOSED / SCREEN GATE FAILED / NO ADVANCE: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, focused depth-2 top-3x8 candidate scored 13-0-27 vs control 16-1-23; paired MP delta -0.0875 (95% CI [-0.25,+0.075]), mean spread delta -18.85 ([-58.975,+18.675]); both blind audits and source freeze passed; Search max 1671.273/1788.195 ms zero >2000, Macondo max 2005.249/2003.407 ms zero >2050/2100; Search game-total 1333.7 vs 3408.2 ms; 38/40 sequences differed. Gate failed; no default/adoption/retune. Main seeds 20304249-20304268 CONSUMED; smoke 20304269 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1469_results.md, M1469_summary.json.
2026-12-26 / OpenCode | M1471 CLOSED / SCREEN GATE FAILED / NO ADVANCE: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, full depth-2 6x4 spread candidate scored 16-0-24 vs control 18-0-22; paired MP delta -0.0500 (95% CI [-0.1750,+0.1000]), mean spread delta -15.575 ([-37.800,+7.425]); both blind audits and source freeze passed; Search max 1008.091/1666.383 ms zero >2000, Macondo max 2010.504/2003.522 ms zero >2050/2100; Search game-total 1012.4 vs 3067.7 ms; 37/40 sequences differed. Gate failed; no default/adoption/retune. Main seeds 20304270-20304289 CONSUMED; smoke 20304290 retired. Evidence ai-vault-scrabble/AI_Vault/experiments/M1471_results.md, M1471_summary.json.
2026-12-26 / OpenCode | M1472 CLOSED / INTEGRITY STOP / NO STRENGTH INFERENCE: Pareto candidate-pool panel control 40-game audit passed; candidate audit failed at games 28/29 with five decision/turn clock limit/validity errors under 2100ms ceiling. No paired summary or outcome analysis; main seeds 20304291-20304310 and smokes 20304311/20304312 remain INVOKED_RETIRED. Evidence ai-vault-scrabble/AI_Vault/experiments/M1472_closeout.md, M1472_main_candidate_audit.json.
2026-12-27 / OpenCode | M1473 SCREEN PASSED / CONFIRMATION REQUIRED / NO ADOPTION: On 20 fresh clusters (40 games/arm) vs Macondo Zig v1.0.8 go auto, Pareto score/leave/exposure candidate pool after exact front-peeling clock repair scored candidate 19-1-20 vs control 17-1-22; paired MP delta +0.0500 (95% CI [-0.1000,+0.2000]), mean spread delta +19.600 ([-18.550,+56.700]); both blind audits and source freeze passed (decision max Search 1989.431/752.803ms zero >2000ms; Macondo 2005.351/2023.476ms zero >2100ms); Search game-total 1099.4/1497.6ms; Macondo 18443.3/17932.3ms; 37/40 sequences differed. Screen gate true; CI crosses zero; no adoption/default change. Main seeds 20304313-20304332 CONSUMED; smoke 20304333 INVOKED_RETIRED. Clock fix diagnostic: archived M1472 overruns 2951/11480/3750ms reduced to 302.6/556.4/334.7ms. Evidence ai-vault-scrabble/AI_Vault/experiments/M1473_results.md, M1473_summary.json, M1473_development_diagnostic.json, M1473_development_preflight.json.
2026-12-27 / OpenCode | M1474 CONFIRMATION FAILED / NO ADVANCE / ROUTE CLOSED: On 60 fresh clusters (120 games/arm) vs Macondo Zig v1.0.8 go auto, Pareto score/leave/exposure candidate pool after exact front-peeling clock repair scored candidate 56-1-63 vs control 56-0-64; paired MP delta +0.0042 (95% CI [-0.1000,+0.1083]), mean spread delta -4.850 ([-23.883,+14.250]). Both 120-game arm audits and source freeze passed (Search max 2044.891/1987.284ms, 1 control >2000 but zero >2050/2100; Macondo max 2012.756/2009.709ms zero >2100); game-total Search 918.9/1290.5ms, Macondo 17783.3/17470.2ms; 118/120 sequences differed. Confirmation gate false; M1473 +0.0500 screen signal did not replicate; no adoption/default change; main seeds 20304334-20304393 CONSUMED, smoke 20304394 INVOKED_RETIRED. Evidence ai-vault-scrabble/AI_Vault/experiments/M1474_results.md, M1474_summary.json, audits, source freeze; reliability matrix/record pass.
2026-12-27 / OpenCode | M1475 CLOSED / GATE FAILED / NO ADVANCE: On 60 fresh clusters (120 games/arm) vs Macondo Zig v1.0.8 go auto, bagless-horizon endgame search on champion court scored candidate 44-0-76 vs control 48-0-72; paired MP delta -0.0333 (95% CI [-0.0833,+0.0167]), spread delta +0.192 ([-8.650,+7.992]). Both 120-game audits/freeze passed (Search max 1992.447/1988.053ms zero >2000; Macondo max 2006.717/2014.555ms zero >2100); game-total Search 1002.2/2616.1ms, Macondo 17650.8/17534.0ms; 71/120 game sequences differed; preflight 37/60 changed, max 1985.184ms zero >2000. Gate false; mechanism active and clock-clean; no adoption/default change; main seeds 20304395-20304454 CONSUMED, smoke 20304455 INVOKED_RETIRED; route closed on these seeds. Evidence ai-vault-scrabble/AI_Vault/experiments/M1475_results.md, M1475_summary.json, M1475_development_preflight.json, audits, source freeze; reliability matrix/record pass.
2026-12-27 / OpenCode | M1476 CLOSED / GATE FAILED / NO ADVANCE: On 100 fresh clusters (200 games/arm) vs Macondo Zig v1.0.8 go auto, depth-2 6x4 spread with static-equity inner evaluation scored candidate 71-0-129 vs control 86-1-113; paired MP delta -0.0775 (95% CI [-0.1650,+0.0100]), spread delta -4.680 ([-19.745,+10.310]). Both 200-game audits/freeze passed (Search max 1985.665/1994.783ms zero >2000; Macondo max 2010.420/2008.867ms zero >2100); Search game-total 947.3/2876.3ms; 193/200 sequences differed; preflight 17/60 changed max 1057.727ms. Gate false; no adoption/default change; main seeds 20304456-20304555 CONSUMED, smoke 20304556 INVOKED_RETIRED; depth-2 static-equity route closed on these seeds. Evidence ai-vault-scrabble/AI_Vault/experiments/M1476_results.md, M1476_summary.json, audits, freeze; reliability matrix/record pass.
2026-12-27 / OpenCode | M1477 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Strict score-gain guard diagnostic on 40 fresh local views, 8 paired native depth-1 replicates/view, 32 shared reference worlds: strict guard changed 35/320 decisions (10.94%), mean reference delta +0.0993 points/decision (view-cluster bootstrap 95% CI [-0.0974,+0.317]); all parity/legal/work checks passed, max wall 321.938ms. Gate required positive mean and CI lower >0; failed. No official seeds reserved, no engine/default change; route closed without retuning. Evidence ai-vault-scrabble/AI_Vault/experiments/M1477_strict_score_gain_guard_closeout.md, M1477_development_diagnostic.json.
2026-12-27 / OpenCode | M1478 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Conditional depth-2 6x4 spread search (bag<=14 or trailing) on 100 fresh local public roots from archived M1476 control turns, 4 paired static-equity terminal worlds/root: 17/100 action changes, conditional active 75/100; paired MP delta -0.0025 (95% CI [-0.025,+0.015]), spread delta +0.950 (CI [-1.44,+3.2575]); candidate max decision wall 1,075.5ms; clock passed. Gate failed; closed on this cohort without retuning, no official seeds/default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1478_conditional_depth2_local_diagnostic_closeout.md, M1478_development_diagnostic.json.
2026-12-27 / OpenCode | M1479 DIAGNOSTIC CLOSED / NO NEW POLICY OR SEED ROUTE: Retrospective postmortem of 200 audited M1476 control games (86-1-113, spread -13.725) replicated the M1464 deal/opening and bingo signature: phase net W/L bag31+ +40.29/-47.44, bag0 -11.36/-29.15; bingos>=50 per game W 2.80 vs 1.86, L 1.50 vs 2.88; native max-score regret mean 2.74 median 0 (W 2.38, L 3.03), 18/428 available 50+ plays missed; Search 0 exchanges/21 bag0 passes vs Macondo 14 exchanges; 170 low-max-score turns (bag>=7) in 109 games. No new causal policy or official seed reservation; EX-218 static exchange remains closed. Evidence ai-vault-scrabble/AI_Vault/experiments/M1479_retrospective_postmortem_closeout.md, M1479_postmortem.json.
2026-12-27 / OpenCode | M1480 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Majority-of-three independent depth-1 6x4 searches on 48 fresh local roots (3-ply Greedy prefixes) changed only 4/48 actions (agreement unanimous 36, two-same 10, distinct 2), below >=5 activation gate; paired static-equity terminal proxy (192 worlds) MP -0.00521 (95% CI [-0.03125,+0.01563]), spread -1.401 (CI [-7.375,+2.646]); candidate wall p95/max 410.6/1091.2 ms clock passed. Majority-ensemble route closed without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1480_majority_ensemble_closeout.md, M1480_development_diagnostic.json.
2026-12-27 / OpenCode | M1481 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Equal-work two-stage adaptive trial allocation (2 each all 6 -> top4 -> top2, 24 trials) on 48 fresh local roots changed only 3/48 actions (<8 gate); held-out 40-trial legacy reference delta -0.3558 (95% CI [-0.8629,0.0]); paired static-equity terminal proxy MP +0.00521 (CI [0,+0.01563]), spread -2.021; adaptive wall mean/max 81.6/206.7 ms clock passed. Route closed without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1481_ocba_adaptive_closeout.md, M1481_development_diagnostic.json.
2026-12-27 / OpenCode | M1482 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Root-level exchange selection (champion + top-3 keep-leave exchanges chosen on 4 discovery worlds, evaluated on 4 holdout worlds) on 48 fresh local roots changed 32/48 actions to exchanges; holdout MP +0.03906 (95% CI [-0.04167,+0.11979]), spread -2.854 (CI [-16.854,+11.094]); selection wall mean/max 1931/2639ms over clock. CI/clock gates failed; route closed without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1482_root_exchange_closeout.md, M1482_development_diagnostic.json.
2026-12-27 / OpenCode | M1483 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Fixed-alpha lower-tail CVaR25 vs EV depth-1 action selection on 48 fresh local roots (32 select / 32 independent heldout trials per candidate): 7/48 action changes; heldout mean legacy delta -0.378 (95% CI [-1.499,+0.574]), heldout CVaR25 delta -0.294 (CI [-1.747,+1.134]). Mean and CVaR gates failed; route closed without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1483_cvar_action_closeout.md, M1483_development_diagnostic.json.
2026-12-27 / OpenCode | BOUNDED RECONSIDERATION after M1479-M1483: discovery_tools triggers high (0 accepted in last 10, 9 consecutive no-advance, repeated closed candidate_width/depth2_search). External source check (Macondo PR #604/#625 leaf-endgame/enumeration, Bayesian inference 51.9% vs BestBot, transformer static evaluator ~57.65% vs HastyBot, Zeroberry CRN/sequential-halving claims) plus local evidence found no new seed-ready mechanism without owner resource/data authorization. Leaf endgame/bagless, Bayesian posterior, adaptive CRN allocation, pre-endgame/diversity, and learned evaluator routes rejected or deferred; no official seeds/default change. Memo docs/research/discovery/RECONSIDERATION_2026-12-27_M1479_M1483.md.
2026-12-27 / OpenCode | M1484 CLOSED / FEASIBILITY GATE FAILED / NO OFFICIAL SEEDS: T09 leaf-endgame enumeration on 20 fresh local bag1-3 roots; bag-emptying top-equity play, enumerate all hidden bag/opponent-rack splits with native outcome-bounded solver (200ms/split, 2000ms/root): 0/20 roots complete (median wall 1999.07ms, max 1999.54ms); bag3 roots had 48-92 splits and processed only 12-14, bag2 14-36 processed 11-16, bag1 6-8 processed all but completed 0-7. Route closed on current solver without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1484_leaf_endgame_enumeration_closeout.md, M1484_development_diagnostic.json.
2026-12-27 / OpenCode | M1485 CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS: Phase-conditioned static-equity softmax reply (top-8, T=6/4 by projected bag) inside champion depth-1 6x4 legacy rollout on 48 fresh local roots changed 9/48 actions; candidate wall mean/p95/max 299.2/572.9/1596.2 ms clock passed; paired static-equity terminal proxy MP -0.02083 (95% CI [-0.06250,+0.01042]), spread -2.182 (CI [-9.682,+4.677]). MP/CI gates failed; route closed without retuning, official seeds or default change. Evidence ai-vault-scrabble/AI_Vault/experiments/M1485_phase_softmax_reply_closeout.md, M1485_development_diagnostic.json.
2026-12-27 / OpenCode | POST-ASTRA HANDOFF OPENING GEOMETRY: Ran pending opening_geometry.py --horizon after 36 discovery tests passed (sha08665397cb8d; 67 switches, 268 paired donors, 9,978 own evals <=18,760, zero missing/pass mass). /800 means: opponent static-score saved 0.7325, static-equity saved 0.6468, own next static-equity +0.0476, net +0.6944. No identity/physical/pairing/scope failure; archived donor-probe result, not match strength. Then preregistered and ran independent greedy-continuation check on 60 fresh local deals (41 switches, 164 paired donors, 8,272 evals): opponent greedy score saved +0.2000, own next greedy -0.2781, net -0.0781 (descriptive SE 0.2306); preregistered gate failed, so stop defense-only opening-geometry work without retuning, engine/default change, official seeds, or strength claim. Docs: docs/research/discovery/OPENING_GEOMETRY_HORIZON_2026-12-27.md, OPENING_GEOMETRY_INDEPENDENT_2026-12-27.md, OPENING_GEOMETRY_INDEPENDENT_RESULT_2026-12-27.md.
2026-12-27 / OpenCode | LEAVE-ONE CLOSE ALTERNATIVES CLOSED / NO OFFICIAL SEEDS: Fixed 18 close unchosen M1476 leave-one roots from boundary_kernel; highest-equity eligible alternative vs recorded action on 4 paired public worlds/root (72 worlds) under static-equity and greedy max-score continuations. Alt-minus-chosen terminal MP -0.0903 (95% CI [-0.2222,+0.0139]), spread -4.722 under static; MP -0.0347 (CI [-0.1944,+0.1042]), spread -0.903 under greedy. Both point estimates negative/CI cross zero; preregistered positive gate false; close leave-one lead without retuning or engine/default change. Evidence docs/research/discovery/LEAVE_ONE_CONTINUATION_RESULT_2026-12-27.md.
2026-12-27 / OpenCode | VETO-TRIGGERED REFINEMENT CLOSED / NO OFFICIAL SEEDS: Exact finite-model diagnostic on all 213 M1476 bag1-6 Search plays (archive sha 08665397cb8d; 5,568 native reply checks): current 4-trial guarded loss mean 0.565642 vs veto-triggered fresh-16 0.484920 (aggregate improvement 0.080723/root), always-16 0.295777, constrained-4 0.564019, veto trigger 0.290771. Root directions 21 improved / 69 worsened / 123 equal; preregistered gate required no more worsened than improved and failed despite aggregate gain. Close route without retuning/official seeds/engine change. Evidence docs/research/discovery/SELECTIVE_REFINEMENT_RESULT_2026-12-27.md.
2026-12-27 / OpenCode | M1486 CLOSED / COMPONENT GATE FAILED / NO OFFICIAL SEEDS: Frozen M1373 candidate zero-shot WDL validation on 2,212 eligible M1476 Macondo post-action states (200 games; 200 last-search skipped; owner errors 0; model hash 5b6e4485...; input turns sha 08665397cb8d): logloss 0.5451, accuracy 0.7319, Brier 0.3500; class loss/draw/win 1236/10/966; constant prior logloss 0.7114/Brier 0.4970. Logloss/accuracy passed but preregistered Brier<0.22 failed; no retraining/engine/default/seeds.
