# M839 preregistration: Scrabble second-decision information-set feasibility

**Date:** 2026-11-22. **Primary family:** Search structure and imperfect-information planning (consecutive family count advances to 2). **Secondary:** Belief-state/world enumeration; correctness/runtime instrumentation. **Status:** registered before implementation, source capture, position generation, or outcome collection.

## Hypothesis and scope

On a fresh legal nonterminal NWL23 position with a small nonempty bag, the existing public-observation MCTS interface can represent a bounded two-own-decision Scrabble tree so that physically distinct hidden assignments that induce the same acting-player observation share one information node and identical legal support, while distinct observations remain separate. Exact rational action values computed by direct physical-instance enumeration will agree with a separately implemented observation-grouped oracle.

This addresses the seam not covered by M683's root-only hidden-world key test: the root acts, draws from the hidden bag, observes an opponent action, then acts again. It is a correctness/feasibility diagnostic only. It does not test MCTS convergence, opponent-policy quality, move strength, or general play.

## Frozen position acquisition

- Use the local NWL23 lexicon only. No network, cloud transfer, Macondo process, official/competitive seed, or tournament data.
- Scan source-game seeds **8391001-8391010** in ascending order, stopping at the first eligible state. For each seed, start a normal `Game.new` and let two seeded `RandomAgent`s play legally; select the first state satisfying all criteria below. Agent seeds are `source_seed+100` and `source_seed+200`.
- Eligibility: nonterminal; bag count exactly 3; both racks contain 7 tiles; public unseen multiset has 10 tiles; at least two legal root plays consume one or two tiles; after each eligible root play the actor draws fewer than all three bag tiles; opponent has at least one legal play. Persist only the selected public state, its legal action identities, aggregate tile counts, seed provenance, and lexicon hash. Do not persist the generated hidden rack/bag split from the source game.
- The first qualifying state is the sole fixed development fixture. If none of the ten sources qualifies, stop as `FIXTURE_SHORTFALL`; do not extend or replace this frame.
- Freeze the top two eligible root plays by `(-equity, -score, tie_key)` using the repository's current static equity. This support is diagnostic and is not a strength comparison.

## Bounded tree and exact reference

For each of the two frozen root plays, enumerate every physical-instance assignment of the fixture's ten public-unseen tiles into a seven-tile opponent rack and an ordered three-tile bag. Apply the root play with normal game transitions, then the opponent's legal **pass** as the frozen diagnostic response, then choose the best static-equity legal root play at the second own decision. The opponent pass is used only to fix a common visible action and isolate the information-set transition; it is not an opponent model or a strategic claim. The evaluation horizon ends immediately after the second own play and reports root-relative score delta.

The independent reference computes exact `Fraction` means over physical tile identities. The treatment groups leaf paths by the second decision's public observation key, aggregates action returns by that key, and checks the resulting weighted means against a second implementation that first groups duplicate tile tokens into multiset outcomes with exact hypergeometric/permutation weights. The tree API under test is existing `PublicInformationMCTS`; no search constants are tuned.

## Gates

1. **Position integrity:** all source-game moves legal; selected fixture nonterminal and meets the frozen bag/rack/action criteria; 100 physical tiles and two blanks conserved before and after every applied action.
2. **Observation semantics:** hidden rack and ordered bag are absent from the public key; at least one second-decision key is reached by two or more distinct hidden assignments; each such class has exactly one public key and identical action support. A deliberately altered visible observation (changed own draw or visible move/history) must key separately.
3. **Information-set action statistics:** selecting and recording at a shared second-decision key reuses one node, retains support without drift, and reports legal actions only. Distinct public keys create distinct nodes.
4. **Exact parity:** physical-instance and duplicate-token grouped oracle values agree exactly as rational numbers for both root actions and every common second-decision action. All probabilities sum to one and all values are finite.
5. **Resource:** position acquisition and diagnostic each finish within 60 seconds wall time; terminate before evaluating further outcomes if the cap is reached.

All gates are required for `FEASIBILITY_PASS`. A fixture shortfall is a generator/stratum failure, not a mechanism falsification. A semantics, legality, conservation, or exact-value mismatch is an implementation/correctness failure. A resource stop leaves algorithm quality unadjudicated. A pass authorizes only a separately preregistered algorithmic experiment; it does not authorize Macondo evaluation or production use.

## Confounds and falsification

The forced-pass horizon is deliberately narrow and may expose a feasible observation-key interface without showing useful policy quality. Static-equity second moves are not a strong continuation policy. Exact aggregation parity is falsified by any rational mismatch, action-support drift within an observation class, or hidden-world dependence of the selected action in that class. The diagnostic does not estimate an effect size, so no confidence interval or strength threshold applies. Do not expand the fixture frame or modify gates after observing eligibility or values.

## Reproduction and artifacts

Implementation will live in `mitsake/scripts/m839_scrabble_second_decision.py` with focused tests in `mitsake/tests/test_m839_scrabble_second_decision.py`. From `mitsake/`, run `.venv/Scripts/python.exe -m pytest tests/test_m839_scrabble_second_decision.py -q`; after a source freeze, run the script's `--preflight`, then its one-shot registered diagnostic. Source freeze, fixture, preflight, result JSON, manifest, and disposition will be stored under `ai-vault-scrabble/AI_Vault/experiments/`. No production defaults, champion, or promotion record may change.
