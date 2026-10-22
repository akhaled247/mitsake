# Todo: NWL23 ladder — simming + elite (`S-SIMMING-ELITE`)

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) — active phase **`S-POMDP-THROUGHPUT`** (see plan § *Phase S-POMDP-THROUGHPUT*)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Agent skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-POMDP-THROUGHPUT|status=ACTIVE|blocked=rung13|next=M-71|prior=plan-session76
```

**Tone:** Rust union depth-2 **landed** (EX-178). Finish **M-71–M-79** (diagnostics, micro-bench, vault reconcile, OQ-T1). Rung 13 still **BLOCKED** — EX-178 confirm **+21.9** ambiguous; **no** `significant_win`. Optional **M-83** confirm on `20263391+` only after **M-79** + owner OK. **M-85 / trials=12** on **HOLD** (EX-179 failed). **M-20** gated on rung 13 clear, not M-85 alone.

**Rules:** One knob per strength `EX-###`; preregister before JSON; simming: `.venv` + `MACONDO_CGP_BOT_TIMEOUT_SIM` **1200**; report **mean spread (95% CI)** on any panel.

---

## Phase S-Infra — harness + seeds

### Task M-1: Refresh NWL23 bot policy alignment

**Description:** Update `NWL23_BOT_POLICY_ALIGNMENT.md` with EX-151 panel court and simming opponent expectations (timeouts, nested MC).

**Acceptance criteria:**
- [x] Table row for EX-151 court kwargs
- [x] Simming rungs 13–18 called out as next formal head
- [x] Session 72 rung-12 clear cited

**Verification:** File diff reviewed; no code change required.

**Dependencies:** None  
**Scope:** XS

---

### Task M-2: CGP all-bots smoke (simming-ready)

**Description:** Run `validate_macondo_cgp_all_bots.py` per plan; set `MACONDO_CGP_BOT_TIMEOUT_SIM` if needed. Record exit code in vault note or checkpoint.

**Acceptance criteria:**
- [x] Command + exit code documented
- [ ] Any simming failure → BLOCKED rung with artifact path, not silent skip

**Verification:**
- [x] `cd ai-vault-scrabble` → documented smoke command exit 0 **or** explicit STOP with reason

**Dependencies:** M-1  
**Scope:** S

---

### Task M-3: Register seed block EX-153–158

**Description:** Add reserved rows to `docs/plan/benchmark-seeds.md` for simming ladder EX-153 (`20263111+`) through elite EX-158 (`20263161+` indicative).

**Acceptance criteria:**
- [x] At least EX-153 row before first JSON
- [ ] `EXPERIMENT_REGISTRY.md` stubs optional until prereg files exist

**Verification:** Seeds not in forbidden list.

**Dependencies:** None  
**Scope:** XS

### Checkpoint: After M-1–M-3

- [x] Infra ready for EX-153 prereg
- [x] `pytest` exit 0 if code touched

---

## Phase S-Rung13 — `macondo-simming` (EX-153)

### Task M-10: Preregister EX-153

**Description:** Formal 10g prefix vs `macondo-simming` with EX-151 court; SC-RUN 4g on `20263111+`; runtime STOP thresholds.

**Acceptance criteria:**
- [x] `EX-153_*_preregistration.md`
- [x] `benchmark-seeds.md` + registry stub

**Dependencies:** M-3  
**Scope:** S

---

### Task M-11: SC-RUN EX-153 (4 games)

**Acceptance criteria:**
- [x] `bench-external/EX-153_scrun_*` or documented STOP + `DECISION_LOG`

**Dependencies:** M-10, M-2  
**Scope:** S

---

### Task M-12: Run EX-153 formal prefix (10g)

**Acceptance criteria:**
- [x] JSON artifact + results md with **mean spread (95% CI)** and gate label

**Dependencies:** M-11 (PASS runtime)  
**Scope:** M

---

### Task M-13: Vault disposition rung 13

**Acceptance criteria:**
- [x] `S4_ladder_state.md` rung 13 **CLEARED** or **BLOCKED** with next EX id
- [x] Session checkpoint if state changed

**Dependencies:** M-12  
**Scope:** XS

### Checkpoint: After M-10–M-13

- [x] Rung 13 resolved (**BLOCKED**; **EX-159** preregistered)
- [x] If **BLOCKED**, one improvement `EX-###` named in disposition (don’t spin without prereg)

---

## Phase S-Rung13-retry — EX-163 confirm (union court)

