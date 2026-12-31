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

Mission (`docs/plan/mitsake-integration-efficiency-mission.md`): improve playing strength and validate competitive advantage on fair matched terms; efficiency matters when supported by matched game-total thinking time. Read `docs/research/METHODOLOGY.md`: exploration/mechanism development are legitimate and do not need confirmation prereqs; confirmation/promotion retain all gates. Couple changes when they form one coherent mechanism; isolate risky changes for diagnosis. One session; never ask the owner to edit files. Use `docs/research/SUPPORT_MANIFEST.md` for capture/provenance and `harness_support.py capture` for lightweight evidence.

## Pipeline (stage-proportional)

1. **Source gap** — `docs/plan/mitsake-integration-efficiency-gap-matrix.md`: external pin (commit/file/function), mechanism, Mitsake equivalent, concrete deficiency, cost, correctness test, expected strength/time, license. Inspect implementations; do not assume absence. **Do not copy** Macondo/Quackle/MAGPIE source; reimplement or call as a harness (`opponent-analysis`).
2. **Route and stage check** — `TASK.md` + `AGENT_CURRENT.md` + `docs/research/METHODOLOGY.md`. Label exploration, mechanism_development, confirmation, or promotion. A diagnostic-only **named slice** authorizes observational/diagnostic work, not an official confirmatory panel or champion default for that slice; a separately scoped exploration/development prototype is allowed if it preserves active work/integrity. Previously failed/closed candidates remain valid negative evidence for tested conditions, but a **materially different** representation/objective/evaluator/activation/foundation fix/complement may justify reconsideration; record that difference rather than blindly repeating an unchanged configuration.
3. **Stage-proportional freeze/record** — exploration: lightweight question/probe/observations/uncertainty/artifacts; mechanism development: lightweight mechanism/assumptions/iterations/observations/uncertainties and optional ablations/complements; multiple mechanisms or architecture changes may be explored together when justified. Confirmation: prospectively freeze the sufficient candidate, controls, primary metric, analysis/stopping, fresh independent seed block, and validation. Promotion: existing adoption/correctness gates. Never let development data become confirmation evidence.
4. **Opt-in first** — default SearchAgent / champion kwargs stay `champion-guarded-legacy-depth1` until `champion-promotion` is authorized. Exploratory/prototype changes stay isolated/opt-in; public-information, restricted-asset, and state-integrity boundaries always apply. Isolated diagnostic APIs when the claim is local (exact endgame screens); privileged-information diagnostics are explicitly isolated and never production inputs.
5. **Correctness** — cwd `mitsake/`: focused changed-surface tests while iterating/prototyping; before retain/commit/promotion use `CONSTRAINTS.md` route-required gate (`maturin develop --release`, `cargo test`, full pytest unless the baseline-failure exception is documented). Native: `$env:SCRABBLE_NATIVE=1` then the same pytest. `PYO3_PYTHON` = venv if cargo embed fails. No new skips to pass a gate. Do not revert solely for a failure already present on the frozen baseline.
6. **Evaluation** — position time/parity: `search-diagnostics`. Heuristic regression: `engine-performance` (official seeds only when TASK/stage allows; exploration/development local fixtures are allowed but never counted as confirmation). External strength/efficiency: `match-experiment` + `engine-strength` for confirmation/promotion; proxy screens are diagnostic evidence, not proof. Missing metrics fail a confirmation claim. Do not change confirmation criteria after seeing results (new `EX-###` or documented fast-path).
7. **Adoption** — only `champion-promotion`. KEEP heuristic or GO_FURTHER_DIAGNOSTIC ≠ default. Expensive exploratory mechanisms may continue when recoverable value and an optimization/conditional path are documented; confirmation must satisfy matched timing/compliance.

## Hard stops

`CONSTRAINTS.md`: no NASPA; no NWL23 cloud transfer; no champion default without adoption criteria. Follow root `AGENTS.md`: commit only after the relevant fully verified gate and stage explicit cycle-owned files; never `git reset --hard`, `git clean`, amend, or `git add -A`; failure uses scoped revert. Third-party `.agents/skills/*` (TDD, experimental-design, …) must not weaken these gates.

Orchestration: `scrabble-autoresearch` (one bounded cycle; not ClawCorp).
