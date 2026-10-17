# Todo: R1-P Phase 2 (SC-PERF-1 close)

Plan: [`plan.md`](plan.md)  
Spec: [`docs/spec/rust-engine-rewrite.md`](../docs/spec/rust-engine-rewrite.md)  
**LOOP:** `LOOP|initiative=R1-P|phase=2|open_tasks=7|constraints=CONSTRAINTS.md+SC-PERF-1`

**Done (evidence in vault, do not re-run):** Phase 1 R1-14–R1-19 (rollout wired; R1-19 ratio **0.829** miss). Baseline for gate: `R1-12_baseline_python_20261601_40games.json` → **3138.013 s** total_wall.

**Execute in order:** R1-21 → R1-22 → R1-23 → (R1-24) → R1-25 → R1-18b (any time after R1-18 code) → R1-20.

---

### Task R1-21: Panel PERF-1 attribution

**Description:** Replay panel seeds with `SCRABBLE_ENGINE=rust`; aggregate `SearchStats` per search ply (`exact_seconds`, rollout wall, `exact_eligible`). Include **`20261612`**, **`20261601`**, top-5 wall games from `R1-19_treatment_*`.

**Acceptance criteria:**

- [ ] `AI_Vault/experiments/R1-21_*.{json,md}` — per-game `search_wall_seconds`, `exact_seconds`, `exact_ply_count`, `rollout_ply_count`
- [ ] Verbatim commands; `git_revision`
- [ ] Documents whether **exact dominates `20261612`** (~2087 s in R1-19)

**Verification:** `scripts/r1_21_panel_attribution.py` (or equivalent); full pytest exit 0  
**Dependencies:** None (R1-19 context in vault)  
**Scope:** S

---

### Checkpoint: After R1-21

- [ ] Evidence row in `plan.md` § Evidence updated
- [ ] Proceed to R1-22 unless attribution refutes exact hypothesis (then replan in todo, do not weaken SC-PERF-1)

---

### Task R1-22: Rust `solve_exact` core

**Description:** `scrabble_native/src/endgame.rs` — empty bag, ≤6 combined rack tiles; alphabeta with native movegen + `game_apply`. Match Python `EndgameResult`.

**Acceptance criteria:**

- [ ] `cargo test` — endgame unit coverage
- [ ] `tests/test_rust_endgame_parity.py` green vs `test_endgame_oracle.py` witnesses
- [ ] No champion kwargs / rollout changes in this slice

**Verification:** TDD RED→GREEN; `cargo test` exit 0  
**Dependencies:** R1-21 (recommended)  
**Scope:** L

---

### Task R1-23: Wire rust exact on champion path

**Description:** `SearchAgent.choose`: when rust + `exact_endgame` + eligible, call Rust solver (one PyO3 RTT), not Python `solve_exact`.

**Acceptance criteria:**

- [ ] `tests/test_rust_full_game_parity.py` green
- [ ] `tests/test_endgame_oracle.py` still fully green (Python path)
- [ ] Game **`20261612`** wall **< 25%** of R1-19 per-game row **or** node-count artifact if still slow

**Verification:** full pytest + `cargo test`; `python -m maturin develop` after Rust changes  
**Dependencies:** R1-22  
**Scope:** M

---

### Task R1-24: Exact-path stats trim (optional)

**Description:** Skip stats-only `generate_plays` on exact-success when rust exact returns a move.

**Acceptance criteria:**

- [ ] No redundant full root enum on exact-success (rust path)
- [ ] Parity tests green

**Verification:** pytest exit 0  
**Dependencies:** R1-23  
**Scope:** S

---

### Task R1-25: SC-PERF-1 re-run (Phase 2)

**Description:** 40-game panel `base_seed=20261601`; compare to fixed baseline **3138.013 s**.

**Acceptance criteria:**

- [ ] `AI_Vault/experiments/R1-25_*.{json,md}` — ratio rust/python
- [ ] Pass if ratio ≤ **0.50** else documented miss + next hypothesis
- [ ] Per-seed table includes **`20261612`**
- [ ] 2-game spread spot-check vs python backend

**Verification:** verbatim commands in results md  

```text
cd ai-vault-scrabble
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts\run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust --json-out AI_Vault/experiments/R1-25_treatment_rust_20261601_40games.json --overwrite
```

**Dependencies:** R1-23 (R1-24 optional)  
**Scope:** S + long wall clock

---

### Task R1-18b: Document implicit native movegen

**Description:** README + `run_strength_panel.py` help — `--search-engine rust` implies native movegen without `--native-movegen`.

**Acceptance criteria:**

- [ ] README one-liner + help text
- [ ] No behavior change

**Dependencies:** R1-18 (code done)  
**Scope:** XS

---

### Task R1-20: D-R1-1 promotion gate

**Description:** Only if R1-25 passes SC-PERF-1 + parity: default `SCRABBLE_ENGINE=rust`, vault adoption.

**Acceptance criteria:**

- [ ] `DECISION_LOG`, `CHAMPION_REGISTRY`, `CURRENT_STATE.md`
- [ ] Default rust; `SCRABBLE_ENGINE=python` opt-out tests pass

**Verification:** full pytest + `cargo test`; loop exit report  
**Dependencies:** R1-25 pass; owner sign-off  
**Scope:** M

---

### Checkpoint: R1-P exit

- [ ] SC-PERF-1 pass **or** `LOOP|status=HALTED|reason=sc_perf_1_blocked` with evidence
- [ ] Session checkpoint + `DONE` per `COMMS_PROTOCOL.md`
- [ ] Owner reply: **Plain language summary** + **What you should do next** (`tasks/loop-exit-report-template.md`)
