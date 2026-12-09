---
title: M-951 production-like depth-2 stage profile (12×8, 6000 ms)
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 M-951 production-like rollout stage profile

## Scope

Local replay profile only. Command (cwd `mitsake/`):

`$env:SCRABBLE_ENGINE='rust'; .\.venv\Scripts\python.exe scripts\profile_m951_rollout_stages.py`

Stdout captured to `session_checkpoints/2026-12-07-m951-production-stage-profile.jsonl` (20 JSON lines). Process exit **0** in **80.86s**. No engine/source/test/script edits. No games, benchmarks, pytest, or official seed reservation. Trace `seed` values are the script’s deterministic replay keys, not a new match.

Preflight: `mitsake/scripts/profile_m951_rollout_stages.py` builds `PublicView` via `_view` from predecision public fields only (`board_before`, `acting_rack_before`, `rack_sizes_before`, `bag_count_before`, `scores_before`, `player`, `public_view_before.consecutive_zeros`). It does not call `_prior_move` and does not read post-move or game-result keys. All **20** control traces `M-951/data/*/independent_sampling/turns.jsonl` (`20298091`–`20298110`) were present. Search settings in-script: 12 candidates, 8 trials, rollout depth 2, `rollout_depth_ms_cap=6000`, `equity_score_union`, `depth2_inner_eval=score`, `diagnostic_depth2_stage_timing=True`. One warmup `choose` plus three recorded samples per selected mid-bag search-seat turn.

PowerShell `1>` first wrote UTF-16 LE BOM; the file was recoded in place to UTF-8 without rerunning search. This note does not inspect M-951 scores, spreads, winners, or other result fields.

## Cap / work status

- Recorded samples: **20 positions × 3 = 60**. **`cap_hit` false on all 60**. **`decision_overrun_ms` = 0** on all 60.
- Script would have raised `RuntimeError` on any recorded cap hit; it did not.
- `trials_full` was identical across the three samples of each position and ranged **112–192** across positions (observed set: 112, 120, 128, 136, 144, 152, 168, 176, 184, 192). This is profiler work telemetry, not a strength metric.

## Timing (60 recorded samples; ms)

| clock | min | median | mean | max |
| --- | ---: | ---: | ---: | ---: |
| `wall_ms` | 285.433 | 829.228 | 933.024 | 2179.808 |
| `native_call_ms` | 284.683 | 828.343 | 932.255 | 2179.056 |
| `trial_body_ms` | 273.151 | 807.191 | 909.574 | 2162.270 |
| `reply_generation_ms` | 155.248 | 282.221 | 409.660 | 1641.076 |
| `our_response_ms` | 41.600 | 294.920 | 469.741 | 1557.055 |
| `trial_setup_ms` | 0.358 | 0.556 | 0.528 | 0.775 |
| `refill_draw_ms` | 5.588 | 7.099 | 7.540 | 10.246 |
| `cross_mask_ms` | 9.746 | 12.430 | 13.832 | 20.879 |
| `movegen_ms` | 0.155 | 1.600 | 3.570 | 16.966 |
| `ranking_ms` | 0.061 | 2.157 | 5.576 | 32.641 |

`native_call_ms` / `wall_ms` median **0.9991** (min 0.9970). Max wall **2179.808 ms** is below the **6000 ms** depth-2 cap.

Share of `trial_body_ms` (median / mean): reply generation **0.529 / 0.495**; own response **0.423 / 0.460**; cross-mask **0.015 / 0.021**; refill/draw **0.008 / 0.011**; trial setup **0.0006 / 0.0008**; unnamed residual **0.010 / 0.012**. Reply vs own-response dominance **varies by position** (reply share 0.11–0.84; own-response share 0.10–0.87).

## Limitations

Warm local mid-bag replays on one turn per control trace, with diagnostic stage clocks on. Not a game, not paired court, not Macondo, not a keep/revert or promotion result. Do not infer strength, move quality, or production thinking-time from these shares. Cold trie ensure is outside the recorded samples. `trials_full` is not interpreted against a 12×8 root product here.
