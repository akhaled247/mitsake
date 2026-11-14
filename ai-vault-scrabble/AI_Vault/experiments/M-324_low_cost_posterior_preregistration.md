---
title: M-324 low-cost observed-play posterior particle ablation
agent_load: optional
---

# M-324: Low-cost observed-play posterior particle ablation

## Motivation and hypothesis

The EX279/280 tau=3, 64-particle posterior had held-out live-choice fit evidence and exact serial/batch parity, but treatment search time remained 13.65% and 9.90% above uniform controls. `mean_search_ms_per_decision` already includes posterior inference. M316's batched update median was 188 ms on isolated positions; EX280 separately logged 237 ms/decision. Test whether fewer latent racks retain predictive signal at a fraction of the compute.

Hypothesis: 8 or 16 public-consistent rack worlds, normalized over all legal moves, preserve positive held-out log-likelihood advantage over fixed tau6 on grouped live replies, while substantially reducing update time. This is a model/runtime feasibility study only; M310/M314 replies are reused discovery data and cannot serve as independent strength confirmation.

## Frozen data and method

- Use the same immutable M310 live turn trace and 218 eligible opponent play replies across 20 games used by M314.
- Budgets: exactly 8, 16, and 32 worlds, evaluated in ascending order. Temperature grid and fold-specific fitting remain M314's frozen grid; do not retune it after viewing outcomes.
- For each reply, reuse `_reply_seed(seed, turn)` and generate each particle budget from the same RNG seed, so 8 and 16 are prefixes of 32. Preserve exact hypergeometric conditioning mass, all-legal-move normalized softmax, public-only data, and game-group leave-one-out validation.
- No new feature, opponent behavior, action cut, or temperature change. Existing 64-world M314 result is the reference.
- Complete all 218 replies for each budget; per-budget wall cap 7,200 sec; no parallel AI inference. Stop a budget on integrity errors or cap, and do not score a partial fold set as a pass.

## Outcomes and gates

Primary quality: held-out mean log-likelihood advantage per reply versus fixed tau6, with M314's game-cluster bootstrap 95% CI. A candidate budget passes the exploratory predictive gate only if the interval lower bound is above zero, at least 18/20 folds improve on fixed tau6, and at least 18/20 folds select tau=3 or its neighboring grid point (2 or 4). Uniform comparison is reported descriptively; do not change criteria.

Runtime: record full offline wall time/world and, for any budget passing quality, run a separate frozen-state native timing test on the same 20 M315 updates using common RNG seeds. Report median/p90/max and posterior-vs-64 total-variation over rack support, ESS, and root-action agreement on the 20 states. A feasible budget must have median native update <=40ms (to target the EX280 +/-5% compute band), p90 <=100ms, no fallback/parity errors, and >=16/20 root-action agreements with the 64-world posterior. This is a screening threshold, not strength evidence.

Reject all reduced budgets if none passes both fit and runtime screens. If quality passes but runtime or decision agreement fails, classify as an approximation tradeoff and do not run strength. If multiple pass, retain the smallest budget as the next candidate; the held-out set remains discovery-only, and a fresh future live-reply cohort is required before any strength panel.

## Reproduction and resource bounds

Create one script that invokes the frozen M314 likelihood function for budgets 8/16/32 and writes one raw JSON per budget, retaining per-reply values, fold outputs, runtime, script hash, trace hash, and exclusions. Cap the whole three-budget run at 4 hours and each native timing screen at 30 minutes. No strength seeds are reserved or consumed by this diagnostic. No champion/default or frozen EX-182 promotion setting changes.
