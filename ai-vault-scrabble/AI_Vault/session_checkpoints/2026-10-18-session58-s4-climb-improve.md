# Session 58 — S4-CLIMB-IMPROVE complete (S4-TOP blocked)

**Date:** 2026-10-18  
**git:** `8c0b02e` (dirty)

## Done

- P-0 seeds; EX-052–059 ladder panels (batch); EX-060 ambiguous on level5-prob
- Track B: EX-050 SC-RUN pass, prefix fail **NO_ADOPT** (**D-S4-EX050**)
- EX-068 trials=8 ambiguous; **EX-069** depth-2 ladder re-probe **significant_win** (**D-S4-L5-D2**)
- Harness: `--search-trials`, `--search-rollout-depth*` on `ex043` / `s4_macondo_climb`
- C-5: `validate_macondo_cgp_all_bots.py` full smoke exit 0
- EX-061 simming panel **BLOCKED** — missing `leaves.klv2` (**D-S4-SIMMING-DATA**)

## Commands

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts\s4_macondo_climb.py --base-seed 20262121 --experiment-id EX-069 --macondo-opponent macondo-level5-prob --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --json-out AI_Vault/experiments/bench-external/EX-069_macondo-level5-prob_20262121_10games.json --overwrite
```

## Gates

- pytest: **310 passed**, 1 skipped

`LOOP|initiative=S4-CLIMB-IMPROVE|open_tasks=0|last_gate=PASS|s4_top=BLOCKED`

`DONE|S4-CLIMB-IMPROVE|result=fast_ladder_cleared_through_level5;EX-050_NO_ADOPT;EX-069_ladder_depth2|decision=D-S4-EX050,D-S4-L5-D2,D-S4-SIMMING-DATA|tests=pytest_310|artifacts=EX-052..069;EX-S4-CLIMB_batch|next=vendor_macondo_strategy_leaves_then_EX-061`

### Plain language summary

We climbed every **fast** Macondo bot through level 5 probabilistic. Champion depth-1 was enough until level 5, where results were noisy; a **ladder-only** depth-2 setting cleared that rung with a strong win. Depth-2 did **not** pass the internal heuristic adoption bar, so defaults stay depth-1. Simming and fast-ml rungs cannot be measured in full games yet because Macondo leave-value data files are missing from the local Macondo install.

### What you should do next

1. Add ENABLE1-compatible `leaves.klv2` under `.tools/macondo-v0.13.8/data/strategy/` (per Macondo docs), then rerun **EX-061–065** with depth-2 ladder kwargs.
2. Commit the dirty tree when ready.
3. Do not promote depth-2 to champion without a new adoption EX beating the heuristic bar.
