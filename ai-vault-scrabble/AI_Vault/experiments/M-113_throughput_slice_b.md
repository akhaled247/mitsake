# M-113 — Throughput slice B (micro-bench vs pre-M-112)

**Session:** S-ENGINE-CORE-V2 / M-113 (2026-10-23)  
**Git:** `4a22c28` (dirty; includes M-112 `search.rs`)  
**Baseline:** M-110 artifacts = **pre-M-112** rust depth-2 (same court, before cap-path optimizations).  
**Treatment:** M-112+ tree (bag scratch + cap-hit fast path). **No second code slice** (M-112 was not doc-only).

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe -m maturin develop --release

.\.venv\Scripts\python.exe scripts/profile_search_three_positions.py ^
  --rollout-depth 2 --rollout-depth-ms-cap 1200 --candidates 12 --trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/M-113_profile_three_positions_ex182.json --overwrite

.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py ^
  > AI_Vault/experiments/M-113_profile_union_cap_hits.json
```

**Profiling hook (this session):** `profile_union_court_cap_hits.py` now records `wall_seconds` per fixture and self-play `wall_seconds` + `mean_rollout_elapsed_ms_per_decision`.

**Macondo / SC-RUN wall:** Not re-run — M-110 memo binds **external subprocess** (~94% of EX-182 10g bench); in-process wins here do not move panel wall materially. Formal promotion timing remains **M-115** (`EX-190` prereg first).

## Fixture one-shot (`wall_seconds`, EX-182 court)

| Fixture | Pre-M-110 | M-113 confirm | Δ vs M-110 |
| --- | ---: | ---: | ---: |
| `opening_seed7` | 3.173 | **2.649** | **−16.5%** |
| `after_one_greedy_opening` | 1.340 | **0.980** | **−26.9%** |
| `empty_bag_8_rack_tiles` | 0.039 | **0.030** | **−23.1%** |

Union script (same fixtures, seed 0): opening **2.777 s**, mid-opening **0.996 s**, endgame **0.031 s** — same notations as M-110.

**Move stability:** All fixture notations match M-110 (`8D PIBAL 24`, `E5 ANCIENT 36`, `H8 AW 5`).

## Self-play (`opening_seed7`, seed base 20263241, ≤36 plies)

| Metric | Pre-M-110 | M-113 |
| --- | ---: | ---: |
| Decisions | 24 | 24 |
| `depth2_cap_hit_fraction` | **0.7083** | **0.5000** |
| `wall_seconds` | *(not recorded)* | **31.80** |
| `mean_rollout_elapsed_ms_per_decision` | *(not recorded)* | **1324.9** |

Lower cap-hit rate with unchanged court kwargs indicates **more full depth-2 mass fits under the 1200 ms cap** after M-112 (expected when per-trial work is cheaper). Self-play scores differ run-to-run (stochastic rollouts); not a strength claim.

## Verdict

| Item | Result |
| --- | --- |
| Throughput vs pre-M-112 | **PASS** — double-digit % fixture wall reduction; cap-hit fraction down in self-play |
| Second code slice | **Skipped** (not required; M-112 shipped rust change) |
| Panel / SC-RUN | **Deferred** to M-115 per phase plan |

## Artifacts

| File | Role |
| --- | --- |
| `M-113_throughput_slice_b.md` | This note |
| `M-113_profile_three_positions_ex182.json` | Fixture profile |
| `M-113_profile_union_cap_hits.json` | Fixtures + self-play |
| `M-110_profile_three_positions_ex182.json` | Pre-M-112 baseline |
| `M-110_profile_union_cap_hits_stdout.json` | Pre-M-112 cap-hit baseline |

## Next

**M-114:** Preregister **EX-190** (one general search knob) + seeds in `benchmark-seeds.md`.
