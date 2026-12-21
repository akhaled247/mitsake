# M1083 MAGPIE feasibility closeout

**Decision:** retain the local adapter as a feasibility harness; do not claim strength or change champion defaults. The sparse 20-game local win table remains feasibility-only. M1038 remains untouched and held.

Pinned MAGPIE v0.2.0 (official Windows release SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`; source tag commit `ee66d1627a30082281916c3d7d90c05f67689d8f`) completed one fresh seat-swapped NWL23 pair on seed 20301638. Champion won with MAGPIE in seat 1, MAGPIE won with MAGPIE in seat 0: 1-1, two playouts, no forfeits. This sample supports no competitive inference.

The independent audit of `M1083_magpie_progress.jsonl` passed 49/49 persisted public turns, including action legality and game-state continuity; it found zero hidden-state fields, 25 MAGPIE turns, three finished empty-bag exact searches, ten through-tile plays and four blank plays. Nonempty-bag search used MAGPIE's native random unseen-rack simulation. Only a public uniquely deduced rack was supplied at bag count zero. A reachable pass was also verified in seedless preflight. Summary and independent audit succeeded; seed 20301638 is CONSUMED.

Both engines had the same 60,000 ms per-side cumulative decision-wall cap. Actual charged MAGPIE/champion wall was 10,939.175/1,780.959 ms and 7,197.242/876.148 ms (totals 18,136.417/2,657.107 ms); resident setup was logged separately. Thus the clock limit and accounting boundary were matched, but actual time use was not. No fairness or strength conclusion is drawn from this pair.

Artifacts: `M1083_magpie_feasibility_preregistration.md`, `M1083_magpie_seedless_preflight.json`, `M1083_magpie_summary.json`, `M1083_magpie_progress.jsonl`, and adapter `mitsake/scripts/m1083_magpie_feasibility.py`. Adapter SHA-256: `af9ec725b464ca85af93a1bce6673c135f6ebfb325aca704d0fa6fa82f6bb551`. Focused adapter tests: 5 passed; Python compilation passed. No Quackle fallback was needed.

**Next:** use this route only for a prospectively registered, adequately powered comparison after pinning a credible MAGPIE win table and defining a fair resource budget; retain the current champion as primary control. Do not reuse this seed or infer strength from M1083.
