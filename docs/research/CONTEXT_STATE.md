# Context and allowance state

Generated (UTC): 2026-12-26T06:07:48.855000+00:00  
Session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` — Mitake Dev with DeepSeek 1214  
Model: `opencode-go/deepseek-v4.1-flash#high`  
Project: `C:\GitHub\scrabble`

## Context utilization

- Measured: **804,873 / 1,000,000** (80.49%); estimated total: **807,163** (80.72%).
- Auto-compaction trigger: 850,000; reserve: 150,000; headroom to trigger: 42,837; to limit: 192,837.
- Compaction: compacted=False, compactionCount=0; last output=1,503, last reasoning=1,295.

## Cache (verified semantics: hit = cacheRead / (uncached input + cacheRead + cacheWrite))

- Session weighted hit: **99.6708%** (cacheRead=200,131,328, uncached input=660,958, cacheWrite=0; misses=1).
- Last request weighted hit: 99.8717% (input=1,033, cacheRead=803,840, cacheWrite=0).

## Token use (local SQLite assistant message records, UTC rolling windows)

### session

| Window | msgs | uncached input | cache read | cache write | weighted hit | output | reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1h | 32 | 20,285 | 25,352,448 | 0 | 99.9201% | 11,484 | 4,892 |
| 5h | 378 | 660,958 | 200,131,328 | 0 | 99.6708% | 123,466 | 183,959 |
| 24h | 378 | 660,958 | 200,131,328 | 0 | 99.6708% | 123,466 | 183,959 |
| 7d | 378 | 660,958 | 200,131,328 | 0 | 99.6708% | 123,466 | 183,959 |

### all_local_sessions

| Window | msgs | uncached input | cache read | cache write | weighted hit | output | reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1h | 32 | 20,285 | 25,352,448 | 0 | 99.9201% | 11,484 | 4,892 |
| 5h | 460 | 959,850 | 216,268,800 | 0 | 99.5581% | 198,121 | 251,469 |
| 24h | 460 | 959,850 | 216,268,800 | 0 | 99.5581% | 198,121 | 251,469 |
| 7d | 817 | 2,430,478 | 244,894,336 | 0 | 99.0173% | 312,717 | 467,514 |

## OpenCode Go allowance meters (from /api/experimental/usage/limits)

| Meter | reported percent | limited | resets (UTC) | resets in (h) | local snapshot rate (%/h) | approx ETA (h) |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| rolling | 5 | False | 2026-12-26T06:41:59+00:00 | 0.57 | 0.0 | None |
| weekly | 2 | False | 2026-12-28T00:00:00+00:00 | 41.87 | 0.0 | None |
| monthly | 1 | False | 2027-01-26T01:33:33+00:00 | 739.43 | 0.0 | None |

Docs semantics: rolling 5-hour limit = 20% of monthly allowance; weekly limit = 50% of monthly allowance, resets Monday 00:00 UTC; monthly resets on billing cycle. Meters are reported percentages; exact rounding is provider-defined. Rates/ETAs are local-snapshot estimates and require >=2 snapshots; absent values mean not yet measurable.

## Checkpoint / research state

- Last checkpoint file mtime: 2026-12-26T06:07:48.328370+00:00 (`C:\GitHub\scrabble\docs\research\SESSION_CHECKPOINT.md`)
- objective: maximize statistically validated Mitsake playing strength vs fixed strong references under fair clocks; primary W/D match points, spread supporting.
- last_verified: 2026-12-26 04:59 UTC (2026-12-25 22:59 local). Reconcile live state before acting.

## Active sessions

- {"ses_d4ffcf811ffexxDHtXQbn6hjwu": {"type": "running"}}

## Recommended action

**75-85%: refresh checkpoint; evaluate selective pruning or controlled compaction at a safe experiment boundary.**

## Unavailable / uncertain metrics (do not fabricate)

- Per-request opencode.allowance value: documented for Go responses but not exposed in inspected local DB/API/logs; only aggregate meters + resets available.
- Exact provider prompt-cache TTL/retention and cache routing internals: provider-managed; not exposed locally.
- Compaction event history: only API compactionCount when event table is empty; session.compaction.* events may not persist.
