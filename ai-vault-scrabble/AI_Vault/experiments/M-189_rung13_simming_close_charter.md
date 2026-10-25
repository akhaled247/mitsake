# M-189 — Rung 13 simming-close phase charter

**Phase:** `S-RUNG13-SIMMING-CLOSE` (M-189–M-204)  
**Initiative:** `NWL23-MACONDO-ELITE`  
**Spec:** [`SPEC-mitsake-ladder-supremacy.md`](../../../docs/spec/SPEC-mitsake-ladder-supremacy.md) Tier B (remaining)  
**Prior exit:** [`M-186_tier_b_pomdp_core_synthesis.md`](M-186_tier_b_pomdp_core_synthesis.md)

## Frozen baseline

**EX-182** rust court unchanged unless an `EX-###` prereg names **one** knob. **EX-200** 5g (**−5.0**, 95% CI −70.5 to +60.5) is the best recent simming signal; confirm uses the same court package (`search_leave_weighted_rack_sample=0.25` per M-181).

Falsified / out of scope for this phase: GADDAG default, margin-weight, trial-rebalance, PV-first promotion, gap-only EX-197-style repeats without v2b labels, full `level5_mix` rust port.

## Serial strength panels

| Order | EX / guard | Seeds (SC-RUN 5g) | Knob class |
| --- | --- | --- | --- |
| 1 | **EX-200 confirm** | `20263621`–`20263630` (**10g**) | Same as M-181 EX-200 5g court |
| 2 | **EX-203** | `20263661`–`20263665` | **One** online knob from M-201 offline fit on v2b JSONL |
| (cond) | **EX-204** | `20263671`–`20263675` | **One** narrow rust reply knob — **only if** M-193 **GO** |

Harness and trace work (**M-190**–**M-191**, **M-197**–**M-198**) precede or parallel calibration; no bench JSON before prereg md.

## Science inputs (citations)

| Source | Use in phase |
| --- | --- |
| [`M-186`](M-186_tier_b_pomdp_core_synthesis.md) | EX-200 ambiguous best 5g; rung 13 **BLOCKED** |
| [`M-147`](M-147_determinism_replay_contract.md) | Dual-replay **FAIL** on `20263571` — harness v2 required |
| [`M-152`](M-152_endgame_parity_timeline_memo.md) | `phase=late` harvest priority; EG wire in search (M-197) |
| M-148 | Optional parallel `ex043` workers — env doc only |

## Halt lines

- **M-192/M-193 HALT** on narrow reply → skip **EX-204** (OQ-SC1 default **no**).
- **M-199 HALT** on inflection effort → M-200 profile-only; no strength EX-205.
- Rung 13 **BLOCKED** until confirm panel **`significant_win`** per ladder spec.

## Exit (M-204)

Determinism harness **PASS** or documented pin list; **EX-200** 10g with **mean spread (95% CI)**; ≥1 of {**EX-204**, endgame in search, **EX-203** SC-RUN} with vault artifacts; synthesis states rung 13 disposition.
