# M731 preregistration amendment 01: synthetic Tier 1 scope

**Recorded before running M731 Tier 1. No fixture or target data have been collected.**

The deterministic unit-test state is constructed from `Game.new(..., seed=0)`, then tiles are moved from the bag to unused board cells until bag count is one. This is deliberately a synthetic tile-conservation fixture, not a reachable/legal Scrabble board and not an outcome position. It is used only to verify physical-index partition cardinality/probability and that the information-observation key ignores hidden rack/bag allocation while retaining public score information. No move generation, action values, or playing claims are taken from it. The separate abstract two-world matrix test uses the already documented tiny information-set mechanism and an independently computed expected value; it contributes no M731 Scrabble data.

This clarifies the scope of Tier 1 without changing the registered legal-state fixture or any strength/evaluation criteria. The deterministic test seed is 0 and is not in any M731 source-game frame.
