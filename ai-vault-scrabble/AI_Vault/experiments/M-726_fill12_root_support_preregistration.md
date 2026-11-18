# M726 preregistration: fill-to-12 root support

**Date:** 2026-11-17. **Primary family:** Root candidate generation and action support (streak 1 after M725 Data). **Class:** fresh-root paired move-value diagnostic. No whole-game strength or promotion claim.

## Hypothesis

On public Scrabble roots with at least 12 legal plays, the native `equity4_score8_fill12` candidate generator selects a move with higher independent shared-world depth-2 value than `equity_score_union`, at equal discovery calls. The causal mechanism is that explicit equity fill restores a missing 12th unique candidate when the score/equity union deduplicates below the requested width, while changing the support on all roots where rankings differ.

## Arms and compute

- Control: first unique native-ranked actions requested with `equity_score_union`, up to 12.
- Treatment: first unique native-ranked actions requested with `equity4_score8_fill12`, up to 12. This registered native policy fills to `min(12, legal_count)` after merging four equity and eight score candidates.
- Require Python/Rust legal-set parity. Verify each support contains unique legal actions; treatment support must have exactly 12 actions for eligible roots. No ordered full-list parity requirement.
- Each arm receives exactly **192 native depth-2 calls/root**. With `n` unique actions, distribute `floor(192/n)` evaluations to every action and the remainder to earliest support indices. Within each arm, all actions share a common prefix of physical rack/evaluator worlds. For actions appearing in both supports, use identical world IDs in both arms.
- Select each arm's action by mean discovery value; stable support index breaks ties. Validate the two selected actions on the same 128 fresh worlds, 256 calls/root. Total **640 calls/root**. Evaluator is frozen native depth-2 `legal_state` / `max_score`.

## Roots and one-shot budget

Collect fresh public SearchAgent roots from alternating Greedy/Random source games, alternating SearchAgent seat and source profile. Capture only the first eligible decision: turns 8-40, bag 1-80, rack size 7, opponent rack nonempty, and 12-300 legal moves. Persist no opponent rack or ordered bag.

- Seed-free runtime frame: **7260001-7260020**, first eligible root, no values during selection, no replacement; 600s scan, 180s/root, 512MiB RSS.
- Fresh target frame: **7260201-7260500**, quota 20/minimum 16 roots and maximum 300 source games. Reserve only after Tier1, one complete seed-free root, and source/native/config freeze. No replacements or frame extension.
- Full target cap 14,400s. One-shot collection/evaluation; integrity or cap failure retires the full reserved frame.

## Metrics and criteria

Primary: root-equal mean of treatment-selected minus control-selected validation value. Use 10,000 root-cluster percentile bootstrap replicates, seed **7260901**. Advance this diagnostic only with at least 16 roots, mean >= +1.0 point/root, and 95% interval lower endpoint >0. Evidence against requires at least 16 roots and interval upper endpoint <0; otherwise inconclusive.

Report candidate counts, fraction of control supports below 12, treatment/control overlap, winner action identity, best-of-union agreement on validation, runtime, calls, and seat/source-profile strata. Assert exact calls, unique independent world/evaluator IDs across roots and streams, physical tile inventory, immutable root, finite values, complete result shell before native values, and no hidden-state leakage.

No M724/M725 fixture roots, labels, values, or seeds are reused. No candidate-pool tuning after opening results, repeated looks, production/default/champion change, or EX-182 change.
