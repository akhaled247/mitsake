# Todo: R1-P Phase 2 (SC-PERF-1 close)

Plan: [`plan.md`](plan.md)  
Spec: [`docs/spec/rust-engine-rewrite.md`](../docs/spec/rust-engine-rewrite.md)  
**LOOP:** `LOOP|initiative=R1-P|phase=2|open_tasks=0|constraints=CONSTRAINTS.md+SC-PERF-1|status=DONE`

**Done (evidence in vault, do not re-run):** Phase 1 R1-14–R1-19; Phase 2 R1-21–R1-25, R1-18b, R1-20. Summary: `AI_Vault/experiments/R1_RUST_INTEGRATION_RECORD.md`. Baseline for gate: `R1-12_baseline_python_20261601_40games.json` → **3138.013 s**.

---

### Task R1-21: Panel PERF-1 attribution

- [x] Panel attribution metrics — `R1_RUST_INTEGRATION_RECORD.md` § R1-21; re-run via `scripts/r1_21_panel_attribution.py`
- [x] Verbatim commands; `git_revision` in JSON
- [x] Documents exact vs `20261612` — **not dominant** (~8% search wall)
- [x] Verification: `scripts/r1_21_panel_attribution.py`; pytest **281 passed** (session 51)

---

### Checkpoint: After R1-21

- [x] Evidence in `plan.md` § Evidence
- [x] Proceeded to R1-22 (exact hypothesis weak; port still justified)

---

### Task R1-22: Rust `solve_exact` core

- [x] `cargo test` — 5 passed
- [x] `tests/test_rust_endgame_parity.py` green
- [x] No champion kwargs / rollout changes in slice

---

### Task R1-23: Wire rust exact on champion path

- [x] `tests/test_rust_full_game_parity.py` green (session gate)
- [x] `tests/test_endgame_oracle.py` green
- [x] Game `20261612` wall **916.77 s** in R1-25 (<< R1-19 row; see R1-21 note)

---

### Task R1-24: Exact-path stats trim (optional)

- [x] Skipped — R1-25 passed without trim

---

### Task R1-25: SC-PERF-1 re-run (Phase 2)

- [x] `R1-25_treatment_rust_20261601_40games.json` + `R1_RUST_INTEGRATION_RECORD.md` — ratio **0.454**
- [x] Pass (≤ **0.50**)
- [x] Per-seed table includes **20261612** in results md
- [x] `tests/test_match_eval_rust_backend.py` spot-check exit 0

---

### Task R1-18b: Document implicit native movegen

- [x] README + `run_strength_panel.py` help
- [x] No behavior change

---

### Task R1-20: D-R1-1 promotion gate

- [x] `DECISION_LOG` D-R1-3, `CHAMPION_REGISTRY`, session checkpoint
- [x] Default rust; `SCRABBLE_ENGINE=python` via `tests/conftest.py` + opt-out tests green

---

### Checkpoint: R1-P exit

- [x] SC-PERF-1 pass — ratio **0.454**
- [x] Session checkpoint `2026-10-17-session51-r1-p-phase2.md` + `DONE` packet
- [x] Loop exit report (owner message)
