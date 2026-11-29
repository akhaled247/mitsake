# M758 preregistration: parallel equal-budget paired allocation

**Status:** hypothesis and protocol preregistered before implementation. No official seed is reserved or consumed yet.

## Question and causal hypothesis

Can Mitsake run the M757 equal-budget paired staged allocator on its 16-worker rollout path, and does it preserve the M757 signal against the current parallel-uniform package at equal root/evaluation budget? M757's serial two-cluster screen showed treatment-minus-control spread differences +24.5 and +41.5, with fewer cap/fallback evaluations, but only two clusters and serial execution. M756 found that uniformly increasing trials to 32 did not improve the small-sample spread and increased cost/cap fallback.

Hypothesis: parallel paired allocation at 8 trials/candidate (96 nominal evaluations/root decision over 12 roots) will reduce cap fallback and improve paired mean spread relative to parallel uniform 8 at the same work budget, while keeping total game decision wall below pinned Macondo SIMMING. Falsifiers: the fixed-root equal budget or shared-world invariant fails; invalid legality/protocol/CPU coverage; paired spread is not directionally better; or allocation increases resource use without reducing fallbacks. An exploratory pass is not a strength claim.

## Treatment semantics to implement

Add an opt-in native allocator, distinct from the serial `paired_sequential_halving` setting. Keep current uniform and production defaults unchanged. Both arms use the same 12 ranked roots (`candidates=12`, `candidate_pool=equity_score_union`), 8 trials/candidate, NWL23, 16 Mitsake workers, parallel root policy `legacy_fixed`, depth 2, score inner evaluation, legacy transition, spread objective, 6000ms cap and exact-endgame threshold 6. The only configured treatment difference is the allocator.

For a treatment decision, require exactly 12 ranked roots and use four synchronized stages. The planned shared-world count by stage is 2 for 12 roots, 4 for 6 roots, 8 for 3 roots, and 12 for 2 roots. This is 96 candidate evaluations total: `[2]*12 + [6]*6 + [14]*3 + [26]*2 = 96` visits by original root. Each world samples one opponent rack and one residual bag draw order, shared across all active roots; candidate-specific post-play states still determine legal replies. Evaluate each stage's candidate/world jobs on the configured worker pool, aggregate deterministically, then retain the top `ceil(n/2)` roots using the same stable mean ordering as the existing serial allocator. Preserve the existing serial allocator's final action semantics unless the correctness audit reveals a defect; if it does, stop and preregister a correction before seed use.

At the time cap, use the existing legal depth-1 fallback for incomplete jobs and record full/fallback counts by candidate. Continue the registered schedule with fallback values only as current serial behavior does; never exceed the 6000ms cap for depth-2 work. If a required root count or exact budget is unavailable, fail closed to the legal equity-top action and mark the allocator inactive for that decision. Do not silently change the candidate set or trial budget.

## Correctness and mechanism gates before seed reservation

- Existing serial equal-budget schedule remains unchanged. Add focused tests for parallel treatment requiring the registered 12-root/8-trial configuration, exact 96 scheduled evaluations and exact visit vector `[2,2,2,2,2,2,6,6,6,14,26,26]` under a no-cap fixture.
- Compare control/treatment root IDs on the same deterministic position; require exact equality. Verify all treatment jobs at each stage share opponent rack and residual draw order, with correct tile-count marginals and deterministic replay under fixed RNG input.
- Verify cap interruption produces a legal fallback, complete decision accounting, no panic/division by zero, and no counted depth-2 result when only the depth-1 fallback ran. Check worker counts/job totals and deterministic aggregation across worker scheduling.
- Run focused Python/Rust correctness checks and build the extension before any official seed use. Freeze all sources/binary and reserve seeds only after these gates pass.

## Exploratory competitive panel (conditional on Tier 1)

Use two fresh official Macondo seeds, 20297196 and 20297197, in both arms, with two seat-swapped games per arm/seed (8 games). Reuse each seed only across the two arms within this M758 paired experiment. Preserve initial racks/bag; later draws may diverge. Run one arm-seed cluster per collector process with live CPU sampling, the 600s helper/1800s cluster watchdog, no retry/replacement, and the same pinned Macondo v0.13.9 `SIMMING_BOT` configuration used in M755?M757. Next fresh seed after the block: 20297198.

Primary descriptive statistic: per-seed paired difference in two-game mean spread (parallel paired allocation minus parallel uniform). Report both seed deltas and uncertainty; two clusters cannot establish strength. Secondary: W/D/L, Mitsake and Macondo decision wall by game, process CPU, worker jobs, scheduled/full/fallback trials, cap hits, exact root coverage, game wall and trace integrity. Resource ratios are valid only if collector and helper PID coverage both pass. No tuning or promotion follows from this small screen. Any collector/harness/source change after freeze requires an amendment and fresh seeds.

## Seed reservation and continuation

Seeds 20297196?20297197 are the proposed first fresh block; they remain unreserved until Tier 1 and source freeze pass. If implementation fails a correctness gate or cannot retain exact marginal/root coverage, record the failure and preserve the uniform parallel path. Do not consume seeds to diagnose an invalid candidate.