**Context:** EX-162 prefix **−37.1** (95% CI **−96.3** to **+22.1**), **ambiguous**. EX-153 **crushed** on EX-151 court.

### Task M-14: Preregister EX-163 confirm

**Description:** 10g confirm vs `macondo-simming` with frozen **EX-162** court (`equity_score_union`, depth-2 @ 1200 ms, k=8). Seeds `20263211`–`20263220`; SC-RUN 4g on `20263211+`; STOP if crushed. Pattern: **EX-152** confirm after **EX-151**; evidence base **EX-162** results md + JSON.

**Acceptance criteria:**
- [x] `EX-163_*_preregistration.md` (court table, seeds, STOP rules, command block)
- [x] `benchmark-seeds.md` row (exists — verify) + `EXPERIMENT_REGISTRY.md` stub

**Verification:**
- [x] Seeds pass `validate_panel_seeds` / not in forbidden list (`docs/plan/benchmark-seeds.md`)
- [x] No bench JSON written before prereg file exists

**Dependencies:** None (EX-162 results exist)  
**Files likely touched:** `AI_Vault/experiments/EX-163_*_preregistration.md`, `EXPERIMENT_REGISTRY.md`  
**Scope:** S

---

### Task M-15: SC-RUN EX-163 (4 games)

**Acceptance criteria:**
- [x] `bench-external/EX-163_scrun_*` or documented STOP + `DECISION_LOG`
- [x] Results note: **mean spread (95% CI)**; label crushed if mean ≤ −40

**Verification:**
- [x] `ex043_macondo_panel.py` exit 0 or intentional STOP recorded in vault

**Dependencies:** M-14  
**Scope:** S (~10–20 min wall)

---

### Task M-16: Run EX-163 formal confirm (10g)

**Acceptance criteria:**
- [x] STOP documented: SC-RUN crushed → `EX-163_*_results.md` (no 10g JSON)

**Verification:**
- [x] Gate **crushed** on SC-RUN recorded in results md

**Dependencies:** M-15  
**Scope:** M — **STOP path taken**

---

### Task M-17: Vault disposition rung 13 (post EX-163 only)

**Acceptance criteria:**
- [x] Rung 13 **BLOCKED** after EX-163 SC-RUN crushed (superseded by **M-60** after EX-171 path)

**Dependencies:** M-16  
**Scope:** XS — **partial**; final disposition = **M-60**

---

### Task M-18: Prep rung 14 (only if M-60 CLEARED)

**Description:** Preregister **EX-154** vs `macondo-simming-no-eg` using **adopted simming court** (EX-162 kwargs); seeds per `benchmark-seeds.md` (`20263121+` block — verify unused).

**Acceptance criteria:**
- [ ] `EX-154_*_preregistration.md` drafted or explicit defer in checkpoint

**Dependencies:** M-60 (**CLEARED**)  
**Scope:** S

### Checkpoint: After M-14–M-17

- [x] EX-163 **crushed** SC-RUN; long-8 follow-ups run (M-40–M-47)
- [ ] Final rung 13 disposition deferred to **M-60**
- [ ] Rung 14 (M-20) gated on **M-60 CLEARED**

---

## Phase S-Long-8H — unattended queue (V1–V8) — **panels run; closeout M-48**

**Plan:** [`tasks/plan.md`](plan.md) § *Long session — 8 variations (~8 hours unattended)*. Run **in order** after M-14 preregs exist (batch all EX-163–170 prereg at session start if faster).

| Task | EX | Variation | Acceptance (min) |
| --- | --- | --- | --- |
| **M-40** | V1 EX-163 | Confirm union depth-2 | [x] SC-RUN crushed; results md |
| **M-41** | V2 EX-164 | depth-1 + `level5_mix` package | [x] SC-RUN crushed; results md |
| **M-42** | V3 EX-165 | Union + ms 1800 | [x] SC-RUN + 10g; results md **M-50** |
| **M-43** | V4 EX-166 | Union + trials 8 | [x] SC-RUN + 10g; results md **M-50** |
| **M-44** | V5 EX-167 | Union + candidates 12 | [x] SC-RUN + 10g; results md **M-50** |
| **M-45** | V6 EX-168 | Union + ms 1500 | [x] SC-RUN only; results md **M-50** |
| **M-46** | V7 EX-169 | Depth-1 union baseline | [x] SC-RUN crushed; results md **M-50** |
| **M-47** | V8 EX-170 | Union + trials 6 | [x] SC-RUN crushed; results md **M-50** |

