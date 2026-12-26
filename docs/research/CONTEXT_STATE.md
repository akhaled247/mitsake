# Context and allowance state

Generated (UTC): 2026-12-26T15:22:43.211000+00:00  
Session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` — Mitake Dev with DeepSeek 1214  
Model: `opencode-go/deepseek-v4.1-flash#high`  
Project: `C:\GitHub\scrabble`

## Context utilization

- Measured: **733,412 / 1,000,000** (73.34%); estimated total: **734,808** (73.48%).
- Auto-compaction trigger: 850,000; reserve: 150,000; headroom to trigger: 115,192; to limit: 265,192.
- Compaction: compacted=True, compactionCount=2; last output=182, last reasoning=66.

## Cache (verified semantics: hit = cacheRead / (uncached input + cacheRead + cacheWrite))

- Session weighted hit: **99.5494%** (cacheRead=119,716,608, uncached input=541,923, cacheWrite=0; misses=1).
- Last request weighted hit: 99.8991% (input=740, cacheRead=732,672, cacheWrite=0).

## Token use (local SQLite assistant message records, UTC rolling windows)

### session

| Window | msgs | uncached input | cache read | cache write | weighted hit | output | reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1h | 70 | 77,232 | 46,752,512 | 0 | 99.8351% | 46,291 | 43,231 |
| 5h | 258 | 541,923 | 119,716,608 | 0 | 99.5494% | 108,178 | 157,953 |
| 24h | 666 | 1,278,384 | 343,865,088 | 0 | 99.6296% | 242,554 | 359,777 |
| 7d | 666 | 1,278,384 | 343,865,088 | 0 | 99.6296% | 242,554 | 359,777 |

### all_local_sessions

| Window | msgs | uncached input | cache read | cache write | weighted hit | output | reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1h | 126 | 469,920 | 70,608,896 | 0 | 99.3389% | 111,939 | 115,091 |
| 5h | 381 | 1,589,399 | 163,390,720 | 0 | 99.0366% | 226,222 | 274,776 |
| 24h | 871 | 2,624,752 | 403,676,672 | 0 | 99.354% | 435,253 | 544,110 |
| 7d | 1228 | 4,095,380 | 432,302,208 | 0 | 99.0615% | 549,849 | 760,155 |

## OpenCode Go allowance meters (from /api/experimental/usage/limits)

| Meter | reported percent | limited | resets (UTC) | resets in (h) | local snapshot rate (%/h) | approx ETA (h) |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| rolling | 5 | False | 2026-12-26T18:25:05+00:00 | 3.04 | 0.0 | None |
| weekly | 4 | False | 2026-12-28T00:00:00+00:00 | 32.62 | 0.1145 | 855.94 |
| monthly | 2 | False | 2027-01-26T01:33:33+00:00 | 730.18 | 0.1145 | 864.68 |

Docs semantics: rolling 5-hour limit = 20% of monthly allowance; weekly limit = 50% of monthly allowance, resets Monday 00:00 UTC; monthly resets on billing cycle. Meters are reported percentages; exact rounding is provider-defined. Rates/ETAs are local-snapshot estimates and require >=2 snapshots; absent values mean not yet measurable.

## Checkpoint / research state

- Last checkpoint file mtime: 2026-12-26T15:02:10.607259+00:00 (`C:\GitHub\scrabble\docs\research\SESSION_CHECKPOINT.md`)
- objective: maximize statistically validated Mitsake playing strength vs fixed strong references under fair clocks; primary W/D match points, spread supporting.
- last_verified: 2026-12-26 ~09:05 local (2026-12-26 ~15:05 UTC). Reconcile live state before acting.

## Active sessions

- {"ses_d4f64a12effeZo9Hd3fPmpVCQD": {"type": "running"}, "ses_d4ffcf811ffexxDHtXQbn6hjwu": {"type": "running"}}

## Recommended action

**65-75%: prepare durable checkpoint and identify removable/reference-only context.**

## Unavailable / uncertain metrics (do not fabricate)

- Per-request opencode.allowance value: documented for Go responses but not exposed in inspected local DB/API/logs; only aggregate meters + resets available.
- Exact provider prompt-cache TTL/retention and cache routing internals: provider-managed; not exposed locally.
- Compaction event history: only API compactionCount when event table is empty; session.compaction.* events may not persist.
