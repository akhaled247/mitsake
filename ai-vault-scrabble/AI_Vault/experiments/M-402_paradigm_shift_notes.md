# M-402 paradigm-shift diagnosis: protected candidate gates to rack-belief quality

## Evidence and supported limitation

M-401's variable-cardinality implementation was valid on 31 fresh roots, but gated selection never displaced its incumbent. Gated protected regret was 4.795 versus 2.799 for narrow12; static protected regret was 6.034. M-398 also selected no challenger on reused roots. This retires the current protected scout/displacement family; another threshold or finalist-count retune is not justified.

Separate fresh evidence from M-386 found paired sequential halving over 12 candidates reduced finite-oracle move regret versus independent uniform allocation by 3.196 points (95% root-bootstrap CI [-4.957,-1.534]) at equal 96-call budget. M-389 found widening 12 to 48 candidates at 96 calls did not help (+1.451 regret, CI [+0.618,+3.730]). Thus broad candidate coverage is not itself the next target.

The existing opponent-belief line has a different profile: M-314's normalized all-legal-move softmax with tau=3 improved held-out live-reply log likelihood, while EX-279's five-game screen was inconclusive and ineligible for confirmation because the serial posterior treatment used 13.65% more search compute than control. M-316 later preserved exact posterior outputs and reduced median update time 78.88% with native batching (median 941.8ms to 188.3ms). EX-279 ran before that batched path was routed into the model. This creates a fresh, falsifiable integration hypothesis with a concrete causal mechanism.

## Independent formulations

1. **Decision-theoretic:** Mitsake acts under a belief over unseen opponent racks. A public action is evidence about that rack; the policy should average its move utility over the posterior. Better log likelihood is only useful if the posterior changes decisions and the full decision remains within the same compute budget.
2. **Adversarial:** The tau=3 likelihood is trained against a single opponent/court and uses Mitsake static equity to explain Macondo's action. It could be miscalibrated for a different Macondo policy, induce harmful rack certainty, or only appear useful because of unmatched compute. A held-out game win result can falsify practical value even if the M-314 likelihood result remains valid.
3. **Cross-domain / source transfer:** Bayesian best-arm methods allocate samples to distinguish likely winners, while paired common random numbers exploit covariance between alternatives. These assumptions do not directly solve rack inference. Macondo's newer rangefinder instead estimates hidden racks from observed actions, uses a hypergeometric tile prior, a softmax policy likelihood, a tunable/scheduled tau, bounded mini-simulation budgets, and refinement/imputation. Mitsake independently has a simpler tau=3 posterior and an exact-output batched evaluator; first test the known compute bottleneck before importing Macondo's much more expensive refinement architecture.
4. **Algorithm inventor:** Preserve the current posterior distribution and change only the execution mechanism from per-rack serial likelihood evaluation to M-316's native batch path. This isolates whether compute matching, rather than posterior quality, blocked the previous screen.
5. **Experimental scientist:** Re-run the frozen five-game paired screen on fresh seeds with the batched path. Require both M-310 audits, exact paired seeds/seats, no truncation, unchanged 6,000ms decision cap, and the original +/-5% compute gate. A five-game screen is advancement evidence only; it cannot establish strength. Any confirm uses a conditional fresh seed block and the frozen criteria.
6. **Performance engineer:** M-316 reports exact output parity for 20 held states and substantial median savings, while tail updates remain state-dependent. The primary mechanism test is end-to-end compute per actual panel decision, including inference and deadline overruns, not isolated kernel speed.

## Registered next hypothesis (M-402)

**H1:** Routing the already validated tau=3, 64-particle normalized posterior through the exact-output batched implementation will bring mean complete Mitsake decision compute within +/-5% of the uniform-rack control on a fresh paired Macondo-simming screen, while avoiding a crushed result.

**Treatment:** Existing `observed_play_softmax_posterior` with normalized all-legal-action likelihood, tau=3, 64 particles and batched Rust likelihood; fixed NWL23/depth-2/12 candidates/48 trials/spread/legacy settings and 6,000ms decision deadline. **Control:** the same frozen configuration with uniform opponent racks. No source copied from Macondo; no code license transfer is needed.

