---
name: research-to-implementation
description: >-
  Turn a pinned-source or paper mechanism into a Mitsake candidate: gap
  matrix, legality, opt-in implementation, correctness, then strength/adoption.
  Use after a source audit, when integrating Macondo/Quackle/MAGPIE methods,
  or when a diagnostic suggests a code change. Do not use to copy third-party
  source, retune closed NO_CANDIDATE knobs, or skip TASK route gates.
---

# Research → implementation

Mission (`docs/plan/mitsake-integration-efficiency-mission.md`): integrate **established** methods, then show advantage vs pinned Macondo SIMMING at **lower game-total thinking time** on the same hardware/workers. Novel discovery is secondary. One focused cycle (`AGENTS.md`). One Cursor session. Never ask the owner to edit files.

## Pipeline

1. **Source gap** — `docs/plan/mitsake-integration-efficiency-gap-matrix.md`: external pin (commit/file/function), mechanism, Mitsake equivalent, concrete deficiency, cost, correctness test, expected strength/time, license. Inspect implementations; do not assume absence. **Do not copy** Macondo/Quackle/MAGPIE source; reimplement or call as a harness (`opponent-analysis`).
2. **Route check** — `TASK.md` + `AGENT_CURRENT.md`. A diagnostic-only **named slice** authorizes only that measurement/prereg, not games or champion defaults. If those files say **no candidate selected**, select a distinct source-backed gap, preregister an **opt-in** candidate, name the new route, then implement it here (Python, tests, data, Rust/Go). Closed ideas named on the live route stay closed unless a materially new mechanism is proposed (`simPliesFor` 9–14-ply continuation, RangeFinder M548/M552/M553/M783, PEG/winPct/allocators, WMP without a derived NWL23 asset, last-ply KLV leftover / EX-206).
3. **Hypothesis freeze** — one knob. Do not repeat `RESEARCH_LOG.md` FAIL / NO_CANDIDATE / RETIRED_STOP. Preregister gates **before** code that will be measured. Development cluster ≠ confirmation cluster.
4. **Opt-in first** — default SearchAgent / champion kwargs stay `champion-guarded-legacy-depth1` until `champion-promotion` is authorized. Isolated diagnostic APIs when the claim is local (exact endgame screens).
5. **Correctness** — cwd `mitsake/`: focused tests while iterating; before retain, `CONSTRAINTS.md` route-required gate (`maturin develop --release`, `cargo test`, full pytest unless the baseline-failure exception is documented). Native: `$env:SCRABBLE_NATIVE=1` then the same pytest. `PYO3_PYTHON` = venv if cargo embed fails. No new skips to pass a gate. Do not revert solely for a failure already present on the frozen baseline.
6. **Evaluation** — position time/parity: `search-diagnostics`. Heuristic regression: `engine-performance` (only if TASK allows games/seeds). External strength/efficiency: `match-experiment` + `engine-strength`. Missing metrics fail. Do not change criteria after seeing results (new `EX-###` or documented fast-path).
7. **Adoption** — only `champion-promotion`. KEEP heuristic or GO_FURTHER_DIAGNOSTIC ≠ default.

## Hard stops

`CONSTRAINTS.md`: no NASPA; no NWL23 cloud transfer; no champion default without adoption criteria. Follow root `AGENTS.md`: commit only after the relevant fully verified gate and stage explicit cycle-owned files; never `git reset --hard`, `git clean`, amend, or `git add -A`; failure uses scoped revert. Third-party `.agents/skills/*` (TDD, experimental-design, …) must not weaken these gates.

Orchestration: `scrabble-autoresearch` (one bounded cycle; not ClawCorp).
