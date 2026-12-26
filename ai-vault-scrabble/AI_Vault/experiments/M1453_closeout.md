# M1453 closeout: depth2 clock gate failed

The single-call shared-prefix preflight reached the eligible root with identical public/referee state. Control depth1 completed in 102.465 ms; candidate depth2 completed in 3,874.171 ms despite the 1,800 ms rollout cap and 2,000 ms total-decision setting. The root was not continued and no terminal outcomes were generated or analyzed. The registered 2,050 ms gate failed.

M1453 main seeds 20303705–20303716 were retired without invocation. No policy-value or strength inference is supported. A fresh, outcome-blind native diagnostic should inspect depth2 cap telemetry (root move generation, effective cap, cap-hit and fallback trial counts) before considering an engine change.

Evidence: `M1453_smoke.json`, `M1453_source_freeze.json`, and `docs/plan/benchmark-seeds.md`.
