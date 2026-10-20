# EX-150 — `level5_mix` reply rollout

**Artifact:** `bench-external/EX-150_nwl23_level5_mix_20263081_4games.json` (4g probe; ~47 s/game — full 10g deferred to avoid SC wall breach)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **+40.8** | **−69.5** to **+151.0** | **ambiguous** (underpowered n) |

**Code:** `reply_eval=level5_mix` in `agents.py`; tests `test_level5_mix_reply.py`.

Rung 12 **not cleared**. Next: fit reply weights from Macondo traces or partial equity floor (new `EX-###`).
