---
name: engine-strength
description: >-
  External engine strength versus pinned Macondo/serious opponents with matched
  thinking time. Use when judging SIMMING/elite, ladder rungs, efficiency
  (strength per game-total time), spread CIs, or whether Mitsake is stronger
  than another engine. Do not use heuristic score_rate as the ultimate court.
---

# Engine strength (external court)

Goal (`docs/intent/scrabble-ai.md`, mission): strongest open-source engine on **fair Macondo panels**, then other serious engines, with **lower game-total thinking time** on the **same** hardware, workers, lexicon, and rules. Heuristic panels are **regression sanity / pre-screen**, not leadership.

## Courts (ranked)

| Court | What it can say | What it cannot |
| --- | --- | --- |
| Pinned Macondo SIMMING / elite (`match-experiment`, `opponent-analysis`) | Comparative spread + time/CPU vs named version | Anything if hardware/workers/lexicon/time unmatched |
| S4 ladder (`scripts/s4_macondo_climb.py`, `ex043_macondo_panel.py`) | Rung clear/fail vs **that** BotCode | ENABLE results transferring to NWL23 (`D-NWL23-SUPERSEDE`) |
| Internal heuristic (`run_strength_panel.py`, paired pre-screen) | Guardrail / keep-revert | Champion promotion; Win Rate vs Macondo |
| Position diagnostics (`search-diagnostics`) | Mechanism/time on frozen states | Whole-game strength |

Read `docs/research/METHODOLOGY.md`. If **TASK / AGENT_CURRENT** names a frozen-position diagnostic, **that slice** is **not** an official strength court — do not start confirmatory/official-seed games for it. Exploratory/development local diagnostic probes are allowed under the methodology when explicitly labeled and isolated; confirmation requires the new prospective prereg/authorized route and fresh independent seeds. Proxy screens are diagnostic/exploratory evidence unless their predictive validity is supported; confirmation failures are candidate/cohort-scoped, not automatic mechanism exhaustion.

## Matching (mandatory)

Freeze before comparison: opponent **binary/version**, helper config, lexicon/rules (NWL23 vs ENABLE), hardware, **worker count**, baseline package, and **game-total thinking time** definition.

- Helper watchdog ≠ thinking time. Record engine decision wall and whole-tree CPU separately (`mitsake-integration-efficiency-mission.md`).
- Same seed ≠ same draws after divergent play. Use seat swaps and cluster-aware inference.
- Adaptive budgets are allowed; do not enforce a per-move ratio against hypothetical opponent moves.
- Efficiency success (prospective): supported competitive superiority **and** supported game-total thinking-time ratio **< 1**. Historical 1200 s combined-wall is a **resource gate**, not the objective.

## Metrics

Report **mean spread** with **95% CI**. Typical adoption bar: CI lower **> 0** and ~**+8** mean spread (`CONSTRAINTS.md`, intent). Prefix kill often mean spread **≤ 0** (10 games). Missing fields fail. Do not pool retired/invalid clusters (M753–M770 family, M-958/M-959).

Champion production defaults today (`CHAMPION_REGISTRY.md`): `champion-guarded-legacy-depth1` — depth 1, `legacy`, `max_score`, 6 candidates × 4 trials, rust, NWL23. M752 16-worker path is **opt-in** (`MITSAKE_SEARCH_PARALLEL_WORKERS`); default workers remain **4**. Opt-in packages are not the champion.

## Commands (cwd `mitsake/`)

```text
.\.venv\Scripts\python.exe scripts\run_strength_panel.py --base-seed <seed> --games 40 --search-engine rust
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --macondo-opponent <id> --base-seed <seed> --games <n> --json-out <path>
.\.venv\Scripts\python.exe scripts\s4_macondo_climb.py --macondo-opponent <id> --base-seed <seed> --experiment-id <EX> --json-out <path>
```

Pin `--macondo-dir` / version in the prereg. Historical ladder default helper is `.tools/macondo-v0.13.8`; efficiency SIMMING work used **pinned v0.13.9**. Never mix versions in one claim.

Promotion: `champion-promotion`. Implementation from source: `research-to-implementation`. Heuristic keep/revert: `engine-performance`.
