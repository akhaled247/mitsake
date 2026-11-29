# M801 preregistration: exact aggregation of exchangeable PEG1 final draws

**Status:** hypothesis registered before implementation or new position generation. Local correctness/mechanism experiment only; no match seeds or strength claim.

**Prospective amendment 01 (before M801 implementation/data):** M800 showed that the existing four-finalist evaluator completes at most 6/32 physical-world evaluations under the frozen 6s cap. Requiring six fully completed four-finalist world sets would make this exact-branch-reduction pilot non-informative on that budget. The evaluation is therefore a same-cap throughput diagnostic with exact per-candidate parity enforced in Tier 1; it does not relax correctness or imply strength. No M801 results or positions had been observed when this amendment was made.

## Evidence motivating the hypothesis

M800's seven fixed one-bag states each had eight physical unseen tile instances, but their unseen multisets contained only 4-7 distinct faces (39 unique outcomes among 56 physical outcomes). The old cohort is descriptive motivation only and is retired; no M801 candidate will be selected from it. Source inspection found PEG1 constructs `pool` by repeating each tile token according to multiplicity and then evaluates every `draw_index` independently. The successor rack/bag state depends on face, not physical-copy identity.

## Hypothesis and causal mechanism

**H-M801 (exact chance-state reduction):** For a one-tile bag and fixed root candidate, all physical copies of the same unseen face create identical successor states. Group equal faces, evaluate each distinct successor once, and multiply its value by that face's multiplicity. The weighted expectation and root action must remain exactly equal to physical-instance expansion; recursive search work should fall by eliminating redundant identical PEG subtrees.

This is a structural symmetry reduction, not a heuristic, approximate abstraction, or parameter sweep. It is distinct from M797-M800's transposition-table policy: M801 skips duplicate chance branches before search rather than relying on a later cache hit.

## Frozen experimental design

1. Add an opt-in grouped-world route; leave physical expansion selectable as the frozen control. No default or champion change.
2. Tier 1: a native deterministic test with duplicate regular tiles and a blank compares exact expected values for every candidate under physical expansion and grouped weighted expansion; also test all-distinct tiles, multiplicity accounting, legal application and tile conservation. A parity failure stops the experiment.
3. Tier 2: capture eight fresh legal NWL23 one-bag positions using the M799 sustained legal one-tile generator and local seeds 8010001-8010008. Freeze all positions before any search, and report physical count, unique-face count, multiplicity, and `unique/physical` ratio. No outcome-based filtering.
4. Run paired control/treatment decisions on each frozen state with 12 candidates, 64 trials, `equity_score_union`, depth two, PEG iterative-TT on, cross-world sharing off in both arms, equal seed per pair, alternating order, and 6,000ms cap. Control uses physical expansion; treatment uses grouped weighted expansion. No more than 16 decisions; no official seeds or Macondo.

## Metrics and decision criteria

Record parity fixture values, source/native hashes, position seed, physical and unique worlds, finalists, completed physical and grouped evaluations, recursive nodes, cap/fallback, wall and process CPU, root action, legality, and tile invariants.

- **Correctness gate:** exact per-candidate value equality in all Tier-1 fixtures, and weighted completed-world counts may never exceed the physical total.
- **Mechanism gate:** at least six of eight states have duplicate faces; the finalist support (rank IDs and count) must match within each pair. On at least six states treatment must complete at least 25% more physical-equivalent finalist/world mass than control under equal cap. Median paired ratio of `completed physical-equivalent world mass / recursive node` (treatment divided by control) must be at least 1.25. Root actions are recorded and must match whenever both arms complete all four finalists over all physical worlds; incomplete fallback action matches are descriptive only. This is a computation-throughput claim, not a move-strength claim.
- A cap/incomplete pair is not a strength result. A mismatch with complete arms or any weighted-value discrepancy falsifies correctness and stops. Low duplicate prevalence or savings below the registered thresholds rejects practical value for this state band; no tuning on these positions.

## Resource, contamination, and provenance rules

At most eight 600-second-bounded generation games and sixteen 6,000ms search calls. Freeze source and the full cohort before search. Use only Mitsake source and NWL23. No rerun, seed replacement, official seed reservation, score analysis, strength claim, production default change, or Macondo invocation. M800 states are retired. This local intervention distribution is diagnostic, not representative of ordinary play.

## Reproduction

The runner, exact preflight command, source freeze, seed ledger, and outcomes will be recorded in the M801 disposition. The source-transfer note is `AI_Vault/references/peg1_exchangeable_draw_aggregation_2026-11-22.md`.
