# M-303 survey — transformer static evaluator feasibility

**Date:** 2026-11-05  
**Rung:** 13 remains blocked; this is research routing, not strength evidence.  
**Current EX state:** EX-239 is complete and ambiguous. M-302's pairwise ranker failed its grouped validation gate. M-301 replacement rows remain sealed.

## Candidate mechanism

Del Solar's 2026 Macondo report describes a transformer evaluator over board-square and tile tokens, with value/WDL and auxiliary heads. The reported improvement came principally from per-square next-move occupancy targets, which teach board geometry through dense spatial supervision. The reported `macondo-tf` result was 57.65% paired wins against HastyBot; the report also found a statistical tie with 2-ply simulation in a separate 1,250-pair match. The work used 36 million labeled positions for the spatial-head result and 54 million self-play/teacher games in its broader training pipeline. Source: https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/.

This is distinct from M-302's linear imitation ranker: it predicts state/action value from board-wide representation, uses terminal outcomes and spatial auxiliary targets, and does not imitate the teacher's candidate ordering as its primary target. A clean Mitsake implementation would need its own data, architecture, weights, and grouped validation; the published weights and Macondo implementation are not copied.

## Feasibility evidence

- M-300 has 24 training game groups and 8 validation groups, not millions of positions. Its replacement test has 8 groups and remains sealed. M-302's validation no-go also shows that the current small corpus does not establish a useful learned ranking signal.
- The current `ai-vault-scrabble/.venv` has no PyTorch, ONNX Runtime, ONNX, NumPy, TensorFlow, or JAX. The machine reports AMD Radeon 780M graphics; CUDA is unavailable.
- The local `macondo-tf` ONNX artifact is inside `.tools/macondo-src`, the GPL Macondo checkout. This survey does not treat that model artifact as cleanly licensed for inclusion or deployment. Do not copy or load those weights into Mitsake absent separate clean-license evidence.
- EX-214 already tested a 100-root Stop99-lite wide-root allocation; its 10-game confirm was -48.8 (95% CI [-102.0, +4.4]). Do not route back to that allocator as a new mechanism.

## Decision

The transformer is a high-value research lead but is not yet panel-ready. Do not register a strength panel or open M-301's test rows until a project-owned data/target pipeline and a small clean-room model pass grouped validation, with measured inference cost on the Rust court. First determine whether the M-300 training traces and per-game manifests can yield valid next-move spatial labels and game outcomes without leakage; if not, design a new project-owned collection split before implementation. The M-301 replacement test remains sealed.

The transformer path is not implementable within this hypothesis because the project lacks a suitable clean training corpus and inference runtime. The next selected package is EX-273: fixed-budget Top-Two Thompson allocation across a truncated 24-play root set, compared with uniform 12×64 allocation at the same 768 rollout jobs. This transfers the best-arm identification mechanism from Russo's COLT 2016 paper (Research Index R-51); it is distinct from the already tested Stop99, PUCT, UCB-V, Gumbel, and WU-UCT allocations. The source is cited for mechanism only; no code is copied.

EX-273 uses the post-EX-239 exploration allowance: up to 6,000 ms per decision, an 8-hour hypothesis cap, 2-hour paired screens, and a conditional 4-hour exploration confirm. Focused correctness, 24-root Rust/Python ranking parity, release build, matched compute, and replay are required. Exploration cannot clear rung 13; formal promotion stays on the frozen EX-182 court. The M-301 replacement test remains sealed.
