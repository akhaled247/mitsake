# M-382 — same-state search-cost decomposition

## Question and hypothesis

M-381's across-panel search-plus-root-generation time ratio was 1.408, while the paired arms reached different board trajectories. The largest unresolved confound is that root-generation cost depends on the position. M-382 measures search stages on identical held states so position complexity cannot differ between allocator arms.

**H1:** On the same legal states, root-generation time is allocator-independent within measurement noise, while depth-2 rollout time increases with requested candidate-world calls (96 versus 144). If so, M-381's aggregate compute mismatch was driven substantially by policy-dependent state composition and/or its cap behavior, and future compute matching must account for mandatory state-dependent root-generation work.

This is a timing/mechanism diagnostic only. It has no playing-strength endpoint. No moves, values, match spreads, or win outcomes are analyzed or used for tuning.

## Frozen states and privacy

Use the M-381 **control** trace only as a development position source. From its M-310-passing search-seat turns, deterministically take the first two unique states per seed in seed order with bag count at least 21, a seven-tile acting rack, and a reconstructible legal public tile multiset, stopping at 10 states. A state key is `(board_before, acting_rack_before, bag_count_before, scores_before, player, search_seat)`. Reconstruct `PublicView` from the board, Mitsake's own recorded rack, public scores, bag count, and the public unseen multiset. Do not load or infer Macondo's hidden rack or future bag order. The source trace SHA-256 is frozen before the diagnostic.

These M-381 states are permitted only for development timing. Exclude M-381 spread outcomes, treatment trace, and selected-move identities. Do not use this cohort for a strength claim or move-value calibration. If fewer than 10 states meet the frozen filter, use all eligible states and report the count; do not alter the filter.

## Treatments and budget

On each exact same state compare three arms:

1. `uniform_fixed12`, 8 trials/root (96 evaluations).
2. `paired_sequential_halving`, 8 trials (96 evaluations).
3. `paired_sequential_halving`, 12 trials (144 evaluations).

All use depth 2, 6,000 ms cap, stable top-12 `equity_score_union`, NWL23, uniform unseen-rack model, max-score reply, spread objective, legacy transition/utility, exact endgame threshold 6, and serial execution. Give all arms the same deterministic RNG seed per state/repetition. Verify identical root IDs within each state. No production default changes.

Warm each arm once on the first state and exclude warm-up. Then use three timed repetitions per state/arm, with arm order cyclically rotated by `(state_index + repetition) mod 3`. Record only root-generation ms, depth-2 rollout ms, total decision ms, requested/completed/fallback calls, cap status, and root ID equality. Do not record or analyze the chosen move or its value.

Primary measures are within-state median root-generation time by arm and paired per-state median rollout-time ratios (paired96/uniform96; paired144/uniform96). Report all 10 state-level values and an across-state median with a percentile bootstrap interval (10,000 resamples, seed 3820001) as descriptive mechanism estimates, not a strength interval. If any call caps, report it and do not interpret the affected timing as a complete-work cost.

## Falsification and interpretation

The position-cost explanation is supported only if exact root IDs match and the paired96 root-generation ratio is near one while M-381-like between-state variation is larger than the within-state allocator difference. H1 is weakened if same-state root generation systematically differs by allocator, or if repeated-run noise is comparable to the measured 1.408 aggregate ratio. If 144-call rollout cost frequently hits the cap, abandon fixed 144 allocation and investigate adaptive deadline-aware budgeting before any strength test.

This experiment does not establish that any allocator is stronger, nor validate elapsed-compute parity in competitive matches. Any subsequent strength evaluation requires its own preregistration and fresh seeds starting at `20266819`.

## Execution integrity

Run the M-310 source audit before extracting states. Freeze the trace, state-selection script, diagnostic script, analyzer, Rust extension, lexicon, and protocol hashes before timing. Validate the unseen tile count for every reconstructed state and compare exact root identities across arms. Preserve all per-run timing records, including caps or errors. No seed block is allocated because M-382 uses a fixed, already collected diagnostic trace and no new games.
