# M-147 — determinism replay contract

**Motivation:** EX-196 **5g** SC-RUN mean **+115.6** vs **10g** confirm **−3.1** on overlapping court kwargs — panel JSON is not a substitute for per-seed dual replay on a fixed harness.

## Scope

Same **seed**, **game_index** (seat rule), **EX-182** court, **macondo-simming** opponent, same repo **git** revision and built `scrabble_native` wheel.

## Pass criteria (dual replay)

| Check | Pass |
| --- | --- |
| Final `spread_search` | Identical both runs |
| Search-seat move list (`notation` sequence) | Identical both runs |
| Turn count | Identical |

**Fail** if any divergence → do not claim panel-to-panel reproducibility; document env pins (`maturin develop`, `.venv` python, `MACONDO_CGP_BOT_TIMEOUT_SIM`).

## Smoke harness

```text
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0
```

Artifact: `M-147_determinism_dual_run_stdout.json` (JSON report, exit 0 = pass).

## Panel vs replay

| Layer | Determinism expectation |
| --- | --- |
| Dual replay (this contract) | **Must pass** before large harvests |
| Re-running `ex043` panel blocks | May differ across code revs or Macondo builds — compare only with prereg kwargs + pinned opponent version |
| 5g vs 10g seed blocks | Different seeds — not comparable for determinism |

## EX-196 5g vs 10g issue

Not a same-seed bug: **5g** and **confirm 10g** are **different seed lists** (`20263571`–`75` vs `71`–`80`). Spread shift is **sampling / panel variance**, not proof of RNG drift on one seed. Dual replay falsifies single-seed drift.

## Harness v2 (M-190)

| Field | Purpose |
| --- | --- |
| `harness_version` | **2** |
| `git_revision`, `env_pins`, `macondo_build_hints` | Pins required for **PASS** attempts |
| `move_diff` | Ply-level `{ply, run_a, run_b}` when search move lists diverge |
| `owner_pin_list_on_fail` | Owner actions when dual-run still **FAIL** |

Artifact path default: `M-147_determinism_dual_run_stdout.json` (`--artifact-out`).

**PASS** still requires identical `spread_search` and search-seat move list; **FAIL** is acceptable when documented pins are listed (stub opponent for calibration-only harvest per charter).

## Search-isolated (M-210, harness v3)

Flag `--search-isolated` on `determinism_replay_smoke.py`:

- **PASS** when search-seat move lists match across dual run (`search_moves_stable`).
- Spread / turn-count divergence does **not** fail the gate (`opponent_variance_quarantined`).
- See [`M-210_search_isolated_replay_contract.md`](M-210_search_isolated_replay_contract.md).

## Smoke result (2026-10-24)

**Harness:** `determinism_replay_smoke.py --seed 20263571 --game-index 0`  
**Artifact:** `M-147_determinism_dual_run_stdout.json`  
**Outcome:** **FAIL** (`pass`: false)

| Run | `spread_search` | Search moves | Turns |
| --- | ---: | ---: | ---: |
| A | **−125** | 10 | 20 |
| B | **+6** | 11 | 22 |

Moves match through ply 7 (`F14 HO 34`); diverge on ply 8 onward. **Do not** treat full-game Macondo replay as bit-identical without further isolation (opponent stochasticity vs search RNG vs subprocess timing).

**Tier A action:** Large offline harvests must record `git_revision` + opponent version; inflection memos are **ordinal** within one replay file, not across reruns.
