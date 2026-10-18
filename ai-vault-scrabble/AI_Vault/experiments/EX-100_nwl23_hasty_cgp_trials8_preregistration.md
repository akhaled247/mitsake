# EX-100 — NWL23 formal rung 1 Track B: trials=8 vs `macondo-hasty-cgp`

Status: **complete** — see `EX-100_nwl23_hasty_cgp_trials8_results.md`.

## Choice: Track B (not depth-1-only re-probe)

**EX-099** on formal court `macondo-hasty-cgp` was **ambiguous** with mean **−26.3** (5–0–5, wide CI). S4 treats ambiguous as **no advance**; negative mean plus EX-099 results md call for an improvement pass before another identical-kwargs re-probe.

**Rejected for this EX:**

- **Depth-2 @ 1200 ms** — EX-098 **crushed** (−47.0) on lua HASTY; vault policy: no depth-2 on HASTY family without a new prereg, and prior evidence is strongly negative.
- **Depth-1-only re-probe (option a)** — same champion kwargs as EX-099 would not address the −26.3 signal; reserved for after a single-knob intervention or if EX-100 fails without a better hypothesis.

## Rationale (vault precedent)

- **EX-068:** trials **4→8** as the single knob after **ambiguous** level5 prefix (stochastic opponent); no tree depth change.
- **EX-071 contrast:** trials=8 hurt vs **heuristic** — opponent class differs; formal court remains Macondo CGP bot.
- **Cross-discipline (`STRENGTH_CROSS_DISCIPLINE_NOTES.md`):** root MC trials reduce comparison variance among top candidates (POMDP particle count); does not violate `ladder_search_depth=1` (EX-091).

## Hypothesis

On a **new** 10-game prefix vs `macondo-hasty-cgp`, `SearchAgent` with **trials=8** (candidates=6, depth-1 @ 2500 ms unchanged) improves mean spread enough for **significant_win** per `classify_prefix_panel` vs EX-099 (trials=4).

## Protocol

- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`
- `--search-trials 8`
- Opponent: `macondo-hasty-cgp` (formal rung 1 per **D-NWL23-HASTY-ORACLE B**)
- `SCRABBLE_ENGINE=rust`; NWL23 CGP

## Seeds

`20262421` … `20262430` (10 games) — registered in `benchmark-seeds.md`.

## Gates

S4 `classify_prefix_panel` defaults (unchanged).

## Non-goals

No default promotion; no threshold edits; no `ladder_search_depth` change; EX-093–096 do not substitute for rung 1 clear.
