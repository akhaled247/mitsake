# Capability map: S4 — Macondo ladder + improvement loop

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| **s4-inventory** | `BotCode` → CGP feasibility + **LADDER_ORDER** | — |
| **s4-harness** | `--macondo-opponent`, client/match dispatch | s4-inventory |
| **s4-climb** | Prefix/main panels, threshold gates, rung state (CLEARED / STUCK / BLOCKED) | s4-harness |
| **s4-improve** | Vault strength EX when crushed / significant loss; return to s4-climb on new seeds | s4-climb, `CONSTRAINTS.md` |
| **s4-elite** | Elite opponent only after all default rungs cleared | s4-climb |

**Build order:** s4-inventory → s4-harness → **s4-climb ⇄ s4-improve** (loop) → s4-elite
