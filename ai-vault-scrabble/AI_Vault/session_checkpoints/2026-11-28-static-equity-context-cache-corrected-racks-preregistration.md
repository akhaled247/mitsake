# Preregistration: static-equity context-cache timing on corrected racks (2026-11-28)

## Question

Does the existing opt-in Rust movegen-context cache reduce decision wall on Mitsake's static-equity depth-2 reply path under identical root support and trial work? This targets Macondo v0.13.9 SIMMING's `GenBestStaticTurn` selector and follows up the earlier profile after discovering that the shared synthetic-rack builder had produced all-A racks.

## Fixed inputs and arms

- Public-only fixture: `2026-11-28-rootwork-public-fixture-20297461-eligible-ordinals1-37.jsonl`, SHA-256 `6a31d7c8889a4337c41abe08b7f29b7e7ce2360f6e39ce1225e215a1ec8ebe6d`. It contains 37 predecision rows from existing M794 control trace 20297461, restricted to public fields and the previously frozen SIMMING-eligible band; no outcomes, actual racks, postdecision fields, M821 data, or new game seeds.
- Synthetic current rack uses the corrected deterministic cycle, dealing at most one copy of each tile per pass through `AEINRST?BCDFGHJKLMOPQUVWXYZ`. Opponent tiles remain hidden.
- Both arms: Rust, `equity_score_union`, 6 candidates, 4 trials, depth 2, `depth2_inner_eval=static_equity`, 2,500ms per-rollout cap, diagnostic stage timing enabled.
- Control: movegen-context cache off. Treatment: existing `search_depth2_movegen_context_cache` on. Nine paired repetitions, alternating order by row and repetition.

## Gates and report

Require identical chosen actions, candidate/trial/simulation counts, full depth-2 and fallback counts for every paired decision. Require treatment context reuse to be nonzero. Report summed-trajectory wall by repetition, median position wall ratio, per-position wins, response-generation/stage medians, and context build/reuse counts. This is a local cost profile only; no action-quality, strength, or full-game-time claim. Keep the option opt-in and make no default/champion change.

Primary artifact: `2026-11-28-rust-static-equity-context-cache-corrected-racks-37x9.json`.

## Resolution (2026-11-28)

The paired harness completed all 37 positions x 9 repetitions with identical selected actions and completed work. Median summed trajectory was 12.0504s control vs 12.0626s treatment (treatment/control 1.0010); control/treatment response-generation stage medians were 87.38/87.12ms. Treatment recorded 10,773 context builds and 6,723 reuses. No timing gain was established on corrected racks; keep the option opt-in. Artifact: `2026-11-28-rust-static-equity-context-cache-corrected-racks-37x9.json`. Earlier skewed-rack cache timing remains historical only.
