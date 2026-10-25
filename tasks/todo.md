# Todo: NWL23 Macondo elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) § *S-RUNG13-SIMMING-CLOSE*  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Agent skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`  
**Spec:** [`docs/spec/SPEC-mitsake-ladder-supremacy.md`](../docs/spec/SPEC-mitsake-ladder-supremacy.md) Tier B (remaining)

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-RUNG13-SIMMING-CLOSE|status=ACTIVE|open_tasks=16|blocked=rung13|next=M-189|last_slice=M-186|last_gate=PASS
```

**Context:** Rung 13 **BLOCKED**; **EX-182** lead court. Post–EX-196 / M-186 synthesis: target **harness**, **EX-200 confirm**, **narrow rust reply**, **endgame in search**, **M-99 v2b calibration** (**EX-203**). GADDAG default **NO-GO** (M-188). Falsified levers out of scope (margin, rebalance, PV-first, gap-only).

---

## Phase S-RUNG13-SIMMING-CLOSE (active)

### Task M-189: Phase charter + seed block

**Description:** Register `20263661+` (**EX-203**) and `20263671+` (**EX-204** conditional) in `benchmark-seeds.md`; vault charter citing M-186, M-147, M-152, spec Tier B open items.

**Acceptance criteria:**

- [ ] `benchmark-seeds.md` rows for EX-203, EX-204 (conditional note)
- [ ] `M-189_rung13_simming_close_charter.md`

**Verification:**

- [ ] No bench JSON before prereg md for new EX ids

**Dependencies:** None

**Estimated scope:** XS

---

### Task M-190: Determinism harness v2

**Description:** Extend `determinism_replay_smoke.py` / contract: pin Macondo build hints, emit diff artifact; rerun M-147 smoke on `20263571`; update `M-147_determinism_replay_contract.md` with v2 pass/fail.

**Acceptance criteria:**

- [ ] JSON smoke artifact with `pass` boolean and move-level diff on fail
- [ ] Contract doc cites pins required for **PASS**

**Verification:**

- [ ] `python scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0` exit 0 or documented **FAIL** with owner pin list

**Dependencies:** M-189

**Files likely touched:**

- `ai-vault-scrabble/scripts/determinism_replay_smoke.py`
- `ai-vault-scrabble/AI_Vault/experiments/M-147_determinism_replay_contract.md`

**Estimated scope:** M

---

### Task M-191: Trace harvest v2b (`macondo_reply`)

**Description:** Implement v2b in `m99_trace_harvest.py`: populate `macondo_reply` per harvested position (CGP/simming opponent move on public view); update `M-149_trace_jsonl_schema_v2.md` v2b section.

**Acceptance criteria:**

- [ ] Schema doc describes `macondo_reply` shape
- [ ] Smoke JSONL ≥3 rows with non-null `macondo_reply` on EX-196 confirm panel

**Verification:**

- [ ] `python -m pytest tests/ -k m99 -q` exit 0 if tests exist; else cited harvest command in results md

**Dependencies:** M-190

**Files likely touched:**

- `ai-vault-scrabble/scripts/m99_trace_harvest.py`
- `ai-vault-scrabble/AI_Vault/experiments/traces/M-149_trace_jsonl_schema_v2.md`

**Estimated scope:** M

---

### Task M-192: Narrow rust stochastic reply charter

**Description:** Revisit M-173 **NO-GO** with bounded scope: one reply mechanism, fixture set, parity bar, single `search_*` knob for optional **EX-204**; no `level5_mix` full port.

**Acceptance criteria:**

- [ ] `M-192_narrow_rust_reply_charter.md` with in/out table and HALT line

**Dependencies:** M-189

**Estimated scope:** S

---

### Task M-193: Rust reply slice (conditional)

**Description:** If M-192 **GO**: implement narrow reply in `scrabble_native` + court kwargs wiring. If **NO-GO**: `M-193_rust_reply_halt.md` only (no search.rs churn).

**Acceptance criteria:**

- [ ] **GO:** code + eligibility doc; **HALT:** halt memo cites M-192 bounds

**Verification:**

- [ ] `maturin develop` clean on GO path

**Dependencies:** M-192

**Estimated scope:** L (GO) / XS (HALT)

---

### Task M-194: Reply parity tests

**Description:** Pytest parity for M-193 reply slice on fixed fixtures; skip with documented N/A if M-193 HALT.

**Acceptance criteria:**

- [ ] `tests/test_*reply*` or cited parity module passes **or** HALT skip note in results md

**Verification:**

- [ ] `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** M-193

**Estimated scope:** M

---

### Task M-195: Prereg EX-200 confirm 10g

**Description:** Prereg confirm panel for **EX-200** court (`search_leave_weighted_rack_sample=0.25`); seeds `20263621`–`20263630`; STOP rules per M-181.

**Acceptance criteria:**

- [ ] `EX-200_nwl23_leave_weighted_rack_confirm10_preregistration.md` (or amend M-181 with confirm section)

**Dependencies:** M-189

**Estimated scope:** XS

---

### Task M-196: EX-200 confirm 10g

**Description:** Run confirm panel vs `macondo-simming`; vault results md + `bench-external/` JSON; report **mean spread (95% CI)**.

**Acceptance criteria:**

- [ ] `EX-200_confirm10_results.md` + JSON artifact
- [ ] `classify_prefix_panel` gate recorded

**Verification:**

- [ ] Prereg md exists before JSON write

**Dependencies:** M-195

**Estimated scope:** M (wall-clock; may run async)

---

### Task M-197: Endgame eligibility in rust search

**Description:** Wire M-178/M-179 eligibility into `search_choose_depth2` (or documented call path); use `solve_exact` / native oracle when armed; EX-182 default off until EX.

**Acceptance criteria:**

- [ ] Integration tests extend `test_m179_endgame_alignment.py` or sibling
- [ ] No change to EX-182 champion defaults

**Dependencies:** M-194

**Files likely touched:**

- `ai-vault-scrabble/scrabble_native/src/search.rs`
- `ai-vault-scrabble/tests/test_m179_endgame_alignment.py`

**Estimated scope:** M

---

### Task M-198: Late-phase trace harvest batch

**Description:** Harvest v2b on ≥2 loss games × ≥4 positions from EX-196 confirm panel, prioritizing `phase=late` plies per M-152; JSONL under `traces/`.

