# M639 preregistration: phase-aware posterior in depth-2 search

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2 if completed substantively). **Class:** fresh paired strength screen derived from EX-182; not an official ladder or promotion result.

## Hypothesis

Replacing the fixed T3 likelihood with M632's fixed T6 likelihood only for high-bag observed opponent actions (the M638 high-phase boundary) improves Mitsake's average game spread against Macondo v0.13.9 `SIMMING_BOT` when both arms use identical 64-particle inference, search settings, and a fixed per-decision budget. The test is the prediction-to-decision link; M638's predictive outcomes are not reused as strength observations or tuning data.

## Arms and collection

- Control: current `observed_play_softmax_budgeted_posterior`, fixed T3 at every phase.
- Treatment: new opt-in `observed_play_softmax_phase_budgeted_posterior`; use T6 iff the bag before the observed opponent action was >=10 and the current public bag is >=10; otherwise T3. The pre-action bag is the saved public view immediately before the opponent acted. No other inference or search change.
- Both arms use 64 particles, 64-particle batches, normalized softmax, 500ms inference cap, same deterministic seed derivation, and no rack-label access. Same 8 trials, 12 candidates, depth 2, 1200ms rollout cap, `equity_score_union`, `max_score`, legacy utility, and **2500ms total decision deadline**.
- Collect 20 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` games in each arm with the same game seeds **20270963-20270982**, same index/seat mapping, one thread, pinned master seed, and the repository venv. The seed block is reserved only for this experiment. Run the control and treatment as separate arms, never interleave outcomes to change code or settings.
- Match EX-182's helper context of **1200 seconds**, Macondo build, lexicon, opponent and search court. Hard cap: **7200 seconds per arm**. At the first helper failure, timeout, panic, source/hash mismatch, or incomplete seed, stop and retire the complete block; do not retry, replace, or conditionally continue.
- Freeze code, binaries, lexicon, environment, seed mapping, collector, analyzer, and time policy before launching either arm. Preserve every game and turn artifact. No 16-ply truncation: this screen measures completed game spread.

## Endpoints and gates

- Primary: paired per-seed difference in Mitsake spread, treatment minus control, across 20 common-random-number seed/seat assignments. Report mean and two-sided paired t 95% CI (df=19), win/draw/loss, spread by seat, and game-cluster bootstrap as a sensitivity analysis with a frozen seed.
- Screen advancement signal: mean >= **+8 points/game** and paired t 95% lower endpoint > **0**. This permits only a separately preregistered held-out confirmation. A mean <=0 with upper endpoint <0 is a harm signal; all other outcomes are inconclusive. No tuning or claim from this screen.
- Compute guardrail: each arm must finish all 20 games; report per-decision wall distributions and deadline overruns. The treatment/control median decision-wall ratio must be <= **1.05**, p95 for each arm <= **3000ms**, and neither arm may exceed 3500ms on any decision. Failure means no strength inference even if spreads favor treatment.
- Integrity: both arm artifacts must replay; exact seed, seat, opponent, settings, source/runtime hashes and game counts must match. The treatment phase branch must be exercised in at least 10 distinct games and its T3 branch in at least 10; otherwise implementation exposure is insufficient and the screen is infeasible.

All criteria are frozen before data. This is an incremental posterior comparison, not T6-versus-uniform adoption evidence and not a champion comparison. No default, champion, EX-182 baseline, official rung, or promotion change is authorized. M638 outcomes and labels cannot be used for strength analysis or implementation tuning. After this second consecutive Belief-family experiment, the next substantive experiment must switch family and compare at least three distinct-family candidates under the research-diversity policy.

## Reproduction

After the implementation freeze is written and verified, record the exact arm commands and hashes in the collection manifest. Do not run either arm before the preregistration and freeze are complete.
