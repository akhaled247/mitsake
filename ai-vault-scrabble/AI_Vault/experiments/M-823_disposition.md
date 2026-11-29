# M823 disposition: cross-set stuck-scan collector stop

**Outcome: integrity stop before analyzable paired results. Retire the complete seed cohort; no algorithmic conclusion.**

## What ran

- Release native build passed; focused M823 Rust test passed, exercising the cross-mask early exit and a multi-tile-only word that must defer to full move generation. Ten focused Python agent tests passed. M823 preflight passed with zero search/Macondo calls.
- Capture produced eight eligible local bagless states from seeds 8230101-8230111; the other attempted seeds were ineligible. The source freeze was recorded before evaluation.
- On the first state, both Mitsake arms returned and applied their moves before the collector attempted to construct the paired row. The collector then raised `KeyError: 'value'` because it expected a leaf-value diagnostic that SearchStats did not expose. No Macondo calls occurred. The failure was instrumentation/collector incompatibility, not a search exception or a correctness failure.
- The integrity rule retires this cohort. Do not analyze the first pair, reuse these states, add replacement states, or rerun seeds 8230101-0120. The exact parity/runtime gate was not evaluated.

## Interpretation and next action

M823 provides no evidence for or against the fast scan's performance or full-search parity. Its native helper fixture supports only the tested exact-zero/fallback cases; it does not replace the registered fresh cohort evaluation.

M824 is preregistered as a fresh replication with the collector corrected and preflight explicitly checking the leaf-value field. It uses fresh local seeds 8240101-8240120 and the same frozen algorithm/gates. The M823 implementation freeze is preserved as an audit artifact; M824 will have its own source freeze. Continue to keep the route opt-in and the champion/defaults unchanged.

No official seeds, Macondo calls, full games, cloud transfer, promotion, or default changes occurred. M796 full-panel host stop and M815 cloud-rights boundary remain.

Artifacts: `external_runs/M823/`. Reproduction is diagnostic only; the runner intentionally refuses artifact overwrite, and its seed cohort is retired.
