# M1253 current-default baseline vs Macondo Zig v1.0.8

- Integrity: passed for 80 complete games / 40 seat-swapped clusters; 1,950 completed decisions replayed, zero integrity errors.
- Setup: NWL23; Macondo Zig v1.0.8 go auto + macondo-tf; four workers each; 2,000 ms per decision; seeds 20302707–20302746.
- SearchAgent W-D-L: 35-0-45; match-point rate 0.4375, paired-cluster 95% CI [0.3375, 0.5375].
- Mean spread: -8.91, paired-cluster 95% CI [-29.29, 10.30]. Preregistered positive bar (lower MP CI > 0.5): False.
- Mean game-total thinking time: SearchAgent 849.0 ms; Macondo 17275.5 ms; ratio 0.0491. SearchAgent consumed about 0.85 s per game on average, despite a 2 s per-decision budget. The large average time gap is a utilization finding, not a matched-compute claim.
- Across 972 SearchAgent decisions: mean 69.9 ms; median 53.3 ms; p90 126.7 ms; p95 170.7 ms; p99 260.0 ms; maximum 1,818.2 ms. 961/972 were under 250 ms, 968/972 under 500 ms, and none reached 1,900 ms (under the 2,000 ms decision budget).
- Timing came from audited M1253_turns.jsonl completed-decision events; analyzer checks SearchAgent decision counts against the panel. The panel summary did not carry the per-turn timing arrays originally assumed by the analyzer.
- Analysis evidence: M1253_summary.json; integrity evidence: M1253_view_generation_audit.json; preregistration: M1253_macondo_108_champion_baseline_preregistration.md.

