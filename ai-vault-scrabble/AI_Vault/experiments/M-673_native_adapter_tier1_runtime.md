# M673 native adapter correctness and runtime screen

**Status:** Tier-1 correctness and fixed four-process scheduling gates passed; no Macondo cohort or competitive panel has been collected. **Date:** 2026-11-16.

## Frozen model set

Amendment 02 supersedes amendment 01's set. The research diagnostic now uses `{max_score, score_top3_uniform, equity_softmax_all}`. Native parameters map to the current Rust search branches: `(topk=0, score_uniform=false)`; `(topk=3, score_uniform=true)`; and `(topk=usize::MAX, score_uniform=false, tau=4.0)`. The last is full-support static-equity softmax. All M673 utility trials use the preregistered `legacy` transition. The bridge rejects non-max-score models on `legal_state` instead of silently ignoring the selected model.

## Correctness

- `maturin develop --release` succeeded for `scrabble_native` and installed the editable package.
- Focused command `.\.venv\Scripts\python.exe -m pytest -q -o addopts= tests/test_robust_reply_policy.py tests/test_robust_reply_diagnostic.py tests/test_m387_transition_bridge.py tests/test_rust_depth2_telemetry.py` passed: **13 passed**.
- Exact synthetic minimax-regret tests still pass. The native adapter invokes each fixed model deterministically for a fixed fixture/seed.
- On a deterministic tiny-lexicon fixture with no remaining bag tiles, native `max_score` and Python serial `_depth2_trial_value` returned exactly `-3.0`. The no-refill fixture isolates policy/search semantics from implementation-specific random draw streams.
- A separate NWL23 opening comparison with a nonempty bag differed by 1.621 spread points between Python and Rust despite the same PRNG seed. Cause is unresolved; different draw streams are one possibility. Do not claim full cross-language value parity from the no-refill fixture; M673 computes all arms using the same native evaluator.

## Runtime-only pilot

The first timing-only pilot measured 345 calls over ten local states and projected 2.80h. A second, broader pilot is frozen in `M-673_runtime_pilot.json`: after warming the NWL23 trie, it measured **3,756 calls** over 107 public states from 12 locally simulated first-legal-play trajectories (seeds 31-42; some ended before ply 27), twelve equity-ranked root actions/state where available, and one legal hidden-rack sample/state. These are engineering fixtures, not Macondo positions or competitive seed cohorts.

- Model-specific mean call time: `max_score` 0.02232s; `score_top3_uniform` 0.02249s; `equity_softmax_all` 0.02824s. Overall equal-model mean 0.02435s/call; overall p95 0.06891s. One-time trie initialization was 1.256s and was excluded from trial timings.
- Weighting these means by the registered workload projects **2.318 hours** across 30 roots. Per-fixture-trajectory projections ranged from 1.556h to 4.011h; this spread shows meaningful state-cost heterogeneity. The 12-fixture-seed normal-approximation upper 95% projection is about 2.81h, still close to the frozen 3h cap and not a validated bound for Macondo-derived positions.
- The registered M673 workload remains 11,520 model-world calls/root: 4,608 max-score, 3,456 score-top-three, 3,456 softmax. Across 30 roots this is 345,600 calls. The first Python-only adapter pilot took 1.348s for three opening calls and projected about 43 hours, so amendment 02 was necessary before native adapter code/data.

## Decision and next gate

Amendment 03's gates passed on the four-state local NWL23 fixture using 1,104 calls/root: serial/four-worker action IDs, selection/reference matrices, regret values, and call counts were exactly equal; elapsed wall was 168.782s serial vs 97.551s four-worker (1.730x, gate >=1.5x). Aggregate evaluator CPU time was 163.359s serial vs 189.156s summed across workers, so the wall gain used more total CPU. The 3-hour wall cap remains protected by the stage runner; no Macondo position or outcome was accessed for this gate. Next: freeze collection and analysis code, reserve the preregistered fresh position-source seeds, collect ten games/profile, and analyze only the 15 development roots until its source/results hash is frozen. Do not inspect held-out utility values before then.

No default, champion, EX-182, objective, benchmark threshold, or seed ledger changed. Source changes are isolated to the research adapter/diagnostic path and optional arguments on the existing diagnostic entry point.
