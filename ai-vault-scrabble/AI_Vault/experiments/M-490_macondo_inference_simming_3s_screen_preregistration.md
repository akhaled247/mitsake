# M490 ? matched 3-second inference-simming screen

Registered before M490 collection. Fresh exploratory frontier screen following M489's opponent timeout/panic; not the official Macondo v0.13.8 ladder or a promotion result.

## Hypothesis and purpose

Macondo v0.13.9 `SIMMING_INFER_BOT` remains a meaningful inference-aware search opponent when given enough wall time to complete its endgame path. M489 showed the 1.2s context can expire and trigger an upstream empty-candidate panic; it cannot support a strength comparison. Give both sides a matched 3,000ms decision cap to test feasibility and obtain a five-game exploratory estimate. Predict Mitsake spread below zero based on the original mechanism hypothesis; this screen is too small for a strength claim.

## Frozen comparison

- Mitsake: EX-182 candidate pool 12, depth-2 trials 8, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, sacrifice guard on; change only the depth-2 time cap from 1,200 to 3,000ms.
- Opponent: Macondo v0.13.9 (`8a2a24b`), NWL23 `SIMMING_INFER_BOT`, one simulation thread, same isolated CGP helper. Set `MACONDO_BOT_DECISION_TIMEOUT_SEC=3.0`; process safety timeout 15s.
- Seeds: five fresh games 20268248?20268252; alternating seats. No M488/M489 seeds reused.
- Total wall cap 7,200 seconds. No retries, substitutions, or replacements. All turns, legal status, seed/version, truncation, decision wall times, and timeout failures recorded.
- Freeze collector, native Mitsake extension, lexicon, Macondo/model/runtime data, helper source/binary, and this preregistration before collection.

## Outcomes and integrity

Primary: mean Mitsake spread with per-game outcomes and descriptive two-sided 95% t interval (df=4). Report wins, seat means, times, and cap hits. Continuation only if integrity passes and mean > -40 with score rate >0.15; any illegal move, incomplete game, wrong version/cap, or timeout/panic retires all five seeds and invalidates strength interpretation. No thresholds or budgets change after collection. Regardless of outcome, five games are exploratory only; no promotion or default change.

## Reproduction

From `mitsake/`, run `scripts/ex043_macondo_panel.py` with `--experiment-id M-490 --base-seed 20268248 --games 5 --macondo-opponent macondo-simming-infer`, the same M489 model/data/helper environment, `MACONDO_BOT_DECISION_TIMEOUT_SEC=3.0`, and EX-182 flags unchanged except `--search-rollout-depth-ms-cap 3000`. Write `M-490_turns.jsonl` and `M-490_results.json`. Master seed remains `4d34383500000000000000000000000000000000000000000000000000000000`.
