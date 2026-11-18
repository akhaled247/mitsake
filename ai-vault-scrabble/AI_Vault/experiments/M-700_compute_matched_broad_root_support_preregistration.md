# M700 preregistration: broader root action support under a fixed rollout budget

**Date:** 2026-11-17. **Primary family:** Root candidate generation and action support (streak 1 after changing from M698-M699 Search). **Status:** preregistered; no implementation freeze or seed use yet.

## Hypothesis and mechanism

The guarded champion evaluates only six equity-ranked actions with four depth-2 trials each. This can exclude high-immediate-score actions with strategically useful board effects before rollout evaluation. Expanding support to the existing `equity4_score8` portfolio (top four static-equity and top eight immediate-score actions, deduplicated) while allocating two trials per candidate should improve the quality of selected root actions under a nominal budget of 24 candidate-trial evaluations.

This tests whether candidate support is a limiting factor at a fixed rollout count. It does not assume the broader pool is better: halving trials per action may increase ranking noise, and the score-ranked portfolio may admit strategically poor plays.

## Frozen arms

- **Control:** guarded legacy Rust SearchAgent, NWL23, depth 2, `candidate_pool=equity`, `candidates=6`, `trials=16`, `reply_eval=max_score`, spread objective, legacy transition/utility, uniform rack sampling, exact endgame enabled at the existing threshold, flat clock, no extra search features.
- **Treatment:** identical settings except `candidate_pool=equity4_score8_fill12`, `candidates=12`, `trials=2`. This pool keeps the top four equity and top eight immediate-score actions, deduplicates, then fills remaining slots to 12 with the next equity-ranked legal actions. The pool correction is frozen in amendment 01. The compute-matched comparison and work gates are amended in amendment 02.
- Control and treatment deliberately use different rollout counts (96 versus 24 nominal root candidate-trial evaluations) because the local pre-data pilots found that their wall cost per call differed substantially. The scientific contrast is broader action support with fewer samples per action versus narrow support with more samples per action at approximately matched observed decision compute. Preserve per-decision candidate counts, completed full/fallback trials, cap hits, and elapsed time. Compute-parity requirements are those in amendment 02; a positive observed mean without passing those gates is not a compute-matched improvement claim.
- Exact endgame decisions bypass or alter rollout counts as in the current engine. Report these separately and use paired game outcomes as the primary strength endpoint.

## Evaluation

Exploratory, seat-balanced paired Macondo panels: 40 games per opponent (20 common seeds, each played twice with Mitsake seats reversed), against NWL23 Macondo v0.13.9 `macondo-hasty` and `macondo-simming`. The two arms use the same seed/seat schedule within each opponent. Each seed is used once per arm and opponent; no seed is reused across opponent blocks. Proposed fresh blocks after source freeze: HASTY 20296458-20296477; SIMMING 20296478-20296497. Validate against the seed guard and forbidden ledger before reservation.

Primary metric: paired treatment-minus-control score spread from the paired games, with a 95% paired game-seed bootstrap interval computed separately by opponent and equally weighted across the two opponent strata. Also report W/D/L, game-level distributions, candidate count/overlap, rollout counts, cap/deadline behavior, and wall time. A positive mean alone is not an improvement claim. Advancement requires both opponent-stratum intervals to exclude zero in the positive direction, compute parity above, integrity pass, and the repository's official gate if any promotion is proposed. This is exploratory evidence and cannot change defaults, champion, or EX-182.

## Protocol and falsification

Before any seed use: implement/verify only the isolated treatment pool selection if needed, add parity tests for action identity/ranking in Python and Rust, run focused tests and compile/build the native extension, validate panel CLI/configuration, inspect Macondo binary/version and NWL23 lexicon hashes, freeze all source/runtime inputs and exact commands, then reserve the listed seed blocks in the benchmark ledger. Run one fixed paired panel under a 3,600-second combined wall cap; no replacement seeds. Use separate per-arm output paths and preserve raw game logs, turn diagnostics, manifests, aggregate JSON, and result memo.

The mechanism is falsified for this court if integrity passes and compute parity passes but the preregistered evidence-against interval is wholly below zero. A nonpositive or zero-crossing interval is inconclusive unless the registered evidence-against criterion applies. Invalid moves, seed/seat mismatch, hidden-rack leakage, differential cap/deadline behavior, compute mismatch, or incomplete panel invalidate strength inference. Do not tune from these games or open any held-out/promotion block conditionally.

## External mechanism transfer

Progressive widening work in Monte Carlo tree search identifies the general finite-action problem: overly broad action spaces reduce evaluation depth, while a fixed domain-informed discrete candidate set can discard useful actions. The IJCAI 2016 study on continuous-action MCTS compares candidate discretization with progressive widening; the small transferable point is to treat root support breadth and per-action sampling as a coupled, budgeted design choice. M700 tests a fixed Scrabble-specific score/equity portfolio, not progressive widening, and makes no claim that the source paper's continuous-action results transfer directly. Source: `https://ijcai.org/proceedings/2016/104` (IJCAI 2016 proceedings; source inspected 2026-11-17). No source code is copied.

## Discovery evidence and limits

M699's fresh public development cohort contained 25-199 legal plays in its six selected states; this motivates measuring support breadth but is not strength evidence and its roots are not reused. M689 demonstrated native top-four/top-eight candidate-value parity, while its separate runtime gate failed. No external implementation is copied. M700 is a new substantive Root candidate support experiment chosen by the required three-family slate; M698/M699 roots, outcomes, and local seed frames are excluded.
