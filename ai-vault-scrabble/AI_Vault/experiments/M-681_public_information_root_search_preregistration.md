# M681 preregistration: public-information root search

**Date:** 2026-11-16. **Primary family:** Search structure and endgame solving (streak 1 after the Belief-state streak of 2). **Secondary family:** Belief state, hidden-information modeling. **Class:** exact finite-horizon decision diagnostic; no competitive-strength or promotion claim. **Status:** preregistered; no M681 seeds or states consumed.

## Hypothesis and intervention

In reachable NWL23 positions with a nonempty bag of 1-3 tiles, an explicit public-information root policy will achieve higher expected final spread over a bounded two-own-decision horizon than a frozen top-static-equity root move followed by the same frozen GreedyAgent continuation.

The treatment enumerates the exact hidden opponent-rack/bag support from the acting player's public unseen multiset and known rack. At the first root, it must select one legal action shared by all hidden worlds. After the opponent's frozen GreedyAgent response and exact without-replacement chance draws, the treatment may choose a second action only as a function of the resulting public observation and the acting player's own rack. Hidden worlds with the same observable information state must share that second action. It maximizes expected terminal score spread under the exact world probabilities. The treatment is a root-search procedure, not a clairvoyant per-world selector.

The baseline chooses the legal top-static-equity root move using the actual acting rack and then uses the same deterministic GreedyAgent at the next own decision. Both policy values are evaluated with identical exact hidden-world priors, legal action generation, GreedyAgent opponent decisions, chance transitions, terminal spread utility, and horizon. A separate independent physical-tile-subset oracle recomputes the selected policy values. M675 demonstrated a local clairvoyance gap but did not test this practical search-versus-equity intervention; M681 tests whether the information-consistent search changes exact decision value relative to a practical move baseline.

## Predicted outcome and scope

On the heldout roots selected by public complexity before policy evaluation, predict a positive mean exact terminal-spread difference (treatment minus equity baseline) of at least **+1.0 point**, with at least **8 of 10** roots positive. Report all root values; this is a diagnostic advancement rule, not a population confidence claim. A single favorable mean or an action disagreement is not sufficient. The result cannot establish general playing strength because the local root cohort is small, the horizon is bounded, and the opponent is fixed.

## Cohort and blind selection

- Generate fresh legal NWL23 RandomAgent-vs-RandomAgent self-play games using seeds **6810201-6810240**. Seeds 6810201-6810220 are development; 6810221-6810240 are heldout. Retire every seed after one collection attempt.
- Collect at most the first eligible state/game where the acting player has a seven-tile rack, bag size 1-3, both racks are nonempty, and a complete legal public history and hidden-world support can be reconstructed. Store only public history/state, acting player's own rack, and public unseen multiset; never serialize the opponent rack or bag order.
- Determine root eligibility and rank by a frozen public-only complexity score (hidden-world count times legal root-play count). Freeze the eligible state list, split, ranking, and source hashes before any policy value is computed.
- Select the top **10** eligible roots per split by that score. Require at least 10 eligible heldout roots; otherwise stop as cohort-infeasible without exact policy-value computation on heldout. No thresholds or selected roots may be changed after seeing policy outcomes.

## Tier 1 correctness and independent oracle

Before state seeds are used, test: multiset hidden-world probabilities sum to one and match an independent physical tile-index subset enumeration; every generated action is legal and complete for the frozen NWL23 lexicon; observations partition worlds exactly by the acting player's public information and own rack; the first treatment action is identical across indistinguishable worlds; second actions are shared within each resulting information set; chance and refill conserve the 100-tile inventory and sample without replacement; both policy simulators agree on deterministic toy trees. The independent oracle must use a separately implemented physical-index subset traversal and explicit legal state transitions, not the primary posterior/search dynamic program. Any mismatch blocks cohort collection or heldout evaluation.

## Tier 2 exact search limits and split procedure

