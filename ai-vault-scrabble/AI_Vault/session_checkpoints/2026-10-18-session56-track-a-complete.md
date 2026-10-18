# Session 56 — Track A CGP bot oracle complete

**Date:** 2026-10-18  
**git:** `e619cde` (dirty)

## Done

- **A-1–A-2:** `docs/plan/macondo-cgp-bot.md`, `cmd/macondo-cgp-bot`, `.tools/macondo-cgp-bot.exe`
- **A-3–A-5:** `macondo_bot_play`, registry, `macondo_match` dispatch, tests
- **A-6:** `validate_macondo_cgp_bot.py` exit 0
- **A-7:** EX-051 prereg + prefix; gate **significant_win**; `S4_ladder_state.md` updated

## Commands

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
python scripts/validate_macondo_cgp_bot.py
python scripts/s4_macondo_climb.py --base-seed 20261941 --games 10 --experiment-id EX-051 --macondo-opponent macondo-no-leave --json-out AI_Vault/experiments/bench-external/EX-051_macondo_no_leave_20261941_10games.json --overwrite
```

## Gates

- pytest: **303 passed**, 1 skipped (~358 s)
- EX-051: mean spread **+61.6**, `classify_prefix_panel` **significant_win**

`LOOP|initiative=S4-A-cgp-oracle|open_tasks=0|last_gate=PASS`

`DONE|S4-A-cgp-oracle|result=A-1..A-7|decision=D-S4-ORACLE-NL|tests=pytest|artifacts=EX-051;macondo-cgp-bot|next=rung3_helper_or_Track_B`

### Plain language summary

Macondo **NO_LEAVE** can now be played fairly move-by-move over CGP via a small Go helper binary. The S4 ladder **rung 2** prefix shows our engine still wins strongly against that bot on held-out seeds; **HASTY** remains on the old Lua path so EX-049 stays comparable.

### What you should do next

1. Build `macondo-cgp-bot.exe` on any machine that runs panels (Go 1.23+).
2. For rung 3+, extend the helper pattern to `HASTY_PLUS_ENDGAME` / level bots, or spike upstream Lua `BestPlay`.
3. Track B (EX-050 depth-2) remains owner-not-approved per `tasks/plan.md`.
