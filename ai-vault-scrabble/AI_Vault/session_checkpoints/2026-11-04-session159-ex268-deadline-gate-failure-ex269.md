# Session 159 — EX-268 deadline gate failure; EX-269 preregistered

**Date:** 2026-11-04. **HEAD:** `24f491e` (working tree dirty; code below was uncommitted). **Formal rung:** 13 blocked; EX-182 promotion court unchanged.

## EX-268 implementation and verification

- Added optional cooperative cancellation checkpoints inside Rust GADDAG traversal, preserving exhaustive behavior when disabled. Root search can return accumulated legal partial roots; reply search stops at the same cooperative boundary.
- Kept the outer 6,000ms decision deadline separate from the new opt-in cooperative movegen flag so the control did not receive the treatment mechanism. Added panel/replay flag propagation and diagnostics for interruption and >100ms overrun counts.
- Added deterministic native checks for future-deadline parity, immediate expiry, retained legal partial roots and replies, and bounded recursive checks. Focused native suite: 4 passed. Focused Python panel/replay suite: 25 passed.
- Release extension build succeeded using `ai-vault-scrabble/.venv`. Full pytest after final code change: **502 passed, 1 existing skipped**. The unfiltered Rust test binary had an unrelated embedded-Python initialization failure (`No module named encodings`); the four focused movegen Rust tests passed.

## Panel disposition

- The first treatment launch failed before game setup due to a wrapper keyword mismatch. No game/JSON was produced; block `20265676-20265680` retired under the preregistered any-start consumption rule. Replacement treatment seeds `20265731-20265735` were registered before retry.
- Treatment screen, seeds `20265731-20265735`: 3–2, mean +40.2 (95% CI −24.21..+104.61), score rate .60, 2,115.4s wall. Search mean 5,478.2ms over 55 decisions. Cooperative movegen interrupted 46 traversals; 46/55 decisions hit the depth-2 cap. Six decisions were >100ms late (10.9%); choose p50/p90/p99/max 6,052/6,103/6,155/6,155ms. Deadline gate failed; screen not crushed.
- Control screen, seeds `20265681-20265685`: 2–3, mean −6.2 (95% CI −173.04..+160.64), score rate .40, 1,516.6s wall. Search mean 6,209.9ms over 62 decisions. No cooperative interruptions; 37/62 decisions were >100ms late (59.7%); p50/p90/p99/max 7,137/10,162/21,193/21,193ms. This control is compute-mismatched with treatment and cannot support an advantage claim.
- Treatment-control screen difference +46.4 (approx. independent-normal 95% CI −132.4..+225.2), diagnostic only. No confirms or guardrail were run. Conditional blocks `20265686-20265730` retired unused. Next fresh seed `20265736`.
- All five games per arm were replayed. Treatment replay: 115 turns, 108 common live/replay turn keys, 20.4% exact normalized move agreement on 54 search decisions, spread-after-move MAE 31.0. Control replay: 113 turns, 113 common keys, 12.5% agreement on 56 search decisions, MAE 87.3. Clock-bound stochastic divergence is diagnostic, not live-panel evidence.
- EX-268 results are in [EX-268 results](../experiments/EX-268_cooperative_deadline_movegen_results.md). The initial launch failure and replacement seed block are recorded in the preregistration and seed ledger.

## Next mechanism

- M-290 surveyed Stockfish's soft optimum / hard maximum time-management mechanism using only mechanism-level GPL attribution, no copied source. EX-269 preregisters a 250ms decision-finalization reserve: 5,750ms internal search within the same 6,000ms end-to-end decision budget, retaining EX-268 cooperative traversal. The cooperative no-reserve control gets the full 6,000ms internal cap.
- EX-269 seeds `20265736-20265790` were registered before preregistration and code. Next fresh seed is `20265791`.
- Rung 13 remains blocked; continue on exploration lane. No default change and no commit.
