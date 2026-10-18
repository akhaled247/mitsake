# EX-097 — NWL23 HASTY re-probe (Track B / ladder unblock)

Status: **complete** — see `EX-097_nwl23_hasty_reprobe_results.md`.

## Motivation

EX-092 (`macondo-hasty`, NWL23) → **ambiguous**, mean **−39.1** (near crushed). S4 state machine: **do not advance** past rung 1 until **significant_win** on HASTY with new seeds.

## Protocol

- Same champion kwargs as EX-092 (depth-1 per EX-091 **ambiguous**)
- Harness: `s4_macondo_climb.py`, opponent `macondo-hasty`
- **New** seed block: `20262391` … `20262400` (register in `benchmark-seeds.md` before run)

## Gates

Unchanged S4 `classify_prefix_panel` defaults.

## Non-goals

Skip threshold edits; no default promotion.
