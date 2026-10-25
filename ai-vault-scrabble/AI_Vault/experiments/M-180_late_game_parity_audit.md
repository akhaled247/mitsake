# M-180 — Late-game parity audit

**Sources:** M-146 `M-146_inflection_summary.json`, M-152, M-179 tests

## Timeline seeds (`phase=late`, cited)

| Seed | Note |
| --- | --- |
| `20263575` | Ply 19 spread drop 86 (M-152) |
| `20263576` | Ply 18 drop 77 |
| `20263577` | Loss seed; mid/late swing ≥150 |

## Eligibility

M-179 test: when `public_view_exact_eligible`, harness `effective_cgp_bot_code` ≠ `SIMMING_BOT_NO_EG` on oracle fixture.

## Cap-hit link

Late plies in M-146 batch often co-occur with `depth2_cap_hit=true`; EG exact solver does not explain simming-only swings (M-98).
