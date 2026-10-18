# EX-051 — S4 ladder rung 2 (`macondo-no-leave`) prefix

**Status:** **COMPLETE** — prefix **significant_win** (ladder probe; not champion adoption).

## Intervention

Track A CGP bot helper (`.tools/macondo-cgp-bot.exe`, `BestPlay(NO_LEAVE_BOT)`). Opponent id `macondo-no-leave`, `oracle=cgp_bot`.

## Environment

| Item | Value |
| --- | --- |
| Macondo | v0.13.8 (`14c080b57608`) |
| Helper | `macondo-cgp-bot` built from `ai-vault-scrabble/cmd/macondo-cgp-bot` |
| Lexicon | enable1 / ENABLE1.kwg |
| Champion | SearchAgent rust depth-1, 6×4, legacy |

## A-6 smoke

`python scripts/validate_macondo_cgp_bot.py` — exit 0; `no_leave_vs_lua=5` on seeds `20261701`–`20261703`.  
Note: `BestPlay(HASTY_BOT)` ≠ Lua `gen`#1 on 5/36 CGPs (documented); ladder HASTY remains Lua.

## Prefix (10 games)

| Field | Value |
| --- | --- |
| Seeds | `20261941` … `20261950` |
| W–D–L | **8–0–2** |
| Mean spread (search − Macondo) | **+61.6** |
| 95% CI | **+13.3 to +110.0** |
| Wall time | **37.6 s** |
| `classify_prefix_panel` | **significant_win** |
| git HEAD | `e619cded36b59a82ee01fdfc433e974980f55d6f` |
| Artifact | `bench-external/EX-051_macondo_no_leave_20261941_10games.json` |

## Disposition

- **Rung 2 CLEARED** for ladder climb (search dominates NO_LEAVE on prefix; opponent is a distinct policy vs Lua HASTY).
- **No** champion default change.
- Rung 3+ still **BLOCKED** without CGP helpers for other `BotCode`s.