**Acceptance criteria:**

- [ ] `M-198-late-batch.jsonl` with ≥8 rows
- [ ] Results md cites seeds and ply filter rule

**Dependencies:** M-191, M-197

**Estimated scope:** S

---

### Task M-199: Inflection effort go/no-go

**Description:** Design memo for **critical-ply** ms/trial budget (not `search_depth2_trial_rebalance_top_k`); cite M-146 inflection + M-156; pick one lever or **HALT**.

**Acceptance criteria:**

- [ ] `M-199_inflection_effort_go_no_go.md` with **GO** or **HALT**

**Dependencies:** M-198

**Estimated scope:** S

---

### Task M-200: Inflection effort slice (conditional)

**Description:** Implement M-199 **GO** lever behind off-by-default kwargs + profile on trace subset; **HALT** → profile-only memo.

**Acceptance criteria:**

- [ ] Code + tests **or** `M-200_inflection_effort_halt.md`
- [ ] No new strength EX in this task (profile only)

**Verification:**

- [ ] Full pytest exit 0

**Dependencies:** M-199

**Estimated scope:** M

---

### Task M-201: Offline reply fit v2

**Description:** Run `m140_offline_reply_fit.py` (or v2 script) on M-191/M-198 JSONL; propose **one** online knob for **EX-203** on held-out seed block (no peek at `20263661+` games).

**Acceptance criteria:**

- [ ] `M-201_offline_reply_fit_v2_memo.md` with proposed knob + value
- [ ] Fit uses `macondo_reply` when present

**Dependencies:** M-198

**Estimated scope:** S

---

### Task M-202: Prereg EX-203 (+ EX-204 conditional)

**Description:** Prereg **EX-203** with M-201 knob on `20263661` SC-RUN 5g. If M-193 **GO**, add **EX-204** prereg on `20263671` with reply knob only.

**Acceptance criteria:**

- [ ] `EX-203_*_preregistration.md`
- [ ] `EX-204_*_preregistration.md` if reply shipped

**Dependencies:** M-201, M-194

**Estimated scope:** S

---

### Task M-203: EX-203 SC-RUN 5g (+ EX-204 conditional)

**Description:** Run preregistered SC-RUN panels; vault results md + JSON; **mean spread (95% CI)** each.

**Acceptance criteria:**

- [ ] `EX-203_scrun_results.md` + bench JSON
- [ ] `EX-204_scrun_results.md` + JSON if preregistered

**Dependencies:** M-202, M-196

**Estimated scope:** M

---

### Task M-204: Phase exit

**Description:** `M-204_rung13_simming_close_synthesis.md`; full pytest; session checkpoint; update `AGENT_CURRENT.md` LOOP line.

**Acceptance criteria:**

- [ ] Synthesis cites EX-200 confirm + EX-203/204 + harness outcome
- [ ] Rung 13 disposition explicit
- [ ] `session_checkpoints/*-m204-rung13-simming-close-exit.md`

**Verification:**

