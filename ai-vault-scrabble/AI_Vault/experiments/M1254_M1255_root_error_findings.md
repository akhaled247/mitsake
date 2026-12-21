# M1254/M1255: development root-error decomposition

These are development diagnostics on 12 outcome-blind positions from M1126 control traces, four each in early/middle/late phases. They are not match-strength evidence. M1254 uses 16 repeated 6x4 choices and 32 independent reference racks; the depth-2 root values cover the 6-equity/6-score union and split discovery/held-out worlds. M1255 repeats 16 paired guard-on/off choices through the Rust native 6x4 equity-root path, checking the reconstructed union roots against M1254.

## Findings

- **Sampling instability:** Native guard-off choices had a mean per-position modal share of 42.2% across 16 seeds. Guard-on modal share was 75.5%. This is real action instability on these positions, though it does not by itself say that the changing actions are harmful.
- **Score guard:** Native guard-on changed the selected action on 78/192 paired decisions (40.6%). Evaluating the paired choices with independent 32-world depth-2 values estimated +1.32 points/view for guard-on; position-bootstrap 95% CI [-0.63,+3.77]. The estimate favors keeping the guard, but uncertainty crosses zero.
- **Evaluator disagreement:** M1254's high-sample depth-1 and depth-2 best roots disagreed on 6/12 positions. On native choices, guard-off actions averaged 4.08 reference points/view below the best depth-2 value among the equity top six; guard-on averaged 2.77 below. These are small-sample diagnostic value gaps, not calibrated playing-strength regret.
- **Candidate omissions:** Expanding equity top six to the equity/score union caused the discovery-selected root to fall outside the equity top six on 1/12 positions. Its held-out 16-world value change was -13.32 there and zero elsewhere; mean -1.11 points/view, position-bootstrap 95% CI [-3.33,0.00]. This screen provides no evidence that the broader pool recovers valuable roots.

## Limits and next test

M1254's repeated choice trace enabled the Python backend; M1255 corrected that by making native guard-on/off choices and verifying 24 completed simulations per 6x4 decision. M1254's root-value reference remains the same independent native depth-2 diagnostic for both analyses. The cohort is only 12 positions from historical M1126 Quackle games, and each root reference uses 32 worlds. The result suggests sampling and value-selection errors matter more than omitted score-union roots, while the guard appears mildly helpful but is not conclusive.

The stronger actionable signal is clock slack from M1253: 961/972 production decisions finished under 250 ms with a 2,000 ms decision budget. The next falsifier is a native 6x64 treatment against the current 6x4 choice on these same separate development views, each with the same 2,000 ms hard decision clock and independent held-out root values. No default or champion change follows from this diagnostic alone.

Artifacts: `M1254_dev_root_error_decomposition.json`, `M1255_native_dev_root_error_decomposition.json`, and scripts under `mitsake/scripts/`.
