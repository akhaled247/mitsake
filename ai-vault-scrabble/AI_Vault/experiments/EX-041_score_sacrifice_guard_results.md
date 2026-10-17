# EX-041 — Score-sacrifice guard (adopted)

**Status:** **ADOPT** (D-041). Default `reject_score_sacrifice_override=True`.

## Hypothesis

Blocking rollout overrides that **lower immediate score** vs equity rank-1 removes the harmful override mass (EX-034) while keeping beneficial overrides (EX-035 mechanism).

## Artifacts

| Panel | File | Mean spread (search vs heuristic) |
| --- | --- | --- |
| P0 champion (40) | `BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json` | **−49.25** |
| EX-041 guard (40) | `EX-041_guard_vs_heuristic_20261601_40games.json` | **+4.0** (20–20) |
| EX-041 guard (10) | `EX-041_guard_vs_heuristic_20261601_10games.json` | **+27.3** (6–4) |

Paired Δspread (guard − champion), same 40 seeds: **+53.25**, 95% CI **+13.61 to +92.89**.

## Command (reproduce guard panel)

```text
cd ai-vault-scrabble
set SCRABBLE_NATIVE=1
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261601 --search-reject-score-sacrifice-override --json-out AI_Vault/experiments/EX-041_guard_vs_heuristic_20261601_40games.json --overwrite
```

Wall: **2459.7 s** (40 games, native).

## Research (why champion failed)

- **4 trials × 6 candidates** is far below Maven/Quackle (~300 iterations): high-variance rollout rankings ([Breaking the Game](http://www.breakingthegame.net/cpu)).
- Overrides that **sacrifice points** were systematically harmful (EX-034); guard is a **static-layer gate** before noisy MC overrides equity (cf. Quackle kibitzer + sim).

## Post-mortem paths if spread stalls

1. More trials / paired racks (EX-042 budget).
2. `equity_minus_reply_score` rollout (EX-037).
3. Global analysis reply model ([GTOal](https://gtoal.com/wordgames/scrabble_solver/analysis.html)) — not implemented.

## Decision

Promote guard default; champion id `champion-guarded-legacy-depth1`.
