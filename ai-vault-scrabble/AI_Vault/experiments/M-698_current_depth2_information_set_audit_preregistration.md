# M698 preregistration: current depth-2 search against an exact information-set oracle

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 1 after M697 Belief). **Secondary:** Belief state, hidden-information modeling. **Status:** preregistered before M698 implementation and seed use; first create three-family slate and seed-map amendment.

## Question and hypothesis

M675 established an exact clairvoyant-versus-observation-consistent value gap on selected legal low-bag Scrabble trees, but did not evaluate a Mitsake search policy. M698 asks whether the opt-in Mitsake depth-2 candidate chooses root moves that are inferior when evaluated with one shared action at each root information set.

**Hypothesis:** on fresh low-bag positions, the frozen depth-2 6-candidate/4-trial SearchAgent has larger exact observation-consistent root regret than the guarded depth-1 6x4 agent, because depth-2 scenario evaluations may exploit future action choices that are unavailable when hidden worlds remain indistinguishable. This is falsified in the tested cohort if exact trees complete and depth-2 regret is no greater than depth-1 regret on all heldout roots, with both actions legal and exact-oracle cross-checks passing.

This is a decision-value diagnostic against a frozen GreedyAgent response model. It is not an equilibrium solver, a general prevalence estimate, or competitive-strength evidence.

## Arms and oracle

- **Control:** current guarded legacy Rust depth-1 6x4 SearchAgent: 6 equity candidates, 4 trials, seed deterministically derived from the public root ID, `rollout_depth=1`, `candidate_pool="equity"`, `reply_eval="max_score"`, legacy rollout utility, and all other optional search features disabled.
- **Treatment:** same configuration and common public root, seed, candidate support, and trial sampling, but `rollout_depth=2` with the registered 2,500ms depth-2 cap.
- **Oracle:** exact finite observation-consistent value over every legal root move, followed by the exact root policy's next decision after public opponent action/draw observations. Opponent response is the same frozen GreedyAgent model in all arms. Use exact without-replacement physical tile worlds and final score spread. Also compute the clairvoyant value as a diagnostic upper bound; do not call its gap an engine bug by itself.
- **Primary paired diagnostic:** exact regret `oracle_best_value - exact_value(frozen_agent_move)` for each arm, by root. Report depth-2 minus depth-1 regret, each root action/value, oracle ranking, clairvoyant gap, exact expansions, runtime, and support. No pooled significance test or strength claim.

## Fresh local cohort and resource rules

Generate new NWL23 RandomAgent source games under the M698 seed amendment, selecting at most one state per source game with bag count 1-3, seven tiles on the acting rack, at least two legal root plays, and at least two physical hidden worlds. Selection and ranking use public descriptors only. Require at least 6 development and 8 heldout roots from at least 5 distinct source games per split. Development and heldout source-seed frames are disjoint; all M675/M697 states, labels, and outcomes are prohibited.

Choose roots by the frozen public-only complexity order `hidden_world_count * legal_play_count`, with deterministic tie-breaking by seed and turn. Freeze the selected public cohort before opening exact values. Each exact tree has limits of 250,000 state/action expansions, 60 seconds, and 2 GiB RSS. Any tree timeout, memory limit, oracle disagreement, or incomplete legal support is a feasibility failure for that root; do not report partial values as exact. If fewer than eight heldout roots complete, classify the heldout mechanism test as infeasible and do not weaken the minimum.

The acting SearchAgents receive only the public view. Hidden racks/bag partitions are used only by the independent oracle after both root moves are serialized. The collector and oracle must check board/rack/bag tile conservation, complete legal support, action replay, and identical public root identity. Freeze the actual loaded native extension, Python interpreter, lexicon, generator, agent construction, exact solver/oracle, tests, and all source hashes before invoking either seed frame.

## Advancement, failure, and interpretation

This is exploratory mechanism evidence. A heldout mean depth-2 regret above depth-1 by at least 2 spread points, with positive paired difference on at least 6 of 8 completed roots and all integrity gates passing, supports the registered hypothesis in this controlled model. A difference within +/-1 point on all roots is evidence that this setup did not expose a material incremental regret; other patterns are inconclusive. Resource/integrity failures are feasibility outcomes, not falsification. Development values may only assess implementation/feasibility; do not tune the agent, candidate support, solver, metric, cohort ranking, or thresholds from them.

No production/default/champion/EX-182 change follows. Any strength claim requires a separate fresh, equal-compute Macondo panel under the authoritative ladder and promotion gates.

## External transfer and provenance

Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*, describes pooling action statistics at shared information sets to limit strategy fusion in determinization-based search. Their evaluation covers imperfect-information games, not Scrabble; M698 transfers the diagnostic criterion (shared action choice at indistinguishable histories), not their code or rollout guarantees. Source: https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf.

Silver & Veness (2010), *Monte-Carlo Planning in Large POMDPs*, presents POMCP using a generative simulator, history-tree UCT, and particle beliefs. Its approximate convergence and scalability assumptions do not establish exact Scrabble policy value; M698 instead uses the existing small-support exact oracle for a falsifiable root audit. Source: https://proceedings.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf.

Richards & Amir (2007), *Opponent Modeling in Scrabble*, describes phase-specific Scrabble search and random-rack determinization in prior Scrabble systems. This motivates a direct engine-policy audit but does not prove Mitsake's depth-2 candidate has the same defect. Source: https://ijcai.org/proceedings/2007/239. No external implementation code is copied.
