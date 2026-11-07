---
title: EX-278 posterior-weighted information-set response search preregistration
agent_load: optional
---

# EX-278: posterior-weighted ISMCTS opponent responses

> **Superseded before panel use (2026-11-06).** M-309 was reframed as the live forensic audit. This preregistration remains for history; its seeds were retired unused. A partial implementation attempt was removed before compilation or panel execution. No EX-278 strength evidence exists.

**Registered:** 2026-11-06, after fresh seed registration and before implementation or strength panels. **Rung 13:** blocked. This is an exploration experiment only.

## Hypothesis and intervention

The combined fixed observed-play rack posterior and shared information-set response search will improve root move choices against `macondo-simming` because ISMCTS response visits will be allocated across racks weighted by the public move history, rather than uniform determinizations. Neither component alone is repeated: EX-222's posterior likelihood/temperature is frozen, and EX-242's uniform-world ISMCTS was harmful.

**Single primary intervention:** enable Rust ISMCTS rack response search using the current `observed_play_posterior` particles as the determinization distribution. On each ISMCTS iteration, draw a posterior rack proportional to its normalized particle weight, subject to exact feasibility against the current unseen multiset. If the posterior is absent, has no feasible positive-mass particles, or fails structural validation, sample uniformly from the unseen pool and increment an explicit fallback diagnostic. Do not alter posterior temperature, likelihood features, particle count, rack support, ISMCTS UCB constant, root/reply set, utility, or response evaluation. The same root candidates, full-game rules, and move generator remain in use.

## Court

Both arms: Rust; NWL23; depth 2; up to 12 `equity_score_union` candidates; 64 requested trials; spread objective; legacy rollout utility/transition; max-score fallback reply; exact endgame tile threshold 6; score-sacrifice guard on; a 6,000 ms rollout cap inside a 6,000 ms end-to-end decision deadline with a 250 ms reserve; Macondo simulation timeout 1,200 seconds; `PYTHONUNBUFFERED=1`.

Treatment adds `--search-opponent-rack-model observed_play_posterior --search-depth2-ismcts-rack-response`. Control uses the same court without either option. Both arms run serially on the same seed block, under the policy's two-hour cap per five-game panel. Count rack-inference and response-search elapsed time in total compute. Report both Mitsake and Macondo actual per-move search compute. A treatment/control mean compute difference above ±5% bars further promotion of the exploration package.

## Seeds and decision rules

- Paired screen treatment and control: `20266139-20266143`.
- Conditional paired 20-game exploration confirm: `20266144-20266163`.
- Conditional treatment guardrail versus `macondo-hasty-cgp`: `20266164-20266168`.

The seed blocks were registered before this preregistration and implementation. The confirm proceeds only if both five-game panels finish, treatment is not crushed (mean > -40 and score rate > .15), the treatment/control compute gate passes, and correctness, parity, and release-build gates pass. If eligible, run the paired confirm within the four-hour combined cap. The hasty guardrail is diagnostic non-collapse only and runs only after the treatment screen is eligible. Retire every unused seed; never recycle it. No tuning or selection uses these screen/confirm seeds beyond the stated gates.

Exploration decisions: report mean spread and 95% CI for treatment and control, paired seed deltas and CI, score rate, actual compute, cap hits, particle ESS, unique posterior racks sampled, invalid-particle and uniform-fallback counts, ISMCTS iterations/visits/availability, endgame diagnostics, replay agreement/divergence, and loss patterns. Replay each completed game with matching flags. A screen or exploration confirm cannot clear a rung.

## Correctness and implementation gates

- Validate posterior rack length, tile multiplicities, finite nonnegative weights, and feasibility against unseen counts before sampling. Normalize only the valid support. Preserve deterministic RNG behavior for fixed inputs.
- Unit-test weighted categorical boundaries, zero/invalid weight support, duplicate posterior racks, unseen-multiset rejection, and uniform fallback. Test ISMCTS response legality/availability for a posterior-selected rack.
- Add configuration checks so the integrated option cannot be mixed with unregistered search features; keep it default-off.
- Run focused Python config/integration tests, Rust weighted-sampling/legality tests, Rust/Python parity where applicable, and `maturin develop --release` with `VIRTUAL_ENV` set to `ai-vault-scrabble/.venv`. Do not weaken quality floors. Do not run pytest during a strength panel.

## Frozen promotion lane

EX-278 can only inform a subsequent adoption decision. Rung 13 still requires a separately preregistered significant-win confirm on the frozen EX-182 court: Rust depth 2, 1,200 ms, 12 candidates, eight requested trials, `equity_score_union`, max-score reply, legacy utility/transition, uniform rack model/allocation, spread objective, exact threshold 6, and score-sacrifice guard. Clear only with mean spread >= +8 and 95% CI lower bound > 0. Do not tune on promotion seeds.

## Provenance

Adapt the published ISMCTS availability-adjusted information-set sampling (Cowling, Powley & Whitehouse, 2012, [DOI](https://doi.org/10.1109/TCIAIG.2012.2200894)) and observed-play Bayesian rack weighting (Richards & Amir, IJCAI 2007, [paper](https://www.ijcai.org/Proceedings/07/Papers/239.pdf)). Implement independently. Do not copy GPL Macondo source, third-party source code, lexicon-derived rack tables, or model artifacts.
