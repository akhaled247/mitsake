# Session 171 — M-303 transformer feasibility review

## State

- HEAD: `24f491e`; worktree remains dirty with prior experiment code and artifacts. No changes were made to engine behavior.
- EX-239 is complete and ambiguous: confirm mean -22.0, 95% CI [-68.84, +24.84]. Rung 13 remains blocked.
- M-302 pairwise ranker failed its preregistered grouped validation gate. M-301 replacement test seeds `20265956-20265963` remain sealed.
- `tasks/todo.md` routes M-303 as active. `AGENT_CURRENT.md` and the `tasks/plan.md` snapshot have been corrected from the stale M-302 routing.

## M-303 research evidence

- The proposed Macondo Stop99-lite wide-root mechanism is not new: EX-214 tested 100 roots and its 10-game confirm was -48.8 (95% CI [-102.0, +4.4]). Do not repeat it.
- A 2026 Macondo transformer static evaluator is a distinct lead. Its author reports that per-square next-move occupancy targets improved the model and that the final system used 36 million positions for the spatial-head result. Source: https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/.
- M-300 traces and manifests provide game outcomes and public board/action transitions, so outcome and spatial targets may be derivable without opening M-301. However, the usable corpus has only 24 training game groups and 8 validation groups. The 8-group replacement test remains unavailable for tuning.
- The current project venv has no PyTorch, ONNX Runtime, ONNX, NumPy, TensorFlow, or JAX. The detected graphics device is AMD Radeon 780M; CUDA is unavailable. The available Macondo ONNX is under `.tools/macondo-src`, the GPL checkout; no weights or code were copied or loaded.

## Decision and next work

The transformer is not panel-ready on the current data/runtime. Continue M-303 by identifying an implementable, distinct package or by preregistering a project-owned data expansion and compact clean-room model feasibility experiment under the 8-hour hypothesis cap. Before any strength panel: reserve fresh seeds, freeze train/validation/test groups without touching M-301, run focused correctness checks, applicable Rust/Python parity, and release build. Keep matched compute, replay completed games, and use exploration outcomes only for discovery. Formal promotion remains frozen on EX-182.

No panel, fit, or test suite was run during this review. This checkpoint records feasibility evidence, not a strength claim.