### Task M-48: Long-session closeout

**Acceptance criteria:**
- [x] All eight EX have prereg + results md (or documented STOP)
- [x] `EXPERIMENT_REGISTRY.md` updated for EX-163–170
- [x] Checkpoint `session_checkpoints/*-long8-*.md` with table **mean spread (95% CI)** per V1–V8
- [x] `AGENT_CURRENT.md` + best lead for next session
- [x] `pytest` exit 0 if code touched

**Dependencies:** M-40–M-47 (run sequentially; M-40 includes M-14–M-17 if not done)  
**Scope:** M

### Checkpoint: After S-Long-8H

- [x] Eight-variation evidence in bench JSON (EX-170 SC-RUN complete)
- [ ] Rung 13 state accurate in `S4_ladder_state.md` after **M-60**

---

## Phase S-CLOSEOUT-LONG8 — vault hygiene (do first)

### Task M-50: Long-8 results + registry

**Description:** Write `*_results.md` for EX-165–170 (and any missing EX-163/164); update `EXPERIMENT_REGISTRY.md` with final gates; note **900 s** sim timeout in results where used.

**Acceptance criteria:**
- [x] Every EX-163–170 has results md or documented STOP
- [x] `EX-170` artifact complete or STOP recorded
- [x] Registry rows not **PENDING** for completed EX

**Verification:** Table in `tasks/plan.md` § *Long-8 results* matches artifacts

**Dependencies:** M-40–M-47 (panels)  
**Scope:** S

---

### Task M-48: Long-session closeout (checkpoint)

**Description:** Checkpoint `session_checkpoints/*-long8-*.md` with **mean spread (95% CI)** table V1–V8; update `AGENT_CURRENT.md` → next **M-51**.

**Acceptance criteria:**
- [x] Checkpoint file exists
- [x] `AGENT_CURRENT.md` points to **EX-171** / **M-52**
- [x] `pytest` exit 0 if code touched

**Dependencies:** M-50  
**Scope:** S

### Checkpoint: After M-50–M-48

- [x] Long-8 fully documented before any EX-171 JSON

---

## Phase S-RUNG13-LEAD-CONFIRM — unattended confirm tree (EX-171+)

**Plan:** [`tasks/plan.md`](plan.md) § *Contingency tree*. **Lead court:** EX-166 (union + trials 8).

### Task M-51: Preregister EX-171–173 + seeds

**Description:** Create prereg md for EX-171 (confirm EX-166), EX-172 (20g main if ambiguous), EX-173 (backup EX-165 ms 1800); add `20263301+` rows to `benchmark-seeds.md`; registry stubs.

**Acceptance criteria:**
- [x] Three prereg files exist before any bench JSON
- [x] Seeds not in forbidden list

**Verification:** No JSON under `bench-external/` for EX-171+ until prereg timestamp

**Dependencies:** M-50  
**Scope:** S

---

### Task M-52: SC-RUN EX-171 (4 games)

**Acceptance criteria:**
- [x] `EX-171_scrun_*` JSON + mean spread (95% CI) in results md
- [x] If mean ≤ **−40**: **crushed branch** → skip M-53, go **M-55** *(not triggered; mean **−15.0**)*

**Verification:** `SCRABBLE_ENGINE=rust`; `MACONDO_CGP_BOT_TIMEOUT_SIM` per prereg

**Dependencies:** M-51  
**Scope:** S (~15–25 min wall)

---

### Task M-53: Confirm EX-171 (10 games)

**Acceptance criteria:**
- [x] 10g JSON + results md + `classify_prefix_panel` gate
- [x] **significant_win** → **M-60** CLEAR path *(not met — **ambiguous** → **M-54**)*

**Dependencies:** M-52 (SC-RUN mean > −40)  
**Scope:** M (~90–120 min wall)

---

### Task M-54: Main EX-172 (20 games) — if M-53 **ambiguous**

**Acceptance criteria:**
- [x] 20g JSON + results md; frozen EX-171 court
- [x] Gate recorded; **significant_win** → **M-60** CLEAR *(not met — **ambiguous** → **M-55**)*

**Dependencies:** M-53 (**ambiguous** only)  
**Scope:** L (~3–4 h wall) — split session OK if checkpointed

---

### Task M-55: Backup SC-RUN + confirm EX-173 — if M-52 crushed **or** M-53/M-54 fail to clear

