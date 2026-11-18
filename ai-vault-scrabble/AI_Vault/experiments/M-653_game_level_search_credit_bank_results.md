# M653 results: game-level search-credit ledger

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1). **Disposition:** ledger arithmetic passed; replay exposed material measurement mismatch and the preregistered live-feasibility gate is inconclusive. No game/strength claim, no Macondo panel, no seed use, and no production/default/champion change.

## Procedure and deviation

The pure ledger implements fixed 1,200ms credit per own turn, a 6,000ms hard per-turn requested cap, and signed debt. Frozen M649 control/treatment per-turn rows were replayed by search seat, charging full `decision_elapsed_ms`. This was a resource-only trace; match outcomes were not recomputed. Thirteen focused tests passed for carry, clamping, debt, zero caps, finite inputs, decision ordering, conservation, and per-game/player isolation.

The implementation and test ran before a formal source-hash freeze was created. This is a sequencing deviation from the reproduction record; the deterministic result is retained as exploratory and is not independent confirmation. M649's original input freeze is preserved. A post-run artifact inventory will hash the exact implementation, tests, replay, inputs, and output; it must not be represented as a pre-run freeze.

## Observations

Across 20 M649 games, the ledger issued a zero search cap on 31 of 240 search decisions in seven games; the longest observed consecutive zero-cap run was nine turns. Full recorded decision wall exceeded the ledger's requested cap in 89/240 replayed decisions. The largest excess was 2,030.215ms. The replay's accounting identity held for every game. The within-arm resource summaries were:

| M649 source arm | Decisions | Zero-cap decisions | Decisions above requested cap | Games ending in debt |
|---|---:|---:|---:|---:|
| Control | 115 | 13 | 44 | 1/10 |
| Treatment | 125 | 18 | 45 | 1/10 |

These are hypothetical ledger outputs over turn timings produced by M649's original fixed-cap policy. They do not predict what a banked/capfill treatment would consume: reducing a future cap changes the turn time, and extra cap changes work. `decision_elapsed_ms` also includes setup and root-generation work that the controller cannot necessarily interrupt at the same boundary. Therefore the zero-cap/debt pattern is a warning, not a valid falsification of the search-credit mechanism. No match outcome was used.

## Disposition and next experiment

Tier 1 passed for ledger arithmetic and deterministic replay. The live feasibility claim remains **unresolved** because M649 does not record elapsed time specifically over the depth-2 cap-metered interval, while full decision wall is an overbroad charge for this proposed controller. Do not integrate the ledger or claim useful compute transfer. First conduct a separate runtime-instrumentation audit/prototype to expose, on local deterministic fixtures, the exact elapsed interval used by the existing cap check and its uninterruptible overrun. Freeze that telemetry before any prospective replay. Keep the substantive family streak at Compute = 1; infrastructure-only measurement work does not advance/reset it.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_game_search_budget.py -q
.\.venv\Scripts\python.exe scripts\m653_game_budget_replay.py
```

Artifacts: `M-653_post_M652_research_slate.md`, `M-653_game_level_search_credit_bank_preregistration.md`, `M-653_game_budget_replay.json`, `mitsake/scrabble_engine/game_search_budget.py`, `mitsake/tests/test_game_search_budget.py`, and `mitsake/scripts/m653_game_budget_replay.py`.
