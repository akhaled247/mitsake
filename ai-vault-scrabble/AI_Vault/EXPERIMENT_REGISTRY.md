# Experiment registry

| ID | Hypothesis | Sample | Result | Record |
| --- | --- | --- | --- | --- |
| EX-000 | Timing only | 1 game, seed 2 | 2.42 s, 23 turns. Not a result | `BASELINE_RESULTS.md` |
| EX-001 | HY-001 | 30 games, seed 20261010, ENABLE, alternate start | Inconclusive. Score-rate 0.55, interval 0.372–0.728, spread −3.7 | `experiments/HY-001.json` |
| EX-002 | HY-002 | 20 games, seed 20261011, ENABLE, alternate start | Greedy won 20/20, spread +403 | `experiments/HY-002.json` |
| EX-003 | Search smoke | 1 position, seed 7, 5×4 | 1.938 s, `H8 PIBAL 20`. Not a match | `experiments/search_probe.json` |
| EX-004 | cProfile analyze opening | 5×4, before/after D-008 | Choose 4.79→4.84 s CLI; agent-only 1.94→1.40 s; 14.3 reply gens/s | `profile_analyze_opening_interpretation.md` |
| EX-005 | Greedy vs search suite | 2 positions, 5×4 | Same word opening, diff square; not strength | `search_benchmark_suite.json`, `search_benchmark_notes.md` |
| EX-006 | Board gen context cache | 2 positions, 5×4, seed 0 | 15/21 context hits; no ≥5% wall-time gain | `EX-006_board_gen_context_cache.md`, `search_benchmark_suite_session3_*_2026-10-10.json` |
| EX-007 | Max reply score (no reply list) | 2 positions, 5×4, seed 0 | Crowded −29% wall; same moves; 5.6 reply/s | `EX-007_incremental_max_reply_score.md`, `search_benchmark_suite_session4_*_2026-10-10.json` |
| EX-008 | Native max-score movegen | Crowded reply microbench 20×5 | Parity pass; ~25× per-call speedup (e2e PyO3) | `EX-008_native_movegen_results.md` |
| EX-009 | Trie edges + rack array | 2 positions, 5×4, seed 0 | Crowded 3.77→3.44 s; same moves | `EX-009_trie_walk_hotpath.md`, `search_benchmark_suite_session5_after_EX009_2026-10-10.json` |
| EX-010 | Native in full `SearchAgent` | 2 positions, 5×4, seed 0; crowded 5× repeat | Crowded ~15× wall; same moves/totals; opening ~9.5× after warmup | `EX-010_native_full_search_validation.md`, `search_benchmark_suite_session7_*_2026-10-10.json` |
| EX-011 | HY-012 exact endgame in search | 20 vs greedy, seed 20261010, paired control | Inconclusive (+0.025 score-rate); spread −2.45→−0.30 | `EX-011_search_exact_endgame_results.md`, `EX-011_search_vs_greedy_*_2026-10-10.json` |
| EX-012 | HY-013 equity opponent reply | 40 vs heuristic, seed 20261010, paired max_score vs max_equity | Inconclusive; Δspread +10.15, 18/40 wins; default stays max_score | `EX-012_equity_opponent_reply_*.md`, `EX-012_search_vs_heuristic_*_2026-10-10.json` |
| EX-013 | HY-014 equity rollout on max_score reply | 40 vs heuristic, seed 20261010, paired legacy vs equity_minus_reply_score | Inconclusive; Δspread +2.13, 18/40 wins, 3/40 games changed; default stays legacy | `EX-013_rollout_equity_utility_*.md`, `EX-013_search_vs_heuristic_*_2026-10-11.json` |
| EX-014 | HY-015 root playout spread on the one-ply value | 40 vs heuristic, seed 20261010, paired `legacy` vs `root_playout_spread`, native, exact endgame on | Inconclusive. Paired mean +0.10, 95% CI −0.096 to +0.296, 1/40 games changed. Default stays `legacy` | `EX-014_root_playout_spread_results.md` |
| EX-015 | HY-018 paired opponent-rack samples across root candidates | 40 vs heuristic, seed 20261010, paired false vs true, native, legacy rollout | Inconclusive. Paired mean +29.95, 95% CI −13.4 to +73.3, 40/40 games changed spread; wall ratio 1.114. Default stays false | `EX-015_paired_trial_samples_results.md`, `EX-015_search_vs_heuristic_*_2026-10-13.json` |
| EX-016 | HY-018 isolated decision-local CRN | 40 vs heuristic, seed 20261010, isolated control vs isolated CRN, native | **Reject.** Paired mean −2.25, 95% CI −35.0 to +30.5, 39/40 Δ≠0; combined wall exceeded prereg ceiling. Defaults stay false | `EX-016_isolated_crn_results.md`, `EX-016_search_vs_heuristic_isolated_*_2026-10-13.json` |
| EX-017 | HY-016 bounded depth-2 rollout | 6×4, cap 2500 ms, legacy, no CRN/isolated. Profile only | **No match.** Native wall ratio 3.878 > 2.05. Runtime estimate ~2448 s > 1200 s. D-019 keeps depth 1 | `EX-017_depth2_bounded_rollout_profile.md`, `EX-017_depth2_bounded_rollout_results.md` |
| EX-018 | HY-019 best-play generator | Same three fixtures as EX-017; parity tests; profile gates | **Profile pass.** Native ratio 1.025; ~1016 s estimate. No match (scope). D-020 | `EX-018_best_play_results.md`, `EX-018_best_play_profile.md` |
| EX-019 | HY-016 depth-2 strength | 40 vs heuristic, seed 20261010, native, depth 1 vs depth 2 cap 2500 | **Invalid.** Combined wall 1361 s > 1200 s. No adoption (D-022). Control matches EX-014 spreads | `EX-019_depth2_strength_results.md`, `EX-019_search_vs_heuristic_depth*_2026-10-13.json` |
| EX-020 | Match-prefix timing for the same depth-2 config | 4 vs heuristic, seed 20261050, both arms | **Prefix fail.** 51.62 + 98.91 s; ×10 = 1505 s > 1200 s. No 40-game match (D-023) | `EX-020_timing_probe_results.md`, `EX-020_timing_probe_depth*_2026-10-13.json` |
| EX-021 | Disagreement audit, search vs equity vs heuristic | 4 games, seed 20261120, native | **Branch 1.** Override rate 0.596. Heuristic move always inside top 6. No match | `EX-021_disagreement_audit_results.md` |
| EX-022 | Equity lead floor `T=9.55` | 40 vs heuristic, seed 20261160, native | **No adoption.** Mean spread −0.675, CI −31.28 to +29.93. Combined wall 1339.8 s (D-024) | `EX-022_equity_lead_floor_results.md` |
| EX-023 | Equity reply flip | Full prefix too slow. Narrow 40 games, seed 20261221 | **No adoption.** Mean −23.6, CI lower −48.4, wall 1525 s (D-025) | `EX-023_equity_reply_flip_results.md` |
| EX-025 | Full equity reply, 1 trial | 40 games, seed 20261260 | **No adoption.** Mean −36.3, CI lower −63.2, wall 1438 s (D-025). EX-024 not started | `EX-025_one_trial_equity_reply_results.md` |
| EX-026 | Decision-component replay of EX-021 | 4 games, seed 20261120, native, no match | **Exact replay.** Override 65/109. Reply term explains 37/37 shared-rack overrides. Shared racks also change rankings (rate 0.596 to 0.413). No adoption (D-026) | `EX-026_decision_component_replay_results.md` |
| EX-027 | Isolated shared racks vs independent samples | Prefix only, 4+4, seed 20261310, native, 6×4 | **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT**. 37.16 + 48.73 s. ×10 = 859 s. CV 0.455, conservative **1250.1 s > 1200 s**. No 40-game match. No strength estimate (D-027) | `EX-027_isolated_shared_rack_results.md` |
| EX-028 | HY-029 reply-penalty calibration on EX-021 positions | 37 search-to-move overrides, no SearchAgent, no match | **INCONCLUSIVE.** Spearman 0.0084, cluster CI −0.171 to 0.256. Wall 22.42 s. No adoption (D-028) | `EX-028_reply_calibration_results.md` |
| EX-029 | HY-030 full rank order, independent vs shared racks | EX-021 replay, 109 rollout decisions, native | **RANK_SHIFT.** Order changed 96/109 (0.881). Mean Spearman 0.432. Winner checksum 60. No adoption (D-029) | `EX-029_rank_shift_results.md` |
| EX-030 | HY-031 two-trial budget on the same racks | Same replay. Primary trials 0–1, six candidates | **SIGNAL.** Notation changes 56/109 (0.514). Override gap 0.266. No adoption (D-030) | `EX-030_reduced_budget_results.md` |

Controlled variables in EX-001 and EX-002: same lexicon, same endgame mode, same engine, starting seat alternates, each game has its own seed. The agents differ only in how they rank plays. When no play exists they share the exchange fallback, except `random`, which never reaches that fallback while a play exists.

No experiment has used Quackle, Macondo, BestBot, or CSW24.
