---
title: Agent current (routing index)
audience: agent
agent_load: default
---

# Agent current - routing only

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-BELIEF-SEARCH-CORE|status=ACTIVE|open_tasks=1|blocked=rung13|next=M-311-LIVE-COLLECTION|last_slice=M-310-DATA-PREREG|last_gate=COLLECTION-DESIGN-FROZEN
```

| Field | Value |
| --- | --- |
| Load rules | [`AGENT_LOAD_RULES.md`](AGENT_LOAD_RULES.md) |
| Source of truth | [`tasks/todo.md`](../../tasks/todo.md), initiative `NWL23-MACONDO-ELITE` |
| Plan | [`tasks/plan.md`](../../tasks/plan.md) snapshot |
| Exit synthesis | [`M-215_search_core_reply_cal_synthesis.md`](experiments/M-215_search_core_reply_cal_synthesis.md) |
| Ladder | Rung 13 **BLOCKED** |

**Checkpoint:** [`session175 M-309 live forensic audit`](session_checkpoints/2026-11-06-session175-m309-live-forensic-audit.md)

**Owner decision:** After EX-239, apply [`RESEARCH-EXPLORATION-POLICY.md`](../../docs/spec/RESEARCH-EXPLORATION-POLICY.md): integrated packages and up to 6,000 ms per Mitsake decision are allowed within the 8-hour effort, 2-hour screen, and 4-hour exploration-confirm caps. Keep quality floors intact and promotion on the frozen EX-182 court.

**Current route:** M-309 completed the 24-hour forensic diagnostic scope using EX-263/264 live panel data: 25 valid games, 636 valid turns, 0 exclusions. Replays were excluded from outcomes. Lead loss, large replies and adjacent-reply accumulation recur in EX-264, but alternatives are not logged and causal attribution is unsupported. See [M-309 report](experiments/M-309_live_audit/M-309_live_forensic_report.md).

**Latest:** The M-309 audit establishes no strength gain and does not clear rung 13. EX-278 was preregistered but superseded before panel use; its partial scaffolding was removed and seeds `20266139-20266168` remain retired. M-301 replacement-test rows remain sealed. EX-182 remains frozen for promotion.

**Next:** M-310 preregistered the fixed EX-264 observational court on seeds `20266169-20266188`; M-311 implements the privacy-bounded telemetry and offline shared-world candidate evaluator, then executes the observation within its registered caps. This is not a strength panel. Next fresh strength seed after this data block is `20266189`. Keep promotion on EX-182; no observational or exploration result clears rung 13.
