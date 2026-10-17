# Session checkpoint — 2026-10-16 session 37 P0 benchmark

## Delta

- Held-out seed registry: `docs/plan/benchmark-seeds.md`
- Panel runner: `scripts/run_strength_panel.py` + `tests/test_run_strength_panel.py`
- P0 baseline: search vs heuristic, 40 games, seeds `20261601`–`20261640`, mean spread **−49.25** (native)
- OSS placeholder: `docs/plan/benchmark-opponents.md`, `AI_Vault/experiments/bench-external/README.md`
- EX-036 prereg (planned): `EX-036_reply_model_preregistration.md`

## Git

- Branch `main`, HEAD `4ee5c1e54821204ae6d306fb7bbf45caa061940d`. Dirty. No reset, commit, or push.

## Commands

- `python -m pytest tests/test_run_strength_panel.py -q` — exit 0 (6 passed)
- `python scripts/run_strength_panel.py --games 2 --base-seed 20261601 --json-out AI_Vault/experiments/BENCH-smoke_20261601_2games.json --overwrite` — exit 0
- `SCRABBLE_NATIVE=1 python scripts/run_strength_panel.py --games 40 --base-seed 20261601 --json-out AI_Vault/experiments/BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json --overwrite` — exit 0, wall ~725 s

## Artifacts

- `AI_Vault/experiments/BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json`
- `AI_Vault/experiments/BENCH-champion_vs_heuristic_20261601_results.md`

## Resume

Implement EX-036 **prefix** (10 games, seeds `20261641`–`20261650`): paired control vs `max_equity` reply. No champion default change without main-sample bar.
