# EX-273 — fixed-budget Top-Two Thompson root allocation

**Status:** preregistered before implementation.  
**Date:** 2026-11-05  
**Rung:** 13 exploration only; no high-budget result can clear it.  
**Source:** Russo, *Simple Bayesian Algorithms for Best Arm Identification* (COLT 2016), https://proceedings.mlr.press/v49/russo16.html.

## Hypothesis

At a fixed 768 rollout jobs per decision, a fixed-budget Top-Two Thompson sampler over a wider 24-play root set will choose better Scrabble moves than uniform allocation of 64 jobs over the top 12 plays. Top-Two probability sampling was designed for best-arm identification under a fixed measurement budget: it concentrates measurements on the likely best option and its most dangerous challenger. Here each root play is an arm, and each legal depth-2 rollout is a noisy measurement of that move's mean spread value.

This is distinct from EX-209 sequential halving, EX-214 Stop99-lite, EX-228/229 PUCT, EX-260 UCB-V, EX-266 Gumbel selection, and EX-272 WU-UCT. Those methods were tested and are closed. EX-273 uses posterior best/second-best sampling with a fixed 768-job budget and a 24-root candidate set; it is not a retune of an earlier exploration constant. No source code or tables are copied.

## Frozen treatment and matched control

Common settings in both arms: Rust engine, NWL23 `macondo-simming`, rollout depth 2, max 6,000ms per decision, four rollout workers, `equity_score_union`, spread objective, uniform opponent racks, legacy rollout utility/transition, max-score reply, exact endgame threshold 6, score-sacrifice guard on, and all other EX-182-compatible defaults. Treatment and control share all settings except root count/allocation.

| Arm | Candidate roots | Job budget | Allocation |
|---|---:|---:|---|
| Treatment | 24 | exactly 768 complete depth-2 rollout jobs maximum; 6,000ms hard decision ceiling | Minimum 8 completed/reserved jobs per root; adaptive fixed-budget Top-Two Thompson sampling thereafter; 64 jobs/root ceiling |
| Control | 12 | exactly 768 complete depth-2 rollout jobs maximum; 6,000ms hard decision ceiling | Fixed 64 jobs/root, with the same root ranking prefix as treatment |

The treatment sampler uses an independent Normal-Inverse-Gamma posterior per root, initialized with a weak zero-centered prior (mean 0, effective prior count 0.01, variance scale 10,000 points squared, shape 2). Each scheduler batch samples posterior means for all eligible roots, identifies the best and second-best sampled roots, and chooses between those two with probability 0.5. Initial coverage is eight jobs/root. Selection samples use a deterministic scheduler RNG derived from the search seed; rollout RNG streams remain independently pre-sampled under the existing game RNG. In-flight jobs count against a root's 64-job ceiling. The final move is the eligible root with the greatest completed empirical mean. The engine reports scheduler seed, posterior visits, total jobs, best/runner-up, and timeouts.

The two arms use the same game seed block but are run serially. Report per-decision measured Rust search time, generated/completed/fallback jobs, candidate-generation time, cap hits, deadline lateness, opponent time where the harness exposes it, and treatment/control mean actual compute. A panel is considered compute-matched only if mean actual Mitsake compute differs by at most 5% and each arm meets the registered deadline gate (at most 5% of decisions more than 100ms late, none more than 500ms late). If total completed rollout jobs differ, treat the matched-compute comparison as failed and report both results descriptively.

## Validation and stop gates

Before the first screen: focused Rust scheduler tests (posterior update/sample determinism, top-two identification, budget conservation, min/max root visits, in-flight bounds), focused Python bridge/CLI/replay tests, Rust/Python candidate-order parity at 24 roots, and `maturin develop --release`. No full pytest requirement is added solely by this preregistration; existing quality floors remain in force.

Run the paired five-game treatment/control screens on `20265964-20265968`, serially, with each five-game arm capped at two hours. Replay every completed game with identical flags. Continue to the paired 20-game exploration confirms on `20265969-20265988` only if both screens complete, the treatment screen is not clearly harmful (mean spread greater than -40 and score rate above .15), scheduler/correctness gates pass, and compute/deadline gates pass. The paired confirm has a combined four-hour wall cap; if exceeded, classify it incomplete and make no strength inference. Run the treatment `macondo-hasty-cgp` guardrail on `20265989-20265993` only after a complete confirm and only as a non-collapse diagnostic.

If the screen is harmful, correctness fails, or compute/deadline matching fails, do not run the confirms. Report the reason and retire all unused conditional reservations. A completed screen is discovery evidence only.

## Analysis and decision

Primary exploration estimand: paired seed treatment-minus-control spread over five screen games; if eligible, the same paired mean and 95% t interval over 20 confirm games. Also report each arm's absolute mean spread and 95% CI, score rate, W-D-L, cap-hit fraction, actual compute, job accounting, and replay divergence. The paired 20-game result is eligible for continued exploration only if its mean is positive and its 95% CI lower bound is above zero; otherwise retain/reject based on the full diagnostics and preregister a new hypothesis on fresh seeds. A positive exploration result is not a rung clear.

Formal rung promotion remains frozen to EX-182. Any discovered package must be locked and tested in a separately preregistered EX-182 confirm with mean spread at least +8 and 95% CI lower bound above zero. Do not tune this sampler or any treatment component on promotion seeds.

## Seed registration and effort caps

Registered blocks are recorded in `docs/plan/benchmark-seeds.md` before this preregistration and any implementation. Total M-303 hypothesis effort is capped at eight hours. Screen cap is two hours per five-game arm; eligible paired confirm cap is four hours combined; conditional guardrail cap is two hours. If any cap stops a run, record it incomplete and do not infer strength from partial games.
