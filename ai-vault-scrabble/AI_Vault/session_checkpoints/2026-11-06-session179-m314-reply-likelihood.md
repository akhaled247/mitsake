# Session 179 — M-314 live reply likelihood (2026-11-06)

## Disposition

M-314 completed its preregistered offline grouped calibration. Leave-one-game-out fitting selected `tau=3` in 20/20 folds. Held-out likelihood improved over fixed `tau=6` and uniform legal-move choice, passing the predeclared gate. This is model-feasibility evidence only; no engine change or strength claim has occurred.

## Evidence

- 218 live play replies, 20 games, 64 deterministic conditional rack proposals per reply, 13,952 rack-world evaluations.
- Exact multivariate hypergeometric correction applied to each conditional rack proposal.
- Improvement over fixed `tau=6`: +0.4866 nats/reply, game-cluster bootstrap 95% CI [0.4160, 0.5554], 20/20 folds positive.
- Improvement over uniform legal-move choice: +3.4961 nats/reply, CI [3.1804, 3.8259], 20/20 folds positive.
- Runtime: 1,408.4s, below 2h.
- Open risk: normalized all-legal-move likelihood is materially more expensive than the old best-move likelihood. Native 64-particle update must meet 6,000ms and matched-compute requirements before any panel.

## Artifacts and continuation

- Preregistration: `experiments/M-314_live_reply_likelihood_preregistration.md`.
- Results: `experiments/M-314_live_reply_likelihood_results.md`.
- Data: `experiments/M-314_live_reply_likelihood_20266169.json`.
- Reproduction: `mitsake/scripts/m314_live_reply_likelihood.py`.
- Next: EX-279, normalized softmax likelihood at `tau=3`, 64 particles, opt-in Rust path. Fresh seeds must be registered (planned `20266189-20266218`) before implementation. Run correctness/parity/release and decision-time gates before strength evaluation; keep EX-182 promotion frozen.
