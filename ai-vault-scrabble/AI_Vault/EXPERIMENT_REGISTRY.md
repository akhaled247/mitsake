# Experiment registry

| ID | Hypothesis | Sample | Result | Record |
| --- | --- | --- | --- | --- |
| EX-182 | rust union + candidates=12 vs simming | Confirm 10 @ `20263411+` | **ambiguous** **+15.3** (95% CI **−58.7** to **+89.3**) | `EX-182_confirm_results.md` |
| EX-181 | rust union + ms 1800 vs simming | SC-RUN `20263401+` | **ambiguous** **−5.25** | `EX-181_scrun_results.md` |
| EX-180 | rust union confirm retry vs simming | Confirm 10 @ `20263391+` | **ambiguous** **+6.7** (95% CI **−47.9** to **+61.3**) | `EX-180_confirm_results.md` |
| EX-179 | union + trials=12 SC-RUN vs simming | SC-RUN `20263361+` | **ambiguous** **−16.5** (do not promote) | `EX-179_union_trials12_scrun_results.md` |
| EX-178 | rust union depth-2 vs simming | SC-RUN/confirm/main `20263351+` / `20263371+` | confirm **+21.9** ambiguous; main **−18.2** ambiguous | `EX-178_rust_union_*_results.md` |
| EX-174 | union + trials=6 probe (M-56) | SC-RUN `20263341+` | **crushed** **−54.8** (probe only) | `EX-174_nwl23_simming_union_trials6_probe_results.md` |
| EX-173 | backup confirm EX-165 ms 1800 vs simming | Confirm 10 @ `20263331+` | **ambiguous** **−14.1** (95% CI **−92.2** to **+64.0**) | `EX-173_nwl23_simming_union_ms1800_confirm_results.md` |
| EX-172 | EX-171 main 20g (ambiguous branch) | Main 20 @ `20263311+` | **ambiguous** **−31.6** (95% CI **−87.7** to **+24.6**) | `EX-172_nwl23_simming_union_trials8_main_results.md` |
| EX-171 | confirm EX-166 trials=8 vs simming | Confirm 10 @ `20263301+` | **ambiguous** **−20.2** (95% CI **−82.9** to **+42.5**) | `EX-171_nwl23_simming_union_trials8_confirm_results.md` |
| EX-170 | union + trials=6 vs simming | SC-RUN `20263281+` | **crushed** **−66.3** (SC-RUN only) | `EX-170_nwl23_simming_union_trials6_results.md` |
| EX-169 | depth-1 union vs simming | SC-RUN `20263271+` | **crushed** **−70.5** | `EX-169_nwl23_simming_union_depth1_results.md` |
| EX-168 | union + ms 1500 vs simming | SC-RUN `20263261+` | **crushed** **−65.0** (SC-RUN only) | `EX-168_nwl23_simming_union_ms1500_results.md` |
| EX-167 | union + candidates=12 vs simming | Prefix 10 @ `20263251+` | **ambiguous** **−23.6** | `EX-167_nwl23_simming_union_cand12_results.md` |
| EX-166 | union + trials=8 vs simming | Prefix 10 @ `20263241+` | **ambiguous** **−11.9** (long-8 lead) | `EX-166_nwl23_simming_union_trials8_results.md` |
| EX-165 | union + ms 1800 vs simming | Prefix 10 @ `20263231+` | **ambiguous** **−35.8** | `EX-165_nwl23_simming_union_ms1800_results.md` |
| EX-164 | depth-1 + level5_mix package vs simming | SC-RUN `20263221+` | **crushed** **−71.8** | `EX-164_nwl23_simming_level5_mix_package_results.md` |
| EX-163 | confirm EX-162 union court vs simming | SC-RUN `20263211+` | **crushed** **−78.3** | `EX-163_nwl23_simming_union_confirm_results.md` |
| EX-162 | rung 13 union pool vs simming | Prefix 10 @ `20263201+` | **ambiguous** **−37.1** | `EX-162_nwl23_simming_union_pool_results.md` |
| EX-161 | level5_mix vs simming | — | **HALTED** (depth-2) | `EX-161_nwl23_simming_level5_mix_preregistration.md` |
| EX-160 | rung 13 improve trials=8 vs simming | SC-RUN 4 @ `20263181+` | **crushed** **−50.3** | `EX-160_nwl23_simming_trials8_results.md` |
| EX-159 | rung 13 improve ms cap 1800 vs simming | SC-RUN 4 @ `20263171+` | **crushed** **−59.5** (prefix STOP) | `EX-159_nwl23_simming_ms_cap_results.md` |
| EX-153 | NWL23 rung 13 `macondo-simming`, EX-151 court | Prefix 10 @ `20263111+` | **crushed** **−72.2** | `EX-153_nwl23_simming_ladder_results.md` |
| EX-152 | EX-151 court confirm | 10 @ `20263101+` | **significant_win** **+82.8** | `EX-152_nwl23_level5_depth2_cand8_confirm_results.md` |
| EX-151 | depth-2 + candidates=8 vs level5-prob | Prefix 10 @ `20263091+` | **significant_win** **+58.7** | `EX-151_nwl23_level5_depth2_cand8_results.md` |
| EX-150 | NWL23 `level5_mix` reply rollout | 4g probe @ `20263081+` | **ambiguous** +40.8 (4g) | `EX-150_nwl23_level5_reply_mix_results.md` |
| EX-149 | EX-148 main 20g depth-2 | Main 20 @ `20263061+` | **ambiguous** **−6.3** | `EX-149_nwl23_level5_depth2_main_results.md` |
| EX-148 | NWL23 rung 12 depth-2 court (no floor) vs level5-prob | Prefix 10 @ `20263051+` | **ambiguous** **+60.1** | `EX-148_nwl23_level5_depth2_results.md` |
| EX-147 | NWL23 static CGP parity vs Macondo gen on level-5 loss positions | 8 positions, 2 loss seeds | **PASS** L1 gate | `EX-147_nwl23_cgp_parity_audit_results.md`, `bench-external/EX-147_*` |
| EX-143 | NWL23 rung 12 `equity_score_union` main 20g, equity-static court | Main 20 @ `20262961+` | **ambiguous** mean **+23.9**, CI lower **−11.8** | `EX-143_nwl23_level5_union_results.md`, `bench-external/EX-143_*` |
| EX-144 | NWL23 rung 12 `search_candidates=8`, equity-static court | Prefix 10 @ `20262981+` | **ambiguous** mean **+48.9**, CI lower **−12.1** | `EX-144_nwl23_level5_candidates8_results.md`, `bench-external/EX-144_*` |
| EX-145 | NWL23 rung 12 `search_candidates=8` main 20g | Main 20 @ `20262991+` | **ambiguous** mean **+31.2** | `EX-145_nwl23_level5_candidates8_main_results.md`, `bench-external/EX-145_*` |
| EX-146 | NWL23 rung 12 level-5 court amend (union+k=8) | Main 20 @ `20263011+` | **ambiguous** mean **+3.2** | `EX-146_nwl23_level5_court_amend_results.md`, `bench-external/EX-146_*` |
| EX-125 | NWL23 formal rung 2 `macondo-no-leave`, equity-static court | Prefix 10 @ `20262771+` | **ambiguous** mean **+45.5**, CI lower **−6.6** | `EX-125_nwl23_no_leave_ladder_results.md`, `bench-external/EX-125_*` |
| EX-126 | Rung 2 confirm, same court | Prefix 10 @ `20262781+` | **significant_win** mean **+103.5**, CI lower **+41.8** | `EX-126_nwl23_no_leave_confirm_results.md`, `bench-external/EX-126_*` |
| EX-051 | S4 ladder rung 2 `macondo-no-leave` (CGP bot helper) | Prefix 10 @ `20261941+` | **significant_win** mean **+61.6** (ladder probe; D-S4-ORACLE-NL) | `EX-051_macondo_no_leave_results.md`, `bench-external/EX-051_*` |
| EX-049 | Macondo confirmation (S3-MAC) | 40 @ `20261901+` | **PASS** mean **+47.0**, CI lower **+21.0** (D-049) | `EX-049_macondo_confirm_results.md`, `bench-external/EX-049_*` |
| EX-048 | OSS remeasure rust champion vs Macondo HASTY | Prefix 10 + main 20 | **PASS** mean spread **+11.5** / **+24.1** (D-048) | `EX-048_oss_baseline_rust_results.md`, `bench-external/EX-048_*` |
| EX-047 | HY-047 depth-2 @ 1200 ms cap vs depth-1 @ 2500 ms | Profile pass; probe STOP | **STOP_AT_RUNTIME_GATE** (D-047). Conservative **2089 s** | `EX-047_depth2_cap_rust_probe_results.md` |
| EX-045 | HY-045 depth-2 vs depth-1 on rust path | Profile pass; probe 4+4 @ 20261761; prefix/main not run | **STOP_AT_RUNTIME_GATE** (D-045). Conservative est. 3157 s > 1200 s | `EX-045_depth2_rust_probe_results.md`, `EX-045_depth2_rust_probe_20261761_4games.json` |
| EX-044 | HY-044 simulation budget vs champion 6×4 | Probe 4+4 @ 20261721; prefix/main not run | **STOP_AT_RUNTIME_GATE** (D-044). Conservative est. 5606 s > 1200 s | `EX-044_simulation_budget_results.md`, `EX-044_simulation_budget_probe_20261721_4games.json` |
| EX-043 | SC-2 Macondo CGP bot-format fix | Compat 3 + prefix 10 @ 20261711–20261720 | **REJECT.** Mean spread −4.9. Protocol gate pass. Main not run | `EX-043_macondo_cgp_protocol_results.md`, `bench-external/EX-043_macondo_prefix_20261711_10games.json` |
| EX-042 | SC-2 vs Macondo HASTY (CGP oracle) | Prefix 10 @ 20261681–20261690, enable1 | **REJECT.** Mean spread −3.6 (unfair CGP). Main not run | `EX-042_oss_macondo_results.md`, `bench-external/EX-042_macondo_prefix_20261681_10games.json` |
| EX-036 | HY-036 equity reply on held-out panel | Prefix 10 @ 20261641–20261650, native | **REJECT** (D-036). Paired Δspread −25.8. Prefix gate fail. Main not run | `EX-036_reply_model_results.md` |
| EX-035 | Frozen score filter on held-out positions | Seeds 20261640–20261649, 10 games, native | **INCONCLUSIVE.** Filtered mean −0.112, CI −0.444 to 0.118. No adoption (D-035) | `EX-035_score_filter_results.md` |
| EX-034 | HY-035 offline override diagnosis | Stored EX-033 primary rows, 10 games, no replay | **SPREAD.** Disagreement mean −1.654. Exploratory score filter not confirmed. No adoption (D-034) | `EX-034_override_diagnosis_results.md` |
| EX-033 | HY-034 one-ply margin, 10-game main | Seeds 20261612–20261621, native, heuristic trajectory | **SINGLE_STAGE_SIGNAL.** Overall −0.944, CI −1.673 to −0.326. Late harm. Opening underpowered. No adoption (D-033) | `EX-033_stage_margin_results.md` |
| EX-032 | HY-033 same one-ply margin, heuristic-only trajectory | Pilot seeds 20261510–20261511, native. Main 16 not started | **STOPPED_AT_RUNTIME_GATE.** Wall 106.588 s. Projection 1279.06 s. No adoption (D-032) | `EX-032_stage_margin_results.md` |
| EX-031 | HY-032 stage-dependent one-ply margin of search vs heuristic | Pilot 2 games, seeds 20261431–20261432, native. Main not started | **STOPPED_AT_RUNTIME_GATE.** Pilot 134.297 s. Projection 1611.56 s. No adoption (D-031). Margins not used | `EX-031_stage_margin_results.md` |
| EX-030 | HY-031 two-trial budget on the same racks | Same replay. Primary trials 0–1, six candidates | **SIGNAL.** Notation changes 56/109 (0.514). Override gap 0.266. No adoption (D-030) | `EX-030_reduced_budget_results.md` |
| EX-029 | HY-030 full rank order, independent vs shared racks | EX-021 replay, 109 rollout decisions, native | **RANK_SHIFT.** Order changed 96/109 (0.881). Mean Spearman 0.432. Winner checksum 60. No adoption (D-029) | `EX-029_rank_shift_results.md` |
| EX-028 | HY-029 reply-penalty calibration on EX-021 positions | 37 search-to-move overrides, no SearchAgent, no match | **INCONCLUSIVE.** Spearman 0.0084, cluster CI −0.171 to 0.256. Wall 22.42 s. No adoption (D-028) | `EX-028_reply_calibration_results.md` |
| EX-027 | Isolated shared racks vs independent samples | Prefix only, 4+4, seed 20261310, native, 6×4 | **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT**. 37.16 + 48.73 s. ×10 = 859 s. CV 0.455, conservative **1250.1 s > 1200 s**. No 40-game match. No strength estimate (D-027) | `EX-027_isolated_shared_rack_results.md` |
| EX-026 | Decision-component replay of EX-021 | 4 games, seed 20261120, native, no match | **Exact replay.** Override 65/109. Reply term explains 37/37 shared-rack overrides. Shared racks also change rankings (rate 0.596 to 0.413). No adoption (D-026) | `EX-026_decision_component_replay_results.md` |
| EX-025 | Full equity reply, 1 trial | 40 games, seed 20261260 | **No adoption.** Mean −36.3, CI lower −63.2, wall 1438 s (D-025). EX-024 not started | `EX-025_one_trial_equity_reply_results.md` |
| EX-023 | Equity reply flip | Full prefix too slow. Narrow 40 games, seed 20261221 | **No adoption.** Mean −23.6, CI lower −48.4, wall 1525 s (D-025) | `EX-023_equity_reply_flip_results.md` |
| EX-022 | Equity lead floor `T=9.55` | 40 vs heuristic, seed 20261160, native | **No adoption.** Mean spread −0.675, CI −31.28 to +29.93. Combined wall 1339.8 s (D-024) | `EX-022_equity_lead_floor_results.md` |
| EX-021 | Disagreement audit, search vs equity vs heuristic | 4 games, seed 20261120, native | **Branch 1.** Override rate 0.596. Heuristic move always inside top 6. No match | `EX-021_disagreement_audit_results.md` |
| EX-020 | Match-prefix timing for the same depth-2 config | 4 vs heuristic, seed 20261050, both arms | **Prefix fail.** 51.62 + 98.91 s; ×10 = 1505 s > 1200 s. No 40-game match (D-023) | `EX-020_timing_probe_results.md`, `EX-020_timing_probe_depth*_2026-10-13.json` |
| EX-019 | HY-016 depth-2 strength | 40 vs heuristic, seed 20261010, native, depth 1 vs depth 2 cap 2500 | **Invalid.** Combined wall 1361 s > 1200 s. No adoption (D-022). Control matches EX-014 spreads | `EX-019_depth2_strength_results.md`, `EX-019_search_vs_heuristic_depth*_2026-10-13.json` |
| EX-018 | HY-019 best-play generator | Same three fixtures as EX-017; parity tests; profile gates | **Profile pass.** Native ratio 1.025; ~1016 s estimate. No match (scope). D-020 | `EX-018_best_play_results.md`, `EX-018_best_play_profile.md` |
| EX-017 | HY-016 bounded depth-2 rollout | 6×4, cap 2500 ms, legacy, no CRN/isolated. Profile only | **No match.** Native wall ratio 3.878 > 2.05. Runtime estimate ~2448 s > 1200 s. D-019 keeps depth 1 | `EX-017_depth2_bounded_rollout_profile.md`, `EX-017_depth2_bounded_rollout_results.md` |
| EX-016 | HY-018 isolated decision-local CRN | 40 vs heuristic, seed 20261010, isolated control vs isolated CRN, native | **Reject.** Paired mean −2.25, 95% CI −35.0 to +30.5, 39/40 Δ≠0; combined wall exceeded prereg ceiling. Defaults stay false | `EX-016_isolated_crn_results.md`, `EX-016_search_vs_heuristic_isolated_*_2026-10-13.json` |
| EX-015 | HY-018 paired opponent-rack samples across root candidates | 40 vs heuristic, seed 20261010, paired false vs true, native, legacy rollout | Inconclusive. Paired mean +29.95, 95% CI −13.4 to +73.3, 40/40 games changed spread; wall ratio 1.114. Default stays false | `EX-015_paired_trial_samples_results.md`, `EX-015_search_vs_heuristic_*_2026-10-13.json` |
| EX-014 | HY-015 root playout spread on the one-ply value | 40 vs heuristic, seed 20261010, paired `legacy` vs `root_playout_spread`, native, exact endgame on | Inconclusive. Paired mean +0.10, 95% CI −0.096 to +0.296, 1/40 games changed. Default stays `legacy` | `EX-014_root_playout_spread_results.md` |
| EX-013 | HY-014 equity rollout on max_score reply | 40 vs heuristic, seed 20261010, paired legacy vs equity_minus_reply_score | Inconclusive; Δspread +2.13, 18/40 wins, 3/40 games changed; default stays legacy | `EX-013_rollout_equity_utility_*.md`, `EX-013_search_vs_heuristic_*_2026-10-11.json` |
| EX-012 | HY-013 equity opponent reply | 40 vs heuristic, seed 20261010, paired max_score vs max_equity | Inconclusive; Δspread +10.15, 18/40 wins; default stays max_score | `EX-012_equity_opponent_reply_*.md`, `EX-012_search_vs_heuristic_*_2026-10-10.json` |
| EX-011 | HY-012 exact endgame in search | 20 vs greedy, seed 20261010, paired control | Inconclusive (+0.025 score-rate); spread −2.45→−0.30 | `EX-011_search_exact_endgame_results.md`, `EX-011_search_vs_greedy_*_2026-10-10.json` |
| EX-010 | Native in full `SearchAgent` | 2 positions, 5×4, seed 0; crowded 5× repeat | Crowded ~15× wall; same moves/totals; opening ~9.5× after warmup | `EX-010_native_full_search_validation.md`, `search_benchmark_suite_session7_*_2026-10-10.json` |
| EX-009 | Trie edges + rack array | 2 positions, 5×4, seed 0 | Crowded 3.77→3.44 s; same moves | `EX-009_trie_walk_hotpath.md`, `search_benchmark_suite_session5_after_EX009_2026-10-10.json` |
| EX-008 | Native max-score movegen | Crowded reply microbench 20×5 | Parity pass; ~25× per-call speedup (e2e PyO3) | `EX-008_native_movegen_results.md` |
| EX-007 | Max reply score (no reply list) | 2 positions, 5×4, seed 0 | Crowded −29% wall; same moves; 5.6 reply/s | `EX-007_incremental_max_reply_score.md`, `search_benchmark_suite_session4_*_2026-10-10.json` |
| EX-006 | Board gen context cache | 2 positions, 5×4, seed 0 | 15/21 context hits; no ≥5% wall-time gain | `EX-006_board_gen_context_cache.md`, `search_benchmark_suite_session3_*_2026-10-10.json` |
| EX-005 | Greedy vs search suite | 2 positions, 5×4 | Same word opening, diff square; not strength | `search_benchmark_suite.json`, `search_benchmark_notes.md` |
| EX-004 | cProfile analyze opening | 5×4, before/after D-008 | Choose 4.79→4.84 s CLI; agent-only 1.94→1.40 s; 14.3 reply gens/s | `profile_analyze_opening_interpretation.md` |
| EX-003 | Search smoke | 1 position, seed 7, 5×4 | 1.938 s, `H8 PIBAL 20`. Not a match | `experiments/search_probe.json` |
| EX-002 | HY-002 | 20 games, seed 20261011, ENABLE, alternate start | Greedy won 20/20, spread +403 | `experiments/HY-002.json` |
| EX-001 | HY-001 | 30 games, seed 20261010, ENABLE, alternate start | Inconclusive. Score-rate 0.55, interval 0.372–0.728, spread −3.7 | `experiments/HY-001.json` |
| EX-000 | Timing only | 1 game, seed 2 | 2.42 s, 23 turns. Not a result | `BASELINE_RESULTS.md` |

Controlled variables in EX-001 and EX-002: same lexicon, same endgame mode, same engine, starting seat alternates, each game has its own seed. The agents differ only in how they rank plays. When no play exists they share the exchange fallback, except `random`, which never reaches that fallback while a play exists.

Macondo used as external opponent only (EX-042, EX-043); no Quackle, BestBot, or CSW24 match panels yet.
