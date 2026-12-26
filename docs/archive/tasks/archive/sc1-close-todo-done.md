# Todo: SC-1 close (EX-045 lane)

Plan: [`plan.md`](plan.md)  
Loop prompt: [`prompt-sc1-constraint-gated-loop.md`](prompt-sc1-constraint-gated-loop.md)  
**LOOP:** `LOOP|status=HALTED|reason=runtime|initiative=SC1-close|open_tasks=0|last_gate=PASS`

Work **one unchecked task per** constraint-gated iteration; mark complete only with command + artifact evidence.

---

### Task SC1-1: Bootstrap read + loop state

**Description:** Read constraints, specs, champion registry, EX-044 halt, R1 record; `git status` / `HEAD`; count open tasks; emit initial `LOOP` packet.

**Acceptance criteria:**

- [x] `CONSTRAINTS.md`, `docs/spec/strength-toward-sc2.md`, `CHAMPION_REGISTRY.md`, `EX-044_simulation_budget_results.md`, `R1_RUST_INTEGRATION_RECORD.md` cited in session notes or checkpoint stub
- [x] `git rev-parse HEAD` recorded; no destructive git ops — `f55bba23cdef6c55f89adc533834a3d698c8dd60`, tree dirty (`tasks/*` only)
- [x] `LOOP|initiative=SC1-close|constraints=CONSTRAINTS.md|open_tasks=10|last_gate=na`

**Verification:** N/A (read-only)

**Dependencies:** None

**Files:** `tasks/plan.md`, vault under `ai-vault-scrabble/AI_Vault/`

**Scope:** XS

---

### Task SC1-2: EX-045 preregistration + seeds

**Description:** Author `EX-045_depth2_rust_preregistration.md` (single intervention: depth-2 vs depth-1 control); register seeds **`20261761+`** in `benchmark-seeds.md`; add `EXPERIMENT_REGISTRY` row; optional `DECISION_LOG` line “proceed EX-045” if owner already approved S2 lane 2.

**Acceptance criteria:**

- [x] Prereg lists control/treatment kwargs, stages (profile / probe / prefix / main), SC-RUN estimator, kill rules (SC-INT), rust engine requirement — `ai-vault-scrabble/AI_Vault/experiments/EX-045_depth2_rust_preregistration.md`
- [x] Seed block documented; no forbidden overlap per `benchmark_seeds.py` — `docs/plan/benchmark-seeds.md` § EX-045; `validate_panel_seeds(20261761, 40)` → None
- [x] No match/probe commands run in this task

**Verification:** `python -m pytest tests/test_bench_external.py tests/test_run_strength_panel.py -q` (exit 0) if seed docs touched

**Dependencies:** SC1-1

**Files:** `ai-vault-scrabble/AI_Vault/experiments/EX-045_*`, `docs/plan/benchmark-seeds.md`, `AI_Vault/EXPERIMENT_REGISTRY.md`

**Scope:** S

---

### Task SC1-3: EX-045 runner skeleton + tests

**Description:** Add `scripts/ex045_depth2_rust.py` (stages: `profile`, `probe`, `prefix`, `main` — long stages may no-op until SC1-4+) and pytest for CLI, seed guards, and config parity with prereg.

**Acceptance criteria:**

- [x] `python scripts/ex045_depth2_rust.py --help` documents stages and rust engine
- [x] Unit tests pass without executing 4-game probe — `.venv\Scripts\python.exe -m pytest tests/test_ex045_depth2_rust.py -q` → 4 passed
- [x] Champion kwargs match prereg control arm; treatment sets `search_rollout_depth=2` in `TREATMENT_KWARGS` (`scripts/ex045_depth2_rust.py`)

**Verification:** `cd ai-vault-scrabble && python -m pytest tests/test_ex045_depth2_rust.py -q` (or named test module)

**Dependencies:** SC1-2

**Files:** `ai-vault-scrabble/scripts/ex045_depth2_rust.py`, `ai-vault-scrabble/tests/test_ex045_depth2_rust.py`

**Scope:** M

---

### Task SC1-4: Three-fixture profile (rust)

**Description:** Run preregistered profile stage; record wall ratio vs depth-1 control on three fixtures with `SCRABBLE_ENGINE=rust`.

**Acceptance criteria:**

- [x] Artifact JSON + `EX-045_depth2_rust_profile_results.md` (or section in results md)
- [x] Ratio ≤ **2.05** → proceed — **0.638** PASS (`EX-045_depth2_rust_profile_20261761.json`; rust engine)

**Verification:** Command from prereg; cite wall seconds and ratio in todo checkbox note

**Dependencies:** SC1-3

**Files:** `AI_Vault/experiments/EX-045_*profile*`

**Scope:** M

---

### Task SC1-5: Runtime probe (SC-RUN)

**Description:** Run 4-game control + 4-game treatment probe per prereg; compute conservative 40-game projection.

**Acceptance criteria:**

