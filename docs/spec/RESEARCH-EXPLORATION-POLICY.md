# Mitsake research exploration policy

**Approved by project owner:** 2026-10-31  
**Applies to:** new rung-13 strength hypotheses after the already preregistered EX-239 is completed.  
**Formal promotion gate:** unchanged; see [`strength-phase-s4-macondo-ladder.md`](strength-phase-s4-macondo-ladder.md).

For new hypotheses after EX-239, this policy supersedes older rung-13 phase statements that require one knob or prohibit exploration above the EX-182 budget. It does not rewrite completed experiment records or change EX-239's frozen design.

## Purpose

Let the research agent test larger, integrated changes without changing what qualifies as a rung clear. Exploration may use a different search architecture and compute budget. Its results are discovery evidence, not ladder promotion evidence.

## Two lanes

### Exploration lane

- The agent may test a coherent multi-part hypothesis, including combinations of search depth, reply policy, opponent model, sampling, evaluator, and allocation. State the hypothesis and package components before implementation; do not require artificial one-knob isolation when the components form one design.
- The agent may use up to **6,000 ms per Mitsake decision** and may choose search depth and candidate/trial allocation to fit that budget. Record the actual per-move compute used by both Mitsake and the opponent.
- Bound each hypothesis to **8 hours of agent effort**, a **5-game screen capped at 2 hours wall time**, and—if the screen is worth continuing—a **20-game exploration confirm capped at 4 hours wall time**. If a cap prevents completion, record the run as incomplete; do not infer strength from partial panels.
- A screen may stop a package after a correctness failure or a clearly harmful result. A five-game point estimate alone is not a rung decision. When uncertainty remains and the package has diagnostic or technical merit, continue within the stated cap or record the reason for stopping.
- Require focused correctness tests, Rust/Python parity where applicable, and a release build before running a strength panel. Keep tests and quality floors intact.
- Compare treatment and control at the same exploration compute budget when measuring the package's value. Also report whether it meets the official court's compute budget; separate strength from compute-for-strength tradeoffs.
- A positive exploration result may trigger ablations or a new implementation pass on fresh seeds. Do not tune on the eventual promotion-confirm block.

### Promotion lane

- Keep the official rung-13 reference court frozen at EX-182: Rust depth 2, 1,200 ms, 12 candidates, eight requested trials, `equity_score_union`, max-score inner reply, legacy rollout utility and transition, uniform rack model and allocation, spread objective, exact endgame threshold 6, and the existing score-sacrifice guard.
- A discovered package must be locked before promotion testing. Register fresh seeds and preregister the final package and analysis before seeing promotion-panel outcomes.
- Rung 13 clears only on the existing `significant_win` confirm: mean spread at least **+8** and 95% CI lower bound above **0**. Exploration screens and high-budget results cannot clear the rung.
- Champion defaults change only after the documented adoption review. High-budget-only gains must be reported as a compute-for-strength tradeoff, not as an EX-182 court clear.

## Constraints that remain

- Use legal Scrabble moves, public information only, and NWL23 for the formal ladder.
- Do not import Macondo or Quackle source code into Mitsake. Mechanism research and independent implementations remain allowed.
- Register fresh benchmark seeds before use; do not reuse or tune on held-out promotion data.
- Preserve the project test floor, artifact requirements, and clear distinction between exploration results and promotion claims.
- Rungs 14–18 remain gated on clearing rung 13.

## Current transition

EX-239's antithetic rack-pair package, court, seeds, and gates were preregistered before this policy. Complete and dispose of EX-239 under its original preregistration. Apply this exploration policy to the next hypothesis; do not alter EX-239 retroactively.
