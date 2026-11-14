# M554 preregistration: Scrabble signaling-game mixed-strategy reproduction

**Date:** 2026-11-13. **Class:** narrow algorithm-mechanism reproduction; no strength claim.

## Hypothesis

In a low-bag Scrabble position where the root move conveys information about the player's hidden rack, deterministic move choice can be exploitable even when the acting player knows its own rack. A mixed policy over a bluff/set-up pair can lower worst-case opponent equity. This hypothesis concerns information-set signaling and is materially distinct from generic hidden-rack CFR response search (EX-241), which was rejected after a large matched loss.

## Source and exact scope

Use Ballard & Chow, *Bluffing in Scrabble* (2025), specifically the authors' NWL2023 position and the two DITZ placements at 8K and H11. The primary-source payoff convention is win=+1, tie=0, loss=-1; it assumes both players reason perfectly and ignores spread because of the final-round prize-equity setup. It does not establish a gain under Mitsake's spread objective or against ordinary Macondo play. Source PDF and version: https://timothychow.net/scrabble.pdf, August 2025; extended derivation: https://timothychow.net/EquilibriumPuzzle_extended.pdf. No source code is copied.

## Frozen procedure

1. Reconstruct the source's published 27-play board from its GCG transcript using Mitsake's current NWL23 parser and verify every recorded move score.
2. Verify the 8K and H11 DITZ moves, both JELL reply placements, and the relevant DONKEYS/MONKEYS continuation placements against the reconstructed board and legal move generator. This is a legality/geometry check, not a re-solution of the source's extensive-form proof.
3. Solve the source's documented 2x2 continuation payoff matrix for row strategy (8K bluff vs H11 set-up) and column strategy (block vs second-guess): `[[0,-1],[-1,+1]]`. Compute mixed probabilities, value, and unilateral exploitability from the matrix.
4. Gate: exact source move scores/placements pass; solver returns 2/3 probability for each first action, value -1/3, and both exploitability gaps <=1e-9; deterministic pure worst-case value is -1. If a gate fails, diagnose the geometry or matrix transcription; do not tune.

## Interpretation

A pass verifies the mechanism and a small equilibrium solver on one constructed pre-endgame state only. The position is deliberately crafted and the paper's utility excludes spread. It does not justify a production policy, broad randomization, an EX-182 panel, or changing champion/defaults. A meaningful follow-up must build or discover additional natural positions and evaluate an information-set strategy under Mitsake's actual objective and opponent distribution, with fresh data.
