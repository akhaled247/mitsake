# Todo: S3 — OSS hardening + rust depth-2

Plan: [`plan.md`](plan.md)  
Spec: [`docs/spec/strength-phase-s3.md`](../docs/spec/strength-phase-s3.md)  
**LOOP:** `LOOP|initiative=S3-oss-harden|phase=plan|open_tasks=9|constraints=CONSTRAINTS.md|awaiting=spec_approval`

Work **one unchecked task** per constraint-gated iteration; evidence = command + artifact path.

**Environment:** `cd ai-vault-scrabble`; `$env:SCRABBLE_ENGINE='rust'`; `.\.venv\Scripts\python.exe`

---

### Task S3-0: Spec approval record

**Description:** Owner approves `docs/spec/strength-phase-s3.md` (or lists edits). Record `DECISION_LOG` row **D-S3-1** or checkpoint note.

**Acceptance criteria:**

- [ ] Spec status updated to Approved OR open questions resolved in spec
- [ ] `DECISION_LOG` or checkpoint cites approval date

**Verification:** N/A (governance)

**Dependencies:** None

**Scope:** XS

---

### Task S3-1: Bootstrap + archive P1

**Description:** Read **D-048**, EX-048 artifacts, `CONSTRAINTS.md`; `git status` / `HEAD`; confirm `tasks/archive/p1-oss-todo-done.md` present.

**Acceptance criteria:**

- [ ] `git rev-parse HEAD` recorded in next checkpoint
- [ ] No destructive git ops

**Verification:** N/A

**Dependencies:** S3-0

**Scope:** XS

---

### Task S3-2: EX-049 prereg + seeds

**Description:** Macondo confirmation panel — **40 games**, `base_seed` **20261901**; prereg `EX-049_macondo_confirm_preregistration.md`; `benchmark-seeds.md` + `EXPERIMENT_REGISTRY` row.

**Acceptance criteria:**

- [ ] Success rule: mean spread > 0 **and** 95% CI lower > 0 (or HALT documented)
- [ ] `validate_panel_seeds(20261901, 40)` → None
- [ ] No match run in this task

**Verification:** `.\.venv\Scripts\python.exe -m pytest tests/test_bench_external.py -q`

**Dependencies:** S3-1

**Files:** `AI_Vault/experiments/EX-049_*`, `docs/plan/benchmark-seeds.md`

**Scope:** S

---

### Task S3-2b (optional): Macondo `--experiment-id` flag

**Description:** Add optional CLI flag to `ex043_macondo_panel.py`; unit test manifest `experiment_id`.

**Acceptance criteria:**

- [ ] Default remains `EX-043` for backward compatibility
- [ ] pytest green

**Verification:** `pytest tests/test_bench_external.py -q`

**Dependencies:** S3-1 (can parallel S3-2)

**Scope:** S

---

### Task S3-3: EX-049 Macondo 40-game panel

**Description:** Run preregistered panel; write JSON + `EX-049_macondo_confirm_results.md`.

**Acceptance criteria:**

- [ ] `bench-external/EX-049_macondo_*_40games.json`
- [ ] Disposition PASS or HALT per prereg
- [ ] `DECISION_LOG` **D-049**

**Verification:** Cite mean, CI, W–D–L, wall, HEAD in results md

**Dependencies:** S3-2

**Scope:** M

---

### Checkpoint: After S3-3

- [ ] Full pytest (venv)
- [ ] If HALT: skip S3-6 strength EX; still may do S3-4 / S3-5

---

### Task S3-4: Quackle spike

**Description:** Per `benchmark-opponents.md` — install pin, lexicon note, smoke or documented blocker; update opponents doc.

**Acceptance criteria:**

- [ ] Vault note or `DECISION_LOG` **D-S3-Q** with outcome
- [ ] No strength claim without fair protocol

**Verification:** Command log in results md or spike doc

**Dependencies:** S3-1

**Scope:** M

---

### Task S3-5: Rust depth-2 design note

**Description:** Short design in `AI_Vault/experiments/` or `docs/spec/` addendum: fixtures, cap_ms behavior, parity scope (match EX-017 formula family).

**Acceptance criteria:**

- [ ] Linked from plan; lists files to touch in S3-6–S3-7

**Verification:** Reviewable markdown

**Dependencies:** S3-1

**Scope:** S

---

### Task S3-6: Rust depth-2 implementation + parity tests

**Description:** Extend `scrabble_native` search path for `rollout_depth=2` (legacy utility); tests vs Python `SearchAgent` on fixed fixtures.

**Acceptance criteria:**

- [ ] `maturin develop` documented in checkpoint
- [ ] New/extended tests pass; **no** default promotion

**Verification:** `pytest tests/test_rust_search_parity.py` (and new tests) + full suite

**Dependencies:** S3-5

**Files:** `scrabble_native/src/search.rs`, `scrabble_engine/agents.py`, `native_bridge.py`, tests

**Scope:** L

---

### Task S3-7: Wire `SearchAgent` rust eligibility for depth 2

**Description:** `_rust_rollout_eligible` includes depth==2 when kwargs match champion family; fallback to Python if rust returns None.

**Acceptance criteria:**

- [ ] Full game parity test green (`test_rust_full_game_parity.py` or depth-2 variant)
- [ ] `search_rollout_depth=2` uses rust when eligible

**Verification:** focused pytest + full suite

**Dependencies:** S3-6

**Scope:** M

---

### Task S3-8: Session checkpoint + registry

**Description:** Update `EXPERIMENT_REGISTRY`, `strength-toward-sc2.md` addendum (EX-048 pointer), checkpoint + DONE packet.

**Acceptance criteria:**

- [ ] `LOOP|open_tasks=0` or explicit HALT reasons for deferred items
- [ ] Plain language summary per loop template

**Verification:** Checkpoint path cited

**Dependencies:** All prior resolved or skipped

**Scope:** S

---

### Checkpoint: S3 exit

- [ ] Spec success criteria addressed or explicitly deferred with decision rows
- [ ] `CONSTRAINTS.md` unchanged to hide failures
