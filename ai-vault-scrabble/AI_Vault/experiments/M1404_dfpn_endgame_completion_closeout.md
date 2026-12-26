# M1404 closeout — DFPN did not improve bounded proof coverage

**Verdict: no advance.** On 300 fresh M1122-style local games, 53 first bag-empty states met the combined-rack limit of 10. With the same 100 ms cap, alpha-beta completed 20/53 (37.7%) and DFPN completed 18/53 (34.0%), a paired completion-rate difference of −0.0377. All 18 positions completed by both solvers agreed on W/D/L. Neither solver exceeded the cap tolerance. The registered DFPN improvement gate (+0.15) failed.

DFPN's completed calls had lower median nodes only as a non-comparable algorithm-specific count (124 vs 40, DFPN vs alpha-beta) and median elapsed time 16.25 vs 8.94 ms; p95 was 58.81 vs 63.25 ms. No exact-label correction or strength conclusion follows. No engine source or default changed.

The run wrote all 300 per-game rows, then the runner's aggregation raised a post-run `KeyError`. The deterministic analyzer summarized the preserved frozen rows; no game or solver call was repeated. Seeds 140410001–140410300 were used only for this local screen; smoke used the disjoint excluded sequence beginning 140419999. All data stayed local.

Evidence: `M1404_results.json`, `M1404_main_progress.jsonl`, `M1404_smoke.json`, `M1404_source_freeze03.json`, and `mitsake/scripts/m1404_analyze.py`.
