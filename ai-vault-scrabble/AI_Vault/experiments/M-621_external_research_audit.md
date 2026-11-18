# M621 external research audit

**Reviewed:** 2026-11-14. **Task:** improve reachable-state coverage after M619's homogeneous greedy cohort yielded no target states. No external implementation was copied.

## Primary source

Anne et al., *Adversarial Coevolutionary Illumination with Generational Adversarial MAP-Elites* (GAME), arXiv v5, last revised 2026-05-08: https://arxiv.org/abs/2505.06617

- **Mechanism:** alternate which side's population evolves by generation while maintaining quality-diverse elites; novelty and stepping-stone preservation help explore adversarial behavior spaces.
- **Assumptions:** meaningful behavioral descriptors, a costly but comparable fitness evaluator, and a coevolutionary loop where candidate quality depends on opponent population.
- **Original evaluation:** multi-agent battle game, soft-robot wrestling, and deck-building game; the authors report better solutions than one-sided QD baselines in those settings. It does not evaluate Scrabble or our state-sampling objective.
- **Transfer:** M621 does not implement GAME's evolutionary algorithm or use its video embedding. It adopts a smaller, testable precursor: a fixed policy portfolio spanning score-greedy, stochastic score choice, short tile shedding, and minimum tile shedding, with a MAP-Elites-like archive keyed by observable rack/branching descriptors. This directly perturbs the M619 generator distribution while preserving legal reachable trajectories.
- **Smallest test:** 64 fresh NWL23 self-play seeds, balanced across the four fixed policies and split by seed into development/held-out; measure legal-state coverage and exact-oracle feasibility before any strength claim.
- **Falsifier:** the portfolio still produces too few eligible states, coverage is confined to one policy/cell, public reconstruction fails, or independent oracle calls mostly cap.
- **Version/provenance:** arXiv v5 dated 2026-05-08, extended version of a 2025 conference paper; paper only, no code copied. The public code link in the paper is not used, so no license-derived code is incorporated.

## Connection to prior M619 sources

M619's MAP-Elites note proposed bins over rack size and branch count; this experiment changes the *generation population* as well as preserving those descriptors. Lan et al.'s constrained adversarial-state idea remains a motivation for independently validating discovered positions, not a Scrabble attack copied from Go. See `M-619_external_research_audit.md`; no M619 seeds or states are reused.
