# M840 external transfer audit: persistent latent opponent type

**Access date:** 2026-11-22. **Code provenance:** no external implementation or code copied.

## Richards & Amir, IJCAI 2007

- Source: Mark Richards and Eyal Amir, *Opponent Modeling in Scrabble*, IJCAI-07, pp. 1482-1486; primary PDF: https://www.ijcai.org/Proceedings/07/Papers/239.pdf.
- Mechanism: Bayesian inference over an opponent's unseen leave, using the observed play's likelihood under a specified move-choice model; resulting rack beliefs bias multi-ply simulations.
- Assumptions/setting: two-player English Scrabble; their action model assumes the opponent chooses the highest-ranked play under the same static evaluator. It addresses observed plays, not exchanges or a persistent hidden policy type. The evaluation used Quackle opponents and a 127-game perfect-information comparison; it did not test Mitsake, NWL23 Macondo, or exchange choice.
- Transfer: hidden rack composition and opponent action likelihood should be represented jointly. M840 extends that idea only to a finite synthetic exchange-action sequence, with an exact posterior oracle; no empirical strength result is imported.

## Hoang & Low, IJCAI 2013

- Source: Trong Nghia Hoang and Kian Hsiang Low, *A General Framework for Interacting Bayes-Optimally with Self-Interested Agents using Arbitrary Parametric Model and Model Prior*, IJCAI-13, pp. 1394-1399, https://ijcai.org/proceedings/2013/209.
- Mechanism: maintain a posterior over a compact parameter `lambda` that specifies action likelihoods, and update that posterior sequentially from observed state/action history. The paper derives an exact finite-horizon representation and a polynomial approximation for its general interactive Bayesian RL formulation.
- Assumptions/setting: a known finite stochastic environment and an explicitly specified opponent model family/prior; its empirical illustration is a traffic-intersection problem, not a board game or Scrabble. Exact planning can have combinatorial growth; M840 tests only finite posterior filtering, not their Bayes-optimal planning algorithm.
- Transfer: preserve one latent policy type across multiple exchange observations instead of independently marginalizing a fresh type at each action. The exact finite model makes the persistence effect falsifiable with rational arithmetic.

## Smallest experiment and falsifier

M840 uses two new exchange policies (retained-face diversity and duplicate-pair retention), a fixed lapse mixture, three miniature unseen-tile pools, and two sequential observations. Compare a persistent-type posterior with a reset-type posterior, require one-observation equality, and compare each complete posterior against independent physical-tile-index enumeration. Any posterior mismatch, mass error, or one-observation difference falsifies implementation correctness; failure of the preregistered Brier gate rejects only the claimed benefit for this synthetic generator. No code license is imported because only published algorithm descriptions are used; the primary papers are attributed above.
