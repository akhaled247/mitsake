# EX-099 — NWL23 formal rung 1 (`macondo-hasty-cgp`)

Status: **complete** — see `EX-099_nwl23_hasty_cgp_formal_rung1_results.md`.

## Motivation

Owner **D-NWL23-HASTY-ORACLE option B:** formal NWL23 ladder rung 1 uses CGP `BestPlay(HASTY_BOT)`, aligned with rungs 2–12. Lua panels EX-092/097/098 do not clear this rung.

## Protocol

- Opponent: `macondo-hasty-cgp` (not `macondo-hasty`)
- Champion kwargs: depth-1 @ 2500 ms, trials=4, candidates=6 (`ladder_search_depth=1` per EX-091)
- Harness: `s4_macondo_climb.py`; `SCRABBLE_ENGINE=rust`

## Seeds

`20262411` … `20262420` (10 games).

## Gates

S4 `classify_prefix_panel` defaults (unchanged).

## Non-goals

No default promotion; no threshold edits; EX-093–096 do not substitute for this rung.
