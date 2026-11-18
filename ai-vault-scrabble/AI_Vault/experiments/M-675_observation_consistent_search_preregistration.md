# M675 preregistration: exact observation-consistency feasibility

**Date:** 2026-11-16. **Primary family:** Search structure and endgame solving (streak 1). **Secondary:** Belief-state and hidden-information modeling. **Stage:** diagnostic mechanism/feasibility; no competitive-strength or promotion claim.

## Question and mechanism

Can a tiny reachable NWL23 Scrabble position with a nonempty bag expose a decision/value gap between clairvoyant determinization and a policy constrained to act identically in states that the player cannot distinguish?

For each public root, enumerate the exact hidden-world support consistent with the acting player's rack, public board/history, unseen tile multiset, and bag count. A world consists of an opponent rack and bag multiset; its probability is the exact multivariate-hypergeometric probability. At each root-player decision, group worlds by the acting player's full information state (public history plus own rack). Every group must select one legal action shared across its worlds. Opponent decisions may condition on their own rack. Chance draws branch without replacement. Compare this constrained policy value with the clairvoyant upper bound that permits the root player to choose separately in each hidden world. Both use identical legal action generation, public observations, chance weights, and terminal spread utility. The gap is a bound on determinization's information advantage, not a playing-strength estimate.

Transfer: Cowling, Powley & Whitehouse's ISMCTS identifies strategy fusion as assigning different actions to states within one information set. M675 tests the underlying observability constraint with an exact tiny Scrabble tree; it does not assume that ISMCTS's sampling method transfers to Scrabble or copy its code. Sources: https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf and https://openspiel.readthedocs.io/en/latest/intro.html.

## Preliminary feasibility evidence, before this preregistration

A local state-generation probe (not a strength experiment) ran three random-vs-random NWL23 self-play games, seeds 6750011-6750013, in 8.7 seconds. All reached bag size 1 or 2 with both racks at seven tiles. Thus root unseen support was 8 tiles at bag=1 (at most 8 distinct rack/bag partitions) and 9 tiles at bag=2 (at most 36); repeated tile identities reduce the number of distinct worlds. No hidden-rack utilities, move comparisons, or strength outcomes were inspected. Retire these probe seeds. An earlier instrumentation attempt failed before producing usable output; its seeds are also retired. This small probe establishes only plausible support size, not exact-search feasibility or a fusion counterexample.

## Candidate slate and scope selection

The post-M674 slate compared Search structure (selected), Belief state, and Evaluation. This preregistration tests only the selected Search-structure mechanism. The registered initial scope is an exact finite horizon ending after two root-player decisions, with intervening opponent response and chance draws. Use complete legal actions at each searched node; do not apply heuristic candidate pruning. Terminal utility is actual current score spread after the bounded sequence, with no appended learned/equity value. State selection and eligibility are determined without comparing the two policy values.

## Cohort, splits, and freeze

Use fresh deterministic local self-play state-generator seeds 6750201-6750240, with the same frozen random legal-play policy for both seats. The collector records every nonterminal public decision where bag count is 1-3, both racks are nonempty, and the complete state passes tile, board, and legal-history checks. Split by seed before any exact policy values: seeds 6750201-6750220 development, 6750221-6750240 heldout. Freeze code, lexicon hash, seed schedule, raw states, and public eligibility before solving development. Heldout policy values remain sealed until the development implementation and analysis are frozen. Retire all seeds regardless of eligibility. These are diagnostic state-generation seeds, not Macondo competitive-panel seeds.

## Feasibility and analysis gates

1. **Legal-state gate:** replay each selected state from its serialized legal game history or verify an independently generated state hash; check all 100 tiles/two blanks, board word legality, turn/score/rack/bag parity, and exact root legal moves.
2. **Belief gate:** independently enumerate each hidden rack/bag partition and exact probability; total probability must equal one, and support must match a second implementation using combinatorial counts.
3. **Tree gate:** exact complete legal action enumeration through the registered two root decisions, explicit chance without replacement, and information-state grouping. A separate disjoint oracle recomputes selected tiny trees. Set hard limits of 250,000 joint state/action expansions per fixture, 60 seconds/fixture, and 2 GiB process memory. No partial tree may be reported as exact.
4. **Minimum informative coverage:** at least 3 eligible heldout roots, each with at least 2 hidden worlds and 2 legal root actions, and at least one repeated root-player information set containing multiple hidden worlds. Otherwise classify as feasibility-inconclusive; do not relax thresholds or inspect policy-value outcomes to select fixtures.
5. If exact trees complete, primary diagnostic is clairvoyant value minus observation-consistent value in spread points, paired by root and evaluated on the heldout split. Report each root exactly; no p-value, pooled strength claim, or promotion gate applies. A positive gap demonstrates only the mechanism on the tested trees. Zero gap does not falsify strategy fusion generally.

## Falsification, failure labels, and stop rules

- The registered mechanism is locally falsified only if eligible heldout trees complete exactly, the two independently verified solvers agree, and clairvoyant and observation-consistent root values/actions coincide on every heldout root.
- Infeasible legal-state coverage, excessive support/tree width, timeout, memory cap, or oracle disagreement is a feasibility/implementation failure, not a negative result. Preserve artifacts and diagnose the limiting factor; do not relax the registered thresholds after seeing outcomes.
- If the ordinary determinization baseline is accidentally given observations it cannot access, or the constrained solver groups states incorrectly, the comparison is invalid and must be repaired under a new preregistration and fresh seeds.
- No candidate from this diagnostic may be integrated into production or described as stronger. Any later playing-strength claim requires a separately preregistered, compute-matched competitive evaluation and repository promotion gates.

## Quality-diversity record and provenance

Behavioral descriptors: hidden-world support size; repeated information-set count; legal-action branching by ply; clairvoyant/constrained gap; exact expansions and runtime. Preserve zero-gap, positive-gap, and high-cost roots as distinct stepping stones. Primary family streak advances from M674 Compute allocation (1) to M675 Search structure (1). Prior evidence not reused: M618's tested empty-bag path had no fusion; M670's broader exact-oracle overlap was infeasible. No source code copied from cited projects.

## Next action

Implement a deterministic state-collection/eligibility probe and exact hidden-world partition counter; run focused correctness checks, freeze sources before consuming the fresh local seed block, and first assess the registered expansion/time/memory gates on development only. Do not begin a Macondo strength panel.
