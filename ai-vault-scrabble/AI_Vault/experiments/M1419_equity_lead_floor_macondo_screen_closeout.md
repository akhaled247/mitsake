# M1419 closeout — equity-lead floor 5.0 screen failed

**Verdict: no advance.** On 20 fresh seat-swapped clusters (40 games/arm) vs pinned Macondo Zig v1.0.8 SIU `go auto`, the `equity_lead_floor=5.0` candidate scored **14-0-26** W-D-L vs control 17-0-23. Paired candidate-minus-control match points were **-0.075** (95% cluster bootstrap CI **[-0.175, +0.025]**); mean paired spread delta was **-2.8** (95% CI **[-21.05, +17.375]**). The registered screen gate (MP delta >= +0.02 and positive spread) failed.

Both 40-game arms passed outcome-excluding legality, deal and 2,100 ms clock audits. SearchAgent game-total decision wall averaged 835.3 ms control vs 794.8 ms candidate (mean per-decision 67.6 vs 67.5 ms); Macondo averaged 17,607.2 vs 17,273.9 ms; raw maxima control Macondo 2,011.467 ms, candidate Macondo 1,998.803 ms, Mitsake 848.258 / 837.720 ms; zero >2,050 or >2,100 ms.

The calibration-only floor of 5.0 points suppressed some small-lead overrides (11/42 in the development sample) but did not improve game outcomes on this screen; close this value/mechanism, no retuning on these seeds. Seeds 20303545–20303564 are consumed; smoke 20303565 was invoked/audited only.

Evidence: `M1419_equity_lead_floor_macondo_screen_preregistration.md`, source freeze, both arm panels/progress/turns/audits, `M1419_main_clock_audit.json`, `M1419_summary.json`, `M1419_results.md`.