# Session 57 — Track A closed (A-8 fast oracle smoke)

**Date:** 2026-10-18  
**git:** `e619cde` (dirty)

## Done

- **A-8:** `validate_macondo_cgp_all_bots.py --fast-only` exit 0 (10 panel-ready static/level bots)
- **D-S4-HPEG:** Rung 3 `macondo-hasty-plus-eg` documented SKIP (upstream `eliteBestPlay` nil simmer)
- `iter_cgp_bot_opponents(..., fast_only=True)` + unit test

## Commands

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest tests/test_macondo_cgp_bot.py -q
.\.venv\Scripts\python.exe scripts\validate_macondo_cgp_all_bots.py --fast-only
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Gates

- pytest: **310 passed**, 1 skipped (full suite after A-8)
- A-8 fast smoke: **10/10** OK

`LOOP|initiative=S4-A-cgp-oracle|open_tasks=0|last_gate=PASS|last_slice=A-8`

`DONE|S4-A-cgp-oracle|result=A-1..A-8|decision=D-S4-ORACLE-NL,D-S4-HPEG|tests=pytest|artifacts=EX-051;A-8-smoke|next=EX-052-level1-prefix`

### Plain language summary

Track A is finished: the Macondo CGP helper can drive every **fast** ladder bot we can fairly query (NO_LEAVE plus all level bots). Rung 3 (Hasty+endgame) is skipped because Macondo’s own code crashes on a normal opening—not because our bridge is missing. EX-051 already cleared rung 2 with a strong prefix win.

### What you should do next

1. Preregister **EX-052** prefix vs `macondo-level1-common` on seeds `20261951+` (new block).
2. Build `macondo-cgp-bot.exe` on any machine running panels (`docs/plan/macondo-cgp-bot.md`).
3. Simming rungs: run `validate_macondo_cgp_all_bots.py` without `--fast-only` only when you accept long subprocess timeouts.
4. Track B (EX-050 depth-2) remains owner-not-approved per `tasks/plan.md`.
5. Commit the dirty tree when you want these artifacts on `main`.
