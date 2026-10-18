# Session 53 — EX-047 STOP, EX-048 OSS pass

**Date:** 2026-10-17  
**git:** `f55bba23cdef6c55f89adc533834a3d698c8dd60` (dirty)

## Done

- **P1-0–P1-3:** EX-047 prereg, `ex047_depth2_cap_rust.py`, unit tests
- **P1-4:** EX-047 profile ratio **0.548** PASS
- **P1-5:** EX-047 probe **STOP_AT_RUNTIME_GATE** (2089 s conservative); **D-047**
- **EX-048:** Macondo remeasure on rust champion — prefix **+11.5**, main **+24.1**; **D-048**

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex047_depth2_cap_rust.py --stage profile
.\.venv\Scripts\python.exe scripts/ex047_depth2_cap_rust.py --stage probe
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --base-seed 20261851 --games 10 --json-out AI_Vault/experiments/bench-external/EX-048_macondo_prefix_20261851_10games.json --overwrite
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --base-seed 20261871 --games 20 --json-out AI_Vault/experiments/bench-external/EX-048_macondo_main_20261871_20games.json --overwrite
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Gates

- pytest (venv): **289 passed**, 1 skipped (260 s)

`LOOP|status=DONE|initiative=P1-OSS|north_star=macondo_mean_spread_positive|open_tasks=0`

`DONE|P1-OSS|result=SC-2_met_EX-048|decision=D-047,D-048|tests=pytest_see_below|artifacts=EX-047_*;EX-048_*;bench-external/EX-048_*|next=optional_quackle_or_wider_macondo_panel`

### Plain language summary

**mitsake** (champion search on the **Rust** engine path) now wins on average against **Macondo HASTY** on fresh held-out games: **+11.5** points over 10 games and **+24.1** over 20 more, using the same fair CGP protocol that previously showed a small loss before Rust was default. A parallel attempt to get stronger via **depth-2 search with a shorter time cap** still blew the vault runtime budget and looked weaker on a timing sample, so that lane stops at **D-047**.

### What you should do next

1. Treat **EX-048** as the OSS reference for Macondo; do not rerun EX-043 seeds for a “win” claim.
2. If you want certainty beyond wide confidence intervals, preregister a larger Macondo panel (new seeds).
3. Depth-2 or higher simulation budget needs a **new** experiment id and a plan to pass SC-RUN (likely Rust depth-2 implementation, not Python).
4. Optional: Quackle or other OSS bots per `benchmark-opponents.md` — not measured this session.
