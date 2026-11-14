# M468 result: reserve reduces overruns, but misses the feasibility gate

## Disposition

The preregistered fixed-state screen **failed its strict feasibility criterion**. A 250 ms SearchAgent deadline reserve substantially reduced overrun frequency, but one of 16 treatment decisions still exceeded the 1,200 ms wall limit (maximum 1,232.204 ms). This is not a strength experiment.

## Results

Eight deterministic early/midgame views were generated from diagnostic seed `20268130`, and each view was searched twice per arm (16 decisions/arm). The 0 ms reserve arm exceeded 1,200 ms on 8/16 calls (maximum 1,386.513 ms; median 1,126.841 ms). The 250 ms reserve arm exceeded the limit on 1/16 (maximum 1,232.204 ms; median 976.545 ms). Native effective caps were ~1,188 ms and 950 ms, respectively. The 250 ms reserve lowered median total wall time by ~150 ms and reduced the observed overrun count, but it did not pass the frozen all-calls deadline criterion.

The first control call was a cold native/lexicon initialization path (reported native search call ~1.2 ms and effective search cap 0 ms while total chooser time was 1,386.5 ms), so the control overrun count is partly confounded by one-time initialization. A warmed control call on the same state took 1,220.3 ms. The treatment's one overrun had a 950 ms effective cap but 1,210.5 ms inside the native search call, followed by ~22 ms chooser overhead. This points to an overrun within a native search unit that is not interrupted exactly at the cap; the summary fields do not prove which internal operation causes it.

The preregistered criterion required control >=4 overruns and treatment zero, max <=1,200 ms. Control met its condition; treatment did not. Do not tune on these same states. There is no move-quality or playing-strength inference.

## Artifacts

- [Preregistration](M-468_decision_deadline_feasibility_preregistration.md)
- [Implementation freeze](M-468_implementation_freeze.json)
- [Diagnostic runner](../../../mitsake/scripts/m468_decision_deadline_feasibility.py)
- [Raw paired timing results](M-468_fixed_state_timing.json)
- [Diagnostic seed record](M-468_seed_reservation.md)

## Follow-up

A new diagnostic on fresh deterministic views should warm the Rust lexicon/native path before timed calls and compare 0 ms with a preregistered 300 ms reserve. Record warmup separately, retain per-call details, and stop if the 180-second limit is reached. The 300 ms test is a new experiment, not a post-hoc amendment to M468.
