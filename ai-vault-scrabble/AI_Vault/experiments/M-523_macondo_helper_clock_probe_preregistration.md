# M523 preregistration: Macondo helper decision-clock probe

**Date:** 2026-11-13. **Class:** harness/runtime feasibility diagnostic; no game-strength inference.

## Hypothesis

The frozen v0.13.9 seeded Macondo CGP helper exposes `MACONDO_BOT_DECISION_TIMEOUT_SEC` as a per-call search deadline. Confirm that 1.2s and 3.0s values produce distinct, bounded end-to-end decision times before any matched-clock game comparison. This validates budget fairness and prevents confusing an environment setting with an effective limit.

## Frozen procedure

- Fixed input: `.tools/m485-opening.cgp`; helper `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`; Macondo v0.13.9 data and `SIMMING_BOT`; explicit NWL23 and one simulation thread.
- Eight paired repetitions of the identical CGP and identical helper RNG seed. Compare `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2` with `3.0`; alternate execution order by repetition index. Outer process watchdog is 15s in both conditions. Measure process wall time externally with a monotonic clock and record return code/stdout/stderr.
- No game seeds or panels. Do not alter the helper or Macondo source during the probe.

## Gates

Feasibility passes only if all 16 helper calls return successfully with a legal `PLAY` response, the 1.2s setting has median wall time <=1.8s, and the 3.0s setting has median >=2.2s and at least 0.6s slower than the 1.2s median. Otherwise conclude the runtime override is ineffective or confounded and do not claim matched-clock feasibility. Report all paired times, not only medians. This probe does not authorize a Macondo strength screen; any such panel requires a separate fresh-seed preregistration and equal measured clocks.
