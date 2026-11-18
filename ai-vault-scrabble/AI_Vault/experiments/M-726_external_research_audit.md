# M726 external research audit and transfer notes

**Reviewed:** 2026-11-17. These sources inform follow-up hypotheses; none supplies evidence for M726's measured result. No external code or weights were copied.

## Macondo v0.13.9 opponent inference implementation

- **Source/version:** [`ai/bot/bot_player.go` at tag v0.13.9](https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/bot_player.go); package API snapshot [`pkg.go.dev` v0.13.9](https://pkg.go.dev/github.com/domino14/macondo@v0.13.9/ai/bot), published 2026-10-19.
- **Mechanism:** Macondo exposes Bayesian inference controls including softmax temperature, mini-simulation iterations per rack, a threshold for switching between sampled and exhaustive leaves, and an inference budget measured in leaves. The API says counted-leaf budgeting makes inference repeatable across runs; it also exposes an oracle-inference mode and a `ScoreLastInference` method to grade the inferred rack posterior against a known true leave in self-play experiments.
- **Assumptions and cost:** The posterior depends on Macondo's internal opponent policy and rack inference model. Cost is bounded by counted leaves (or seconds if no leaf budget is set), with a sampled/exhaustive crossover. The cited public documentation gives interfaces, not a general strength guarantee or a directly comparable per-move cost.
- **Original setting:** Macondo Scrabble engine, including HASTY/SIMMING and analysis configurations. Version 0.13.9 source is GPL-3.0 according to the package page.
- **Smallest mitsake experiment:** Implement an in-process inference-only adapter over already available frozen action likelihoods; compare uniform-rack, inferred posterior, and true-rack oracle predictions/value on a fresh, sufficiently large decision cohort, under a fixed number of evaluated rack leaves. Record posterior scoring separately from move-value impact. First establish that counted-leaf budget gives deterministic work and acceptable latency on high-bag states.
- **Falsifiable prediction:** At the same counted-leaf budget, policy-conditioned rack posterior improves held-out true-rack log score or decision value over uniform sampling without exceeding the registered runtime ceiling. If it only improves rack likelihood but not decision value, the strategic mechanism is unsupported.
- **Provenance:** GPL-3.0 applies to Macondo source. Treat it as an independently reviewed design reference; do not copy source into mitsake without a separate license/provenance review.

## Opponent modeling in Scrabble

- **Source:** Katz-Brown and O'Laughlin, [“Opponent Modeling in Scrabble,” IJCAI 2007](https://www.ijcai.org/Proceedings/07/Papers/239.pdf).
- **Mechanism:** Model posterior rack contents from a prior tile-composition distribution and likelihood of the opponent's observed play, then use that posterior to bias opponent racks during multi-ply simulations. The paper separates rack inference from opponent move-choice modeling and includes a true-rack oracle comparison.
- **Assumptions and cost:** The action likelihood approximates the opponent as choosing the highest static-ranked move; the authors explicitly note that this simplifies stronger simulation-based agents. Their experiments compare against Quackle Strong Player and report a large full-information upper bound, but that upper bound is not achievable by noisy inference.
- **Original setting:** Historical Quackle / tournament Scrabble setup, pre-NWL23 and not directly comparable to current Macondo ladder configurations.
- **Smallest mitsake experiment:** Use a frozen current Macondo action-policy model, evaluate an independently held-out true-rack log score, and include the uniform and oracle controls. Then test a move-value metric on disjoint roots to check whether inference signal changes decisions.
- **Falsifiable prediction:** A model that provides strategically useful rack information should move posterior mass toward true racks and reduce action-value regret relative to uniform beliefs. Better likelihood alone is insufficient.
- **Provenance:** Paper mechanism only; no code reuse.

## Information-set MCTS and determinization

- **Source:** Cowling, Powley, and Whitehouse, [“Information Set Monte Carlo Tree Search,” IEEE TCIAIG 4(2), 2012](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf), DOI `10.1109/TCIAIG.2012.2200894`.
- **Mechanism:** Search one shared tree over information sets rather than separate perfect-information trees per sampled hidden state. This shares action statistics across determinizations and can reduce strategy fusion. The paper identifies strategy fusion and nonlocality as distinct determinization failures.
- **Assumptions and cost:** Shared information-set action statistics are useful when sampled states reuse meaningful decision structure. The paper reports domain-dependent outcomes: ISMCTS gains in two of three tested domains, while large branching in Dou Di Zhu erases its benefit. It is not universally superior.
- **Original setting:** Lord of the Rings: The Confrontation, Phantom Tic-Tac-Toe, and Dou Di Zhu; not Scrabble.
- **Smallest mitsake experiment:** First use a tiny exact Scrabble information-set counterexample, then compare root action value and node expansion for determinization versus shared-observation statistics on only low-bag states with exact oracles. Do not port an unrestricted MCTS tree before a bounded feasibility test.
- **Falsifiable prediction:** On roots where hidden racks induce repeated public decision structure, information-set sharing reduces action-value regret or node cost at equal compute; if the branching factor dominates, it will not.
- **Provenance:** Research algorithm only; no code reuse.

## Bayesian best-arm allocation

- **Source:** Russo, [“Simple Bayesian Algorithms for Best Arm Identification,” COLT/PMLR 49, 2016](https://proceedings.mlr.press/v49/russo16.html).
- **Mechanism:** Top-two probability sampling allocates measurements between the two arms with the highest posterior probability of being optimal; related variants weight the expected amount of superiority. The paper establishes asymptotic optimality under its stochastic assumptions.
- **Assumptions and cost:** The guarantee is for finite-arm stochastic measurement models with the paper's posterior assumptions. Scrabble root values share physical worlds and are correlated across actions, so the guarantee cannot be imported without modeling covariance.
- **Original setting:** General best-arm identification theory, not a game-playing benchmark.
- **Smallest mitsake experiment:** A synthetic replay using archived paired-world action values can first test whether top-two allocation improves selected-action regret at fixed calls; a fresh Scrabble confirmatory cohort is separate and only justified if the replay's assumptions survive a covariance audit.
- **Falsifiable prediction:** Under a fixed call budget, posterior top-two allocation improves held-out selected-action regret over balanced allocation without degrading worst-phase results. Failure on shared-world values rejects direct transfer.
- **Provenance:** Published method, no implementation copied.

## Implication for M727 selection

M726 found no selected-action change between two 12-action supports on its 20 roots, and its proposed underfill mechanism could not occur under the eligible `equity_score_union` definition. A new root-support experiment would need a different causal mechanism. The most promising distinct candidate from this audit is a bounded, counted-work rack-posterior decision-value experiment with uniform and oracle controls. Prior M705's rack-composition Brier result was inconclusive; M725's profile-prediction hypothesis stopped at sample support before scoring; M708's repeated high-bag evaluation exceeded its latency gate. A new study must therefore use a substantive compute-sharing/counting design and demonstrate feasibility before reserving fresh data.