**Prediction:** Batched inference reduces end-to-end compute overhead enough to pass the preexisting +/-5% gate. If both arms finish, treatment is not crushed, compute matches, and integrity/correctness gates pass, proceed only to the already conditional 20-game fresh-seed exploration confirm. No champion/default/promotion inference at the screen stage.

**Falsification:** Any invalid posterior, audit/privacy failure, panel truncation, treatment crushing (mean spread <= -40 or score rate <= .15), or mean compute difference outside +/-5% blocks confirm. No tuning on the screen.

## External source notes

- Macondo `v0.13.8`, release commit `d69baf9` (GPL-3.0 repository): release notes list rack-inference replay, ordering diagnostics, leave-value term, and inference work. `rangefinder` API docs expose `SetBudget` in mini-sim evaluations, tau scheduling, bounded refinement rounds, posterior summaries, ESS, calibration/imputation diagnostics, and proposal-mode controls. The API documentation states that pinned lower tau means a stronger-optimal-play assumption. Transferable experiments: compare calibrated opponent-specific tau and bounded posterior refinement after the present compute-matched baseline. Falsifiable prediction: a new posterior method must improve held-out action likelihood or paired playing strength at equal whole-decision compute. Do not copy source code without a separate license review.
- Macondo's “How does Macondo work?” page describes a default two-ply truncated Monte Carlo ranking: equity-sort all legal moves, sample opponent racks and draws for a top subset, then compare spread and leftover equity. It also describes exact endgame search and notes that leave values need calibration. This reinforces keeping the NWL23 Macondo-simming court and distinguishing full-game strength from a fixed evaluator's finite-oracle regret.
- Russo (2020), “Simple Bayesian Algorithms for Best-Arm Identification,” *Operations Research* 68(6):1625–1647, proposes top-two probability sampling and related adaptive allocation for finite noisy alternatives. Its decision is a best-arm recommendation under a posterior; Scrabble candidate returns share random worlds and are correlated, so only the allocation principle transfers, not its independent-noise guarantees.
- Komiyama, Jang & Honda (AISTATS 2026), “Rate-optimal Design for Anytime Best Arm Identification,” PMLR 300:748–756, presents Almost Tracking for anytime best-arm identification without preknown total budget. Transferable later if Mitsake introduces a genuine online stopping process; it does not directly address hidden racks or common-world covariance.
- Pearce, Branke & Poloczek (2022), “Bayesian Optimization Allowing for Common Random Numbers,” *Operations Research* 70(6):3457–3472, models seed-specific correlated outcomes and adaptively chooses design/seed evaluations. This supports modeling covariance explicitly in future allocation work; Mitsake M-376/M-386 already established useful paired sampling, and a Gaussian-process surrogate would be premature before candidate return structure warrants it.

URLs and source versions:

- Macondo method: https://domino14.github.io/macondo/howitworks.html (accessed 2026-11-10)
- Macondo v0.13.8 release, commit `d69baf9`: https://github.com/domino14/macondo/releases/tag/v0.13.8
- Macondo rangefinder API v0.13.8: https://pkg.go.dev/github.com/domino14/macondo@v0.13.8/rangefinder
- Del Solar, Bayesian Rack Inference in Macondo (2026-04-26): https://www.cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/
- Russo (2020): https://doi.org/10.1287/opre.2019.1911
- Komiyama et al. (2026): https://proceedings.mlr.press/v300/komiyama26a.html
- Pearce et al. (2022): https://doi.org/10.1287/opre.2021.2208

## Reproduction lineage and limits

Relevant local artifacts: `M-314_live_reply_likelihood_results.md`, `EX-279_normalized_live_choice_posterior_results.md`, `M-316_batched_softmax_timing_results.md`, `M-385_low_budget_paired_racing_results.md`, `M-386_fresh_position_paired_racing_results.md`, `M-389_candidate_support_results.md`, and the M-401 result/manifest. EX-279's conditional seeds were retired; M-402 must use fresh seeds beginning at 20267100. The old 5-game outcome is not a training result for screen thresholds and is not a strength claim.
