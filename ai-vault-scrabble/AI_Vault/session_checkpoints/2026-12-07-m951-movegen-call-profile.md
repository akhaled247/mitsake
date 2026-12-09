---
title: M-951 diagnostic first-call generate_plays_best profile
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 M-951 movegen call profile

## Scope

Diagnostic-only extension of the local M951 production-stage profile. Command (cwd `mitsake/`):

`$env:SCRABBLE_ENGINE='rust'; .\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\session_checkpoints\_run_m951_movegen_call_profile.py`

Process exit **0** in **81.51s**. Same 20 `M-951/data/*/independent_sampling/turns.jsonl` control traces and the same one eligible mid-bag public decision per trace as `mitsake/scripts/profile_m951_rollout_stages.py`. Only predecision position/rack and public bag/unseen fields were used. SearchAgent RNG seed is the fixed diagnostic value **0**, not archived game seeds. No engine/native/test/frozen M951/M959 edits. No games, benchmarks, pytest, or official seed reservation.

Per position: one unprofiled warmup `choose`, then three recorded `choose` calls. Both native one-shot arms were set before each recorded call; captures came from `last_depth2_first_reply_best_play_profile` and `last_depth2_first_own_response_best_play_profile`. Best/count parity used the profiled capture only (no extra `best_play` replay).

Raw JSONL: `2026-12-07-m951-movegen-call-profile.jsonl` (UTF-8).

## Cap / capture status

- Recorded samples: **20 positions × 3 = 60**.
- `cap_hit` false on all recorded samples (script fail-closes on cap).
- Both stage captures present on all recorded samples, with matching `capture_site`.
- Profiled best/count parity held on all recorded captures.

## Timing (recorded samples)

| stage | clock | min | median | mean | max |
| --- | --- | ---: | ---: | ---: | ---: |
| `opponent_reply` | `total_elapsed_ns` | 441800 | 1780600.0 | 4290365.0 | 52399600 |
| `opponent_reply` | `walk_elapsed_ns` | 412700 | 1734850.0 | 4202056.7 | 51973300 |
| `opponent_reply` | `dedup_key_construct_lookup_insert_ns` | 56600 | 252650.0 | 552191.7 | 6383900 |
| `opponent_reply` | `placement_scored_play_ns` | 85200 | 313800.0 | 772001.7 | 8689200 |
| `opponent_reply` | `remaining_traversal_ns` | 238500 | 1139700.0 | 2877863.3 | 36900200 |
| `opponent_reply` | `walk_node_visits` | 2893 | 16255.0 | 44231.2 | 541487 |
| `own_response` | `total_elapsed_ns` | 424800 | 1804000.0 | 4976108.3 | 23503100 |
| `own_response` | `walk_elapsed_ns` | 397400 | 1755400.0 | 4900218.3 | 23163800 |
| `own_response` | `dedup_key_construct_lookup_insert_ns` | 29300 | 331050.0 | 751593.3 | 4897100 |
| `own_response` | `placement_scored_play_ns` | 41100 | 482300.0 | 1008380.0 | 5949700 |
| `own_response` | `remaining_traversal_ns` | 209300 | 1033950.0 | 3140245.0 | 15422500 |
| `own_response` | `walk_node_visits` | 1994 | 15431.0 | 49859.3 | 245805 |

Values are nanoseconds except `walk_node_visits` (visit count).

## Limitations

Warm local mid-bag replays on one public turn per control trace. The first opponent-reply and first own-response `generate_plays_best` in each recorded search run through `generate_plays_best_profiled`; later inner calls stay on the ordinary path. Instrumentation perturbs those two calls. Not a game, not paired court, not Macondo, not a keep/revert or promotion result. Do not infer strength, move quality, or production thinking-time. Cold trie ensure is outside the recorded samples. Diagnostic seed 0 is not an official benchmark seed.

