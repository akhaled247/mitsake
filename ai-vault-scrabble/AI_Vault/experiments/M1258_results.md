# M1258 native 6x64 vs 6x4 under matched Macondo clock

- Integrity: both arms passed 80-game / 40-cluster legal replay and clock audits.
- Setup: fresh shared seeds 20302747–20302786; each arm 80 seat-swapped games; Macondo Zig v1.0.8 `go auto` / `macondo-tf`; NWL23; four workers each; 2,000 ms per decision.
- Control 6x4 W-D-L: 38-0-42; MP 0.4750, 95% CI [0.3750,0.5750].
- Candidate 6x64 W-D-L: 38-0-42; MP 0.4750, 95% CI [0.3625,0.5875].
- Primary paired candidate-minus-control MP delta: 0.0000, 95% CI [-0.1375,0.1250]. Registered gate: lower bound > 0 = False.
- Mean spread control/candidate: -4.86/-8.26; paired delta -3.40, 95% CI [-28.98,21.77].
- Mean game-total thinking time: control 961.8 ms; candidate 11620.6 ms; Macondo 17728.9 ms.

No champion default is changed by this experiment. Full inputs and seed disposition are recorded in `M1258_summary.json` and the arm audit artifacts.
