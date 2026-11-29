# M850 divergent research slate after M849

**Date:** 2026-11-22. M849 produced no utility evidence: two harness stops were followed by a 60-second exact-oracle timeout, and the fixture was found to reuse M846. Do not repeat that fixture or solver. The next experiment must use a materially different mechanism and preserve the Search-family diversity record.

## Sequential independent perspectives

### A. First-principles theorist

Scrabble's information state contains the public board, scores, bag size, observed history and the acting player's rack. Determinization assigns one opponent rack to each hidden world. If each world maintains its own future choice for a later decision, the analysis grants the player knowledge it will not have. Correcting this requires sharing action statistics across worlds that produce the same information state, not enumerating every hidden world before search.

### B. Adversarial critic

M838's toy witness demonstrated strategy fusion, but it did not exercise Scrabble legal move generation or draws. M839/M842 exact hidden-world audits exceeded their registered caps. A sampled information-set search could avoid full enumeration, but can still fail through information-set key collisions, inconsistent own-rack observations, biased determinizations, or invalid root actions. A Scrabble-specific identity and legality audit is required before any value comparison.

### C. Cross-domain researcher

Cowling, Powley and Whitehouse's ISMCTS searches information sets and shares statistics among hidden states consistent with an observer's information. The paper reports results in several imperfect-information domains, not Scrabble. Transfer the information-set node identity and shared statistics only; do not assume its selection policy or results generalize. OpenSpiel's public state/action/chance APIs offer a useful source-level precedent for separating observed state from hidden state, but no code will be imported.

### D. Algorithm inventor

Candidate A: root-conditioned ISMCTS with nodes keyed by the current player's observable state (including own rack) and a hidden-world sampler consistent with public tile counts. Compare against determinization with per-world continuation policies on a tiny two-world witness, then adapt to a fresh legal Scrabble low-bag state. Candidate B: exchange-conditioned rack inference under a latent policy mixture, using M835's exact posterior primitive; M836/M840 show predictive gains may vanish when policy types are weakly separated. Candidate C: exact late-game spread/win utility comparison with a memoized value oracle; M849 showed naive full-tree enumeration exceeds the bounded budget and its fixture protocol was invalid.

### E. Experimental scientist

The first useful test should not make a strength claim. It must prove on an independent two-world Scrabble witness that two hidden states sharing the same player information map to one decision node, while states with different own racks remain separate. Require exact legal-action parity, tile accounting, deterministic replay, and a shared-policy oracle whose action choice is computed without accessing the hidden rack. Then measure a fixed number of root determinizations on fresh local states, with independent held-out worlds and no root reuse. A toy-only pass is insufficient for algorithm transfer.

### F. Performance engineer

Avoid enumeration over all opponent racks. Sample determinizations with common public unseen counts and reuse the same information-set node table during each search. First profile node-key construction, root legal generation, and sample throughput on a tiny test; cap search work by node expansions rather than wall alone. Persist per-determinization progress and a final candidate-root/legal-action audit. Keep implementation in an isolated research module and default-off.

## Candidate comparison

| Candidate | Primary family | Evidence and information value | Potential | Cost and uncertainty |
|---|---|---|---|---|
| **A. Scrabble-specific sampled information-set search** | Search structure and endgame solving | M838's toy strategy-fusion witness passed; M839/M842 exact enumeration timed out. The sampled shared-information-state architecture directly addresses that resource limit with a different mechanism. | High if current determinization-based replies value impossible hidden-state-specific plans. | High implementation/correctness cost; transfer from toy to Scrabble remains uncertain. |
| **B. Policy-mixture exchange posterior** | Belief state, rack inference, and hidden-information modeling | M835 verified exact exchange conditioning; M836/M840 show behavior-separation limits. Fresh real-position prediction could decide whether it contains usable signal. | Medium/high for rack-informed replies. | High; policy misspecification and data capture costs. |
| **C. Memoized exact objective-disagreement oracle** | Evaluation, utility, and learned value or policy models | M780 objective transfer was inconclusive; M849's exhaustive reference timed out and reused an old fixture. Memoization is a plausible bounded method but would continue the same utility question. | Medium; concentrated in terminal states. | Moderate; exact state keys and full-tree size remain uncertain. |

## Selection

Select **A for M851**, primary family **Search structure and endgame solving**. It is a structural change from M839/M842's exhaustive hidden-world enumeration: sample worlds and merge their decision statistics by observable information state. M838 provides only toy mechanism evidence; the new experiment must use fresh, legal Scrabble-specific inputs. First implement an independent two-world adapter fixture and shared-policy checks. No competitive seed, cloud, Macondo, strength claim, or production-default change is authorized. If the information-set key/legality tests fail or the root cannot be captured within its cap, stop and archive without extending the budget.

## External sources and provenance

- Cowling, Powley & Whitehouse, ?Information Set Monte Carlo Tree Search,? IEEE TCIAIG 4(2), 2012. Mechanism: aggregate search statistics at information sets to respect hidden information; tested in several game domains. Scrabble assumptions and performance remain untested. No code copied. https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf
- Long et al., ?Understanding the Success of Perfect Information Monte Carlo Sampling in Game Tree Search,? AAAI 2010. Mechanism: identifies strategy fusion when determinized worlds receive distinct future policies despite indistinguishable information. Supports the failure mode, not an ISMCTS strength claim. https://www.cs.du.edu/~sturtevant/papers/pimc.pdf
- OpenSpiel `spiel.h`, read as an API design reference for public state, legal actions and chance outcomes. No source copied. https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/spiel.h
- Macondo repository is GPL-3.0. No Macondo code, model, data, game, or benchmark asset is used here. https://github.com/domino14/macondo

M849 remains protocol-invalid/resource-stopped; M794 remains the latest valid competitive screen. Local NWL23 only; M796 host and M815 cloud-rights restrictions remain.
