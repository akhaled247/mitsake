# M511 preregistration: information-set-correct response selection screen

**Date:** 2026-11-13. **Class:** exploratory competitive screen; not an official ladder or promotion result.

## Question and hypothesis

Does selecting simulated replies with a shared hidden-refill belief improve Mitsake's competitive decisions against Macondo's simming policy compared with the prior score-only reply selector, under equal decision budgets?

H511: replacing the EX-182 inner `score` reply selector with M507's `counter_search_expected` will improve paired spread against Macondo v0.13.9 `SIMMING_BOT`, because reply selection accounts for how the root's hidden post-play refill changes the opponent's best response without revealing the realized refill. The expected-reply estimator diagnostic M508 passed its preregistered approximation gate; that is a feasibility observation, not evidence for H511.

## Frozen comparison

- Control: EX-182 Rust settings with `--search-depth2-inner-eval score`.
- Treatment: identical settings with `--search-depth2-inner-eval counter_search_expected`.
- Both: NWL23; depth 2; eight trials; 12 root candidates; `equity_score_union`; max-score reply; legacy transition and rollout utility; uniform rack model/allocation; spread objective; exact endgame threshold 6; 1,200ms rollout-depth cap and 1,200ms total decision deadline with 300ms reserve; warmed native search; keep last completed legal action on exact-solver timeout; root order 0; remaining EX-182 flags unchanged.
- Opponent: Macondo v0.13.9 `SIMMING_BOT`, with `MACONDO_DEFAULT_LEXICON=NWL23`, NWL23, one simulation thread, 3,000ms decision context, using the frozen v0.13.9 executable/data and cgo-1p2 CGP helper. Both Mitsake arms receive identical opponent configurations.
- Five common NWL23 game seeds **20269583-20269587**, one game per seed per arm, same seed and seat assignment in the two arms. These are the next fresh seeds after the retired/completed M506 block. No replacements or retries.
- Run each arm with the same 1,200ms Mitsake depth-2 cap. The 3,000ms Macondo context is fixed across all games; record observed decision times, timeouts, and any truncated games.
- Maximum panel wall time: 7,200 seconds, including both arms. If integrity fails or the cap interrupts collection, preserve all outputs and make no paired strength inference.

## Analysis and decision rule

Primary: per-seed paired difference in Mitsake spread (treatment minus control), mean and two-sided 95% t interval with five seed pairs (df=4). Also report each arm's mean spread/interval, W-D-L, seat balance, wall time, decision-time distributions, cap hits, and completed games. No pooling with other cohorts.

Continue this algorithm family to a separately preregistered 20-game exploration confirmation only if all ten games complete legally without opponent panic/timeout and the paired mean difference is positive. A nonpositive estimate or integrity failure means diagnose before further strength testing. This five-pair screen is exploratory and does not establish strength, clear a ladder rung, authorize a default/champion change, or satisfy EX-182 promotion.

## Falsifiers and interpretation limits

- A nonpositive paired mean fails the screen's continuation rule; it does not prove the information-set model is universally harmful.
- Any illegal move, incomplete game, wrong bot/version, incorrect compute setting, timeout/panic, or missing telemetry invalidates paired strength interpretation; retire all reserved seeds.
- If the treatment differs from control in any setting beyond the registered inner reply evaluator, classify the run as a protocol failure.
- The M508 regret/agreement data are public-state mechanism diagnostics only; they are not game outcomes and are not included in this analysis.

## Reproduction

Run the frozen `scripts/m510_information_set_response_screen.py` supervisor from `mitsake/`. It invokes `scripts/ex043_macondo_panel.py` for five games per arm and enforces the combined 7,200-second cap. Frozen invocation arguments and environment are recorded in its implementation freeze; outputs are separate JSON, turn JSONL, and logs for each arm. The supervisor refuses existing outputs, kills the active process tree on cap expiry, and records partial artifacts. Freeze panel code, driver, engine binary, Macondo executable/helper/data identity, and this preregistration before opening either arm's outcomes.


