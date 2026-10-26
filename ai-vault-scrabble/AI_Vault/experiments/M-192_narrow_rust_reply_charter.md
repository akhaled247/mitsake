# M-192 — Narrow rust stochastic reply charter

**Revisit:** M-173 **NO-GO**, M-157, M-122  
**Phase:** `S-RUNG13-SIMMING-CLOSE`

## Bounded scope (if **GO**)

| In | Out |
| --- | --- |
| **One** reply mechanism: fixed-seed **top-1 Macondo CGP reply** replayed in rust trials (not full `level5_mix`) | Full equity top-3 enumeration per trial |
| Fixture parity on ≥2 frozen `PublicView` rows from M-191 v2b JSONL | `search_reply_eval=level5_mix` court default |
| Single knob: `search_depth2_macondo_reply_weight` (proposed) on **EX-204** only | Combo with leave-weight / margin / rebalance |
| Pytest parity module `tests/test_m194_narrow_reply_parity.py` | `search.rs` trial-major RNG changes when knob off |

## Parity bar

Same seed + view → same depth-2 move as Python stub that plays recorded `macondo_reply` with weight `w` (document tolerance in M-194).

## HALT line

**HALT** if implementation needs >1 session, touches >2 rust functions outside trial reply hook, or v2b harvest shows <3 usable `macondo_reply` rows on EX-196 panel.

## Decision (M-193 input)

**Default: HALT** until M-191 v2b smoke proves non-null `macondo_reply` on ≥3 rows **and** owner overrides M-173 in vault.
