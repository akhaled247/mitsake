---
title: Stub benchmark harness replaced
audience: agent
agent_load: default
---

# 2026-12-06 replace stub `benchmarks/benchmark.py`

## Route

- LOOP `NWL23-MACONDO-ELITE` / `REPLACE_STUB_BENCHMARK_HARNESS` / `DONE`
- next `PERFORMANCE_CYCLES_COMPARE_TO_HARNESS_BASELINE_NO_PROMOTION`
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit.

## Seeds (registered before match)

| Field | Value |
| --- | --- |
| Block | `20298311`–`20298314` (4 games) |
| Registry | `docs/plan/benchmark-seeds.md` |
| Forbidden unused | P0 `20261601`–`20261640`; M952 `20298111`–`20298150`; M956 `20298271`–`20298310` |
| Next fresh | `20298315` |

## Availability (this host)

- Local NWL23 text lexicon: `mitsake/lexicons/nwl23.txt` (engine-development use; not copied to cloud)
- Native extension importable from `mitsake/.venv`
- Macondo v0.13.8 + `NWL23.kwg` present under `.tools/macondo-v0.13.8`; **panel not run** (first baseline is frozen heuristic)

## Commands

- `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` → **1519 passed, 1 skipped, 783.62s** (exit 0)
- Root `python3 benchmarks/benchmark.py` → exit 0

## Measured baseline (not an improvement)

| Metric | Value |
| --- | --- |
| Moves/Sec | **243327.23** legal plays/s (`generate_plays_max_score`; 406 plays; warmup 3; timed 20; wall 0.033s) |
| Win Rate | **50.0%** = `score_rate` 0.5 vs **frozen heuristic** |
| score_rate SE / 95% CI | 0.289; **−0.066 to 1.066** |
| mean spread / 95% CI | **+62.0** (**−74.6 to +198.6**) |
| W/D/L | 2–0–2 |
| Engine | rust + native movegen |
| Opponent | frozen heuristic (6×4, max_score, legacy, depth 1) — **not Macondo** |
| Macondo field | skip string (not 0.0%) |
| git | `d4f07ba4e522b980c80b48cebc75adea2bdd1149` dirty |
| Artifacts | `experiments/BENCH-root-harness-20298311.json`, `experiments/BENCH-champion_vs_heuristic_20298311_4games.json` (overwrite refused) |

Dirty correctness-gate tree left in place. No promotion. 4-game CI is wide; do not treat as strength evidence.
