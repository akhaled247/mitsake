# Todo: NWL23 Macondo elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) (snapshot)  
**Load rules:** [`AGENT_LOAD_RULES.md`](../ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-BELIEF-SEARCH-CORE|status=ACTIVE|open_tasks=8|blocked=rung13|next=M-216|last_slice=M-215|last_gate=PASS
```

**Context:** Rung 13 **BLOCKED**; lead court **EX-182**. Last phase **HALT** Track C ([`M-215`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md)).

---

## Phase S-SEARCH-CORE-REPLY-CAL (complete — 2026-10-25)

All tasks **M-205–M-215** checked; M-209 **HALT** (Track C). Full task bodies: [`archive/todo-s-search-core-reply-cal-completed.md`](archive/todo-s-search-core-reply-cal-completed.md).

---

## Phase S-BELIEF-SEARCH-CORE (ACTIVE)

**Goal:** clear rung 13 by changing the search mechanism, not by tuning trials, time caps, or equity gaps on the stalled policy class. Evidence base: [`M-218_external_mechanism_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-218_external_mechanism_survey.md) · prereg [`EX-206`](../ai-vault-scrabble/AI_Vault/experiments/EX-206_depth2_inner_equity_preregistration.md).

### Task M-216: Recover environment + baseline gates

**Description:** Verify the mandated Windows test path (project venv, maturin, pytest) and record the pre-change gate.
**Acceptance criteria:**
- [x] `pytest --tb=line --override-ini addopts= -q` baseline recorded (green after phase-pin update)
**Verification:** session checkpoint; no code claims without it.

### Task M-217: EX-182 baseline timelines + loss audit

**Description:** Replay the EX-182 confirm seeds (`20263411`+ 10g) with `game_timeline_replay.py`; audit worst losses and determinism.
**Acceptance criteria:**
- [x] `traces/EX-182-baseline-timeline.jsonl` with 10 games
- [x] Loss-pattern notes (plies, phases, spread deltas) in the EX-206 results md
**Dependencies:** M-216.

### Task M-218: External mechanism survey

**Description:** Survey Macondo simming/inference/endgame, Quackle simulation, and public Rust engines; write a provenance memo with actionable mechanisms.
**Acceptance criteria:**
- [x] [`M-218_external_mechanism_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-218_external_mechanism_survey.md) with sources + license notes
**Verification:** memo cites upstream links; GPL code not copied.

### Task M-219: Package preregistration

**Description:** Select one primary search-core package, register fresh legal seeds, preregister its EX with pass/fail gates.
**Acceptance criteria:**
- [x] Seed block `20263711+` registered in `docs/plan/benchmark-seeds.md`
- [x] [`EX-206_depth2_inner_equity_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-206_depth2_inner_equity_preregistration.md) (hypothesis, court, gates)
**Dependencies:** M-218.

### Task M-220: Implement depth-2 inner static-equity eval

**Description:** Test-first rust-native knob `search_depth2_inner_eval=static_equity`: inner reply/counter select by score + leave(remaining); terminal value charges the opponent's post-draw rack.
**Acceptance criteria:**
- [x] `tests/test_m220_depth2_inner_equity.py` green
- [x] `maturin develop --release` installs; rust parity test for `best_play_static_equity`
**Dependencies:** M-219.

### Task M-221: Full gates + guardrail

**Description:** Rebuild native bindings; pass focused, full pytest, and solved-rung guardrail panels.
**Acceptance criteria:**
- [x] Full pytest exit 0 (**403 passed, 1 skipped** after M-220 + sequential halving)
- [x] `macondo-hasty-cgp` 5g guardrail not regressed (+19.4, knob-on court, artifact `M-221_guardrail_20263721_5games.json`)
**Dependencies:** M-220.

### Task M-222: EX-206 panel + timelines

**Description:** Run the preregistered SC-RUN 5g then confirm 10g vs `macondo-simming` on `20263711+`, plus same-seed timelines; publish JSON, diagnostics, and loss patterns.
**Acceptance criteria:**
- [x] SC-RUN 5g JSONs (EX-206, EX-207, EX-209) + confirm 10g JSONs (EX-207, EX-209)
- [x] Results mds with mean spread (95% CI) + gate classification (EX-206 crushed; EX-207 ambiguous; EX-209 SC-RUN +78.8 / confirm −15.7 ambiguous)
- [ ] Timeline-script knob passthrough + knob-court timelines (owed)
**Dependencies:** M-221.

### Task M-223: Disposition + routing

**Description:** Adopt, revise, or reject from evidence; update ladder/task/checkpoint state and open the next mechanism or rung.
**Acceptance criteria:**
- [ ] Gate classified per S4 thresholds; rung state updated
- [ ] Checkpoint + DONE/HALT routing per protocol
**Dependencies:** M-222.

**Task bodies archived:** M-118–M-204 → [`archive/todo-nwl23-m118-m204-completed.md`](archive/todo-nwl23-m118-m204-completed.md).

**Prior exit:** [`M-215_search_core_reply_cal_synthesis.md`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md) · checkpoint [`session109`](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-25-session109-m215-search-reply-cal-exit.md).

