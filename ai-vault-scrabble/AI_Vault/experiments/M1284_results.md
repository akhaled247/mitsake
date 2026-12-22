# M1284 paired-sampling Macondo panel

- Integrity: both 80-game / 40-cluster arms passed independent legal replay and 2,050ms decision audits.
- Setup: NWL23/WESPA; Macondo Zig v1.0.8 `go auto` / `macondo-tf`; four workers; both arms requested 2,000ms/decision; same seed block 20302867-20302906.
- Control champion W-D-L: 35-0-45.
- Paired-sampling candidate W-D-L: 25-0-55.
- Primary candidate-minus-control paired MP delta: -0.1250, 95% cluster CI [-0.2500,0.0125]. Registered signal passed: False.
- Supporting spread delta: -21.14, 95% cluster CI [-45.29,3.25].
- Mean game-total SearchAgent thinking: control 1689.9ms; candidate 1810.7ms. Mean Macondo game total 35245.4ms.

No champion default or promotion change follows from this panel. Both arms' audited artifacts and freeze manifests are stored with `M1284_summary.json`.
