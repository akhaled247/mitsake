# Spec: Rust engine rewrite (performance path)

**Status:** **In progress** (2026-10-17) — R1-0b web removed; R1-0 baseline + R1-1 crate layout done  
**Goal:** Run champion `SearchAgent` decision logic primarily in Rust for **wall-time** gains; **behavior parity** with current Python until an explicit adoption decision.  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)  
**Plan / tasks:** [`tasks/plan.md`](../../tasks/plan.md) § R1, [`tasks/todo.md`](../../tasks/todo.md) § R1

## Non-goals (initial phases)

- Beating Macondo on strength (separate SC-2 track).
- Browser UI / `web_server` ( **removed** for R1; no Rust HTTP in this initiative).
- Importing Quackle/Macondo source.

## Success criteria (performance)

| ID | Criterion | Measurement |
| --- | --- | --- |
| **SC-PERF-1** | Champion 6×4 panel | 40-game `base_seed=20261601` wall ≤ **50%** of Python-backend baseline at same `HEAD`, documented JSON |
| **SC-PERF-2** | Parity | Full pytest exit 0 with **default** Rust search/movegen backend on champion kwargs |
| **SC-PERF-3** | No silent drift | Dual-run parity tests on fixed seeds before flipping default; `SCRABBLE_ENGINE=python` escape hatch until promotion recorded |

## Architecture

- Grow **`scrabble_native`** (or `crates/engine` + `crates/pyo3`) — do not fork a second movegen.
- Python retains: `match_eval` CLI, Macondo bridge, `scripts/ex*.py`, vault JSON shape (thin orchestration).
- **Default backend:** Rust for search + movegen once R1-11 passes; document in `DECISION_LOG` + `CHAMPION_REGISTRY` backend row.
- Rust owns: board, game step, movegen, heuristic, search rollout (phased).
- **Exact endgame (R1-9 Option B):** `solve_exact` stays in Python when eligible on the rust search path until a future slice ports `endgame.rs`; parity oracle remains Python-only.
- **TDD:** every slice adds Rust `cargo test` + pytest parity (RED → GREEN → REFACTOR) before the next slice.

## Boundaries

### Always

- Prereg for any **default** backend change (`CHAMPION_REGISTRY`, `DECISION_LOG`).
- Record `movegen_backend` / `search_backend` in match JSON.

### Never

- Delete Python tests to pass parity.
- Claim strength from wall-time alone.

## Owner decisions (2026-10-17)

1. **Cutover:** **Rust is the default** after parity + `DECISION_LOG` adoption for backend (`D-R1-1`). Use `SCRABBLE_ENGINE=python` only for parity debugging during R1 slices.
2. **Web:** **Remove** localhost browser UI for now (`web_server`, static `web/`); not part of R1 scope.
