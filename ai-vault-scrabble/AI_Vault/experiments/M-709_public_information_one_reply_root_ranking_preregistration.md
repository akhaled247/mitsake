# M709 preregistration: public-information one-reply root ranking

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 1 after the Belief streak of 2). **Secondary:** hidden-information modeling and opponent reply policy. **Class:** exact bounded decision diagnostic; no competitive-strength or promotion claim.

## Divergent diagnosis

- **First principles:** a root action must be selected from the player's public information and own rack. With bag size 1-3, the exact opponent-rack support is finite and often small. The immediate cost of a move includes the best legal reply available to the hidden opponent rack.
- **Adversarial critic:** assuming an opponent always chooses its maximum immediate score can overstate threat and mis-rank moves; the diagnostic will not claim strength against Macondo. The one-reply objective omits future own actions and opponent policy uncertainty.
- **Cross-domain transfer:** M675's exact information-set constraint identifies the strategy-fusion issue, while information-set game search formalizes that one root action must be shared across indistinguishable hidden worlds. M709 applies only the observability constraint to a bounded one-reply Scrabble value; no third-party code is copied.
- **Algorithm proposal:** for every legal root action, compute its immediate score minus the exact expected maximum immediate opponent reply score over the public hidden-rack distribution. Recommend the single root action with highest value. This is a response-aware ranking, not a recursively searched policy.
- **Experimental scientist:** compare every recommendation with a disjoint physical-tile-index oracle and report per-root gain over the frozen static-equity action; freeze legal roots and split before values.
- **Performance engineer:** runtime scales roughly with root actions × hidden rack worlds × legal replies. Record each factor and enforce per-root hard caps; do not repeat M681's full second-own-decision tree.

## Hypothesis and exact objective

On fresh legal public states with bag size 1-3, the one-reply root ranker will identify a common legal root action with strictly higher expected one-response score spread than the frozen static-equity root action on at least 3 of 5 heldout roots, with mean gain at least +1.0 spread point.

For public state `s`, legal root action `a`, and hidden opponent rack `r` drawn from the exact multivariate-hypergeometric marginal over `s.unseen`, define:

`V(a) = current_spread(s) + score(a) - E_r[max_{b in legal_replies(board_after_a, r)} score(b)]`.

If there is no legal reply, its score is zero. The root recommendation maximizes `V(a)` over the complete legal root action set. The baseline is the action selected by the frozen current static-equity ranking. No hidden rack may choose the root action; only the expected value is marginalized. The metric ends after this one opponent reply and does not append spread adjustments, leaf equity, own draw utility, or another future decision.

This deliberately simple objective isolates response-aware root ranking. It does not approximate full-game optimality, opponent choice probability, nor terminal match winning probability.

## Cohort, split, and blinding

Generate fresh local NWL23 RandomAgent-vs-RandomAgent games with seeds **7090201-7090240**, using fixed random legal-play agents and one first-eligible root/game with bag size 1-3, a seven-tile acting rack, at least two legal root actions, and nonempty opponent rack. Store public history, acting rack, public unseen multiset, and board only; never serialize opponent rack or bag order. Retire the full frame after one collection attempt.

Split by source seed before policy evaluation: 7090201-7090220 development and 7090221-7090240 heldout. Rank eligible roots using public-only `hidden_world_count × legal_root_action_count`; freeze the first five lowest-complexity eligible roots per split, with at least five required in each. If either split lacks five, stop as cohort-infeasible. The deliberately low-complexity slice tests feasibility first and is not population-representative.

M675 and M681 roots, values, labels, and source seeds are excluded from selection, tuning, implementation, and scoring. M708/M707 contain no playing outcomes and are not inputs.

## Correctness and resource gates

**Tier1 before any cohort seeds:**

1. On hand-built tiny positions, legal root/reply action sets match the independent move oracle; every move is legal and scores identically under the NWL23 rules.
2. Hidden rack probabilities sum to one and match a separately implemented physical-tile-index subset enumerator, including duplicate letters and blanks.
3. For every root action, the primary expected maximum reply score matches the disjoint physical-index oracle within `1e-12`; every recommendation is one common legal action and equals the independent argmax under deterministic tie-breaking.
4. Exact inventory, public unseen, score, bag, rack-size, and replay invariants hold after root and reply. Pass, exchange, and no-reply cases are explicit fixtures.

**Tier2:** complete all five selected development roots under 20 seconds/root and 100,000 root-action × world-reply expansions/root; preserve incremental counters. No heldout values may be computed unless all five development roots complete and the source/analysis freeze passes. A timeout or oracle disagreement blocks heldout evaluation.

If Tier2 passes, compute the five heldout roots once under the same caps and independent oracle. Report each root's treatment-minus-static-equity value, action agreement, world count, root branching, reply branching, expansions, and time. Advancement of this diagnostic requires at least 4/5 oracle-verified heldout roots, mean gain >=+1.0, and at least 3/5 positive. Report development descriptively and heldout as the primary test. Since there are only five heldout roots, no population strength inference or p-value is claimed. A later competitive-strength test requires a separate fresh Macondo panel on EX-182 with matched compute.

## Falsification and classification

- Oracle disagreement or invalid action/support: implementation failure; do not inspect heldout.
- Development cap failure: feasibility failure; do not loosen limits or select easier roots after values.
- If heldout completes with oracle parity and every root gain is <=0, evidence against this one-reply ranking mechanism on the registered low-complexity domain.
- Positive local gains support only the stated bounded objective; they do not establish better play against credible opponents.

## Compute, provenance, and promotion

The physical-index oracle is independent of the primary multiset-world enumerator but shares the repository's rules and move generator; this limitation must remain in the report. Candidate and baseline use the same complete root and reply supports. This diagnostic is not compute-matched to an engine-strength panel. No production/default/champion/EX-182 change follows. All M709 local seeds are unreserved until Tier1 and source freeze pass. Next fresh Macondo seed remains 20296618.

## External source and transfer

Cowling, Powley & Whitehouse, *Information Set Monte Carlo Tree Search* (2012), https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf, formalizes information-set action consistency and strategy fusion. M709 transfers the action-sharing constraint to an exact finite rack distribution; it does not copy ISMCTS or assume its playing results transfer. M675's OpenSpiel references are background only. No third-party implementation code is copied.
