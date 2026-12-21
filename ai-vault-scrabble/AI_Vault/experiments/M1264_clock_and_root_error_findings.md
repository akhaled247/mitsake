# M1264: clock utilization and root-error findings

This is an outcome-excluding diagnosis. The only M1253 fields analyzed were
charged decision times; game outcomes were not opened. Move-choice evidence
comes from separate outcome-blind M1126 development views.

## Clock

M1253's frozen launch passed a 2,000 ms total-decision deadline to depth-1
SearchAgent and retained a 20 ms reserve. Across 972 SearchAgent decisions,
961 finished under 250 ms (98.87%), 968 under 500 ms, and 971 under 1,000 ms.
Median was 53.25 ms, p95 170.66 ms, p99 259.98 ms, and maximum 1,818.16 ms;
none reached 1,900 ms. The hard allowance is wired into the native search, but
it is usually slack rather than a binding clock. This is charged decision
time, not per-game strength evidence.

Depth-1 native-call telemetry was zero for all these decisions because the
native depth-1 bridge does not populate `native_search_call_ms`. Charged
decision wall time remains available; substage attribution needs a telemetry
fix before it can guide optimization.

## Where root choices lose value

The separate M1254/M1255 development diagnostics point mainly to instability
and value disagreement, with no established causal winner:

- Native 6x4 guard-off choices had 42.2% mean per-position modal share; the
  score guard raised this to 75.5%. Guard-on changed 78/192 choices.
- The high-sample depth-1 and depth-2 best roots disagreed on 6/12 positions.
  Guard-on's independent depth-2 value estimate was +1.32 points/view, but
  its position-bootstrap 95% CI [-0.63, +3.77] crosses zero.
- Expanding from six equity roots to the equity/score union changed the
  selected root outside the equity top six on only 1/12 positions; held-out
  value change averaged -1.11 points/view (95% CI [-3.33, 0.00]). This does
  not support candidate omission as the dominant loss.
- Uniformly spending near the 2 s cap on 6x64 trials failed independent value
  confirmation and produced no W-D-L improvement over 6x4 in the registered
  Macondo comparison. More samples alone are not a demonstrated fix.

The current evidence cannot separate remaining sampling error from a biased
one-reply value model. It does disfavor simply widening the root pool or
uniformly multiplying trials. A small pairwise move-value predictor is the
next development hypothesis: train on paired public move features and common
world continuation values, split strictly by source game, and test held-out
decision regret and CPU inference before any engine integration.

## Evidence

- M1253 outcome-excluding turn telemetry: `M1253_turns.jsonl`; launch and
  2,000 ms clock configuration: `M1253_launch.ps1`.
- Separate root diagnostics: `M1254_M1255_root_error_findings.md` and its
  cited JSON artifacts.
- Clock spending tests: `M1256_M1257_closeout.md` and `M1258_closeout.md`.

No outcome, strength, or champion claim follows from this diagnosis.
