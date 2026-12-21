# M-1010 — depth-2 bingo quiescence extension (local seedless screen)

**Status:** **CLOSED / INTERRUPTED BEFORE RESULT / DUPLICATE OF EX-231** — do not invoke or retune. Same `bingo_quiescence_extension` mechanism as `EX-231_bingo_quiescence_results.md` (confirm mean **−34.35**, 95% CI **[−78.40, +9.70]**, ambiguous / no promotion). No `M-1010_profile.json`; runner removed unrun. See `M-1010_depth2_bingo_quiescence_closeout.md`.

## Motivation (source-backed)

- M-966 costly-loss diagnostic (`M-995_m966_costly_position_diagnostic.json`) motivates better tactical rollout depth on high-leverage lines without repeating closed allocator/rebalance knobs.
- **EX-231** / `EX-231_bingo_quiescence_preregistration.md`: when a sampled opponent reply is a seven-tile bingo with bag remaining, extend that trial one opponent/our ply pair (effective depth 4). Macondo confirm mean **−34.35** (ambiguous); court was **8×12 @ 1200 ms**.
- **Hypothesis:** On the serial **12×64** spread court (`EX-256`-style fixed work), selective bingo-line extension improves held-out depth-2 spread regret vs `score`-only depth-2 at acceptable root wall vs control.

## Mechanism

| Arm | `bingo_quiescence_extension` |
| --- | --- |
| Control | `false` |
| Treatment | `true` |

Implementation: existing `should_extend_bingo_line` / `BINGO_QUIESCENCE_EXTENSIONS` in `mitsake/scrabble_native/src/search.rs` (no champion default).

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `depth2_objective=spread`, `depth2_transition=legacy`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Distinct from:** EX-199 / M-1009 trial rebalance; M-1005 partial CRN; M-1006 `score_exch`; M-1007 `threat_min_top4`; EX-215/216 reply overlays; closed allocators/PEG/winPct/margin-weight; Macondo seeds **20301395–20301434** (consumed).

## Local court

**Fixtures (12):** 101010007 … 101010117 (step 10).

**Generation:** `Game.new(seed=fixture_seed)` + **4** greedy plies; decision with bag ≥ 7.

**Search seed:** `fixture_seed ^ 0x1010A000`. Held-out regret: 32 racks via `diagnostic_shared_trial_racks` with `fixture_seed ^ 0x1010B000`.

**Forbidden cohorts:** 100110xxx–100910xxx, 9981xxxx, 9971xxxx, official consumed Macondo blocks.

## Prospective gates (no post-hoc changes)

**Correctness:** focused M-1010 pytest pass; repeatable actions; `simulations==768`, no fallback, no cap hit; control `depth2_bingo_extension_trials==0`; treatment extensions > 0 on ≥3/12 positions.

**Effect:** action change ≥3/12; mean held-out spread regret reduction ≥0.25.

**Cost:** root wall geomean ratio ≤1.35; worst ≤2.0; CPU geomean descriptive.

**Disposition:** any fail → NO ADVANCE (opt-in flag only; no rollback required); pass → retain opt-in pending external evaluation; no champion default.

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1010_depth2_bingo_quiescence_screen.py -q
.\.venv\Scripts\python.exe scripts/m1010_depth2_bingo_quiescence_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1010_depth2_bingo_quiescence_local_screen.py --execute --overwrite
```

## Artifacts

Runner `mitsake/scripts/m1010_depth2_bingo_quiescence_local_screen.py`; tests `mitsake/tests/test_m1010_depth2_bingo_quiescence_screen.py`; results `M-1010_profile.json` / `.md`, closeout `M-1010_depth2_bingo_quiescence_closeout.md`.