# EX-205 — EX-178 court ms-cap sweep (owner diagnostic)

**Preregistered:** 2026-10-25 (owner in-thread)

## Court

Same as **EX-178** confirm (`k=8`, trials=8, rust depth-2, `equity_score_union`, `max_score`) vs `macondo-simming`; **only** `search_rollout_depth_ms_cap` varies.

| Arm | ms cap | Seeds (10g) |
| --- | ---: | --- |
| A | **2500** | `20263681`–`20263690` |
| B | **5000** | `20263691`–`20263700` |
| C | **10000** | `20263701`–`20263710` |

## Artifacts

Per arm: `bench-external/EX-178-ms{cap}_*.json`, `traces/EX-178-ms{cap}.jsonl`, `diagnostics/EX-178-ms{cap}_phase_cap_hit.json`, inflection summary.

## STOP

No adoption claims; measure-only.
