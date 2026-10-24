# Todo: NWL23 Macondo elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Agent skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-ENGINE-CORE-V2|status=DONE|open_tasks=0|blocked=rung13|next=owner|last_slice=M-117|last_gate=PASS
```

**Context:** Rung 13 **BLOCKED** (EX-182 simming lead **+15.3** ambiguous). **S-ENGINE-CORE-V2** **DONE** (2026-10-23). No active task phase — owner picks next hypothesis or reopens deferred rungs.

---

## Completed phases (archive)

| Phase | Tasks | Archive |
| --- | --- | --- |
| **S-ENGINE-CORE-V2** | M-110–M-117 | [`archive/todo-engine-core-v2-completed.md`](archive/todo-engine-core-v2-completed.md) |
| **S-RUNG13-EXPLOIT** | M-90–M-105 | [`archive/todo-nwl23-simming-elite-completed.md`](archive/todo-nwl23-simming-elite-completed.md) |

## Deferred (not scheduled)

- **M-85 HOLD**, **M-20–M-33** (rungs 14–18 / elite) until **`significant_win`** on simming lead or owner reopen
- **M-99** offline calibration (separate initiative)
- **EX-189** 10g confirm (owner-gated per vault)

---

## Owner — plausible next tracks

1. New `EX-###` on rung 13 simming (fresh knob; do not reuse `trials=10` without new hypothesis).
2. Reopen **M-20+** only after rung 13 **CLEARED** on confirm `significant_win`.
3. Engineering: rust **`depth2_equity_gap_max`** without disabling rust (EX-188 follow-up).
