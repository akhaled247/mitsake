# M597 preregistration: balanced cap-fill E4+S8 screen

**Date:** 2026-11-14. **Class:** fresh five-pair mechanism/harmfulness screen. Not a rung confirm. Pre-run clarification; no seed has been consumed.

## Hypothesis

M596's fixed-96 E4+S8 mode used less completed depth-2 work and less search time than the current union on the same EX-182 court. A balanced, deadline-driven root allocator over the unchanged E4+S8 roots will use more of the existing 1200ms rollout budget than stopping after 96 requested calls. This screen tests the throughput mechanism and screens only for obvious game-level harm; it does not measure move-selection regret. Five-game outcomes are descriptive and are not strength evidence.

## Treatment and controls

On five fresh paired seeds **20270273 through 20270277**, run three arms against pinned Macondo v0.13.9 `SIMMING_BOT`:

1. `equity_score_union` control, current EX-182 behavior.
2. `equity4_score8_budget96` fixed-budget reference.
3. New `equity4_score8_capfill` treatment: exactly the same E4+S8 candidates and rank order as arm 2; visit roots in complete uniform rounds until the EX-182 1200ms rollout deadline. Check the deadline before each root trial, stop without synthetic post-cap fallback trials, and report actual completed visits per root. At stopping, maximum minus minimum visits must be <=1 except for at most one final in-flight trial that crosses the internal cap; document any such event. The balancing metric is the median range across eligible cap-fill decision records; also report the fraction with range <=1 and all exceptions.

All arms use Rust depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials for the two existing arms, score-based inner evaluation with max-score reply selection, legacy rollout utility/transition, uniform rack model/allocation, spread objective, exact endgame threshold 6, existing score-sacrifice guard, pinned helper 24s, one helper thread, and all other EX-182 settings. No total-decision deadline, reserve, or cooperative-movegen override. The treatment's cap-fill loop is its sole algorithmic change. Arms run sequentially. No retries or replacement seeds. Combined wall cap 2 hours.

## Correctness and integrity gates

Before collection: focused tests verify identical E4+S8 root membership/order, actual per-root completed-count accounting, no score denominator based on requested-but-unrun calls, cap-stop behavior, legal fallback/incumbent, and Python/Rust candidate parity; rebuild the release extension and freeze all implementation, helper, model, lexicon and data hashes. Do not start the panel if a gate fails.

After collection require all three arms 5/5 terminal on the exact same seeds; zero truncations, helper failures, illegal actions, court mismatches, and frozen-hash failures. If this integrity gate fails, report no outcome comparison and retire the block.

## Primary mechanism metrics and advancement rule

Primary mechanism contrast is cap-fill vs fixed-96 E4+S8. Compute full trials per search decision as total `depth2_trials_full` divided by total `search_decisions`; compute decision-weighted search time as total `search_rollout_elapsed_ms` divided by total `search_decisions`. Require (a) trials/decision at least **20% higher**; (b) mean search time at least **15% higher**; (c) median per-record max-minus-min candidate visits <=1, excluding only a single documented in-flight cap-crossing visit; and (d) no integrity failure. If any fails, stop this branch and archive the result.

Report all three arms' paired spreads and W/D/L descriptively. To guard against an obviously harmful treatment, do not advance if cap-fill loses all five paired games to union and its paired mean is <= -40 spread points. Otherwise a mechanism pass without this harm signal may justify a separate fresh 20-pair relative confirmation. Do not compute a significance claim from five pairs, pool with M595/M596, or change defaults/champion.

## Reproduction

After implementation and a pre-run freeze, use the M597 runner and analysis script recorded in the freeze. Seeds and outcome files are sealed until integrity passes.
