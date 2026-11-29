# M853 preregistration: observable information-set merges in Scrabble rollouts

**Status:** preregistered before implementation/capture. **Primary family:** Search structure and endgame solving; second consecutive Search experiment after M851. **Classification:** local mechanism/feasibility diagnostic, not a strength test.

## Hypothesis

In short legal Scrabble rollouts from reachable states, different opponent-rack/bag determinizations can lead to the same future observable state for the acting player. At such nodes, the M851 key and shared statistics table can merge visits without merging states that differ in the player's own rack or legal action support. If such nodes rarely recur, sampled ISMCTS may not amortize useful information on this engine/horizon.

## Design

Capture 8 first-eligible reachable states from 8 distinct local Greedy-vs-Greedy games using fresh local seeds 8530101-8530132. Eligible root: game live, turn >=4, bag count 8-35, both racks full, at least 12 legal root plays, and at least 8 bag tiles to draw. Keep the first eligible state per seed; capture stops at 8 roots or the complete seed block / 600s. Use only local NWL23; no Macondo, cloud, official seeds, or historical position reuse.

For each frozen root, preserve the full state, root player, public view, state hash and source/lexicon identity. Choose the baseline Greedy root action once from the public view. For each root, generate 16 deterministic without-replacement opponent-rack/bag splits from that public unseen multiset using the frozen local PRNG schedule. Keep the same public root and root action across worlds. Apply that action, let the determinized opponent choose via the unchanged Greedy policy, apply the reply, then observe the root player's next decision view. This is one legal two-decision rollout (our root choice, opponent reply, our next decision).

At the second own decision, key the view with M851 and generate its full legal action list. Construct one shared node per observable key and a diagnostic determinization node per `(observable key, actual opponent rack)`. Verify equal observable keys share identical legal action identities/order and shared statistics; different hidden racks merge under the shared key but split under determinization. Do not yet use UCB values to rank root actions or claim strategic superiority.

## Integrity and primary metrics

Before comparison, validate hidden rack plus residual bag equals public unseen counts; full tile/blank conservation; exact round-trip of frozen root states; legal root and reply transitions; deterministic replay; identical source and local lexicon hashes; and no duplicate seed/state. Freeze the complete root cohort before sampling worlds.

Primary feasibility measures:
- complete roots and worlds per root;
- roots with at least one second-decision information key reached by >=2 worlds that have different opponent racks;
- number of world visits merged per shared key versus determinization nodes;
- legal action support parity for every repeated key;
- hidden rack, own rack, board, score and unseen counts for each group.

## Gates and stop rules

- Integrity and action support must pass for all 8 roots and all 16 worlds/root; otherwise stop/quarantine with no replacement.
- Mechanism-transfer feasibility passes only if at least 4/8 roots contain a future own-decision key reached by at least two distinct hidden opponent racks, with identical legal action support and no own-rack difference.
- Below that gate, conclude the short rollout produces too few reusable observable nodes in this sampled stratum; do not increase depth/world count or alter eligibility on the same data.
- Capture under 600s and world replay/analysis under 300s. A parent timeout retires all M853 local seeds and captured states from comparative use.
- Any mismatch, hidden information leaked into the shared key, nonconserving tile split, or invalid transition stops immediately. Preserve partial records.

## Interpretation boundary

A pass shows only that short local Scrabble rollouts create repeated observable information sets suitable for shared statistics. It does not show better root decisions, strength, or cost. A later search-value test requires a new three-family slate and preregistration because the Search family streak will reach two. No production default/champion change or promotion is authorized. M794 remains the latest valid competitive screen. M796 host and M815 cloud-rights boundaries remain.

## Sources and provenance

M851's synthetic key/sampler implementation is the opt-in diagnostic under test; M838 toy outcomes are not reused. Cowling et al. (2012) describe ISMCTS sharing statistics at information sets; Long et al. (2010) analyze strategy fusion under determinization. No source code is copied.

- https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf
- https://www.cs.du.edu/~sturtevant/papers/pimc.pdf

Freeze implementation, exact seed reservation, lexicon/source hashes and commands before capture. Freeze complete root cohort before any deterministic world generation or value/statistics measurement.
