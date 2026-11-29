# M852 research slate after M851

**Date:** 2026-11-22. M851 passed a necessary synthetic information-state key/sampler gate, but did not evaluate game transitions or search. Select a fresh mechanism test from three different primary families before collecting data.

| Candidate | Primary family | Evidence / falsifier | Potential and cost |
|---|---|---|---|
| **A. Sampled Scrabble information-set search transfer** | Search structure and endgame solving | M851 key/sampler primitive passes; M838 only established strategy fusion in an abstract toy, while M839/M842 exhaustive world enumeration exceeded caps. Capture fresh legal games, construct multiple hidden rack/bag splits with one public view, and test whether shared nodes actually recur during legal two-decision rollouts. | High potential if hidden-state-specific continuation policies are distorting reply search; high correctness and implementation cost. |
| **B. Fresh exchange-conditioned rack posterior prediction** | Belief state, rack inference, and hidden-information modeling | M835 exact physical posterior passed; M836 exploratory policy robustness and M840 latent-type Brier gain were weak. A fresh data test could quantify whether exchange choices add predictive signal under more separated behaviors. | Medium/high; high policy misspecification and local data cost. |
| **C. Full-support opponent action model for reply generation** | Opponent action or reply policy | Historical M565 likelihood gains did not ensure hypothetical-reply value (M602 lost its screen); M844 duplicated earlier observed-play posterior work. A new held-out support audit could isolate whether a different candidate model improves reply coverage. | High potential; risk of repeating established work and compute cost. |

## Sequential views

**First principles:** Correct decisions must condition on what the acting player sees; the key includes their own rack, not the opponent rack. The unknown rack/bag partition is sampled from public counts.

**Adversarial critic:** A matching key does not prove useful sharing if two determinized simulations almost never reach the same observable board/rack. A successful test must report collision/merge frequency and show that merges preserve legal support and do not pool incompatible action semantics.

**Cross-domain transfer:** ISMCTS shares statistics at information sets; its prior empirical results are from other games. M851 validated serialization/sampling only. No Scrabble performance claim follows.

**Algorithm invention:** Candidate A couples the verified public key to a short sampled search in actual game states, contrasting shared information nodes against a determinization baseline under identical worlds and node expansions. The first study should be mechanism-only, with independent held-out worlds.

**Experimental design:** Capture fresh reachable local states, freeze each full state and public view, derive hidden splits without replacement, and test key collisions before values. Separate root states by game cluster; no replacement after a low merge rate or time cap.

**Performance:** Measure legal move generation, sampled worlds per second, information-node visits/merges, and expansion counts. Keep allocation and simulation budget identical between shared and determinized arms.

## Selection

Select **A for M853**, primary family **Search structure and endgame solving**. M851 removed the key/sampler correctness blocker; M838 suggests strategy fusion can matter, and the prior exact-world resource failures favor a sampled architecture. M853 must first preregister a fresh local reachable-state capture, a real-transition two-decision diagnostic, equal sampled worlds/node expansions, and a held-out world stream. No official seed, Macondo match, cloud processing, production default, champion change, or strength claim is authorized. If no repeated observable information state occurs, stop as a transfer infeasibility result rather than raising search budget or broadening the position stratum after outcomes.

No code/data/seed reservation yet. Keep M796 host and M815 cloud-rights restrictions.
