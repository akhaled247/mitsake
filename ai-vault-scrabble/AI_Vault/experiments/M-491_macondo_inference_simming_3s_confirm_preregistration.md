# M491 ? fresh 20-game characterization vs Macondo inference-simming at 3s

Preregistered after M490 passed the feasibility/non-crushed screen. Exploratory frontier characterization only; not the official v0.13.8 ladder or promotion court.

## Hypothesis

At matched nominal 3,000ms decision contexts, Macondo v0.13.9 `SIMMING_INFER_BOT` may have a small advantage over EX-182; M490's five-game result was inconclusive and cannot estimate strength reliably. Predict Mitsake mean spread below zero. M491 estimates this comparison independently; no outcome from M490 will be used to change criteria.

## Frozen comparison

- Mitsake: M490 configuration exactly: Rust EX-182 candidate pool 12, eight depth-2 trials, 3,000ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on.
- Opponent: Macondo v0.13.9 (`8a2a24b`), NWL23 `SIMMING_INFER_BOT`, one simulation thread, same helper/model/runtime/data and 3,000ms decision context as M490; 15s subprocess safety timeout.
- Seeds: 20 fresh starts 20268253?20268272, alternating seats. None reused from M488?M490.
- Total wall cap 14,400 seconds; no retries, substitutions, or replacements. Freeze all input hashes before collection.

## Outcomes and gate

Primary: mean Mitsake score spread and two-sided 95% t interval (df=19). Classify frontier advantage if mean >= +8 and lower endpoint >0; disadvantage if mean <= -8 and upper endpoint <0; otherwise inconclusive. Report win/draw/loss, per-game and seat means, truncation/legal status, context-cap outcomes, decision wall-time distributions, and full wall time. Any illegal/incomplete game, wrong bot/version/seed/configuration, or context timeout/panic retires the whole block and invalidates strength interpretation. Do not tune or replace seeds. These labels do not clear an official rung or authorize promotion.

## Reproduction

From `mitsake/`, use the M490 environment and EX043 flags, changing experiment ID to M491, base seed to 20268253, games to 20, EX-182 cap to 3000ms, and output paths to `M-491_turns.jsonl` and `M-491_results.json`. Keep master seed `4d34383500000000000000000000000000000000000000000000000000000000`.
