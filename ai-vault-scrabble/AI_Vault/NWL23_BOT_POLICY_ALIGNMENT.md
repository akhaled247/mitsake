# NWL23 bot policy alignment (N-9)

**Date:** 2026-10-18

## Macondo vs SearchAgent (champion defaults)

| Dimension | Macondo NWL23 bots | Our `SearchAgent` |
| --- | --- | --- |
| Lexicon | `NWL23.kwg` CGP | `lexicons/nwl23.txt` (exported from same kwg) |
| Leave equity | `NWL23.klv2` | **`evaluate.leave_value`** → `klv2_reader` when klv2 present |
| Reply model | Bot-specific (HASTY score, level sim, simming MC) | `reply_eval=max_score`, `rollout_utility=legacy`, depth-1 |
| Endgame | Full simming on NWL23 | WESPA double; exact ≤6 tiles |
| Stochastic bots | SIMMING / FAST_ML / elite | Fixed trials=4, candidates=6 |

## ENABLE legacy

- `effective_cgp_bot_code` NO_EG fallback applies only when CGP lexicon is **ENABLE1**.
- ENABLE panels are regression-only; ladder promotion court is **NWL23** per D-NWL23-SUPERSEDE.

## Action items (N-10+)

- [x] NWL23 leaves wired via klv2 on default path
- [ ] Re-climb ladder EX-092+ on seeds `20262231+` (see `tasks/todo.md` N-15…)
- [ ] CSW24 extension post-elite
