# EX-POMDP profile baseline — union court (M-70)

**Date:** 2026-10-20  
**git:** `60a68cb`  
**Frozen court:** EX-166 (`equity_score_union`, depth-2, ms cap **1200**, k=**8**, trials=**8**, `max_score` / `legacy`)

## Code path (rust vs Python depth-2)

With `SCRABBLE_ENGINE=rust` (default), simming panels still take the **Python** depth-2 rollout whenever `search_candidate_pool=equity_score_union`:

| Check | Result |
| --- | --- |
| `SearchAgent._rust_rollout_eligible()` with EX-166 kwargs | **true** (fixed session 76 — union in rust `rank_search_candidates`) |
| Branch taken | Rust `native_search_choose_depth2` with `candidate_pool=equity_score_union` |
| Prior bug | Union court forced Python depth-2 (~95% cap-hit); see pre-fix measurements below |

**Implication:** Session 74–75 Macondo panels ran rust for movegen/heuristic paths but **not** for depth-2 search on the adopted simming court.

## Measured `depth2_cap_hit` (local, NWL23)

**Repro:**

```powershell
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts\profile_union_court_cap_hits.py
```

Raw JSON (this run): `EX-POMDP-profile_baseline_run.json`

| Sample | Decisions / positions | `depth2_cap_hit` fraction | Notes |
| --- | --- | --- | --- |
| Three profile fixtures (one `choose` each) | 3 | **3/3 (100%)** | Opening move alone **4039 ms** wall (> 1200 ms cap) |
| Self-play both sides, opening `sample_opening.json`, seed base `20263241` | 22 (game over) | **21/22 (95.5%)** | `rust_rollout_eligible_decisions` **0** |

Per-fixture detail (single decision):

| Fixture | Cap hit? | depth2 full / fallback trials | rollout ms |
| --- | --- | --- | --- |
| `opening_seed7` | yes | 0 / 112 | 4039 |
| `after_one_greedy_opening` | yes | 35 / 77 | 2319 |
| `empty_bag_8_rack_tiles` | yes | 50 / 14 | 1368 |

**Read:** Under EX-166, most decisions hit the per-decision ms cap and fall back to depth-1 for some or all candidate×trial work—consistent with high variance and weak discrimination in confirm panels. Throughput work (M-72–M-74) targets the same policy class with a faster path, not a new strength knob.

## Next

- **M-71:** Export aggregated cap-hit / rollout ms into bench JSON from `SearchAgent.last_stats` (and cumulative counters) during `ex043` panels.
