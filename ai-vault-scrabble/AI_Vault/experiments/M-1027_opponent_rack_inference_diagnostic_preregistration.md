# M-1027 — opponent rack inference diagnostic (seedless)

**Status:** CLOSED **DIAGNOSTIC_GATES_FAILED (G4)** / **NO ENGINE CHANGE** (2026-12-13). Closeout `M-1027_closeout.md`; results `M-1027_diagnostic.json`. **No** Macondo / official seeds (**next unused 20301475**).

## Selection

See `M-1027_source_selection_analysis.md`. No genuinely **new** implementable mechanism cleared for an M-1027 treatment screen; run diagnostic and nominate M-1028.

## Fixtures (12)

**102710007, 102710017, …, 102710117** — `Game.new(seed)` + **4** greedy plies; require bag ≥ **7** at decision.

**Forbidden seed prefixes:** all prior **100110xxx–102610xxx** cohort families, **9971xxxx**, **9981xxxx**.

## Diagnostic probes (per position)

1. **Opponent turn mix** during 4-ply warm-up (counts of play / exchange / pass by opponent).
2. **Last transition** before root decision: classify `play` | `exchange` | `pass` | `unknown`.
3. **Play-turn inference:** `update_draw_conditioned_rack_posterior` on last `(own_view, own_move, current_view)` — record `updated`, `fallback_reason`, `particle_count`, `effective_sample_size` (descriptive reference only).
4. **Uniform vs reference posterior root action:** paired `SearchAgent.choose` on same public state:
   - control: `opponent_rack_model=uniform`
   - reference: `opponent_rack_model=draw_conditioned_observed_play` (existing; **not** M-1027 treatment)
   - Court: serial **12×64**, `rollout_depth_ms_cap=6000` ms, `equity_score_union`, spread objective, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.
5. **Held-out spread regret** (32 racks, diagnostic legacy transition) for control vs reference when actions differ.

## Prospective diagnostic gates

| Gate | Criterion |
| --- | --- |
| G1 | Focused pytest **pass** (`test_m1027_*`, no `--execute` in CI) |
| G2 | **12/12** fixtures bag ≥ 7 |
| G3 | **≥ 6/12** positions with last opponent transition = **play** (draw-conditioned path eligible in principle) |
| G4 | **≥ 1/12** positions with opponent **exchange** in warm-up (validates M-1028 motivation) |
| G5 | Report root action match rate uniform vs draw-conditioned and positions where held-out regret ordering flips |

**Pass:** write `M-1027_diagnostic.json`, closeout, **AUTHORIZE_M-1028_PREREG** for `exchange_count_observed_play_posterior` when G4 holds.

**Fail G3 only:** still close diagnostic; M-1028 nomination requires amended cohort (longer warm-up) in its own prereg.

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1027_opponent_rack_inference_diagnostic.py -q
.\.venv\Scripts\python.exe scripts/m1027_opponent_rack_inference_diagnostic.py --validate-only
.\.venv\Scripts\python.exe scripts/m1027_opponent_rack_inference_diagnostic.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1027_opponent_rack_inference_diagnostic.py`
- Tests: `mitsake/tests/test_m1027_opponent_rack_inference_diagnostic.py`
- Results: `M-1027_diagnostic.json`, `M-1027_diagnostic.md`, `M-1027_closeout.md`