**Acceptance criteria:**
- [x] EX-173 SC-RUN; 10g if SC-RUN pass; results md with **mean spread (95% CI)**
- [x] **significant_win** → **M-60** CLEAR with EX-165 court *(not met — **ambiguous**)*

**Dependencies:** Contingency branch per plan  
**Scope:** M

---

### Task M-56: Optional EX-174 SC-RUN (trials 6) — if M-55 **ambiguous** only

**Acceptance criteria:**
- [x] Prereg + SC-RUN JSON + results md (probe only; no ladder clear)

**Dependencies:** M-55 ambiguous  
**Scope:** S

---

### Task M-57: Halt memo — if lead + backup both fail clear bar

**Acceptance criteria:**
- [x] `DECISION_LOG` or disposition note **D-NWL23-SIM-HALT-*** candidate
- [x] `STRENGTH_CROSS_DISCIPLINE_NOTES.md` bullet: nested-sampling asymmetry
- [x] Rung 13 stays **BLOCKED**; **no** new ms/trials knob without owner/new initiative

**Dependencies:** Contingency terminal branch  
**Scope:** XS

---

### Task M-59: Pytest gate (if code touched)

**Acceptance criteria:**
- [ ] `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** Any code change in session  
**Scope:** XS

---

### Task M-60: Rung 13 disposition + routing

**Acceptance criteria:**
- [x] `S4_ladder_state.md` updated (**CLEARED** or **BLOCKED** + next EX id)
- [x] If **CLEARED**: `NWL23_BOT_POLICY_ALIGNMENT.md` simming row = winning court (EX-166 or EX-165 or EX-172 main) *(N/A — **BLOCKED**)*
- [x] `session_checkpoints/*-session75-*.md` + `AGENT_CURRENT.md`
- [x] Unblocks **M-18** / **M-20** only on **CLEARED** *(still gated)*

**Dependencies:** M-53 and/or M-54 and/or M-55 outcome  
**Scope:** XS

### Checkpoint: After S-RUNG13-LEAD-CONFIRM

- [x] Contingency tree fully walked or terminal **M-57**
- [x] **Mean spread (95% CI)** cited for every panel run
- [x] `CONSTRAINTS.md` not weakened

---

## Phase S-POMDP-THROUGHPUT — engineering (active)

**Plan:** [`tasks/plan.md`](plan.md) § *Phase S-POMDP-THROUGHPUT*. **Do not** start **M-20** until **M-85**.

### Task M-70: Baseline profile — union court path

**Description:** Document on frozen EX-166 kwargs whether decisions use rust or Python depth-2; sample `depth2_cap_hit` rate from `SearchAgent.last_stats` over a short scripted replay or 1 simming game.

**Acceptance criteria:**
- [x] Vault note or `experiments/EX-POMDP-profile_baseline.md` cites code path (`_rust_rollout_eligible` + union)
- [x] At least one measured cap-hit fraction (even rough)

**Verification:** Repro command in note; no bench JSON required

**Dependencies:** None  
**Scope:** S

---

### Task M-71: Panel diagnostics in bench JSON

**Description:** Extend `ex043_macondo_panel.py` / match wrapper to aggregate per-game search stats (e.g. fraction of turns with `depth2_cap_hit`, mean rollout ms) into `games_detail` or top-level summary.

**Acceptance criteria:**
- [x] New fields documented in `bench-external-protocol.md` or results template
- [x] One smoke panel JSON shows non-null diagnostics

**Verification:** `python -m pytest tests/ -k ex043 -q` or focused test if added

**Dependencies:** M-70  
**Scope:** M

---

### Task M-72: Union candidate parity tests

**Description:** Fixture tests: Python `_rank_search_candidates(..., equity_score_union)` matches intended set vs future rust ranking (stable ordering on ties).

**Acceptance criteria:**
- [x] `tests/test_rust_union_candidate_parity.py` (or extend `test_search_candidate_pool.py`) with ≥2 fixtures
- [x] Fails before rust implementation (red) or documents rust not wired yet

**Verification:** `python -m pytest tests/test_search_candidate_pool.py tests/test_rust_union_candidate_parity.py -q`

**Dependencies:** M-70  
**Scope:** S

---

### Task M-73: Rust — union candidate set in search

**Description:** Implement `equity_score_union` candidate shortlist in `scrabble_native` search path (mirror Python union logic).

**Acceptance criteria:**
- [x] Rust unit/integration tests pass for union shortlist
- [x] M-72 tests **PASS**

**Verification:** `maturin develop` + pytest parity tests

**Dependencies:** M-72  
**Scope:** M

---

### Task M-74: Wire rust depth-2 for union pool

**Description:** Extend `_rust_rollout_eligible()` for `equity_score_union` + depth-2; update `test_rust_search_kwargs_matrix` documentation.

**Acceptance criteria:**
- [x] With `SCRABBLE_ENGINE=rust`, SearchAgent union d=2 uses native `search_choose_depth2`
- [x] Full pytest exit 0

**Verification:** `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q`

**Dependencies:** M-73  
**Scope:** S

---

### Task M-75: Micro-benchmark artifact

**Description:** Script `scripts/bench_search_wall.py` (or extend existing probe): N decisions, EX-166 kwargs, reports median ms/decision Python vs rust union path.

**Acceptance criteria:**
- [x] Results md under `AI_Vault/experiments/` with before/after or python-only baseline if M-74 incomplete
- [x] Micro-bench **≥1.3×** ms/decision **and** projected whole-game gain (see plan OQ-T1) or documents why not

**Verification:** Command block in results md

**Dependencies:** M-74  
**Scope:** S

---

### Task M-76: Vault reconcile EX-178 vs EX-175

**Description:** **EX-178** already ran the planned **EX-175** engineering SC-RUN on `20263351+`. Alias in vault; register **EX-179** (negative trials=12 probe); footnote **S4_ladder_state** (best post-rust panel EX-178 confirm **+21.9**, not a clear).

**Acceptance criteria:**
- [x] `EXPERIMENT_REGISTRY.md` rows for **EX-178**, **EX-179** (not PENDING where JSON exists)
- [x] `DECISION_LOG` or note: EX-175 superseded by EX-178 on same seed block; **no** duplicate EX-175 JSON
- [x] `benchmark-seeds.md` rows consistent with plan § EX-178 reconciliation
- [x] `S4_ladder_state.md` footnote: rung 13 still **BLOCKED**; cite EX-178 vs session 75 bests

**Verification:** Table in `tasks/plan.md` § *Session 76* matches artifacts

**Dependencies:** None (artifacts exist)  
**Files likely touched:** `AI_Vault/EXPERIMENT_REGISTRY.md`, `S4_ladder_state.md`, `DECISION_LOG.md`  
**Scope:** S

---

### Task M-77: Close OQ-T1 (engineering) from EX-178

**Description:** Write `EX-178_*_throughput_closure.md` (or extend results md): median wall/game SC-RUN vs **EX-171** (~209 s/game); micro-bench cross-ref from **M-75**; **PASS/FAIL** OQ-T1 dual gate; **mean spread (95% CI)** on SC-RUN only (strength label, not ladder).

**Acceptance criteria:**
- [x] OQ-T1 table with cited JSON paths (`EX-178_scrun_*`, `EX-171_scrun_*`)
- [x] Explicit: ladder still **BLOCKED** regardless of positive SC-RUN mean
- [x] If M-71 done: note whether future panels must include diagnostics fields

**Verification:** Owner-readable md under `AI_Vault/experiments/`

**Dependencies:** M-75, M-76  
**Scope:** XS

---

### Task M-78: Pytest gate

**Acceptance criteria:**
- [x] `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** M-74–M-77 (any code touched)  
**Scope:** XS

---

### Task M-79: Throughput phase checkpoint

**Acceptance criteria:**
- [x] `session_checkpoints/*-pomdp-throughput-*.md` with speedup table + **EX-178** SC-RUN spread + OQ-T1 label
- [x] `AGENT_CURRENT.md` → **M-83** (optional strength) or **M-80** backlog; **not** auto **M-85** while EX-179 negative
- [x] `CONSTRAINTS.md` not weakened

**Dependencies:** M-77, M-78  
**Scope:** XS

### Checkpoint: After M-70–M-79

- [x] Rust union depth-2 is default path for simming court kwargs (M-74)
- [x] M-71–M-79 complete; ladder still **BLOCKED** until **`significant_win`** (M-83 or successor)

---

## Phase S-STRENGTH-OPTIONAL — rung 13 retry (owner gate; after M-79)

**Plan:** [`tasks/plan.md`](plan.md) § *Session 76* + § *EX-175 / EX-178 reconciliation*. **Do not** start without owner approval or explicit unattended brief.

### Task M-83: Preregister + SC-RUN **EX-180** (confirm retry)

**Description:** One **fresh** 10g confirm vs `macondo-simming`, frozen **EX-178** court (rust union, trials=8), seeds **`20263391+`**; SC-RUN 4g first; STOP if crushed.

**Acceptance criteria:**
- [ ] `EX-180_*_preregistration.md` + `benchmark-seeds.md` row before JSON
- [ ] SC-RUN JSON + results md with **mean spread (95% CI)**
- [ ] If SC-RUN mean **> −40**: 10g confirm JSON + gate label
- [ ] If **`significant_win`**: trigger **M-84** disposition (not automatic in unattended mode)

**Dependencies:** M-79  
**Scope:** M

---

### Task M-84: Rung 13 disposition (only if M-83 **significant_win**)

**Acceptance criteria:**
- [ ] `S4_ladder_state.md` rung 13 **CLEARED** + court row in `NWL23_BOT_POLICY_ALIGNMENT.md`
- [ ] Session checkpoint + unblocks **M-18** / **M-20** path per plan

**Dependencies:** M-83 **significant_win** only  
**Scope:** XS

---

## Phase S-Rung13-resume — gated (do not start until M-79; EX-176 on HOLD)

### Task M-85: Preregister + SC-RUN **EX-176** (iso-wall trials=12) — **HOLD**

**Description:** Plan OQ-T3 default; **EX-179** SC-RUN **−16.5** → do **not** run until owner reopens or **M-80** enables paired trials + new prereg.

**Acceptance criteria:**
- [ ] Owner or `DECISION_LOG` entry reopening trials=12 hypothesis **or** task explicitly cancelled with rationale
- [ ] If reopened: `EX-176_*_preregistration.md` + SC-RUN on **new** seeds (not `20263361+` reuse for adoption)

**Dependencies:** M-79; **blocked** on EX-179 negative unless owner overrides  
**Scope:** S

---

## Phase S-Rungs14–17 — one EX per opponent

### Task M-20: EX-154 `macondo-simming-no-eg`

**Acceptance criteria:** Same slice as M-10–M-13 pattern; seeds `20263121+`; court = adopted simming package from **M-60**  
**Dependencies:** M-85 + rung 13 **CLEARED** on new confirm  
**Scope:** M

---

### Task M-21: EX-155 `macondo-simming-infer`

**Seeds:** `20263131+`  
**Dependencies:** M-20 disposition  
**Scope:** M

---

### Task M-22: EX-156 `macondo-simming-infer-no-eg`

**Seeds:** `20263141+`  
**Dependencies:** M-21 disposition  
**Scope:** M

---

### Task M-23: EX-157 `macondo-fast-ml`

**Seeds:** `20263151+`  
**Dependencies:** M-22 disposition  
**Scope:** M

### Checkpoint: Simming segment

- [ ] `S4_ladder_state.md` rungs 13–17 updated
- [ ] Each EX has prereg + results md

---

## Phase S-Elite — rung 18

### Task M-30: Preregister EX-158 elite

**Seeds:** `20263161+` (register in M-3 or here)  
**Dependencies:** M-23 (rung 17 cleared)  
**Scope:** S

---

### Task M-31: SC-RUN + EX-158 prefix panel

**Dependencies:** M-30  
**Scope:** M

---

### Task M-32: Confirm / main if ambiguous

**Dependencies:** M-31  
**Scope:** M

---

### Task M-33: Elite milestone + initiative exit report

**Acceptance criteria:**
- [ ] `session_checkpoints/*-nwl23-elite-exit.md`
- [ ] Plain language summary per `tasks/loop-exit-report-template.md` (**mean spread + 95% CI**)

**Dependencies:** M-32  
**Scope:** XS

---

## Completed (archive)

- [x] **S-RUNG13-LEAD-CONFIRM** — EX-171–174; **D-NWL23-SIM-HALT-CONFIRM**; M-50–M-60 complete
- [x] **S-Long-8H-panels** — EX-163–170; lead **EX-166**
- [x] **S-Rung13-probe** — EX-153 formal crushed; EX-159/160 SC-RUN STOP; EX-162 union **ambiguous** (session 73)
- [x] **R-L12-RESUME** — EX-151/152; rung 12 **CLEARED** (session 72)
- [x] **R-L12-MODEL** — EX-147–150; sessions 69–71
- [x] N-0 … N-63 — infra, rungs 1–11
