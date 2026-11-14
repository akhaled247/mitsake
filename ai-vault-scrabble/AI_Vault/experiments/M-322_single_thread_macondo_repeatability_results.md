---
title: M-322 single-thread Macondo helper repeatability results
agent_load: optional
---

# M-322: Single-thread Macondo helper repeatability

**Result:** Single-threading improved seed agreement from 13/20 to 18/20, but did not eliminate variation. Seeds 10 and 14 remained unstable across five repetitions. The scheduling hypothesis is supported as a contributor, not a complete explanation.

| Seed | Five returned actions |
| ---: | --- |
| 10 | `(exch Q)`, `(exch Q)`, `8G QI`, `(exch Q)`, `(exch Q)` |
| 14 | `8G QI` x3, `(exch IJPQ)`, `8G QI` |

All other 18 seeds returned one action across five fresh processes. No calls failed; the run completed within five minutes. See [raw output](M-322_single_thread_repeatability_diagnostic.json). The alternate helper alone received `MACONDO_BOT_SIM_THREADS=1`; the frozen multi-thread helper and Macondo opponent remain unchanged.

The unstable calls took roughly 1.05-1.10 seconds. Macondo's `eliteBestPlay` sets the adaptive `Stop99` condition and executes under the context deadline. Similar times suggest adaptive stopping may end before the deadline, but do not prove it. M323 freezes a longer deadline for only these two seed/snapshot pairs to test whether clock truncation explains the residual variation.
