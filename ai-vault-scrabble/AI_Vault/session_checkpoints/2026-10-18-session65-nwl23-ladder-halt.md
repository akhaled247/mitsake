# Session 65 — NWL23 ladder HALT (EX-101–104) + harness kwargs

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Completed

- Harness: `--search-reply-eval` / `--search-rollout-utility` on `ex043_macondo_panel.py`, `s4_macondo_climb.py`, `macondo_match.py`, `merge_external_scores` (+ tests)
- **EX-101** `equity_minus_reply_score` → ambiguous −24.6
- **EX-102** `max_equity` → ambiguous +28.8
- **EX-103** confirm `max_equity` → ambiguous +18.5
- **EX-104** 20-game `max_equity` main → ambiguous −7.0
- **D-NWL23-LADDER-HALT**; closed N-20…N-25 in ladder archive; `tasks/todo.md` open_tasks=0
- `pytest` **330 passed**, 1 skipped

## Disposition

Formal rung 1 **`macondo-hasty-cgp`** not cleared on champion kwargs; `max_equity` not adopted. Initiative infra **done**; elite exit **paused**.

```text
LOOP|status=HALTED|initiative=NWL23-MACONDO-ELITE|gate=PASS|tests=330|reason=rung1_hasty_cgp
DONE|session65|ex=101-104;dec=D-NWL23-LADDER-HALT;open_tasks=0;harness=reply_rollout_cli
```
