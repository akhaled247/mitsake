# M-173 — Go/no-go: rust stochastic reply (revisit)

**Decision:** **NO-GO** (2026-10-24, `S-TIER-B-POMDP-CORE`)

## Label

**NO-GO** — do **not** port Python `level5_mix` / equity top-3 reply into rust for this phase. **EX-200** uses **belief-only** knob from M-172 (`search_leave_weighted_rack_sample`).

## Revisit vs M-157 / M-122

| Signal | Read |
| --- | --- |
| M-157 | Full reply port still **per-trial** cost under 1200 ms cap |
| EX-185 / EX-198 | Cap-hit + falsified margin lever — reply port unlikely to help wall or spread |
| M-150 v2 | `macondo_reply` still **null** — no calibration target |

## EX-200 alternate (approved)

**Single knob:** leave-weighted opponent rack sampling (M-174). No `reply_eval` court change.

## Owner override

~2 sessions + new `EX-###`; requires explicit M-122 override in vault.
