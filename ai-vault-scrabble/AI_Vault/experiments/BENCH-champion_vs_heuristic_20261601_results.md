# BENCH — champion vs heuristic on held-out panel

**Not an adoption claim.** Baseline only for P0 / six-month initiative.

## Command

```text
cd ai-vault-scrabble
set SCRABBLE_NATIVE=1
python scripts/run_strength_panel.py --games 40 --base-seed 20261601 --json-out AI_Vault/experiments/BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json --overwrite
```

Wall time (script): **725.3 s** (~12.1 min). JSON `total_wall_seconds`: **721.1 s**.

## Config

- Agents: `search` (A) vs `heuristic` (B)
- Seeds: `20261601` … `20261640` (`base_seed + index`)
- Champion search: 6×4, `max_score` reply, `legacy` rollout, depth 1, exact endgame on
- Lexicon: ENABLE
- `movegen_backend`: native
- Git: `4ee5c1e54821204ae6d306fb7bbf45caa061940d`

## Summary

| Metric | Value |
| --- | --- |
| W–D–L | 13–0–27 |
| Score rate | 0.325 |
| Mean spread (search as A) | **−49.25** |
| 95% CI spread | −82.45 to −16.05 |

## Artifact

`AI_Vault/experiments/BENCH-champion_vs_heuristic_20261601_40games_2026-10-16.json`

## Next

EX-036 prefix (`reply_eval=max_equity` vs control) per `EX-036_reply_model_preregistration.md`.
