# M555 preregistration: exact zero-sum subgame solver prototype

**Date:** 2026-11-13. **Class:** solver feasibility and independent mechanism check; no playing-strength claim.

## Motivation and divergent diagnosis

M554's one published signaling position passed move/score reconstruction, but its 2x2 matrix routine was specialized to an interior equilibrium. Historical results bound the opportunity: EX-241 generic MCCFR lost 54.8 points paired against control; EX-242 ISMCTS was crushed; EX-246's staged one-bag continuation was crushed and completed zero refinement worlds. Do not repeat those treatments. EX-246's result is a runtime/fidelity failure and does not falsify exact imperfect-information solving.

Candidate structural shift: represent a small, already-compiled imperfect-information subgame by its normal-form payoff matrix and solve it with a deterministic primal-dual linear program. This can handle rectangular matrices, dominated actions, and boundary/pure equilibria without sampling worlds or choosing a separate best response in each determinization. It does not yet compile Scrabble game trees, model spread from source continuations, or show that such subgames are common or affordable in Mitsake.

## Hypothesis

For finite zero-sum payoff matrices, an LP solver will return strategies whose independently computed row guarantee and column cap differ by at most `1e-8`, including the M554 signaling matrix and non-square/degenerate cases. This gives a reusable exact subgame primitive for a later sequence-form or restricted Scrabble-subgame compiler.

## Independent perspectives / competing explanations

- **First principles:** imperfect information requires one action policy per information set; maximizing independently in each hidden world is clairvoyant and wrong. Exact mixed strategies are valuable only where private rack types alter public-action consequences.
- **Adversarial critic:** the M554 matrix is copied from a paper, and LP agreement can be vacuous if matrix construction is wrong. Degenerate supports, sign conventions, omitted chance weights, or inconsistent utility units can silently produce plausible strategies.
- **Cross-domain transfer:** zero-sum matrix-game primal/dual LPs offer an exact restricted-game oracle; later extensive-form solving must preserve perfect recall and information sets.
- **Algorithm inventor:** use duality gap as the correctness invariant and test asymmetric rectangular and degenerate games, rather than only reproducing the known 2x2 formula.
- **Experimental scientist:** compare against analytic fixtures and a separately coded vertex/support enumeration for small matrices; seeded random matrix gaps alone are not an independent oracle.
- **Performance engineer:** LP overhead may be negligible on small matrices, while normal-form action growth can dominate; measure prototype latency and make no extrapolation to full games.

## Frozen experiment

1. Implement a general finite zero-sum matrix solver using SciPy HiGHS `linprog`, solving row maximin and column minimax separately.
2. Verify the M554 matrix `[[0,-1],[-1,1]]`: value `-1/3`, each first-action probability `2/3`, duality gap <= `1e-9`.
3. Verify analytic fixtures: matching pennies value 0 and half/half strategy; 3x3 rock-paper-scissors value 0; a dominated-action game with value 2; a rectangular 2x3 game with an analytically known value.
4. Generate 100 deterministic integer payoff matrices with dimensions 2..6 by 2..5 and entries in [-9,9]. Require valid distributions, finite values, independently recomputed primal/dual gap <= `1e-8`, and row/column solver values agreeing within `1e-8`.
5. Cross-check all fixtures and seeded matrices no larger than 4x4 with a separate support-enumeration oracle where nondegenerate supports exist. Degenerate cases are judged by primal/dual feasibility and the analytic cases.
6. Measure wall time, but do not set a production performance target from this synthetic workload.

## Falsification and interpretation

Any analytic fixture error, feasibility failure, NaN/Inf, duality gap above threshold, or mismatch with the independent small-matrix oracle fails the candidate. Passing establishes only a correct normal-form matrix-game primitive. It does not establish a correct Scrabble subgame compiler, value of randomization under spread scoring, competitive strength, or practical integration. No engine code/default, champion, benchmark court, or seeds will be changed.

## Provenance

Input M554 payoff matrix is transcribed from Ballard & Chow, *Bluffing in Scrabble* (2025), https://timothychow.net/scrabble.pdf; that paper's example uses prize equity and ignores spread. No source code is copied. Existing EX-241/242/246 outcomes are reference facts from the local AI Vault.
