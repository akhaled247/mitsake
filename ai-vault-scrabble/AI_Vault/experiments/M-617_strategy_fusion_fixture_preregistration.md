# M617 preregistration: exact strategy-fusion fixture

**Date:** 2026-11-14. **Family:** search structure / imperfect information. **Class:** deterministic mechanism fixture; no engine code, game seeds, or strength claim.

## Hypothesis and mechanism

If a future decision is evaluated independently in each determinization, the search can select different actions in states the acting player cannot distinguish. The resulting expected value is `E_h[max_a U(h,a)]`, which can exceed the legal information-set value `max_a E_h[U(h,a)]`. This tests a specific mechanism relevant to extending Mitsake beyond its current two-ply default; it does not assert that current search has this defect.

## Frozen fixture and procedure

Nature selects hidden state h in {0,1}, each with probability 1/2. The same player later chooses one action from {A,B} without observing h; both states are one information set. Candidate root move X leads to the payoff matrix `h0: A=1,B=0; h1: A=0,B=1`. Candidate root move SAFE yields 3/4 in either hidden state. Enumerate both states and both actions exactly. Compare (i) per-determinization maximization followed by averaging and (ii) one shared action chosen over the information set. Independently derive expected values by hand.

## Predictions and falsification

The clairvoyant evaluator predicts X=1 and chooses X over SAFE=0.75. The legal information-set evaluator predicts X=0.5 for either shared A/B and chooses SAFE=0.75. The mechanism is falsified for this fixture if implementation output differs from the hand enumeration, if the legal policy changes action between hidden states, or if the two root rankings are not as predicted. Passing establishes only the mathematical mechanism in the fixture. A separate legal Scrabble position and engine-level search are required before claiming relevance to Mitsake.

## Reproduction

From repository root: `python mitsake/scripts/m617_strategy_fusion_fixture.py`.
