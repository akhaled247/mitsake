---
title: Todo S-SEARCH-CORE-REPLY-CAL
audience: agent
agent_load: skip
---

## Phase S-SEARCH-CORE-REPLY-CAL (active)

### Task M-205: Phase charter + owner reopen

**Description:** Vault charter, owner M-193 reopen memo, calibration seed rows in `benchmark-seeds.md`.

**Acceptance criteria:**

- [x] `M-205_search_core_reply_cal_charter.md`
- [x] `M-205_owner_m193_reopen_decision.md`
- [x] `benchmark-seeds.md` train/hold-out/EX-204 rows

**Verification:**

- [x] Spec approved and linked from `SPEC-mitsake-ladder-supremacy.md`

**Dependencies:** None

**Estimated scope:** XS

---

### Task M-206: Search-isolated replay contract

**Description:** Extend `determinism_replay_smoke.py` (or companion) with `--search-isolated` mode: dual-run compares **search-seat move list** only; document pins in `M-210_search_isolated_replay_contract.md`; update M-147 contract § search-isolated.

**Acceptance criteria:**

- [x] Harness artifact reports `search_moves_stable: true` on smoke seed **or** documents known instability with pins
- [x] `M-210_search_isolated_replay_contract.md` on disk

**Verification:**

- [x] `python scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0 --search-isolated` (exact flags per M-210)

**Dependencies:** M-205

**Files likely touched:**

- `ai-vault-scrabble/scripts/determinism_replay_smoke.py`
- `ai-vault-scrabble/AI_Vault/experiments/M-147_determinism_replay_contract.md`

**Estimated scope:** M

---

### Task M-207: Train v2b harvest

**Description:** Run `m99_trace_harvest.py --schema-v2b` on train seeds `20263571`–`20263574`; target ≥40 rows with non-null `macondo_reply`.

**Acceptance criteria:**

- [x] JSONL under `AI_Vault/experiments/traces/` with `harvest_id` cited in results md
- [x] ≥40 train rows with `macondo_reply`

**Verification:**

- [x] Row count in `M-207_train_harvest_results.md`

**Dependencies:** M-206

**Estimated scope:** M

---

### Task M-208: Reply-ply metric + offline fit

**Description:** Extend `m140_offline_reply_fit.py` to compute **reply ply** match (`max_score` reply notation vs `macondo_reply`); held-out check on `20263575`; propose **one** `search_depth2_macondo_reply_weight` for EX-204.

**Acceptance criteria:**

- [x] `M-208_offline_reply_fit_v3_memo.md` with train match rate and proposed weight
- [x] No use of `20263671+` seeds in fit

**Verification:**

- [x] `python scripts/m140_offline_reply_fit.py --jsonl <train.jsonl>` cited in memo

**Dependencies:** M-207

**Estimated scope:** M

---

### Task M-209: GO/NO-GO (Track C)

**Description:** Decision memo: **GO** if train reply match ≥15% **or** fixture parity bar per spec; else **HALT** (skip M-210–M-213 strength).

**Acceptance criteria:**

- [x] `M-209_reply_hook_go_no_go.md` states **GO** or **HALT**

**Verification:**

- [x] Cites M-208 metrics — **HALT** (train max_score **0%**, max_equity **4.55%**)

**Dependencies:** M-208

**Estimated scope:** XS

---

### Task M-210: Narrow rust reply hook

**Status:** **SKIPPED** — M-209 **HALT** (2026-10-25)

**Description:** Implement M-192 bounded hook (`search_depth2_macondo_reply_weight`); knob-off = EX-182.

**Acceptance criteria:**

- [ ] Rust + Python court kwargs wire knob
- [ ] Scope within M-192 charter

**Verification:**

- [ ] `pytest` focused on reply hook

**Dependencies:** M-209 (**GO** only)

**Estimated scope:** L

---

### Task M-211: Reply parity tests

**Status:** **SKIPPED** — M-209 **HALT** (2026-10-25)

**Description:** `tests/test_m194_narrow_reply_parity.py` on ≥2 frozen v2b fixtures.

**Acceptance criteria:**

- [ ] ≥80% parity at `w=1.0` on fixtures **or** documented tolerance in M-211 results

**Verification:**

- [ ] `python -m pytest tests/test_m194_narrow_reply_parity.py -q`

**Dependencies:** M-210

**Estimated scope:** M

---

### Task M-212: Prereg EX-204

**Status:** **SKIPPED** — M-209 **HALT** (2026-10-25)

**Description:** `EX-204_nwl23_macondo_reply_weight_scrun_preregistration.md` — EX-182 + one weight from M-208; no leave-weight.

**Acceptance criteria:**

- [ ] Prereg md before any bench JSON

**Verification:**

- [ ] File exists; kwargs match EX-182 + one knob

**Dependencies:** M-211

**Estimated scope:** XS

---

### Task M-213: EX-204 SC-RUN 5g

**Status:** **SKIPPED** — M-209 **HALT** (2026-10-25)

**Description:** Run panel vs `macondo-simming`; results md with **mean spread (95% CI)**.

**Acceptance criteria:**

- [ ] `bench-external/EX-204_scrun_20263671_5games.json`
- [ ] `EX-204_scrun_results.md`

**Verification:**

- [ ] `ex043_macondo_panel.py` command in results md

**Dependencies:** M-212

**Estimated scope:** L (wall time)

---

### Task M-214: Hasty guardrail (optional)

**Description:** 5g vs `macondo-hasty-cgp` on **EX-182** baseline (no EX-204 knob) if Track C ran.

**Acceptance criteria:**

- [x] Prereg + results md **or** skip note in M-215 synthesis — skipped in [`M-215_search_core_reply_cal_synthesis.md`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md)

**Verification:**

- [ ] Mean spread (95% CI) if run

**Dependencies:** M-213

**Estimated scope:** M

---

### Task M-215: Phase synthesis

**Description:** `M-215_search_core_reply_cal_synthesis.md`, pytest gate, session checkpoint, AGENT_CURRENT.

**Acceptance criteria:**

- [x] Synthesis cites EX-204 or HALT path
- [x] Rung 13 disposition explicit
- [x] `pytest --tb=line --override-ini addopts= -q` exit 0

**Verification:**

- [x] Checkpoint in `session_checkpoints/`

**Dependencies:** M-209 (HALT path) or M-213/M-214

**Estimated scope:** S

---
