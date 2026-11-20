# M745 preregistration: restricted-sequence double-oracle feasibility

**Date:** 2026-11-20. **Primary family:** Search structure and endgame solving (streak 2 if substantive result). **Secondary:** runtime and correctness infrastructure. **Study class:** synthetic algorithm-mechanism feasibility; no playing-strength claim.

## Question and hypothesis

Can restricted-sequence double-oracle solving preserve the exact value of small perfect-recall, two-player zero-sum imperfect-information games while reducing total expanded game edges on sparse-support games relative to full sequence-form compilation?

**Hypothesis:** Starting with one legal action per information set, repeatedly solving the restricted sequence-form game and adding valid best-response sequences will reach the full-game value within `1e-8`; on the registered sparse-support stratum it will use fewer total game-edge expansions and a smaller restricted LP than full compilation. Dense-support controls may show no gain; they must remain within hard caps and expose the failure mode.

This tests RS-DO, not Scrabble strength or M742's original strategic hypothesis. It does not assume M742's timeout came from the LP. No M742/M744 fixture or old experiment outcomes are used as test data.

## Treatment and baseline

- **Baseline:** Existing M742 `compile_game` plus `_maximin` on each generated complete extensive-form tree; record exact value, terminal/edge traversals, sequence counts, payoff matrix dimensions/nonzeros, and wall time.
- **Treatment:** New M745 restricted-sequence solver. Initialize at least one legal action per information set using a deterministic seed-independent action rule. Construct only currently restricted sequence-form rows/columns/payoff coefficients; solve the restricted game; calculate exact full-game best responses against the opponent realization plan; add all sequences required to maintain a valid restricted game; repeat until exploitability gap <= `1e-8`.
- Tie-breaking is lexicographic by stable action identifier. Duplicate sequence additions are forbidden. The solver must detect no-progress before claiming convergence.
- The full best-response oracle may traverse the complete tree. Its work counts fully in treatment expansions; no cost is hidden or excluded.

## Tier 1 correctness design

Generate 120 deterministic perfect-recall trees using PCG64 seed `74501`: 60 sparse-equilibrium-support and 60 dense/noisy-support cases. Depth 2-4, branching 2-3, chance branching 2-3, no more than 243 terminal paths/case, identical legal action sets within each information set, and zero-sum terminal payoff in [-10,10]. The registered generator creates two-player hidden-state splits with repeated information sets. Independent validity checks will verify perfect recall, action consistency, chance normalization, and terminal finiteness.

For every tree, compare RS-DO's value against independently invoked full M742 sequence-form value and its exploitability against independent best-response calculations. Required value/gap tolerance: `1e-8`. Require legal sequence closure, monotone restricted support, deterministic repeated output, no information leakage, and no duplicate additions. Fail closed on any mismatch, cycle, nonfinite result, or hard cap.

## Primary outcomes and decision criteria

Primary feasibility measures are total edge expansions (including all treatment best-response traversals) and peak restricted payoff-matrix dimensions. Analyze sparse and dense strata separately. The mechanism passes only if:

1. All 120 exact values and exploitability gaps meet `1e-8` parity.
2. Median treatment-to-baseline edge-expansion ratio is `< 1.0` on the 60 sparse-support cases.
3. Median treatment restricted-matrix entry count is `< 0.75` of the full matrix on sparse-support cases.
4. No case exceeds 10,000,000 edge visits, 20 seconds wall time, or 1 GiB peak RSS.

Report all per-case values, work counts, and failures; no selective exclusions. Dense-stratum results are diagnostic and cannot substitute for sparse-stratum gates. Passing permits a separately preregistered fresh Scrabble fixture feasibility study. It does not permit seed reservation, strength inference, or promotion.

## Falsification and diagnosis

- **Implementation/correctness failure:** value, exploitability, information partition, or legal support mismatch.
- **Mechanism falsification on registered family:** exact parity passes but sparse-stratum edge-expansion or LP-size gate fails.
- **Budget failure:** cap hit; retire this generated suite and do not regenerate until a new preregistration explains the mechanism change.
- **Insufficient diversity:** fewer than 50 valid cases in either stratum makes the study incomplete, not a pass; do not loosen generator bounds after observing outcomes.

If LP entries fall but edge expansions do not, conclude restricted solving reduces LP size but does not resolve tree traversal cost; do not proceed to Scrabble feasibility. If exact parity fails, stop before any Scrabble fixture. A passing result is a narrow mechanism finding and requires fresh legal Scrabble feasibility followed by independent competitive-strength preregistration.

## Resources, provenance, and authority

No Macondo seeds or Scrabble fixture seeds are reserved or used for Tier 1. No outcomes from M742, M744, M673, M675, or M718 are reused. No threshold, champion, production default, EX-182 court, ladder configuration, or benchmark definition changes. Execution is one process, with 20s per-case timeout and 10-minute total wall cap; no background workers.

External source mechanism and limitations are recorded in `M-745_post_disposition_three_family_slate.md`. M745 uses no copied source code. Reproduction command and exact implementation hashes will be frozen before Tier 1 in `M-745_implementation_freeze.json`. Amendment 01 records one unseeded development smoke that occurred before the freeze; its non-reproducible fixture and outcome are retired, and no registered PCG64 case has been evaluated.
