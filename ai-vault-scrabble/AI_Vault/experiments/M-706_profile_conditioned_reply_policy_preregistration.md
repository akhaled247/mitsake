# M706 preregistration: frozen profile-conditioned depth-2 reply policy

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (streak 1 after M705 Belief). **Secondary family:** Evaluation/utility. **Class:** fresh competitive panel exploration; not an official promotion confirm.

## Hypothesis and causal mechanism

M704 established out-of-sample action-likelihood heterogeneity for the two pinned Macondo profiles. Its selected high/low-bag static-equity softmax temperatures were HASTY T2/T2 and SIMMING T6/T6, versus equal-profile shared T4/T4. M705 showed that inserting those maps into rack-composition inference did not transfer uniformly and missed its uniform-reference guard. M706 tests a separate downstream use: in Mitsake's depth-2 rollout, sample the simulated opponent reply from the frozen profile-specific softmax rather than assume a deterministic maximum-score reply.

**Prediction:** under the same 1,200 ms decision clock and root candidate/trial settings, the profile-matched softmax reply policy will improve paired score spread against the matching Macondo profile compared with current `max_score`, with the largest gain in its matching profile. The mechanism is successful only if choices change through a legal full-support reply draw and the treatment retains sufficient completed-search throughput under that clock.

M704 development-selected maps are fixed inputs; M704 confirmation and all M705 labels/results are prohibited from fitting, tuning, or selecting M706 behavior. M705 may motivate the question but cannot be pooled into M706 outcomes. Profile identity is supplied by the pinned opponent configuration in this controlled evaluation; this does not claim online profile identification.

## Arms and frozen settings

Three SearchAgent arms, all otherwise identical:

1. **Current control:** depth-2 rollout, `reply_eval=max_score`.
2. **Shared policy control:** full-legal-action static-equity softmax, T4 in both bag phases.
3. **Treatment:** full-legal-action static-equity softmax using M704's frozen map for the opponent profile: HASTY T2/T2; SIMMING T6/T6. Phase is determined from the public projected bag count immediately before the simulated opponent action, using the same boundary (>=10 versus <10) as M704.

Use the frozen NWL23/Macondo v0.13.9 setup and the same 12 root candidates, `equity_score_union`, eight depth-2 trials, legacy rollout utility, native Rust backend, 1,200 ms per-decision cap, seat alternation, and all other EX043 settings in every arm. Do not change candidate sets, trial counts, utility, clock, lexicon, opponent settings, seed policy, or statistical thresholds after observing results. Reuse the existing native streaming softmax where exact; generalize its temperature selector without changing move generation or equity calculation. A pure-Python fallback is not eligible for panel use.

## Staged procedure and compute gates

**Tier 1 correctness:** focused Rust tests must cover all three temperature schedules at projected bag counts 0, 9, 10, and 12; action probabilities must match an independent full-legal-action equity-softmax oracle within 1e-12 on frozen small fixtures; same seed/state must reproduce the sampled legal move; different temperatures must produce the expected categorical probabilities on a deterministic synthetic action set. SearchAgent config validation must reject profile modes outside serial depth-2 eligibility. Existing baseline modes and defaults must retain parity.

**Tier 2 local feasibility:** use fresh local legal positions not drawn from M704/M705 artifacts, fixed common state/rack/draw scenarios, and 1,200 ms clocks. Require 20/20 arm runs to return legal moves; treatment deadline-overrun fraction <=1%; median completed root trial count at least 80% of max-score control; and the profile schedule passed to native reply sampling must match the phase/profile truth table. Freeze implementation, loaded native binary, runtime, and test outputs before any Macondo seed invocation. If any gate fails, stop and dispose without external seeds; do not relax the gates.

**Tier 3 paired Macondo screen:** reserve 30 fresh game seeds/profile after Tier 1, Tier 2, compile, CLI, and source/runtime freeze pass. Run all three arms on each same seed (common initial random stream); alternate Mitsake's seat by seed index identically across arms. HASTY and SIMMING blocks are separate strata. Complete all games to terminal settlement. One total 7,200-second wall cap; any runner/helper failure, incomplete arm/game, hash mismatch, legality/replay failure, or seed/seat imbalance invalidates and retires the full launched block. No replacement seeds. Keep arm outcomes sealed until all three blocks pass integrity and the paired analysis inputs are frozen.

## Outcomes, analysis, and falsification

Primary endpoint: treatment-minus-current-control final spread, paired by seed; average paired differences within profile and weight HASTY/SIMMING equally. Compute a two-sided 95% paired bootstrap interval with 20,000 replicates, resampling seed pairs independently within profile, PCG64 seed **70620261117**. Report each profile separately and together. Report W/D/L, move/action changes, decision latency, deadline overruns, full trials completed, and treatment/shared-control throughput. The shared-T4 contrast is secondary and diagnostic.

A competitive exploration signal requires primary mean >= **+8 spread points** and 95% paired-bootstrap lower endpoint >0, integrity pass, at least 29/30 complete paired seeds/profile, no treatment-control asymmetry in missingness, and Tier 2 runtime gates retained in the panel. This does not satisfy official EX-182 promotion: champion changes remain gated by the repository's independent court and adoption rules.

Falsification for this tested package: with integrity and compute gates passed, primary 95% upper endpoint <=0. If the interval crosses zero, or support/completion/runtime gates fail, classify as inconclusive or infeasible as appropriate. A positive result in one profile with harm in the other is profile-conditional, not general superiority. Do not inspect repeatedly, replace seeds, refit maps, or change the objective after the one-shot analysis.

## External transfer and provenance

Richards & Amir's Scrabble work uses action likelihoods to update hidden-rack beliefs and biases simulation; M706 instead uses a probabilistic action model to choose a simulated reply, so the historical result does not imply M706 strength. Macondo's notes describe equity-ranked legal moves and search over selected candidates, motivating use of the engine's own static-equity feature. Ge et al.'s poker work studies balancing exploitation against model error; M706 does not implement their algorithm, but preserves the current max-score and shared-T4 arms and reports profiles separately. No third-party source code is copied.

- Richards & Amir (IJCAI 2007): https://ijcai.org/proceedings/2007/239
- Macondo notes: https://domino14.github.io/macondo/howitworks.html
- Ge et al. (ICML/PMLR 2024): https://proceedings.mlr.press/v235/ge24b.html

## Proposed seeds and current state

Proposed fresh Macondo seed pairs: HASTY **20296618-20296647**; SIMMING **20296648-20296677**. The same seed is deliberately reused across the three arms solely as a paired common-random-number design within M706; no seed is reused across profiles or from prior experiments. These ranges are **not reserved or to be invoked** until all registered pre-data gates and a full implementation/runtime freeze pass. Next unused seed remains **20296618**. No production/default/champion/EX-182 change.
