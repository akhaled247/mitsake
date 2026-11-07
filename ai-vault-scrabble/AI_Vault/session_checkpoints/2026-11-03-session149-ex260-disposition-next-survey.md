# Session 149 — EX-260 disposition; M-276 next

**Date:** 2026-11-03  
**Initiative:** `NWL23-MACONDO-ELITE`  
**State:** Rung 13 remains BLOCKED. EX-260 is closed as exploration only. The next task is M-276, surveying the next mechanism under the owner-approved post-EX-239 policy.

## EX-260 result

The preregistered treatment was UCB-V root allocation over the fixed EX-259 draw-conditioned rack model. The matched control was `uniform_total` allocation with the same rack model and search court.

| Arm | Seeds | Games | Record | Mean spread | 95% CI | Score rate | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| UCB-V screen | 20265211–20265215 | 5 | 2–3 | −17.8 | −87.48..+51.88 | .40 | 843s |
| Uniform screen | 20265216–20265220 | 5 | 2–3 | +13.4 | −104.32..+131.12 | .40 | 480s |
| UCB-V confirm | 20265221–20265240 | 20 | 4–16 | −48.75 | −88.96..−8.54 | .20 | 4,007s |
| Uniform confirm | 20265241–20265260 | 20 | 6–14 | −22.95 | −61.37..+15.47 | .30 | 4,617s |

Treatment minus control: **−25.8** (approximate Welch 95% CI **−81.41..+29.81**). The two confirms ran serially in 8,624 seconds total, below the four-hour cap. Neither panel had truncations. Treatment was a significant loss against Macondo, but the treatment-control difference is ambiguous and negative. No promotion or champion change.

The conditional hasty guardrail was not run because the treatment met the significant-loss stop condition. Seeds `20265261–20265265` remain reserved and unused. The next fresh seed after reservations is `20265266`.

## Fidelity, compute, tests

- Treatment confirm: 204/217 full draw-conditioned updates (94.01%); mean search 2,356ms/decision; cap-hit fraction .0252; mean ESS about 100.6.
- Control confirm: 209/219 full updates (95.43%); mean search 2,131ms/decision; cap-hit fraction 0; mean ESS about 100.2.
- Both confirms passed the 90% update gate and 6,000ms mean compute limit. Opponent per-move CPU was not exposed; there were no opponent timeouts or truncated games.
- Rust release tests: 47/47; release build succeeded; focused EX-260 pytest: 3 passed; full pytest: 484 passed, 1 skipped. No test and strength panel overlapped.

## Replay

All 50 screen/confirm panel games were replayed. On confirms, treatment exact live/replay spread agreement was 6/20, mean absolute divergence 52.9 (median 31); control was 7/20, mean absolute divergence 47.2 (median 26). These traces retain substantial divergence, so reconstructed move lines are diagnostic, not proof of the original choice path.

Treatment replay loss observations include high-scoring opposing replies in severe games. Seed 20265224 was −208 live, first reached ≤−100 in the midgame, and included four opponent turns scoring ≥50, including an 82-point opening play. Seed 20265232 was −150 both live and replay, with four ≥50 opponent plays. Seeds 20265223 and 20265230 changed from live losses (−133 and −140) to replay wins (+58 and +75), illustrating nondeterminism. Across treatment replays, 54/235 opponent turns scored at least 50, 15 in opening phase; control had 49/251, also 15 opening. A ≥50 score is only a high-score proxy, not a definitive bingo label.

Full report: [`EX-260 results`](../experiments/EX-260_ucbv_draw_conditioned_allocation_results.md). Seed ledger: [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md).

## Goal and policy routing

The active project goal now follows [`RESEARCH-EXPLORATION-POLICY.md`](../../../docs/spec/RESEARCH-EXPLORATION-POLICY.md) for hypotheses after EX-239: coherent integrated packages are allowed; exploration has up to 6,000ms per Mitsake decision, an 8-hour effort ceiling per hypothesis, two-hour screen-arm caps, and a four-hour paired-confirm cap. Focused correctness tests, applicable parity, release builds, quality floors, provenance, and artifacts remain required. Formal promotion remains frozen at EX-182 and requires mean spread ≥ +8 with the 95% CI lower bound > 0.

Next: M-276 surveys one untried mechanism, registers fresh seeds from `20265266` before preregistration or implementation, then starts the next package loop. Do not retune EX-260 after seeing its confirms.
