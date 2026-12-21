# M1140 current depth-2 telemetry closeout

**Verdict: stage-level work is dominated by native depth-2 rollout, but reply/counter substage attribution is unavailable.** All 16 frozen views returned legal moves and complete SearchStats. Configuration remained six roots, four trials, depth two, and a 2,000 ms decision/rollout cap; current Python/Rust source hashes were unchanged across the run.

On the seven historical-slow positions after the first call, median current decision wall was **193 ms**, versus **202 ms** for the ordinary stratum. All completed 24 full trials with zero fallback trials and zero cap hits. Median root move generation was **1.1 ms** (slow) and **1.8 ms** (ordinary); native search took about **192 ms** and **201 ms**, respectively. Per-candidate trial timers summed close to native search time. The first call took **1,928 ms** wall but only **172 ms** process CPU, with a 615 ms effective remaining rollout budget; this one-off needs a cold/warm replication before attribution.

The native bridge leaves opponent-reply and counter-generation counters at zero despite reporting 24 full depth-2 trials, so those zeros do not mean those stages were skipped. The actual extension was resolved immediately after execution as `scrabble_native.cp313-win_amd64.pyd` (SHA-256 in the results); its binary hash was not captured from inside the run. The current checkout differs from the historical frozen M1126 build, and historical wall values were deadline-censored. Therefore this profile does not explain historical cost or establish a throughput improvement.

Next test whether the isolated first-call wall delay reproduces as a cold-process effect and disappears on the same position after cache/native initialization. No source/default/seed changes or strength inference.

Artifacts: `M1140_current_depth2_telemetry_preregistration.md`, `M1140_frozen_fixtures.json`, `M1140_current_depth2_telemetry.py`, `M1140_progress.jsonl`, and `M1140_results.json`.
