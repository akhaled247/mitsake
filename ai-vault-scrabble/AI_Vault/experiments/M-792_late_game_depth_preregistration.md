# M792 preregistration: Macondo phase-adaptive simulation depth transfer

**Status:** registered seedless integration and mechanism pilot. No official seeds or strength claim yet. **Primary family:** search structure / depth control.

## Evidence and hypothesis

M776 found the 16-worker M752 package weak on the registered development cohort (mean spread -23.80, 95% cluster interval [-49.59,+1.99]) while using far less CPU than Macondo; M782 did not select a budget8/16 profile, and the 32-trial arm in M781 failed its operational watchdog. More uniform samples or another generic confidence allocation are not justified.

Pinned Macondo v0.13.9 `ai/bot/elite.go` uses two-ply sims for most of the game, increases simulation plies to the total unseen-tile count when 8 < unseen <= 14 (2-7 tiles remain in the bag), then routes unseen=8 to its one-tile pre-endgame solver and unseen<=7 to endgame. Mitsake uses a fixed two-ply rollout except for narrowly triggered depth-four extensions and its one-bag research modes. The source schedule spends extra lookahead specifically as the bag shrinks, where each sampled continuation has greater strategic relevance.

**H1:** On Mitsake states with 9-14 unseen opponent-plus-bag tiles, increasing each sampled continuation from two to four plies should improve late-game decisions against pinned Macondo SIMMING while leaving ordinary-game work at depth two. Four plies are a compute-bounded, implementable approximation to Macondo's full unseen-count horizon. It may fail because added plies consume the call budget, amplify greedy reply-policy error, or do not change selected actions.

## Frozen treatment and scope

- Add opt-in `adaptive_late_game_depth`, valid only for the Rust depth-two search package with base depth 2, flat spread objective, and uniform rack sampling. Default false.
- Define `tiles_unseen = view.bag_count + view.opponent_rack_size`. Treatment uses rollout depth 4 exactly when `9 <= tiles_unseen <= 14`; it uses depth 2 otherwise. This mirrors Macondo's phase boundary but caps its deeper horizon at four plies. It does not alter Mitsake exact endgame or one-bag routing.
- A four-ply continuation evaluates alternating greedy replies after the candidate root action: opponent, us, opponent, us, with rack refills drawn from the same sampled hidden-rack/residual-bag world. No other evaluator, candidate, rack sampler, allocator, clock, or production-default changes.
- At every decision, preserve the existing 6,000 ms per-decision rollout cap and legal fallback. Record selected effective depth, trials completed/fallback, wall time, and cap overrun. An interrupted four-ply world contributes no partial value under the current native semantics.
- Baseline is the unchanged M752 16-worker, depth-2 package. Treatment differs only by the unseen-count depth schedule.

## Tier 1/2 mechanism gate (seedless)

Before any official seed reservation:

1. Unit-check the policy boundary at unseen counts 7, 8, 9, 14, 15 and verify the flag is off by default and rejects incompatible configurations.
2. On 12 deterministic legal NWL23 positions generated without official benchmark seeds, require at least four eligible late-game positions spanning bag counts 2-7. Verify the treatment passes effective depth 4 only on eligible positions and depth 2 on every other state.
3. Require all returned actions legal, unchanged exact-endgame/one-bag dispatch, correct board/rack/bag tile conservation, and correct PRNG rollback on an interrupted rollout.
4. Compare both profiles on each eligible state with the same public root, initial RNG state and hidden-rack scenarios. Record completed four-ply trials, selected-move changes, depth-2/depth-4 wall and process CPU, cap/fallback frequency, and maximum deadline overrun. The pilot passes only if at least one eligible world completes depth four, no correctness/parity failures occur, and the 6-second cap has no >250 ms overrun in at least 11/12 states.

The seedless pilot cannot establish value or strength. If it fails feasibility, stop this implementation without a match panel and return to the gap matrix. If it passes, separately preregister a fresh-seed, integrity-gated exploratory SIMMING comparison before using any official seed.

## Strength-stage gates (prospective; not run under this registration)

Any later development screen must use fresh paired seat-swapped clusters against the pinned v0.13.9 SIMMING_BOT, identical hardware/worker count and same 6,000 ms cap. The selected package must meet the owner mission's supported competitive-superiority and total Mitsake decision-wall criteria before independent confirmation. Report process CPU separately; same worker count is not equal compute. Preserve the original champion/promotion gates.

## Source and provenance

Primary implementation source: Macondo v0.13.9 [`ai/bot/elite.go`](https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go), specifically `eliteBestPlay` stage dispatch and `simPliesFor`. The function uses `unseen <= 14` to simulate all unseen tiles in the late game, while its dedicated pre-endgame/endgame solvers take the lower regimes. Macondo is GPL-3.0; this is a behavioral reimplementation with attribution, and no Macondo code or data is copied.

## Reproduction and no-change rule

Run the focused M792 tests and seedless pilot exactly as logged in its disposition. No official seeds are authorized by this preregistration. Any competitive panel requires a distinct preregistration, source freeze, seed reservation, frozen analysis and preflight. Do not alter thresholds or criteria after observing pilot output.

## Pre-pilot implementation constraint addendum (2026-11-21)

Before running the pilot, source inspection found that Mitsake's parallel Rust trial worker is explicitly a depth-two implementation and the native parallel court rejects any other depth. The serial Rust evaluator already accepts a plies parameter and preserves its cap rollback behavior, so the first mechanism/feasibility pilot will run both arms serially with identical candidates, trial limits, RNG seeds, states, and 6-second caps. This is a preregistered scope clarification made before pilot observations. It does not satisfy the 16-worker comparison or establish practical competitive value. A pass only permits a separate implementation and preregistration for compute-matched strength testing; no official seed or promotion authorization is implied. The adaptive option will reject parallel rollouts until a correct parallel four-ply worker is implemented and parity-checked.
