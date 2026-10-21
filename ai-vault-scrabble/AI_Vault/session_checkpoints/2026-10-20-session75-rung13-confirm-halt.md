# Session 75 — rung 13 confirm tree **terminal** (BLOCKED)

**git:** `60a68cb` (dirty)  
**Decision:** `D-NWL23-SIM-HALT-CONFIRM`

## Confirm path (mean spread, 95% CI)

| EX | Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-171 | confirm 10g | **−20.2** (**−82.9** to **+42.5**) | ambiguous |
| EX-172 | main 20g | **−31.6** (**−87.7** to **+24.6**) | ambiguous |
| EX-173 | backup confirm 10g | **−14.1** (**−92.2** to **+64.0**) | ambiguous |
| EX-174 | SC-RUN probe | **−54.8** (**−193.5** to **+84.0**) | crushed |

## Disposition

- Rung 13 **BLOCKED**; **M-20** / rungs 14–18 still gated.
- Simming panels: `ai-vault-scrabble/.venv` + `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` (900 s insufficient for some games).

```text
DONE|session75|rung13=BLOCKED;decision=D-NWL23-SIM-HALT-CONFIRM;best_confirm=EX-173-14.1;next=owner-or-engineering
```
