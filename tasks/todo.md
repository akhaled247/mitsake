# Todo: NWL23 ladder — simming + elite (`S-SIMMING-ELITE`)

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) — **`S-RUNG13-EXPLOIT-CLOSEOUT`** **DONE** (sessions A–P complete)  
**Archive:** [`tasks/archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md) — M-1–M-89, session 77 panels, deferred M-20+  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Agent skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-RUNG13-EXPLOIT-CLOSEOUT|status=DONE|blocked=rung13|next=owner-EX-189-or-deferred-M-20|last_slice=M-105|last_gate=PASS
```

**Rules:** One knob per strength `EX-###`; preregister before JSON; simming: `.venv` + `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`; report **mean spread (95% CI)**. **One Composer prompt = one session row** in plan.

**Context:** Rung 13 **BLOCKED**. Lead court **EX-182** (10g **+15.3**); main **EX-184** **−20.6** (20g). Explore tail **M-97–M-99**; closeout **M-100+**. **M-85 / trials=12** on **HOLD**. Rungs 14–18 in archive until **`significant_win`**.

---

## Phase S-RUNG13-EXPLOIT-EXPLORE (active — tail)

**Exit:** All session rows **H–J** checked → start **S-RUNG13-EXPLOIT-CLOSEOUT**.

| Session | Task | Summary | Open |
| --- | --- | --- | --- |
| **A** | **M-90** | **EX-184** main 20g, frozen EX-182 court, `20263421+` | [x] prereg + 20g JSON + results (`EX-184_main20_results.md`); [x] **M-84** N/A (ambiguous) |
| **B** | **M-91** | Rust depth-2 telemetry → `search_diagnostics` | [x] cap-hit counters; [x] pytest + `M-91_rust_depth2_telemetry.md` |
| **C** | **M-92** | `pair_trial_samples` on rust depth-2 (M-80) | [x] parity tests; [x] `M-92_rust_pair_trial_depth2.md` |
| **D** | **M-93** | **EX-185** d=2 + reply package; SC-RUN | [x] prereg + SC-RUN (`EX-185_scrun_results.md`) |
| **E** | **M-94** | Simming loss audit (EX-147 pattern) | [x] `simming_loss_audit_results.md` + `M-94_simming_loss_audit.json` |
| **F** | **M-95** | Selective depth-2 gating + micro-bench | [x] `depth2_equity_gap_max` + `M-95_*_results.md` |
| **G** | **M-96** | **EX-186** ms 1500, frozen EX-182 else | [x] prereg + SC-RUN (`EX-186_scrun_results.md`) |
| **H** | **M-97** | **EX-187** SC-RUN vs `macondo-simming-infer` (diagnostic) | [x] prereg + SC-RUN + results (`EX-187_scrun_results.md`) |
| **I** | **M-98** | Endgame / negamax parity note | [x] `M-98_endgame_negamax_parity_note.md` |
| **J** | **M-99** | Offline reply calibration **spec** | [x] `M-99_offline_reply_calibration_spec.md` |

### M-97 acceptance (Session H)

- [x] `EX-187_*_preregistration.md` before JSON; seeds `20263471+` in `benchmark-seeds.md`
- [x] SC-RUN 4g: frozen **EX-182** court, opponent `macondo-simming-infer` only
- [x] `EX-187_scrun_results.md` with **mean spread (95% CI)**; label **diagnostic** (not ladder clear)

### M-98 acceptance (Session I)

- [x] Note in vault: NWL23 simming path vs `solve_exact` / negamax; cite ≥1 command or test artifact
- [x] No engine default changes

### M-99 acceptance (Session J)

- [x] `M-99_offline_reply_calibration_spec.md`: trace harvest plan, held-out seeds, fictitious-play scope
- [x] Cross-ref **M-94** audit + **EX-185** cap-hit mechanism; no panel

### Task M-84: Rung 13 disposition

**Only if M-90 (or prior) `significant_win`:** [ ] `S4_ladder_state.md` **CLEARED** + `NWL23_BOT_POLICY_ALIGNMENT.md`; [ ] checkpoint; unblocks **M-20** path (see archive).

### Checkpoints

- [x] **After A:** EX-184 gate in vault; `AGENT_CURRENT.md` updated  
- [x] **After B–C:** `pytest` exit 0; non-degenerate cap-hit on fixture (self-play **0.35**)  
- [x] **After D–G:** EX-185/186 SC-RUN + M-94/M-95 artifacts (sessions 80–83)  
- [x] **After H–J:** infer probe + EG note + calibration spec in vault  

---

## Phase S-RUNG13-EXPLOIT-CLOSEOUT (active after H–J)

**Goal:** Synthesize explore panels (no new ms/trials fishing); owner-ready disposition without weakening **CONSTRAINTS.md**.

| Session | Task | Summary | Open |
| --- | --- | --- | --- |
| **K** | **M-100** | Explore synthesis memo | [x] `M-100_rung13_explore_synthesis.md` (EX-184/185/186/187 + M-94/95) |
| **L** | **M-101** | M-94 audit scale-up | [x] 4 loss games; pass rate **0.875** vs **0.90** bar (**FAIL**) |
| **M** | **M-102** | **EX-188** optional equity-gap court | [x] prereg + SC-RUN (`EX-188_scrun_results.md`) |
| **N** | **M-103** | **EX-189** optional EX-185 follow-up | [x] `EX-189_nwl23_ex185_10g_confirm_preregistration.md`; **no JSON** (owner gate) |
| **O** | **M-104** | Vault cross-discipline refresh | [x] `STRENGTH_CROSS_DISCIPLINE_NOTES.md` § 2026-10-22 closeout |
| **P** | **M-105** | Phase exit gate | [x] pytest **363 passed**, 1 skipped; checkpoint session 85; archive M-90–M-105 |

### M-101 acceptance

- [x] Re-run `simming_loss_audit.py` with `--max-loss-games 4`; update `simming_loss_audit_results.md`

### M-102 acceptance (defer if M-100 says skip)

- [x] One knob: `depth2_equity_gap_max` on **EX-182** court; prereg **EX-188**; SC-RUN 4g; seeds `20263481+`

### M-103 acceptance (owner-gated)

- [x] Prereg documents Python vs rust path + cap-hit risk from EX-185; **no JSON** until owner approves 10g

### M-105 acceptance

- [x] `tasks/archive/` append M-90–M-105 completed rows; `LOOP` → closeout **DONE** + `tasks/plan.md` status line

---

## Deferred (not in active loop)

See [`archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md): **M-85 HOLD**, **M-20–M-33** (rungs 14–18 / elite).
