# Todo: NWL23 ladder — simming + elite (`S-SIMMING-ELITE`)

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) — **`S-RUNG13-EXPLOIT-EXPLORE`** (§ *Composer 2.5 agent sessions*)  
**Archive:** [`tasks/archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md) — M-1–M-89, session 77 panels, deferred M-20+  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Agent skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-RUNG13-EXPLOIT-EXPLORE|status=ACTIVE|blocked=rung13|next=M-90|prior=archive-condense
```

**Rules:** One knob per strength `EX-###`; preregister before JSON; simming: `.venv` + `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`; report **mean spread (95% CI)**. **One Composer prompt = one session row** in plan.

**Context:** Rung 13 **BLOCKED**. Lead court **EX-182** (10g **+15.3**). **M-85 / trials=12** on **HOLD**. Rungs 14–18 in archive until **`significant_win`**.

---

## Phase S-RUNG13-EXPLOIT-EXPLORE (active)

| Session | Task | Summary | Open |
| --- | --- | --- | --- |
| **A** | **M-90** | **EX-184** main 20g, frozen EX-182 court, `20263421+` | [ ] prereg + 20g JSON + results; [ ] **M-84** if `significant_win` |
| **B** | **M-91** | Rust depth-2 telemetry → `search_diagnostics` | [ ] cap-hit counters; [ ] pytest + vault note |
| **C** | **M-92** | `pair_trial_samples` on rust depth-2 (M-80) | [ ] parity tests; [ ] no strength panel in task |
| **D** | **M-93** | **EX-185** d=2 + reply package; SC-RUN | [ ] prereg + SC-RUN results |
| **E** | **M-94** | Simming loss audit (EX-147 pattern) | [ ] `simming_loss_audit_results.md` |
| **F** | **M-95** | Selective depth-2 gating + micro-bench | [ ] after M-91 |
| **G** | **M-96** | **EX-186** ms 1500, frozen EX-182 else | [ ] after M-90 panel |
| **H** | **M-97** | SC-RUN vs `macondo-simming-infer` (diagnostic) | [ ] if M-90 ambiguous |
| **I** | **M-98** | Endgame / negamax parity note | [ ] vault bullet |
| **J** | **M-99** | Offline reply calibration **spec** | [ ] spec md only |

### Task M-84: Rung 13 disposition

**Only if M-90 (or prior) `significant_win`:** [ ] `S4_ladder_state.md` **CLEARED** + `NWL23_BOT_POLICY_ALIGNMENT.md`; [ ] checkpoint; unblocks **M-20** path (see archive).

### Checkpoints

- [ ] **After A:** EX-184 gate in vault; `AGENT_CURRENT.md` updated  
- [ ] **After B–C:** `pytest` exit 0; non-degenerate cap-hit on fixture  

---

## Deferred (not in active loop)

See [`archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md): **M-85 HOLD**, **M-20–M-33** (rungs 14–18 / elite).
