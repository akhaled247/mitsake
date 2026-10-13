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
| EX-014 | HY-015 root playout spread on the one-ply value | Not run. Design: 40 vs heuristic, seed 20261010, paired `legacy` vs `root_playout_spread` | Preregistered only. No match. Default stays `legacy` | `EX-014_root_playout_spread_preregistration.md` |

Controlled variables in EX-001 and EX-002: same lexicon, same endgame mode, same engine, starting seat alternates, each game has its own seed. The agents differ only in how they rank plays. When no play exists they share the exchange fallback, except `random`, which never reaches that fallback while a play exists.

No experiment has used Quackle, Macondo, BestBot, or CSW24.
