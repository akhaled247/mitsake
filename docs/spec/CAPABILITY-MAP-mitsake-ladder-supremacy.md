# Capability map: mitsake ladder supremacy

**Spec:** [`SPEC-mitsake-ladder-supremacy.md`](SPEC-mitsake-ladder-supremacy.md)  
**Status:** Draft v1 (2026-10-24)

## Modules

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| **observability** | Turn-level replay, spread timeline, decision forensics | — |
| **search-core** | Belief-aware rollout + reply model (rust-unified) | observability |
| **effort-allocation** | Cap-aware deepening, trial budget, ordering | search-core |
| **endgame-parity** | EG vs Macondo simming / negamax alignment | observability |
| **bench-velocity** | Faster iteration (R&D, not strength) | — |
| **calibration-pipeline** | Offline reply fit → one online knob per EX | observability |
| **ladder-execution** | Prereg panels, rungs 13→18, elite | search-core, endgame-parity |
| **human-track** | Analyze UI, human-facing eval (optional) | ladder-execution |

## Build order

```text
observability
    ├─► search-core ──► effort-allocation
    ├─► endgame-parity
    └─► calibration-pipeline
bench-velocity (parallel where cheap)
ladder-execution (after search-core shows rung-13-class signal)
human-track (after OSS ladder lead is credible)
```

## Module → existing roadmap tasks

| Module | Prior / ongoing artifacts |
| --- | --- |
| observability | M-145–M-147 timelines + determinism contract; M-138–M-139 harvest |
| search-core | M-93, M-97, M-99 spec; EX-185 mechanism; M-122 rust `level5_mix` NO-GO |
| effort-allocation | M-95, EX-191/197 gap; M-132 slice C; EX-176 trials=12 HOLD |
| endgame-parity | M-98 |
| bench-velocity | M-110, ops dashboard |
| calibration-pipeline | M-140–M-143 EX-197 |
| ladder-execution | `tasks/plan.md` rungs 14–18, S-Elite |
| human-track | `six-month-strength-roadmap.md` P4 |

## Promotion rule

**Tier A** **DONE** (`S-TIER-A-MINOR`, M-153 exit 2026-10-24). **Tier B** modules are unblocked for owner-selected LOOP slice — see `M-153_tier_a_minor_synthesis.md`.
