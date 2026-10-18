# EX-098 — NWL23 Track B: depth-2 @ 1200 ms vs `macondo-hasty`

Status: **complete** — see `EX-098_nwl23_hasty_depth2_improve_results.md`.

## Hypothesis

After EX-097 ambiguous (+25.9, CI crosses 0), shallow **2-ply** rust lookahead (cap **1200** ms, trials=4, candidates=6) improves prefix spread vs lua HASTY enough for **significant_win** on a new seed block. Single-knob vs champion depth-1 @ 2500 ms; **no default promotion** without adoption bar.

## Protocol

- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`
- `--search-rollout-depth 2 --search-rollout-depth-ms-cap 1200`
- Opponent: `macondo-hasty`; `SCRABBLE_ENGINE=rust`; NWL23 CGP

## Seeds

`20262401` … `20262410` (10 games) — register in `benchmark-seeds.md` before run.

## Gates

S4 `classify_prefix_panel` defaults (unchanged).

## Non-goals

No threshold edits; no `ladder_search_depth` default change from EX-091 ambiguous disposition.
