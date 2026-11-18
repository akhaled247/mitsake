# M722 preregistration: equal-call all-legal screening

**Date:** 2026-11-17. **Primary family:** Search structure (streak 1 after M721 Data). **Class:** fresh public-root paired move-selection diagnostic. No strength or promotion claim.

## Hypothesis and mechanism

The current search spends its rollout budget on a restricted equity-ranked candidate set. M722 tests whether broad, shallow evaluation of every legal move finds stronger actions than deep evaluation of the first 12 `equity_score_union` actions when discovery call counts are equal.

The mechanism is allocation over action support, not a new evaluator: the broad arm pays a small number of common-world samples to every legal move; the shortlist arm spends the same number of calls on its 12 candidates. Each arm chooses from discovery estimates only. A separate shared validation stream evaluates the two selected actions, preventing broad-arm winner's curse from being counted as a gain.

## Arms and compute

- **Broad treatment:** all legal moves; exactly 4,800 discovery calls/root, assigned as `floor(4800/L)` common hidden-rack/evaluator worlds per legal move, where `L` is the full legal-move count. Any remainder is assigned one additional world to the first legal actions in frozen native equity-score-union order. Select the highest discovery mean; stable legal-order tie break.
- **Shortlist control:** the first 12 unique native `equity_score_union` actions; exactly 4,800 discovery calls/root, 400 common worlds/action. Select highest discovery mean; stable candidate-order tie break.
- Both use identical discovery rack worlds and evaluator seeds for every action at a given world index. Broad arms map each world index over all legal moves; the control uses the same fixed worlds for its 12 actions.
- **Validation:** evaluate each arm's selected action on the same 128 new hidden-rack/evaluator worlds/root, independent of discovery streams. Exactly 256 validation calls/root.
- Evaluator remains frozen native depth-2 `legal_state` / `max_score`. This metric measures the fixed one-reply reference, not terminal spread or game win probability.

## Roots, seed policy, and budgets

Collect fresh NWL23 source games between the frozen current Rust SearchAgent configuration from M721 and alternating Greedy/Random opponents. Alternate SearchAgent seat/profile by seed ordinal. Capture only first eligible public SearchAgent decision; never serialize hidden opponent rack, ordered bag, or private agent state. Eligibility: turn 8-40, bag 1-80, rack size 7, opponent rack nonempty, and 12-300 legal moves.

- Seed-free fixture frame: **7220001-7220020**, first eligible root only. No move-value calls during fixture selection. Stop if no eligible root; no replacement or extension. Fixture scan cap 600s, parent RSS cap 512MiB.
- Fresh target frame: **7220201-7220500**, quota 20 roots, minimum 16, maximum 300 source games. Reserve only after Tier1, one-root full-path runtime, source/native/config freeze pass. No replacement, frame extension, or eligibility changes.
- Per-root cap 180s and 512MiB; full split cap 14,400s. Exactly 5,056 calls/root (4,800 discovery + 256 validation). One-shot writes only; any cap or integrity failure retires the frame and forbids retry on those seeds.

## Integrity and analysis

Validate Python/native full legal move order, uniqueness, legality, and frozen first-12 support. Verify physical unseen-tile inventory, finite values, immutable roots, exact call counts, shared worlds across actions, independent discovery/validation streams, no stream reuse across roots, deterministic tie breaks, and complete result serialization before any value call. Freeze source, models/config, lexicon, Python environment, loaded native binary, tests, and seed-free fixture before source reservation.

Primary: mean across roots of **broad-selected validation value minus shortlist-selected validation value**. Positive favors broad screening. Root-cluster percentile bootstrap: 10,000 resamples, seed 7220901. Advancement diagnostic requires at least 16 roots, mean >= +1.0 point/root, and 95% interval lower endpoint >0. Evidence against requires at least 16 roots and 95% interval upper endpoint <0. Otherwise inconclusive. Report paired per-root values, discovery choice indices, action support membership, legal counts, runtime, and uncertainty. No repeated looks or retuning.

## Falsification and limits

The hypothesis is not supported if broad-screen validation values do not exceed shortlist control under the registered gate, even if the discovery maximum is larger. An advantage that vanishes on independent validation is selection noise. This diagnostic cannot establish whole-game strength, opponent-independent performance, Macondo ladder advancement, or production value. No default/champion/EX-182 change is authorized.
