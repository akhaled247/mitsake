# EX-061 — simming panel unblock (M-3)

**Status:** **PASS** (smoke + harness fix; not full 10-game prefix).

## Changes

1. `vendor_macondo_enable1_leaves.py` — NWL23 → `ENABLE1.klv2` + `strategy/default/leaves.klv2`
2. `effective_cgp_bot_code` — `SIMMING_BOT` → `SIMMING_BOT_NO_EG` when bag empty (ENABLE1 endgame alphabet gap)

## Evidence

- 1-game panel `macondo-simming`, seed `20262041`, exit 0, wall **311 s** (`bench-external/_smoke_simming_1game.json`)
- `validate_macondo_cgp_all_bots.py` — run at session end (pytest floor)

## Note

Full **EX-061** 10-game prefix deferred to **EX-081** under MITSAKE-STRONGEST (new seeds `20262201+`).
