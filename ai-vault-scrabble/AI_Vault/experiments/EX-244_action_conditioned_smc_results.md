# EX-244 results: action-conditioned rack SMC

## Decision

**Implementation fidelity failure; no strength conclusion and no rung promotion.** Neither the Amendment 1 treatment screen nor the Amendment 2 treatment screen passed its correctness/fidelity gate. The v2 treatment and confirm seed blocks remain unused and reserved; do not run them unless a new mechanism repairs the support failure and reopens the experiment under a new preregistration.

## What ran

- Amendment 1 treatment screen: seeds `20264521`–`20264525`. The panel emitted one line for seed `20264521` (+137, 252.0 seconds) and then stopped making progress. It produced no panel JSON or timeline and was terminated. The block is consumed/incomplete; the console line is not evidence.
- Matched-control screen: seeds `20264526`–`20264530`, five completed games. Mean spread **−0.8**, 95% CI **−49.71 to +48.11**, score rate **0.40**, 2–0–3, 38/57 cap hits (**0.667**), mean Mitsake search time **8,043 ms**. This is context only because the treatment panel did not complete.
- A replay of the partial treatment game on seed `20264521` completed 19 turns from a diagnostic source record assembled after the panel stalled. It is not panel evidence. It showed only one particle resampling event and `guided_refill_action_no_support` fallbacks on two observed-opponent decisions; history advanced through lengths 0–3 before resetting.
- The matched-control timeline completed 117 turns. Same-seed replay diverged from panel outcomes on four of five seeds, reinforcing that replay is diagnostic and the panel JSON is authoritative.
- No valid treatment loss-pattern summary could be extracted: the treatment emitted no panel JSON, and the lone partial game's replay is not a completed panel game. The control replay's outcome divergence also makes it unsuitable as a substitute for treatment forensics.
- The Amendment 2 proposal conditioned jointly on the opponent's required refill tiles and the known own draw, with the exact joint hypergeometric normalizer. Focused tests and full pytest passed, but the local multi-turn simulation still lost ancestor support after several observed plays (`guided_refill_action_no_support`). Because this contradicts the registered persistence/fidelity gate, no Amendment 2 strength screen was run.

## Verification and limits

- Release native build completed successfully; Rust source was unchanged for the final proposal update.
- Focused posterior tests: **10 passed**.
- Full pytest after the final code update: **458 passed, 1 skipped**.
- Direct local simulation was a diagnostic only. It observed support resets around plies 6, 12, and 22; it does not estimate strength.
- Worktree was dirty at HEAD `24f491e`; panel JSON revision does not include these uncommitted changes. No commit was made.

## Seed disposition

Consumed/incomplete: treatment `20264521`–`20264525`; completed control `20264526`–`20264530`. The original confirm/guardrail reservations `20264531`–`20264555` remain reserved and unused. Amendment 2 reservations `20264556`–`20264590` remain reserved and unused. None may be recycled. A repaired mechanism requires a new EX and fresh seed registrations.

## Artifacts

- Preregistration and Amendment 1/2: [`EX-244_action_conditioned_smc_preregistration.md`](EX-244_action_conditioned_smc_preregistration.md)
- Matched-control panel: `bench-external/EX-244_control_screen_20264526_5games.json`
- Partial treatment replay source (diagnostic only): `bench-external/EX-244_treatment_partial_20264521_replay_source.json`
- Timelines: `traces/EX-244-control-screen.jsonl` and `traces/EX-244-treatment-partial-20264521.jsonl`
- Seed ledger: [`benchmark-seeds.md`](../../../../docs/plan/benchmark-seeds.md)
