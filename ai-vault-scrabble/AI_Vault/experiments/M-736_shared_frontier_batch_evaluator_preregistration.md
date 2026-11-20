# M736 preregistration: shared-frontier batch evaluation

**Date:** 2026-11-19. **Primary family:** Search structure and endgame solving (streak 1 after M735 Root candidate generation). **Secondary:** Runtime optimization. **Class:** exact-semantics feasibility/performance diagnostic; no strength claim.

## Hypothesis and mechanism

The current Rust fixed-world depth-2 diagnostic repeatedly parses the same root board/rack, rebuilds cross masks, and regenerates the full legal root play list for each candidate/world scalar call. M735 needed 13,824 scalar native calls and 2,095.7s total. A batched evaluator can share the root frontier across candidate actions and common hidden-rack worlds while preserving every scalar value exactly. This may make substantially more root simulations practical under the same move clock.

**Falsifiable claim:** On six preregistered fresh fixture roots covering low/medium/high legal-play branching, the batch API returns bit-identical values to the scalar API for all 12 actions x 8 common worlds and increases median per-root throughput by at least 1.25x after warmup, with no root below 1.0x. If exact parity fails, reject immediately. If parity passes but the throughput gate fails, classify the shared-frontier premise as too small to matter under this workload. Intermediate gains are a feasibility signal only.

## Treatment and baseline

- **Baseline:** existing `native_diagnostic_depth2_trial_value`, called independently for each action/world pair, with the same public view, sampled opponent rack, evaluator seed, `transition="legal_state"`, `reply_model="max_score"`, WESPA terminal mode, and counter-response enabled.
- **Treatment:** new experimental native batch API accepts the same ordered legal actions and common worlds, precomputes root board/cross-mask/legal-play data once, and returns the candidate-by-world matrix in the registered order. Each candidate/world must start from an identical Python RNG state to the scalar baseline.
- Both modes evaluate exactly 96 candidate/world values per root; no extra simulations, policy changes, or adaptive compute. The production SearchAgent and defaults are not changed.

## Fixtures and resource limits

Tier 1 uses seed-free constructed legal views for exact Python/Rust result parity, empty/duplicate/illegal candidate checks, common-world order, public-view immutability, and nonfinite/error propagation. After source freeze and reservation, Tier 2 uses local NWL23 RandomAgent-vs-RandomAgent game seeds **7360001-7360020** to collect the first eligible public root in each fixed branch stratum: two roots with 12-99 legal plays, two with 100-299, and two with 300 or more; all roots require bag 1-20, rack size 7, nonempty opponent rack, and >=12 plays. One root/game; stop at six roots or retire the full frame if quota is not met. No game outcome or opponent rack is retained.

For each root, freeze the native `equity_score_union` top 12 action order and sample 8 common opponent racks/evaluator seeds from public unseen tiles. Warm each path once, then run three paired timing rounds with scalar/batch order alternated by root and round. Time the full 96-value API workload, excluding root generation and common-world sampling. Maximum 180s/root and 900s aggregate, with a killable parent supervisor. No retries or replacement fixtures.

Primary metric: median across six roots of per-root scalar-time / batch-time throughput ratio. Require >=1.25, and every root's median ratio >=1.0. Also report individual ratios and branching stratum; no seed, timing, threshold, or fixture change after results.

## Correctness and limitations

For each root/action/world, values must be bit-identical to scalar results; candidate ordering, sampled tile multiset, seed streams, public view, and output dimensions are checked. A speed pass establishes only that the batch mechanism reduces repeated root setup under this diagnostic. It does not show stronger moves, better win rate, or faster production search. A later competitive test must compare the same SearchAgent decision budget and clock, and must be registered on fresh seeds.

## Reproduction and stop conditions

Tier1 command, source freeze, fixture reservation, one-shot Tier2 command, and postrun audit will be archived before any M736 fixture seed is invoked. Any native parity, inventory, public-state, process-cleanup, or call-count failure retires the fixture frame immediately. Source/native/NWL23 hashes and champion settings are frozen; no EX-182, ladder, or promotion criteria are altered.


## Pre-data amendment 01: fixture frame expansion

Before any M736 fixture seed use, expand the proposed one-shot fixture frame from seeds 7360001-7360008 to **7360001-7360020**. The Tier2 quota remains exactly six roots (two per registered legal-play branching stratum); collection stops when the quota is reached, otherwise retires the entire expanded frame. This gives the three fixed branching strata a feasible chance to fill without changing the six-root benchmark, action/world counts, metrics, timing rounds, thresholds, or interpretation. No M736 fixture/source seeds were used before this amendment.