- [x] `EX-045_*probe*.json` + results md with conservative estimate — `EX-045_depth2_rust_probe_20261761_4games.json`, `EX-045_depth2_rust_probe_results.md`
- [x] If conservative **> 1200 s**: disposition **STOP_AT_RUNTIME_GATE** (D-045); skip SC1-6–SC1-7 → SC1-10 — **3157.2 s** FAIL
- [ ] If ≤ 1200 s: record PASS and continue — N/A (STOP)

**Verification:** Prereg estimator reproduced in results md

**Dependencies:** SC1-4 pass

**Files:** `AI_Vault/experiments/EX-045_*`

**Scope:** M

---

### Checkpoint: After SC1-5

- [x] Full pytest: `.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` exit 0 — 285 passed, 1 skipped
- [x] Vault checkpoint draft if any code changed — `session_checkpoints/2026-10-17-session52-ex045-runtime-stop.md`
- [x] If SC1-5 STOP or SC1-4 STOP: proceed to **SC1-10** only

---

### Task SC1-6: Prefix 10 vs heuristic (SC-INT)

**Description:** Paired prefix on seeds `20261761`…`20261770`; control vs treatment per prereg; apply kill if paired mean Δspread ≤ 0.

**Acceptance criteria:**

- [x] `EX-045_*prefix*10games.json` + results md with mean, CI, W–D–L — **skipped** (SC1-5 STOP_AT_RUNTIME_GATE)
- [x] Kill rule applied; if REJECT, skip SC1-7 → SC1-10 — N/A; skipped via runtime gate

**Verification:** JSON path + paired Δspread in results md

**Dependencies:** SC1-5 pass

**Files:** `AI_Vault/experiments/EX-045_*`

**Scope:** M

---

### Task SC1-7: Main 40 (SC-1 bar)

**Description:** Run 40-game panel **only if** prereg continue rule met (prefix paired Δspread ≥ **+5.0** and SC-INT not killed).

**Acceptance criteria:**

- [x] `EX-045_*40games.json` + results md — **skipped** (runtime gate)
- [x] Record whether SC-1 adoption bar met (CI lower > 0, mean ≥ +8 vs control arm) — N/A
- [x] No default promotion in this task without explicit criteria met → SC1-8

**Verification:** Artifact + comparison table in results md

**Dependencies:** SC1-6 continue

**Files:** `AI_Vault/experiments/EX-045_*`

**Scope:** L (single task; do not split mid-run)

---

### Task SC1-8: Adoption decision record

**Description:** If SC-1 met: update `CHAMPION_REGISTRY.md`, `DECISION_LOG` (D-045+), champion id. If not: record **NO_ADOPT** with disposition.

**Acceptance criteria:**

- [x] One `DECISION_LOG` row with artifact pointers — **D-045** STOP_AT_RUNTIME_GATE / NO_ADOPT
- [x] Defaults changed **only** on adoption pass — champion unchanged

**Verification:** Diff matches decision; pytest still green

**Dependencies:** SC1-7 or SC1-6 if main skipped per prereg

**Files:** `AI_Vault/CHAMPION_REGISTRY.md`, `AI_Vault/DECISION_LOG.md`

**Scope:** S

---

### Task SC1-9: OSS gate (EX-046) — optional

**Description:** If SC1-6/7 show SC-INT continue (prefix Δ > 0 and owner OSS-only bet still **no**): record go/no for EX-046 in checkpoint; run EX-046 prefix **only** on explicit go with new seeds.

**Acceptance criteria:**

- [x] Checkpoint or `DECISION_LOG` go/no — **no** EX-046; SC-INT not reached (session52 checkpoint)
- [x] If go: `bench-external/EX-046_*` per EX-043 protocol; if no: skipped with reason — skipped

**Verification:** Artifact or explicit skip note

**Dependencies:** SC1-6 continue; SC1-8 done

**Files:** `AI_Vault/experiments/bench-external/*`, prereg if go

**Scope:** M

**Skip when:** Prefix kill, runtime/profile STOP, or owner declines OSS in-thread

---

### Task SC1-10: Session checkpoint + loop exit report

**Description:** Write `session_checkpoints/YYYY-MM-DD-sessionNN-ex045-*.md`, `DONE` packet per `COMMS_PROTOCOL.md`, and owner-facing **Plain language summary** + **What you should do next** per `loop-exit-report-template.md`.

**Acceptance criteria:**

- [x] `LOOP|status=HALTED|reason=runtime|...`
- [x] All non-skipped tasks checked with evidence
- [x] Final full pytest cited once — 285 passed (venv)

**Verification:** Checkpoint path + loop packet in checkpoint

**Dependencies:** All prior tasks resolved or skipped per gates

**Files:** `ai-vault-scrabble/AI_Vault/session_checkpoints/*`

**Scope:** S

---

### Checkpoint: SC1 initiative exit

- [x] Every applicable SC1-* task checked or explicitly skipped with gate reason
- [x] `CONSTRAINTS.md` unchanged to hide failures
- [x] `LOOP|status=HALTED|reason=runtime|initiative=SC1-close|open_tasks=0`
