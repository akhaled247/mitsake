---
title: Agent current (routing index)
audience: agent
agent_load: default
---

# Agent current — routing only

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-BELIEF-SEARCH-CORE|status=ACTIVE|open_tasks=8|blocked=rung13|next=M-216|last_slice=M-215|last_gate=PASS
```

| Field | Value |
| --- | --- |
| Load rules | [`AGENT_LOAD_RULES.md`](AGENT_LOAD_RULES.md) |
| SoT | `tasks/todo.md` — **S-BELIEF-SEARCH-CORE** active |
| Plan | `tasks/plan.md` snapshot only |
| Exit synthesis | [`M-215_search_core_reply_cal_synthesis.md`](experiments/M-215_search_core_reply_cal_synthesis.md) |
| Ladder | Rung 13 **BLOCKED** |

**Checkpoint:** [`session_checkpoints/2026-10-26-session110-s-belief-search-core-ex206-207.md`](session_checkpoints/2026-10-26-session110-s-belief-search-core-ex206-207.md)

**Next:** Rung 13 **BLOCKED**. Latest panels, all vs `macondo-simming`: EX-217 frozen EX-182 20g **−50.4 (−105.5..+4.7)**; EX-218 exchanges **−85.0 significant loss**; EX-219 pure depth-2 10g **−45.9, score_rate 0.10, crushed**. Do not promote any of these. Next work has to change the rollout model, not add another default-off flag on the same depth-2 mean.
