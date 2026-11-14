# M598 preregistration: cap-fill E4+S8 relative EX-182 confirmation

**Date:** 2026-11-14. **Class:** fresh 20-pair official-court relative confirmation. This is evidence for adoption review only; it does not authorize a default or champion change.

## Rationale and hypothesis

M597 passed its registered mechanism gates: cap-fill completed 225.2% more full depth-2 trials per search decision than fixed-96, used 53.7% more mean search time, and kept the median root-visit range at one. Its five-game paired spread difference versus union was +84.0, but this is descriptive only. M598 tests whether cap-fill improves general competitive spread over the current `equity_score_union` policy on a fresh EX-182 cohort.

**Hypothesis:** `equity4_score8_capfill` improves paired spread over `equity_score_union` under the same per-decision rollout cap and frozen EX-182 settings.

## Frozen design

Run 20 games per arm on fresh paired NWL23 seeds **20270278 through 20270297** against pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, and a 24-second helper timeout. Control is `equity_score_union`; treatment is `equity4_score8_capfill`.

Both arms use Rust depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials, score-based inner evaluation with max-score reply selection, legacy rollout utility/transition, uniform rack model/allocation, spread objective, exact endgame threshold 6, and the existing score-sacrifice guard. No total-decision deadline, reserve, cooperative-movegen override, or other policy change. Run arms sequentially, no retries or replacement seeds, combined panel wall cap four hours. Freeze all source/runtime/helper/model/lexicon/data hashes before launch.

## Integrity and compute reporting

Require exact shared seed coverage, 20/20 terminal games per arm, no truncations, helper failures, illegal actions, court mismatches, log errors, or frozen-hash mismatches. Do not analyze outcomes unless both arms pass and combined wall is within four hours. The per-decision cap is the same in both arms. Report completed full depth-2 trials/search decision, rollout and native-call time, full decision wall, cap-hit/overrun counts, and cap-fill visit/fallback telemetry to make actual resource use visible. EX-182 has no total-decision deadline; report outside-rollout work and any single in-flight cap crossing, without changing the registered court or filtering games by timing.

## Primary analysis and advancement criteria

For each seed, `d = capfill spread - union spread`. The primary relative contrast is the mean of these 20 paired differences with the two-sided paired t 95% interval (df=19; critical value 2.093024054). Relative adoption evidence requires mean **>= +8 spread points** and interval lower endpoint **>0**. An interval upper endpoint **<0** is evidence against the candidate; all other results are inconclusive.

Separately evaluate the candidate's absolute rung result from its 20-game panel interval. The existing `significant_win` criterion passes only if candidate mean spread is **>= +8** and its 95% interval lower endpoint is **>0**. A champion-adoption review is eligible only if both the relative adoption-evidence rule and this absolute rung criterion pass. This experiment never automatically changes the champion or defaults. No pooling with M595, M596, M597, or other seed blocks.

Report paired deltas, W/D/L, both absolute panel means/intervals, all registered integrity checks, and compute/timing descriptives. No post-hoc strength thresholds or filtered subsets.

## Reproduction

Run the frozen M598 runner after the implementation freeze verifies. The analyzer must pass integrity before writing any strength summary. The frozen commands, hashes, and reproduction paths are recorded in `M-598_implementation_freeze.json`.
