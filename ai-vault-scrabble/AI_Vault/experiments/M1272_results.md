# M1272 score-guard comparison against Macondo

- Integrity: both 80-game / 40-cluster arms passed independent legal replay and clock audits.
- Pinned setup: Macondo Zig v1.0.8 `go auto` / `macondo-tf`; NWL23/WESPA; four workers/threads; 2,000 ms per decision; shared seeds 20302827-20302866.
- Raw guard-off W-D-L: 29-0-51; match points 0.3625.
- Guarded W-D-L: 28-1-51; match points 0.3563.
- Primary paired MP delta (guarded minus raw): -0.0063, 95% cluster CI [-0.1250,0.1062]. Gate passed: False.
- Supporting mean spread delta: -0.11, 95% cluster CI [-22.06,21.80].
- Mean game-total SearchAgent thinking: raw 1014.6 ms; guarded 932.1 ms. Mean Macondo: 17558.0 ms.

This panel alone does not change champion defaults. Full arm data, audits, freeze, and seed disposition are recorded alongside `M1272_summary.json`.