- [ ] `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** M-203, M-200

**Estimated scope:** S

---

## Checkpoint: After M-191 (science inputs)

- [ ] Determinism v2 artifact recorded
- [ ] v2b JSONL with non-null `macondo_reply`
- [ ] Pytest green

## Checkpoint: After M-194 (reply slice)

- [ ] M-192/M-193 on disk
- [ ] Parity pass or HALT documented

## Checkpoint: After M-196 + M-197

- [ ] EX-200 confirm **mean spread (95% CI)**
- [ ] Endgame integration tests green

## Checkpoint: After M-204 (exit)

- [ ] EX-203 (and EX-204 if any) with **mean spread (95% CI)**
- [ ] Phase synthesis on disk

---

## Phase S-TIER-B-POMDP-CORE (complete — 2026-10-25)

### Task M-170: Seed block + phase charter

**Description:** Register `20263621+` / `20263631+` / guard `20263651` in `benchmark-seeds.md`; charter memo citing M-169 and spec unchecked items.

**Acceptance criteria:**

- [x] `benchmark-seeds.md` rows for EX-200, EX-201, EX-202 (optional), M-185 guard
- [x] `M-170_tier_b_pomdp_core_charter.md`

**Verification:**

- [ ] No bench JSON before prereg md

**Dependencies:** None

**Estimated scope:** XS

---

### Task M-171: GADDAG owner undefer + spike design

**Description:** Record owner **GO**; supersede M-111 **DEFER** for `S-TIER-B-POMDP-CORE`; spike scope, files, parity bar for M-187.

**Acceptance criteria:**

- [x] `M-171_owner_gaddag_undefer.md` with **GO** label

**Dependencies:** M-170

**Estimated scope:** XS

---

### Task M-187: GADDAG rust spike (slice 1)

**Description:** Build/load GADDAG for NWL23; rust play enumeration on ≥1 crowded midgame fixture; parity vs Python `generate_plays` (move set or score+notation per prereg in M-171).

**Acceptance criteria:**

- [x] `scrabble_native` GADDAG module + `maturin develop` clean
- [x] Pytest parity test(s) cited in `M-187_gaddag_spike_results.md`

**Verification:**

- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** M-171

**Files likely touched:**

- `scrabble_native/src/` (new `gaddag.rs` or `movegen.rs`)
- `ai-vault-scrabble/tests/test_gaddag_parity.py` (new)

**Estimated scope:** L

---

### Task M-188: GADDAG profile delta

**Description:** Measure `root_gen_seconds` / wall on crowded midgame fixture vs M-110/M-118 baseline; vault memo with go/no-go for wiring GADDAG into default rust root gen.

**Acceptance criteria:**

- [x] `M-188_gaddag_profile_delta.md` + JSON or cited profile command output

**Dependencies:** M-187

**Estimated scope:** S

---

### Task M-172: Explicit belief rollout design

**Description:** Infer-style rack belief contract vs CGP-only opponent; PyO3 fields for M-174; in/out of scope for EX-200.

**Acceptance criteria:**

- [x] `M-172_explicit_belief_rollout_design.md` references M-98, M-150 v2, M-157

**Dependencies:** M-170

**Estimated scope:** S

---

### Task M-173: Go/no-go — rust stochastic reply

**Description:** Revisit M-122/M-157 for full or narrowed `level5_mix` rust port; define EX-200 court if **no-go** (belief-only).

**Acceptance criteria:**

- [x] `M-173_rust_stochastic_reply_go_no_go.md` with **go** or **no-go**

**Dependencies:** M-172

**Estimated scope:** S

---

### Task M-174: Rust reply / belief implementation (conditional)

**Description:** If M-173 **go**: `reply_eval` / belief hook in `search.rs` + bridge + eligibility. If **no-go**: `M-174_skipped.md` only.

**Acceptance criteria:**

- [x] Code + pytest **or** skip memo

**Verification:**

- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Dependencies:** M-173 (**go** for code)

**Files likely touched:**

- `scrabble_native/src/search.rs`, `lib.rs`, `agents.py`, `native_bridge.py`

**Estimated scope:** M

---

### Task M-175: Reply / belief parity tests

**Description:** Fixed fixtures: python vs rust depth-2 with M-173 mode; skip if M-173 **no-go**.

**Acceptance criteria:**

- [x] Tests in `tests/` cited in vault note (`test_m174_m177_pomdp_knobs.py`)

**Dependencies:** M-174 (**go** path)

**Estimated scope:** M

---

### Task M-176: Go/no-go — PV / progressive deepening

**Description:** Pick one lever: within-move ms schedule, candidate PV reorder, or partial deepening; document `search.rs` touch points.

**Acceptance criteria:**

- [x] `M-176_pv_progressive_deepening_go_no_go.md` with **go** or **no-go**

**Dependencies:** M-170

**Estimated scope:** S

---

### Task M-177: PV / deepening implementation (conditional)

**Description:** Implement M-176 **go** path; rust depth-2; preserve trial-major RNG when knob off.

**Acceptance criteria:**

- [x] Scoped code + pytest green

**Dependencies:** M-176 (**go** only)

**Estimated scope:** M

---

### Task M-178: Endgame parity implementation spec

**Description:** M-98 → concrete alignment plan: `solve_exact` vs Macondo simming EG; harness fixtures; test strategy.

**Acceptance criteria:**

- [x] `M-178_endgame_parity_implementation_spec.md`

**Dependencies:** M-170

**Estimated scope:** S

---

### Task M-179: Endgame alignment slice + tests

**Description:** First code slice per M-178 (e.g. eligibility flags, move agreement on frozen late-game CGPs); pytest gate.

**Acceptance criteria:**

- [x] Code + tests; results stub `M-179_endgame_alignment_results.md`

**Dependencies:** M-178

**Estimated scope:** M

---

### Task M-180: Late-game audit (timeline / traces)

**Description:** Filter M-146 JSONL `phase=late`; optional v2 harvest rows; memo linking cap-hit + EG eligibility.

**Acceptance criteria:**

- [x] `M-180_late_game_parity_audit.md` cites ≥3 seeds

**Dependencies:** M-179

**Estimated scope:** S

---

### Task M-181: Prereg EX-200

**Description:** One knob court from M-172–M-175; seeds `20263621+`; `macondo-simming`.

**Acceptance criteria:**

- [x] `EX-200_*_preregistration.md`

**Dependencies:** M-175, M-172

**Estimated scope:** S

---

### Task M-182: EX-200 SC-RUN 5g

**Description:** SC-RUN per prereg; results md + JSON; **mean spread (95% CI)**.

**Acceptance criteria:**

- [x] `EX-200_scrun_results.md` + `bench-external/EX-200_*.json`

**Dependencies:** M-181

**Estimated scope:** M (wall-clock)

---

### Task M-183: Prereg EX-201

**Description:** One PV/deepening knob on EX-200 engineering package; seeds `20263631+`.

**Acceptance criteria:**

- [x] `EX-201_*_preregistration.md`

**Dependencies:** M-182

**Estimated scope:** S

---

### Task M-184: EX-201 SC-RUN 5g

**Description:** SC-RUN per prereg; spread + mechanism.

**Acceptance criteria:**

- [x] `EX-201_scrun_results.md` + JSON

**Dependencies:** M-183

**Estimated scope:** M (wall-clock)

---

### Task M-185: Hasty-cgp guardrail 5g

**Description:** EX-182 baseline vs hasty; seeds `20263651+`.

**Acceptance criteria:**

- [x] `M-185_guardrail_results.md` + JSON

**Dependencies:** M-184

**Estimated scope:** S

---

### Task M-186: Phase exit

**Description:** `M-186_tier_b_pomdp_core_synthesis.md`; pytest; checkpoint; `AGENT_CURRENT`.

**Acceptance criteria:**

- [x] Synthesis + `session_checkpoints/*-m186-tier-b-pomdp-core-exit.md`
- [x] Full pytest exit 0

**Dependencies:** M-185

**Estimated scope:** S

---

## Checkpoint: After M-188 (GADDAG)

- [x] M-171 **GO** on disk
- [x] M-187 parity + M-188 profile memo

## Checkpoint: After M-172 (design)

- [x] M-172 belief design on disk

## Checkpoint: After M-175 (reply engineering)

- [x] Pytest green
- [x] EX-200 court shape documented

## Checkpoint: After M-180 (endgame)

- [x] M-179 tests pass
- [x] Late-game audit memo complete

## Checkpoint: After M-186 (exit)

- [x] EX-200/201 artifacts or HALT
- [x] Rung 13 **BLOCKED** stated

---

## Phase S-TIER-B-SEARCH (complete — 2026-10-24)

### Task M-154: Seed block + phase charter

**Description:** Register held-out seed blocks for **EX-198** (`20263591+`) and **EX-199** (`20263601+`) in `docs/plan/benchmark-seeds.md`; short vault memo stating frozen EX-182 baseline, serial EX order, and halt lines.

**Acceptance criteria:**

- [x] `benchmark-seeds.md` rows for EX-198, EX-199, M-166 guard (`20263611`)
- [x] `AI_Vault/experiments/M-154_tier_b_search_charter.md` cites M-153 + capability map

**Verification:**

- [x] No prereg JSON yet (seeds only)

**Dependencies:** None

**Files likely touched:**

- `docs/plan/benchmark-seeds.md`
- `ai-vault-scrabble/AI_Vault/experiments/M-154_tier_b_search_charter.md`

**Estimated scope:** XS

---

### Task M-155: Belief-aware rollout design memo

**Description:** Contract for rust-unified rollouts: rack belief vs CGP-only opponent model, trial reply stochasticity (narrow vs M-122 full `level5_mix`), stage/margin utility vs `legacy` score−reply. Names PyO3 surface for M-158.

**Acceptance criteria:**

- [x] `M-155_belief_aware_rollout_design.md` with explicit in/out of scope
- [x] References M-122, M-150 v2 traces, EX-185 mechanism

**Verification:**

- [x] N/A (doc only)

**Dependencies:** M-154

**Estimated scope:** S

---

### Task M-156: Inflection ∩ cap-hit targeting memo

**Description:** Join M-146 inflection summary with cap-hit profiling (M-130/M-133 scripts) on overlapping seeds; rank plies/phases for effort-allocation hypothesis in M-160.

**Acceptance criteria:**

- [x] `M-156_inflection_cap_hit_targets.md` lists ≥3 seeds with proposed critical-ply criteria

**Verification:**

- [x] Cites `M-146_inflection_summary.json` and profile JSON paths

**Dependencies:** M-154

**Estimated scope:** S

---

### Task M-157: Go/no-go — narrow rust stochastic reply

**Description:** Revisit M-122 **NO-GO** with **scoped** port (calibrated top-k reply weights, minimal full-play enumeration). Label **go** or **no-go** for M-158; if no-go, define EX-198 fallback (e.g. utility-only package).

**Acceptance criteria:**

- [x] `M-157_rust_stochastic_reply_go_no_go.md` with **go** or **no-go**

**Verification:**

- [x] Estimates ≤2 sessions implement or documents HALT

**Dependencies:** M-155

**Estimated scope:** S

---

### Task M-158: Rust reply / belief slice (conditional)

**Description:** If M-157 **go**: thread reply mode through `search_choose_depth2` → trial value + `native_bridge` + `_rust_rollout_eligible`. If **no-go**: vault SKIP note only (no code).

**Acceptance criteria:**

- [x] **No-go reply port;** shipped `search_match_margin_weight` + `M-158_skipped.md`

**Verification:**

- [x] `tests/test_m158_tier_b_search.py`; maturin develop

**Dependencies:** M-157 (**go** only for code)

**Files likely touched:**

- `scrabble_native/src/search.rs`, `scrabble_native/src/lib.rs`
- `scrabble_engine/native_bridge.py`, `scrabble_engine/agents.py`
- `ai-vault-scrabble/tests/test_rust_depth2_*.py`

**Estimated scope:** M

---

### Task M-159: Reply mode parity tests

**Description:** Fixed `PublicView` fixtures: python vs rust depth-2 with M-157 reply mode; seed-stable move or value tolerance.

**Acceptance criteria:**

- [x] `tests/test_m158_tier_b_search.py` + rust depth-2 parity suite green

**Verification:**

- [x] `python -m pytest tests/test_m158_tier_b_search.py tests/test_rust_depth2_parity.py -q`

**Dependencies:** M-158 (**go** path)

**Estimated scope:** M

---

### Task M-160: Go/no-go — clock-smart effort lever

**Description:** Pick **one** lever: ply-aware trial budget, progressive deepening within move, or PV/order reuse — from M-156 targets. Document touch points in `search.rs`.

**Acceptance criteria:**

- [x] `M-160_clock_smart_effort_go_no_go.md` with **go** or **no-go**

**Dependencies:** M-156

**Estimated scope:** S

---

### Task M-161: Rust effort lever (conditional)

**Description:** Implement M-160 **go** path only; no ms-cap ladder widen; rust depth-2 only.

**Acceptance criteria:**

- [x] `search_depth2_trial_rebalance_top_k` in rust + Python depth-2

**Verification:**

- [x] `tests/test_m158_tier_b_search.py`

**Dependencies:** M-160 (**go** only)

**Files likely touched:**

- `scrabble_native/src/search.rs`
- `scrabble_engine/native_bridge.py` (if kwargs exposed)

**Estimated scope:** M

---

### Task M-162: Profile post-slice vs baseline

**Description:** Re-run union + midgame cap-hit profiling on inflection seed subset; compare to M-130/M-133 JSON; vault table in results memo.

**Acceptance criteria:**

- [x] `M-162_post_slice_profile.md` + `M-162_profile_union_cap_hits_ex182.json`

**Verification:**

- [x] `profile_union_court_cap_hits.py` cited in memo

**Dependencies:** M-158 or M-161 (at least one engineering slice landed, or both HALT with profile on EX-182 only documented)

**Estimated scope:** S

---

### Task M-163: Mechanism fields in timeline / trace v2

**Description:** Extend `game_timeline_replay.py` or `m99_trace_harvest.py` to record reply mode, effort scheduler state, cap-hit fraction on instrumented moves; one smoke JSONL row.

**Acceptance criteria:**

- [x] `M-163_mechanism_timeline_fields.md` + `_stats_record` extension

**Verification:**

- [x] `tests/test_game_timeline_replay.py::test_stats_record_mechanism_knobs_m163`

**Dependencies:** M-158 or M-161

**Estimated scope:** M

---

### Task M-164: Prereg EX-198

**Description:** Preregister **one** court package (reply/belief knob from M-155/M-158); seeds `20263591+`; opponent `macondo-simming`; kwargs frozen in prereg md.

**Acceptance criteria:**

- [x] `EX-198_nwl23_match_margin_scrun_preregistration.md`

**Dependencies:** M-155, M-163

**Estimated scope:** S

---

### Task M-165: EX-198 SC-RUN 5g

**Description:** Run SC-RUN **5g** vs simming per prereg; results md + JSON with **mean spread (95% CI)** and `search_path` labels.

**Acceptance criteria:**

- [x] `EX-198_scrun_results.md` + `bench-external/EX-198_scrun_20263591_5games.json`

**Verification:**

- [x] Prereg seeds only; one knob — mean **−81.0** (95% CI **−173.2** to **+11.2**)

**Dependencies:** M-164

**Estimated scope:** M (wall-clock panel)

---

### Task M-166: Prereg EX-199

**Description:** Preregister **one** effort knob (M-161); baseline court = EX-198 engineering package if shipped, else EX-182; seeds `20263601+`.

**Acceptance criteria:**

- [x] `EX-199_nwl23_trial_rebalance_scrun_preregistration.md`

**Dependencies:** M-165 (serial discipline)

**Estimated scope:** S

---

### Task M-167: EX-199 SC-RUN 5g

**Description:** SC-RUN **5g** vs simming for EX-199; report spread + cap-hit / mechanism from M-163.

**Acceptance criteria:**

- [x] `EX-199_scrun_results.md` + `bench-external/EX-199_scrun_20263601_5games.json`

**Dependencies:** M-166

**Estimated scope:** M (wall-clock panel)

---

### Task M-168: Hasty-cgp guardrail 5g

**Description:** EX-182 baseline vs `macondo-hasty-cgp` **5g** (`20263611+`); no adoption claim — regression guard post engineering.

**Acceptance criteria:**

- [x] `M-168_guardrail_results.md` + `bench-external/M-168_guardrail_hasty_cgp_20263611_5games.json`

**Dependencies:** M-167 (or M-165 if EX-199 skipped per OQ-TB4)

**Estimated scope:** S

---

### Task M-169: Phase exit

**Description:** Synthesis memo, full pytest, checkpoint, update `AGENT_CURRENT.md`; recommend next LOOP (ladder confirm vs endgame-parity vs calibration scale).

**Acceptance criteria:**

- [x] `M-169_tier_b_search_synthesis.md`
- [x] `session_checkpoints/2026-10-24-session103-m169-tier-b-search-exit.md`
- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 — **382 passed**, 1 skipped

**Dependencies:** M-168 (or documented skip)

**Estimated scope:** S

---

## Checkpoint: After M-156 (design)

- [x] Seed blocks registered; M-155 + M-156 on disk
- [x] EX-182 defaults unchanged

## Checkpoint: After M-159 (reply engineering)

- [x] Pytest green (gate re-run at M-169)
- [x] M-157 **no-go**; EX-198 = `search_match_margin_weight`

## Checkpoint: After M-162 (effort + profile)

- [x] Profile memo vs M-130/M-133
- [x] M-160 **go** trial rebalance

## Checkpoint: After M-169 (phase exit)

- [x] EX-198/EX-199 artifacts — simming 5g **falsified**; see synthesis
- [x] Rung 13 **BLOCKED**

---

## Phase S-TIER-A-MINOR (complete — 2026-10-24)

### Task M-145: Game timeline JSONL schema + replay script

**Description:** Per-turn replay for panel seeds: score spread, bag, whose turn, search diagnostics on our moves. Frozen EX-182 court kwargs.

**Acceptance criteria:**

- [x] Schema in vault (`traces/` or `experiments/`) + `scripts/` replay entrypoint
- [x] Smoke: 1 seed from EX-196 confirm JSON → JSONL with ≥10 turns

**Verification:**

- [x] Cited command in results stub or task memo — `M-145_game_timeline_smoke_results.md`
- [x] `python -m pytest` exit 0 if tests added — `tests/test_game_timeline_replay.py`

**Dependencies:** None

**Files likely touched:**

- `scripts/game_timeline_replay.py` (new)
- `AI_Vault/experiments/traces/M-145_*_schema.md`

**Estimated scope:** M

---

### Task M-146: EX-196 timeline batch + inflection memo

**Description:** Run timeline replay on EX-196 confirm seeds (`20263571`–`20263580`); identify largest spread swings and phase (opening/mid/late).

**Acceptance criteria:**

- [x] Append-only JSONL batch + `M-146_game_timeline_results.md` with per-seed inflection summary

**Verification:**

- [x] Memo cites ≥8 seeds replayed or documents skip reason per seed — **8** seeds `20263571`–`20263578`

**Dependencies:** M-145

**Estimated scope:** M

---

### Task M-147: Determinism replay contract

**Description:** Dual replay same seed/court; document score/move divergence vs EX-196 5g vs 10g issue. Pass/fail criteria for future panels.

**Acceptance criteria:**

- [x] `M-147_determinism_replay_contract.md` + smoke script or pytest — `scripts/determinism_replay_smoke.py`

**Verification:**

- [x] Dual-run output attached or cited in memo — **FAIL** on seed 20263571 (`M-147_determinism_dual_run_stdout.json`)

**Dependencies:** M-145

**Estimated scope:** S

---

### Task M-148: Bench velocity go/no-go

**Description:** Wall-time breakdown + options (parallel games, env knobs). **No** implementation without go in memo.

**Acceptance criteria:**

- [x] `M-148_bench_velocity_go_no_go.md` with explicit go/no-go for parallel `ex043`

**Dependencies:** None

**Estimated scope:** XS

---

### Task M-149: M-99 trace schema v2

**Description:** Extend M-138 harvest: top-k candidate equity/score (+ optional Macondo reply field); update `m99_trace_harvest.py`.

**Acceptance criteria:**

- [x] `M-149_trace_jsonl_schema_v2.md` + script accepts v2 fields
- [x] Smoke harvest 1 position — `traces/M-149-smoke.jsonl`

**Dependencies:** None (parallel with M-145 after M-145 schema pattern exists — soft: start after M-145 smoke)

**Estimated scope:** M

---

### Task M-150: M-99 v2 harvest smoke

**Description:** 2 loss games × 4 positions from EX-184 or EX-196 losses; JSONL under `traces/`.

**Acceptance criteria:**

- [x] Batch file + `M-150_trace_v2_harvest_results.md`

**Dependencies:** M-149

**Estimated scope:** S

---

### Task M-151: Rust `pair_trial_samples` parity

**Description:** Parity tests rust vs Python depth-2 with `pair_trial_samples=True`; document `_rust_rollout_eligible` when enabled. **No** EX-182 court default change.

**Acceptance criteria:**

- [x] New or extended tests in `tests/`; short vault note — `M-151_pair_trial_parity.md`, `test_m151_ex182_pair_trial.py` + existing parity matrix

**Dependencies:** None

**Estimated scope:** M

---

### Task M-152: Endgame parity memo (timeline-informed)

**Description:** Extend M-98 using M-146 late-game turns: tag EG-eligible positions vs Macondo bot path.

**Acceptance criteria:**

- [x] `M-152_endgame_parity_timeline_memo.md`

**Dependencies:** M-146

**Estimated scope:** S

---

### Task M-153: Tier A phase exit

**Description:** Synthesis, full pytest, checkpoint, `AGENT_CURRENT.md`; recommend Tier B entry slice.

**Acceptance criteria:**

- [x] `M-153_tier_a_minor_synthesis.md`
- [x] `session_checkpoints/*-m153-tier-a-exit.md`
- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 — **376 passed**, 1 skipped

**Dependencies:** M-147, M-148, M-150, M-151, M-152

**Estimated scope:** S

---

## Phase S-RUNG13-SERIAL-B (complete)

### Task M-130: Cap-hit baseline (pre–slice C)

**Description:** Re-run EX-182 profiling on trace, midgame (M-118 script), and three fixtures; save JSON artifacts and cite in a short vault memo. Regenerate `cap_hit_runs_catalog.html` for comparison baseline.

**Acceptance criteria:**

- [x] `profile_union_court_cap_hits.py` + `profile_midgame_cap_hit_m118.py` outputs with git rev cited
- [x] Memo `AI_Vault/experiments/M-130_cap_hit_baseline_pre_slice_c.md` tables opening vs midgame vs self-play fractions

**Verification:**

- [x] `python scripts/build_cap_hit_runs_bar_chart.py` exit 0
- [x] No code changes required (measure-only)

**Dependencies:** None

**Files likely touched:**

- `AI_Vault/experiments/M-130_cap_hit_baseline_pre_slice_c.md`
- `AI_Vault/experiments/diagnostics/cap_hit_runs_catalog.html`

**Estimated scope:** S

---

### Task M-131: Throughput slice C — go/no-go memo

**Description:** From M-111/M-112 scope, pick **one** rust depth-2 lever (trial scheduling, cap-path, safe pruning). Document files, risks, and explicit **go** or **no-go** for M-132.

**Acceptance criteria:**

- [x] `AI_Vault/experiments/M-131_throughput_slice_c_go_no_go.md` with **go** or **no-go**
- [x] Cites `search.rs` / `native_bridge.py` touch points

**Verification:**

- [x] N/A (doc only)

**Dependencies:** M-130

**Estimated scope:** S

---

### Task M-132: Implement throughput slice C

**Description:** Implement the M-131 **go** path in rust depth-2 (or document HALT if **no-go**).

**Acceptance criteria:**

- [x] Code change scoped to agreed lever only
- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0

**Verification:**

- [x] Focused tests if new behavior; full suite gate above

**Dependencies:** M-131 (**go** only; if **no-go**, skip to M-137 with vault reason)

**Files likely touched:**

- `scrabble_native/src/search.rs`
- `tests/` (as needed)

**Estimated scope:** M

---

### Task M-133: Post–slice C profile delta

**Description:** Re-run M-130 profiling commands; compare cap-hit fraction and fixture wall vs M-130 memo.

**Acceptance criteria:**

- [x] Vault memo `M-133_throughput_slice_c_profile.md` with before/after table
- [x] Meets plan checkpoint (≥5 pp trace cap-hit drop **or** ≥10% fixture wall vs M-130) **or** documents no-go for EX-196

**Verification:**

- [x] `build_cap_hit_runs_bar_chart.py` updated catalog includes post-slice runs

**Dependencies:** M-132 (or skip chain from M-131 no-go)

**Estimated scope:** S

---

### Task M-134: Prereg EX-196 + seeds

**Description:** Register `20263571`–`20263575` (**5g** SC-RUN) in `benchmark-seeds.md`; prereg **EX-196** frozen EX-182 @ 1200 ms vs simming (post–slice C revision).

**Acceptance criteria:**

- [x] `EX-196_nwl23_ex182_throughput_scrun_preregistration.md`
- [x] Seed row in `docs/plan/benchmark-seeds.md`

**Verification:**

- [x] Grep seed block not in forbidden list

**Dependencies:** M-133 (profile PASS or owner override in memo)

**Estimated scope:** XS

---

### Task M-135: EX-196 SC-RUN 5g

**Description:** Run preregistered panel; results md with **mean spread (95% CI)** and `search_diagnostics`.

**Acceptance criteria:**

- [x] JSON under `bench-external/` + `EX-196_scrun_results.md`
- [x] STOP mean ≤ **−40** documented

**Verification:**

- [x] `classify_prefix_panel` gate label in results md

**Dependencies:** M-134

**Estimated scope:** L (wall time)

---

### Task M-136: Hasty-cgp guardrail 5g

**Description:** EX-182 frozen court **5g** vs `macondo-hasty-cgp` (seeds `20263576`–`20263580`; `M-136_hasty_cgp_guardrail_preregistration.md`).

**Acceptance criteria:**

- [x] Results md; mean spread + CI; not crushed (mean **> −40**)

**Dependencies:** M-132

**Estimated scope:** S

---

### Task M-137: Phase 1 synthesis + checkpoint

**Description:** Summarize throughput track (M-130–M-136), **EX-196** vs EX-182/EX-191 baselines; session checkpoint; update `AGENT_CURRENT.md`.

**Acceptance criteria:**

- [x] `M-137_rung13_serial_b_phase1_synthesis.md`
- [x] `session_checkpoints/*-m137-serial-b-phase1.md`
- [x] pytest exit 0 cited

**Dependencies:** M-135, M-136

**Estimated scope:** S

---

### Checkpoint: Phase 1 (after M-137)

- [ ] Throughput + **EX-196** evidence filed
- [ ] Explicit go for M-99 track (default: proceed unless M-131/M-132 halted)

---

### Task M-138: M-99 trace harvest tooling

**Description:** JSONL schema + script extending `simming_loss_audit.py` pattern per `M-99_offline_reply_calibration_spec.md`.

**Acceptance criteria:**

- [x] Schema documented in vault or script docstring
- [x] Output path under `AI_Vault/experiments/traces/`

**Verification:**

- [x] Dry-run or smoke harvest on one seed

**Dependencies:** M-137

**Estimated scope:** M

---

### Task M-139: M-99 harvest batch

**Description:** Harvest ≥ 4 loss games × 6 positions (M-101 scale); cite commands in results memo.

**Acceptance criteria:**

- [x] Append-only JSONL batch file(s) + `M-139_trace_harvest_results.md`

**Dependencies:** M-138

**Estimated scope:** M

---

### Task M-140: Offline fit (exploratory block)

**Description:** Fit reply statistics on calibration block `20263421`–`20263430` only; **no** validation seed peek.

**Acceptance criteria:**

- [x] `M-140_offline_reply_fit_memo.md` with proposed **one** online knob + rationale

**Dependencies:** M-139

**Estimated scope:** M

---

### Task M-141: Prereg EX-197 + seeds

**Description:** Register `20263581`–`20263585` (**5g**); prereg names single knob from M-140.

**Acceptance criteria:**

- [x] `EX-197_*_preregistration.md` + `benchmark-seeds.md` row

**Dependencies:** M-140

**Estimated scope:** XS

---

### Task M-142: Wire EX-197 knob + tests

**Description:** Minimal online integration (rust-eligible if possible); pytest.

**Acceptance criteria:**

- [x] One knob only; `_rust_rollout_eligible` documented (`tests/test_ex197_m99_gap_knob.py`)
- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (session 101; post-`maturin develop`)

**Dependencies:** M-141

**Estimated scope:** M

---

### Task M-143: EX-197 SC-RUN 5g

**Description:** Preregistered panel on held-out seeds; results md.

**Acceptance criteria:**

- [x] JSON + `EX-197_scrun_results.md` with **mean spread (95% CI)**

**Dependencies:** M-142

**Estimated scope:** L

---

### Task M-144: Phase exit (serial B)

**Description:** Full pytest, combined synthesis (throughput + M-99), checkpoint, `AGENT_CURRENT.md`, loop disposition.

**Acceptance criteria:**

- [x] `M-144_rung13_serial_b_synthesis.md`
- [x] `session_checkpoints/*-m144-rung13-serial-b-exit.md`
- [x] Loop exit report if HALTED/DONE per template

**Dependencies:** M-143

**Estimated scope:** S

---

## Phase S-RUNG13-RUST-COURT (complete — archive)

### Task M-118: Midgame cap-hit profile memo

**Description:** Extend M-110 profiling beyond opening-only self-play: add at least one **midgame** fixture (or scripted trace) and document cap-hit rate, ms/decision, and rust path share vs EX-182 court.

**Acceptance criteria:**

- [x] Vault memo `AI_Vault/experiments/M-118_midgame_cap_hit_memo.md` with commands cited
- [x] Compares opening vs midgame cap-hit (fraction or counts)
- [x] States whether throughput work should target midgame vs opening

**Verification:**

- [x] `python scripts/profile_midgame_cap_hit_m118.py` run with EX-182 kwargs; output path in memo
- [x] New script only; no pytest subset required

**Dependencies:** None

**Files likely touched:**

- `ai-vault-scrabble/scripts/profile_search_three_positions.py` (optional)
- `ai-vault-scrabble/AI_Vault/experiments/M-118_midgame_cap_hit_memo.md`

**Estimated scope:** S

---

### Task M-119: Register EX-191 / EX-192 seeds

**Description:** Reserve seed blocks in `docs/plan/benchmark-seeds.md` before any EX-191/192 prereg or JSON.

**Acceptance criteria:**

- [x] Rows for **EX-191** (`20263521+`) and **EX-192** (`20263531+`) in `benchmark-seeds.md`
- [x] SC-RUN 4g + 10g confirm ranges documented

**Verification:**

- [x] Grep confirms seeds not in forbidden list (`20263521`–`20263540` absent from forbidden table; no overlap with EX-190 / EX-190-D blocks)

**Dependencies:** None

**Files likely touched:**

- `docs/plan/benchmark-seeds.md`

**Estimated scope:** XS

---

### Checkpoint: Foundation (after M-118–M-119)

- [x] Measure + seeds ready; no prereg JSON yet

---

### Task M-120: Rust depth-2 equity-gap gate

**Description:** Implement `depth2_equity_gap_max` inside rust `search_choose_depth2` so top-2 equity gap can force depth-1 rollout **without** setting `depth2_equity_gap_max` on the Python agent in a way that disables rust (update `_rust_rollout_eligible` contract).

**Acceptance criteria:**

- [x] When gap ≤ threshold, behavior matches pre-gate depth-2; when gap > threshold, depth-1 path used and stats record `depth2_equity_gated` (or rust equivalent)
- [x] `_rust_rollout_eligible()` remains **true** when only `depth2_equity_gap_max` is set (plus EX-182 kwargs)

**Verification:**

- [x] New or extended tests in `tests/test_depth2_equity_gate.py` covering rust path
- [x] `python -m pytest tests/test_depth2_equity_gate.py -q` exit 0 (5 passed, 2026-10-23)

**Dependencies:** M-119

**Files likely touched:**

- `ai-vault-scrabble/scrabble_native/src/search.rs`
- `ai-vault-scrabble/scrabble_engine/agents.py`
- `ai-vault-scrabble/scrabble_engine/native_bridge.py`
- `ai-vault-scrabble/tests/test_depth2_equity_gate.py`

**Estimated scope:** M

---

### Task M-121: Profile rust eligibility with equity gap

**Description:** Run `profile_union_court_cap_hits.py` (or sweep script) with `depth2_equity_gap_max=10.0` and confirm `search_path=rust` on self-play/fixtures; vault snippet in `M-121_rust_gap_gate_profile.md`.

**Acceptance criteria:**

- [x] Artifact JSON or memo shows rust path with gap gate enabled
- [x] Cap-hit fraction reported at 1200 ms for trace or self-play

**Verification:**

- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (366 passed, 1 skipped, 2026-10-23)

**Dependencies:** M-120

**Files likely touched:**

- `ai-vault-scrabble/AI_Vault/experiments/M-121_rust_gap_gate_profile.md`

**Estimated scope:** S

---

### Checkpoint: Rust-gate (after M-120–M-121)

- [x] pytest exit 0
- [x] Ready for **EX-191** prereg

---

### Task M-122: Go/no-go — `level5_mix` in rust depth-2

**Description:** Read `search.rs` depth-2 trial reply path and Python `_level5_mix_pick`; write `M-122_level5_mix_rust_go_no_go.md` with estimate, risks, and **go** or **no-go** for M-123.

**Acceptance criteria:**

- [x] Memo cites files/functions to change
- [x] Explicit **go** or **no-go** label — **NO-GO** (`M-122_level5_mix_rust_go_no_go.md`)

**Verification:**

- [x] N/A (doc only)

**Dependencies:** M-119

**Files likely touched:**

- `ai-vault-scrabble/AI_Vault/experiments/M-122_level5_mix_rust_go_no_go.md`

**Estimated scope:** S

---

### Task M-123: Implement rust `level5_mix` reply (conditional)

**Description:** If M-122 **go**: implement stochastic reply in rust depth-2 trials with parity to Python on fixed seeds. If **no-go**: mark task **skipped** in checkpoint with blocker only.

**Status:** **SKIPPED** — M-122 **NO-GO** (2026-10-23); see `M-122_level5_mix_rust_go_no_go.md`.

**Acceptance criteria:**

- [ ] **Go:** `_rust_rollout_eligible()` true for `reply_eval=level5_mix` + union pool + depth-2
- [x] **No-go:** No partial rust reply shipped; HALT documented

**Verification:**

- [ ] **Go:** `pytest` parity tests (M-124) pass

**Dependencies:** M-122

**Files likely touched:**

- `ai-vault-scrabble/scrabble_native/src/search.rs`
- `ai-vault-scrabble/scrabble_engine/agents.py`

**Estimated scope:** L (split session if needed)

---

### Task M-124: Python/rust parity tests (`level5_mix`)

**Description:** Fixed PublicView fixtures: same seed → same move or value tolerance between Python and rust depth-2 with `level5_mix`.

**Status:** **SKIPPED** — M-122 **NO-GO**.

**Acceptance criteria:**

- [ ] At least 2 fixtures in tests
- [x] Skipped entirely if M-122 **no-go**

**Verification:**

- [ ] `python -m pytest tests/ -k level5_mix -q` exit 0

**Dependencies:** M-123

**Files likely touched:**

- `ai-vault-scrabble/tests/test_rust_depth2_level5_mix.py` (new)

**Estimated scope:** M

---

### Checkpoint: Rust-reply (after M-122–M-124)

- [x] HALT: M-122 **no-go** — EX-192 path **not** unlocked (`M-122_level5_mix_rust_go_no_go.md`)

---

### Task M-125: Prereg + SC-RUN **EX-191** (simming)

**Description:** Preregister EX-191: EX-182 court + `search_depth2_equity_gap_max=10.0`; run 4g SC-RUN vs `macondo-simming`; results md + JSON.

**Acceptance criteria:**

- [x] `EX-191_*_preregistration.md` exists before JSON
- [x] SC-RUN mean spread + **95% CI** in results md
- [x] STOP if mean ≤ **−40** (no 10g) — mean **+21.8** → 10g **allowed**, not auto-run

**Verification:**

- [x] `ex043_macondo_panel.py` with seeds `20263521`–`20263524` (`EX-191_scrun_20263521_4games.json`)

**Dependencies:** M-121

**Files likely touched:**

- `ai-vault-scrabble/AI_Vault/experiments/EX-191_*`

**Estimated scope:** M (wall time)

---

### Task M-126: Prereg + SC-RUN **EX-192** (simming, conditional)

**Description:** Only if M-123 **go**. Prereg EX-192: EX-182 + `search_reply_eval=level5_mix`; 4g SC-RUN vs simming.

**Status:** **SKIPPED** — M-122 **NO-GO**.

**Acceptance criteria:**

- [ ] Prereg before JSON; results md with CI
- [x] Skipped with reason if M-122/123 no-go

**Dependencies:** M-124

**Files likely touched:**

- `ai-vault-scrabble/AI_Vault/experiments/EX-192_*`

**Estimated scope:** M

---

### Task M-127: 10g confirm (conditional)

**Description:** For EX-191 or EX-192 whichever passed SC-RUN gate (mean **> −40**), run 10g confirm on registered seeds; classify via `classify_prefix_panel`.

**Status:** **SKIPPED** (owner, 2026-10-23) — EX-191 SC-RUN **ambiguous** (+21.8, CI includes 0); EX-192 path already **NO-GO**. See `EX-191_scrun_results.md` § M-127.

**Acceptance criteria:**

- [ ] Results md + JSON — **n/a (skipped)**
- [x] Rung 13 **CLEARED** only if **`significant_win`** — **not claimed**; rung 13 **BLOCKED**

**Dependencies:** M-125 and/or M-126

**Estimated scope:** L (wall time)

---

### Task M-128: Hasty-cgp guardrail 4g

**Description:** Run EX-182 frozen court 4g vs `macondo-hasty-cgp` (seeds TBD in prereg or reuse diagnostic block) to ensure rust changes did not crush promotion rung.

**Acceptance criteria:**

- [x] Results md; mean spread + CI
- [x] Not required to pass for phase exit; document if crushed — **not crushed** (mean −19.8 > −40)

**Dependencies:** M-120 (or M-123 if only reply changed)

**Estimated scope:** S

---

### Task M-129: Phase exit

**Description:** Full pytest, synthesis memo, checkpoint, update `AGENT_CURRENT.md`.

**Acceptance criteria:**

- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (366 passed, 1 skipped, 2026-10-23)
- [x] `session_checkpoints/2026-10-23-session95-m129-rung13-rust-court-exit.md`
- [x] Loop exit report if phase HALTED or DONE per template (in final session reply)

**Dependencies:** M-125–M-128

**Estimated scope:** S

---

### Checkpoint: Phase complete (M-129)

- [x] All applicable tasks checked or explicitly skipped with vault reason
- [x] Owner-facing synthesis: `M-129_rung13_rust_court_synthesis.md`

---

## Completed phases (archive)

| Phase | Tasks | Archive |
| --- | --- | --- |
| **S-TIER-A-MINOR** | M-145–M-153 | [`M-153_tier_a_minor_synthesis.md`](../ai-vault-scrabble/AI_Vault/experiments/M-153_tier_a_minor_synthesis.md) |
| **S-RUNG13-RUST-COURT** | M-118–M-129 | [`archive/todo-rung13-rust-court-completed.md`](archive/todo-rung13-rust-court-completed.md) |
| **S-ENGINE-CORE-V2** | M-110–M-117 | [`archive/todo-engine-core-v2-completed.md`](archive/todo-engine-core-v2-completed.md) |
| **S-RUNG13-EXPLOIT** | M-90–M-105 | [`archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md) |

## Deferred (not scheduled)

- **M-85 HOLD**, **M-20–M-33** (rungs 14–18 / elite) until rung 13 **`significant_win`**
- **EX-193** (midgame throughput) — folded into **M-130–M-133** slice C track unless M-131 defers
