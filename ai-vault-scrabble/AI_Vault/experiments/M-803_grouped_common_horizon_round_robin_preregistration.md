# M803 preregistration: weighted duplicate-face tasks in common-horizon PEG search

**Status:** registered before M803 implementation and fresh position collection. Local correctness/feasibility only; no strength claim.

## Evidence and recombination

M801 verified exact multiplicity weighting but the world-major integration produced no extra completed mass because duplicate faces were reached only after expensive per-world search. M802's common-horizon scheduler returned a complete depth-one value vector over all four finalists and all eight physical draw outcomes in 5/8 positions, missing its 6/8 gate by one. Its tasks were physical-instance expanded. Recombine the two verified mechanisms: group identical tile faces before scheduling, preserving multiplicity in chance expectation and completion accounting.

## Hypothesis

**H-M803 (exact chance quotient × anytime scheduling):** Under a fixed six-second decision cap, a common-horizon round-robin across finalists and unique unseen faces, weighting each exact value by its physical multiplicity, will complete depth one for all finalists/world mass in at least 6/8 fresh one-bag states and outperform the same common-horizon scheduler with physical-copy tasks. All root candidates must share one completed depth and one complete chance-distribution horizon.

## Frozen arms and procedure

1. Control uses M802 common-horizon round-robin with one task per physical unseen tile instance.
2. Treatment uses the same round-robin schedule but groups identical unseen `Tile` faces per candidate. A face with count `m` contributes `m * value` to the candidate total and `m` to completed physical-world mass after its task finishes.
3. Both use 12 candidates, 64 trials, `equity_score_union`, depth three, iterative TT within each task only, cross-world TT sharing off, same paired seed, alternating order, and 6,000ms decision cap.
4. Tier 1 native parity: compare grouped and physical round-robin expected values at completed depths 1-3 for every candidate in fixtures with duplicate regular faces, duplicate blanks if representable in unseen state, mixed duplicates plus blank, and all-distinct faces. Deterministically interrupt after completed horizon one and verify the exact same vector and no partial round. Any failure stops before data.
5. Tier 2: capture eight fresh legal NWL23 one-bag positions with the sustained legal single-tile policy, local seeds 8030001-8030008. Freeze all before search; no selection or replacement.

## Metrics and gates

Record candidate support, unique task count, physical-equivalent mass, common completed depth, full candidate/world coverage, nodes, cap/fallback, time, action, legality, tile invariants, exact parity and environment/source hashes.

- Tier 1 exact candidate-value equality and correct multiplicity accounting are hard correctness gates.
- Treatment must complete common depth one across all four finalists and all physical unseen mass in at least 6/8 states.
- Treatment must complete at least 25% more physical-equivalent finalist/world mass than control on at least six paired states under equal cap; candidate support must match in at least six pairs.
- If both arms complete depth three, full candidate values and actions must match exactly. Incomplete or different-horizon actions are descriptive only.
- Any mixed-depth vector, incomplete-world weighted mean, tile/legality/source defect, or runtime-environment mismatch stops. A pass only authorizes a separate competitive development screen; no strength inference.

## Resource and contamination limits

Eight generator games (600s cap), at most sixteen 6,000ms decisions, no Macondo or official seeds, no reruns/replacements, no outcome selection, no production-default/champion change. M797-M802 cohorts remain retired. Use only Mitsake and NWL23. This is a diagnostic intervention distribution, not representative competitive evidence.

## Reproduction

The M803 runner, exact preflight, source/position freeze and results will be recorded in its disposition. Relevant antecedents: M801 exact aggregation and M802 common-horizon round-robin dispositions.
