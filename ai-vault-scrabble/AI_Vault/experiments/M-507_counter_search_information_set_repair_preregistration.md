# M507 preregistration: remove future-draw leakage from counter-search

**Date:** 2026-11-13. **Class:** deterministic mechanism/correctness diagnostic; no strength panel, no seed use, no production-default change.

## Divergent diagnosis

- **Decision-theoretic view:** the simulated opponent observes the board, the root play, and its own rack. It does not observe our future refill. Therefore its reply must minimize expected continuation value over that hidden draw, rather than condition on one realized draw.
- **Adversarial view:** EX-224 explicitly grants the simulated opponent knowledge of a sampled future rack. With two refill outcomes where different replies are dangerous in different worlds, this lets the opponent choose both replies across mutually exclusive worlds and can create a large strategy-fusion penalty.
- **Cross-domain transfer:** ISMCTS and CFR aggregate a player's decisions at that player's information set. Applying a full solver is neither necessary nor justified here; the smallest transfer is to choose one response for a shared information set using the common expected payoff across possible future refills.
- **Performance view:** the smallest coherent extension evaluates the frozen top-three opponent replies against a fixed batch of K possible refill worlds with common support, then selects by expected `counter_score - reply_score`. Cost grows by at most K counter move-generation calls per reply; no strength study should begin until exact semantics and cost are known.

## Hypothesis and counterexample

The current `counter_search` response rule can condition the opponent's choice on a future refill it cannot observe. Replacing that choice with one expected-value decision per opponent information set will remove this strategy-fusion error on exact finite fixtures.

Frozen two-world payoff fixture (root utility after an opponent reply and our counter):

| Opponent reply | Hidden refill B | Hidden refill C | Expected root utility |
|---|---:|---:|---:|
| R1 | 0 | 100 | 50 |
| R2 | 100 | 0 | 50 |

The clairvoyant baseline chooses R1 in B and R2 in C, returning 0. The information-set opponent must choose one reply before the refill is known; either reply returns 50 in expectation. With fixed tie-breaking, the repaired rule must match the exact reference at 50. This falsifies the claimed information leak if the production path cannot reproduce the clairvoyant 0 on this fixture; in that case stop and inspect the abstraction before implementation.

## Minimal executable experiment

1. Implement an independent deterministic oracle for simultaneous hidden-refill worlds and a shared opponent information set.
2. Implement the candidate response selector using exactly **8** common sampled residual-bag orders for every candidate reply; average root utility per reply, then select the opponent reply minimizing expected root utility. In each world, draw the opponent's reply refill first and our hypothetical counter rack second, both without replacement. Do not reuse an outcome-specific draw to select the reply. After choosing the reply, the actual depth-2 continuation performs its own draws from the unmodified trial bag.
3. Check the two-world counterexample above and 100 preregistered payoff matrices generated from a fixed local PRNG seed. For every matrix, compare the candidate selector and expected value against exhaustive information-set enumeration, including ties and nonuniform world weights.
4. Independently verify that the clairvoyant baseline differs on the fixed counterexample and record the size of the bias over the 100 generated fixtures. Do not inspect or tune the fixture generator after outcomes.
5. Audit the real `depth2_trial_value` call path to establish exactly which sampled future draws are visible when `counter_search_reply` selects a response. If the standalone oracle passes and the leak is confirmed, implement a separate opt-in native candidate and test legal move/value parity on fixed synthetic Scrabble positions before any Macondo screen.

## Criteria and limits

- **Correctness gate:** 101/101 fixtures match exhaustive information-set reply and expected-value references exactly within `1e-9`; all weights normalize; tie-breaking is deterministic; no candidate reply is evaluated on a different world support.
- **Mechanism gate:** the frozen two-world example returns baseline value 0 and repaired value 50; the production source audit confirms the opponent reply can currently depend on at least one future refill unavailable to that opponent.
- **Falsification:** failure of either gate rejects the proposed implementation path. Do not patch the frozen fixture or loosen tolerance after seeing results.
- This diagnostic cannot establish playing strength. No seeds, match budgets, champion settings, or promotion thresholds are changed. If correctness passes, separately preregister native integration, compute matching, and a fresh competitive screen; do not reuse EX-224/M506 outcomes as confirmation data.

## Provenance and boundaries

EX-224 already tested a three-reply, sampled-future-rack counter-search and was ambiguous against Macondo simming; its preregistration acknowledged the sampled-future-rack information advantage. M507 does not repeat that panel or tune its reply width. The transfer is limited to the information-set constraint in Cowling, Powley & Whitehouse (2012), [ISMCTS, DOI 10.1109/TCIAIG.2012.2200894](https://doi.org/10.1109/TCIAIG.2012.2200894). No external source code or proprietary data will be copied.

## Preregistration amendment before native implementation

After the exact synthetic oracle passed and before changing production source, fix the candidate support at eight residual-bag orders per response decision. Eight worlds give a bounded first prototype while allowing common-random-number comparison across the frozen three replies. This setting is correctness/feasibility only and cannot be tuned on the synthetic or strength outcomes.
