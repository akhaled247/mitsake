# NWL23 bot policy alignment (N-9)

**Date:** 2026-10-18

## Macondo vs SearchAgent (champion defaults)

| Dimension | Macondo NWL23 bots | Our `SearchAgent` |
| --- | --- | --- |
| Lexicon | `NWL23.kwg` CGP | `lexicons/nwl23.txt` (exported from same kwg) |
| Leave equity | `NWL23.klv2` | **`evaluate.leave_value`** → `klv2_reader` when klv2 present |
| Opening TW exposure | not in Macondo static equity | `exposure_penalty` in `equity()` (product default) |
| Reply model | Bot-specific (HASTY score, level sim, simming MC) | `reply_eval=max_score`, `rollout_utility=legacy`, depth-1 |
| Endgame | Full simming on NWL23 | WESPA double; exact ≤6 tiles; harness uses `SIMMING_BOT_NO_EG` when Macondo endgame would run at **&lt;2 plies** (negamax floor) |
| Stochastic bots | SIMMING / FAST_ML / elite | Fixed trials=4, candidates=6 |

## Panel court (rung 12 cleared — EX-151/152)

Formal NWL23 ladder head through **`macondo-level5-prob`** uses this **panel-only** package (not champion defaults):

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 8 |
| `search_trials` | 4 |
| `search_equity_lead_floor` | omitted |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| `search_candidate_pool` | `equity` |
| Backend | `SCRABBLE_ENGINE=rust` |

Evidence: session 72 — EX-151 **+58.7** (95% CI **+23.0** to **+94.4**); EX-152 confirm **+82.8** (CI **+6.4** to **+159.2**). See `session_checkpoints/2026-10-18-session72-nwl23-rung12-clear-ex151-152.md`.

## Simming rungs 13–18 (formal head)

| Topic | Macondo | Our engine |
| --- | --- | --- |
| Opponents | `SIMMING_BOT`, variants, `FAST_ML_BOT`, elite | Same EX-151 court until preregistered amend |
| Nested MC | Opponent runs internal sim per move | Depth-2 rollout only (no nested MC) — **POMDP mismatch** |
| CGP smoke | `validate_macondo_cgp_all_bots.py` NWL23 opening; sim bots **600 s** (`MACONDO_CGP_BOT_TIMEOUT_SIM`) | N-3 full smoke PASS |
| Panel wall | N-50 ~**104 s/game** (`macondo-simming`, depth-1 probe) | SC-RUN 4g before every 10g prefix |
| Endgame | Full NWL23 simming | WESPA double; exact ≤6 tiles |

Rungs **13–17**: simming family + `macondo-fast-ml`. Rung **18**: `macondo-elite`. Seeds from **`20263111+`** per `tasks/plan.md`.

## ENABLE legacy

- `effective_cgp_bot_code` NO_EG fallback applies only when CGP lexicon is **ENABLE1**.
- ENABLE panels are regression-only; ladder promotion court is **NWL23** per D-NWL23-SUPERSEDE.

## Action items (N-10+)

- [x] NWL23 leaves wired via klv2 on default path
- [x] Re-climb ladder EX-092–096 on seeds `20262231+` (session 62); **blocked** at HASTY  
- [x] EX-097 ambiguous (+25.9); EX-098 depth-2 crushed (−47.0) — **D-NWL23-HASTY-ORACLE B**
- [x] EX-099–120 formal `macondo-hasty-cgp` — blocked until EX-122
- [x] EX-122 equity-static court — rung 1 **CLEARED** (prefix `significant_win`); default champion unchanged
- [x] Session 69: formal rungs 2–11 **CLEARED** (EX-125–137); rung 12 blocked until session 72
- [x] Session 72: rung 12 **`macondo-level5-prob` CLEARED** (EX-151/152 panel court above)
- [ ] Rungs 13–18 simming/elite (EX-153+)
- [x] Session 66: Rust/Python rollout uses **NWL23.klv2** when vendored (`init_nwl23_klv2`); EX-105–113 still ambiguous on rung 1
- [ ] CSW24 extension post-elite (ladder halted)
