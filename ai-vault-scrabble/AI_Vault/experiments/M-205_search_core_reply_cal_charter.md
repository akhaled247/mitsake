# M-205 — Search-core reply calibration phase charter

**Phase:** `S-SEARCH-CORE-REPLY-CAL` (M-205–M-215)  
**Initiative:** `NWL23-MACONDO-ELITE`  
**Spec:** [`SPEC-search-core-reply-calibration.md`](../../../docs/spec/SPEC-search-core-reply-calibration.md) (approved 2026-10-25)  
**Prior exit:** [`M-204_rung13_simming_close_synthesis.md`](M-204_rung13_simming_close_synthesis.md)

## Frozen baseline

**EX-182** rust court unchanged unless **EX-204** prereg names **one** reply-weight knob. No leave-weight, margin, rebalance, PV-first, or GADDAG default.

## Calibration seed split

| Split | Seeds | Use |
| --- | --- | --- |
| Train harvest | `20263571`, `20263572`, `20263573`, `20263574` | v2b JSONL (`M-207`) |
| Held-out metric | `20263575` | Reply match rate only (`M-208`); no knob tuning |
| Strength | `20263671`–`20263675` | **EX-204** SC-RUN 5g only after M-209 **GO** |

Do not harvest or fit on `20263671+`.

## Serial tracks

```text
M-206 search-isolated replay contract
    └── M-207 v2b harvest (≥40 train rows)
            └── M-208 reply metric + offline fit
                    └── M-209 GO/NO-GO
                            └── M-210–M-211 reply hook + parity (if GO)
                                    └── M-212 prereg EX-204 → M-213 SC-RUN
                                            └── M-214 guardrail (optional) → M-215 synthesis
```

## GO bar (M-209)

**GO** Track C if **either**:

- Train **rollout reply match rate** ≥ **15%** (Macondo `macondo_reply.notation` vs depth-2 `max_score` reply on reply ply), **or**
- Narrow rust hook ≥ **80%** parity on ≥ **2** frozen v2b fixtures at `w=1.0`.

Else **HALT** Track C; phase may still exit with synthesis.

## Halt lines

- M-210 scope exceeds M-192 (full `level5_mix`, >1 knob, >2 rust hook functions).
- Bench JSON before prereg md for **EX-204**.

## Exit (M-215)

M-210 memo on disk; M-207 JSONL meets row count; M-209 decision; if GO then EX-204 artifacts with **mean spread (95% CI)**; `M-215_search_core_reply_cal_synthesis.md`; pytest gate; rung 13 disposition explicit.