Every selected tree must enumerate complete legal action sets, exact chance, and every hidden world with its exact probability. No heuristic pruning or appended static leaf value is permitted. Use a 250,000 joint state/action expansion cap, 60-second per-policy/per-root cap, and 2GiB process-memory cap. Partial or timed-out trees are not exact and cannot enter the primary comparison.

Run development first. Freeze implementation, exact values, oracle comparison, and analysis before opening heldout policy values. Heldout exact values are computed once. If fewer than 8 of 10 heldout roots complete for both arms and oracle checks, classify the result infeasible; do not relax caps or replace roots.

## Primary metric, advancement, and falsification

Primary metric is the exact treatment-minus-baseline expected terminal spread, equally weighted across the 10 heldout roots. Report all individual root deltas, root action disagreement, hidden-world support, legal branching, repeated information-set counts, expansions, runtime, and oracle parity. Advancement requires >=8 complete oracle-verified heldout roots, mean delta >=+1.0, and at least 8/10 positive deltas. If integrity and completion pass but the mean is <=0 and at least 8/10 roots are nonpositive, classify evidence against this registered intervention on the selected domain. Other outcomes are inconclusive/infeasible. No p-value is claimed; roots were deliberately complexity-selected rather than sampled to estimate population strength.

The mechanism is falsified for the registered domain if the exact public-information treatment fails the above useful-effect gate under complete oracle parity, with the direction and root distribution determining evidence-against versus inconclusive classification. Oracle disagreement, incomplete action support, incorrect information grouping, or resource-cap failures are implementation/feasibility failures, not evidence against the hypothesis.

## Compute, integrity, and promotion limits

The two procedures have different computational work; M681 is a decision-quality diagnostic with explicit per-tree caps, not a compute-matched strength comparison. Keep treatment and baseline root/action semantics frozen. Do not use M680's partial labeled stream, any M642/M676 rack labels, M675 roots/values, or other heldout outcomes. M680's helper failure motivates using local self-play only; it does not authorize changing a Macondo opponent or reusing M680 records. No production/default/champion/EX-182 integration follows. Any strength claim needs a fresh competitive panel with fair compute and the official ladder promotion gates.

## Divergent perspectives and source transfer

- **First principles:** the legal action is a function of observations, not hidden rack worlds. Exact support lets the root maximize expected bounded utility while respecting that constraint; the key value is the decision gain over a practical equity baseline.
- **Adversarial critic:** a two-decision GreedyAgent tree can favor the treatment because it has more computation and a narrow opponent model. Complexity-selected roots inflate effects. Results must stay diagnostic and report per-root heterogeneity.
- **Cross-domain transfer:** information-set MCTS research formalizes strategy fusion as choosing different actions in indistinguishable states. M681 uses exact enumeration rather than importing ISMCTS, and tests a concrete legal Scrabble action policy.
- **Experimental scientist:** fresh seed-level dev/heldout separation, public-only ranking, hard exact caps, and a disjoint physical-subset oracle can distinguish a policy effect from hidden-state leakage or search implementation errors.
- **Performance engineer:** exact low-bag support is at most a modest multiset partition set, but full legal action branching may dominate. Measure worlds, branching, expansions, and memory; infeasibility is informative and does not justify relaxing caps.

Sources: Cowling, Powley & Whitehouse, *Information Set Monte Carlo Tree Search* (2012), https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf; OpenSpiel's imperfect-information game concepts, https://openspiel.readthedocs.io/en/latest/intro.html. These sources motivate information-set constraints only; their algorithms and empirical results do not establish M681. No external code is copied.

## Reproduction

After focused correctness tests pass, implement a separate state collector and exact policy runner; freeze source, native extension, lexicon, deterministic seed schedule, and oracle before consuming 6810201-6810240. Keep development and heldout artifacts separate. Preserve all roots, no-op/infeasible outcomes, and oracle traces. This preregistration is the active continuation point; do not use M680's sealed partial data.
