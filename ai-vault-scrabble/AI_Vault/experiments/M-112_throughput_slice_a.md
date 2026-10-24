# M-112 — Throughput slice A (Rust depth-2 cap path)

**Session:** S-ENGINE-CORE-V2 / M-112 (2026-10-23)  
**Git:** `4a22c28` (dirty tree)  
**Scope:** Per `M-111_gaddag_go_no_go.md` — depth-2 rollout / cap utilization (no GADDAG).

## Change

`scrabble_native/src/search.rs` — `search_choose_depth2`:

1. **Reused bag scratch** — `reset_bag_from_unseen` + one `bag_scratch` per decision instead of allocating `unseen_to_bag` on every depth-2 trial.
2. **Cap-hit fast path** — once `depth2_cap_hit` is set, skip `multiset_legal_sample` and depth-2 attempts; go straight to depth-1 fallback (same totals semantics as before).

No champion default changes. No new CLI flags.

## Build

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m maturin develop --release
```

## Tests

```text
python -m pytest --tb=line --override-ini addopts= -q
```

**Result:** 363 passed, 1 skipped (2026-10-23).

Parity: `tests/test_rust_depth2_parity.py`, `tests/test_depth2_rollout.py`, `tests/test_rust_depth2_telemetry.py`.

## Micro-bench (EX-182 court fixtures)

Command:

```text
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/profile_search_three_positions.py ^
  --rollout-depth 2 --rollout-depth-ms-cap 1200 --candidates 12 --trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/M-112_profile_three_positions_ex182.json --overwrite
```

| Fixture | M-110 `wall_seconds` | M-112 `wall_seconds` | Δ | Move (notation) |
| --- | ---: | ---: | ---: | --- |
| `opening_seed7` | 3.173 | **2.945** | **−7.2%** | 8D PIBAL 24 (unchanged) |
| `after_one_greedy_opening` | 1.340 | **1.054** | **−21.3%** | E5 ANCIENT 36 (unchanged) |
| `empty_bag_8_rack_tiles` | 0.039 | **0.033** | **−15.4%** | H8 AW 5 (unchanged) |

**Note:** Faster decisions complete more full depth-2 trials before the ms cap binds (`opening_seed7`: full trials 92→106, fallbacks 84→70); chosen moves unchanged on all three fixtures.

## Artifacts

| File | Role |
| --- | --- |
| `M-112_throughput_slice_a.md` | This note |
| `M-112_profile_three_positions_ex182.json` | Post-change profile JSON |
| `scrabble_native/src/search.rs` | Implementation |

## Next

**M-113:** Micro-bench / whole-game wall vs pre-M-112 baseline (or second slice if needed).
