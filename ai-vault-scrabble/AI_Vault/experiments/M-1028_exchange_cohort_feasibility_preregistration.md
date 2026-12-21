# M-1028 — exchange-observed cohort feasibility diagnostic (seedless)

**Status:** CLOSED **FEASIBILITY_GATES_FAILED (G4)** / **NO ENGINE CHANGE** (2026-12-13). Closeout `M-1028_closeout.md`; results `M-1028_diagnostic.json`. **M-1029** exchange-posterior implementation **not** authorized. **No** Macondo / official seeds (**next unused 20301475**). **No** `SearchAgent` / implementation treatment on this route.

## Hypothesis context (distinct mechanism — not exercised here)

After **M-1027** (G4 **fail**, **0/12** opponent exchange in **4**-ply warm-up), a future **`exchange_count_observed_play_posterior`** opt-in would use public bag/rack deltas on opponent **exchange** turns. This diagnostic only asks whether a **fixed** warm-up protocol yields enough **exchange-last** public states for a later screen — without seed search or outcome-based fixture selection.

## Prior broad scan — INTERRUPTED / INCOMPLETE (do not rerun)

An **unregistered** exploratory feasibility scan was started in a prior session before this prereg existed:

- **Seed enumeration:** `102820007` through `102839997` inclusive, step **10** (up to **2000** seeds per pass).
- **Warm-up lengths:** **seven** ply counts (including **12** among them; full set not retained as artifact).
- **Target metric (exploratory only):** last opponent transition `exchange` with bag ≥ **7** at decision — used to **inform** protocol design only.
- **Outcome:** **INTERRUPTED_INCOMPLETE** — session ended before any scan completed; **no** `M-1028_*.json`, closeout, or preregistered gates. **Do not rerun** this broad scan; it is **invalid** as evidence.

This prereg **supersedes** cohort formation: exactly **12** pre-announced seeds, one warm-up length, treatment-blind.

## Fixed fixture protocol (exact — no substitution)

| Field | Value |
| --- | --- |
| Seeds | **102820007, 102820017, …, 102820117** (12 fixtures, step **10**) |
| Warm-up | `Game.new(seed)` + **12** consecutive `GreedyAgent.choose` plies (same agent/lexicon as M-10xx diagnostics) |
| Decision snapshot | Public state **after** warm-up; require `bag_count` ≥ **7** |
| Belief pair | Last `(own_view, own_move)` before current view — last opponent transition inferred only from public fields |

**Forbidden:** Macondo/official seeds; alternative seeds; warm-up length changes post hoc; substituting fixtures by exchange prevalence; any `SearchAgent` or `exchange_count_observed_play_posterior` wiring.

**Forbidden seed prefixes (prior cohorts):** **100110xxx–102710xxx**, **9971xxxx**, **9981xxxx**.

## Diagnostic probes (per fixture — descriptive only)

1. **Warm-up opponent transition counts** — tally `play` / `exchange` / `pass` / `unknown` on opponent turns between our moves (same classifier as M-1027).
2. **Final opponent transition** — classify last transition before decision snapshot: `play` \| `exchange` \| `pass` \| `unknown`.
3. **Inferred exchange tile count** (only when kind = `exchange`) — from public **bag_count** and **opponent_rack_size** deltas after our last play; no private rack reads.
4. **Integrity fields** — `bag_count`, `opponent_rack_size`, board unchanged flag for exchange classification, `unknown` reason if any.

**Explicitly excluded:** root search, paired arms, posterior update, held-out regret, engine default changes.

## Prospective gates

| Gate | Criterion |
| --- | --- |
| G1 | Focused pytest **pass** (`test_m1028_*`, no `--execute` in CI) |
| G2 | **12/12** fixtures `bag_count` ≥ **7** at decision |
| G3 | **12/12** last opponent transitions **not** `unknown` (no data ambiguity) |
| G4 | **≥ 3/12** fixtures with **final** opponent transition = **`exchange`** |
| G5 | Write `M-1028_diagnostic.json`, `M-1028_diagnostic.md`, `M-1028_closeout.md` |

**G4 pass + G3 pass:** **AUTHORIZE_SEPARATE_M-1029_PREREG** — implementation + local **12×64** paired screen for `exchange_count_observed_play_posterior` vs `uniform` on this same fixture list (new experiment id; **not** silent continuation of M-1028).

**G4 fail OR G3 fail:** close M-1028 with exact counts; **no** implementation; select a **distinct** engine lever under LOOP (not M-1029).

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1028_exchange_cohort_feasibility_diagnostic.py -q
.\.venv\Scripts\python.exe scripts/m1028_exchange_cohort_feasibility_diagnostic.py --validate-only
.\.venv\Scripts\python.exe scripts/m1028_exchange_cohort_feasibility_diagnostic.py --execute --overwrite
```

## Artifacts

- Prereg: this file
- Runner: `mitsake/scripts/m1028_exchange_cohort_feasibility_diagnostic.py`
- Tests: `mitsake/tests/test_m1028_exchange_cohort_feasibility_diagnostic.py`
- Results: `M-1028_diagnostic.json`, `M-1028_diagnostic.md`, `M-1028_closeout.md`

Preserve **M-1027** closeout and artifacts unchanged.