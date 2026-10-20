# Session 73 — rung 13 **BLOCKED** (EX-153); harness fix + EX-159 queued

**git:** `ce2e9cc` (dirty)

## Infra (M-1–M-3)

- `NWL23_BOT_POLICY_ALIGNMENT.md` — EX-151 court + simming rungs 13–18
- NWL23 full CGP smoke: `validate_macondo_cgp_all_bots.py` **exit 0** (17 opponents, ~115 s)
- Seeds EX-153–158 + EX-159 in `benchmark-seeds.md`
- `pytest` **348 passed** (session gate; +1 test for 1-ply endgame fallback)

## Harness fix

`effective_cgp_bot_code` — `SIMMING_BOT_NO_EG` when Macondo endgame would use &lt;2 plies (`D-NWL23-SIM-1PLY-EG`). Unblocks full-game simming panels on NWL23.

## EX-153 vs `macondo-simming` (EX-151 court)

| Stage | Mean spread | 95% CI | Gate |
| --- | --- | --- | --- |
| SC-RUN 4g | **+18.3** | **−86.7** to **+123.2** | not crushed |
| Prefix 10g | **−72.2** | **−123.5** to **−20.9** | **crushed** |

## Improvement SC-RUNs (same session)

| EX | Knob | Mean spread | Gate |
| --- | --- | --- | --- |
| EX-159 | ms cap 1800 | **−59.5** | crushed → prefix STOP |
| EX-160 | trials=8 | **−50.3** | crushed → prefix STOP |

## EX-162 union pool (10g)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **−37.1** | **−96.3** to **+22.1** | **ambiguous** |

## Next

Confirm **EX-163** on fresh seeds if preregistered; rungs 14–18 (M-20+) still gated on rung 13 clear.

```text
DONE|session73|rung13=BLOCKED;ex=153-162;harness=sim-1ply-eg;lead=EX-162-union-ambiguous
```
