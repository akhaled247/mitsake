---
title: EX-280 batched normalized posterior screen preregistration
agent_load: optional
---

# EX-280: batched normalized live-choice posterior

**Registered:** 2026-11-07, after M316 passed exact-output and timing gates and after fresh seed reservation; before the EX-280 panel. **Lane:** exploration only. Promotion remains frozen on EX-182.

## Hypothesis and mechanism

The EX-279 policy may improve playing decisions, but its serial native call path used 13.65% more search compute than uniform control, making the five-game strength comparison ineligible for confirm. M316 batched the same 64 public rack proposals into one Rust call, preserving every posterior output within `1e-12` while reducing median update time by 78.88% on 20 fixed states. EX-280 tests the same treatment policy and search settings with this batched implementation. It predicts the normalized posterior can improve play while remaining within the frozen +/-5% measured-compute band.

Treatment mechanism: reconstruct only public action and tile transitions; evaluate the observed play's normalized softmax probability over all legal replies for each public-consistent rack at fixed tau 3; use 64 particles; pass weighted opponent racks to existing depth-2 search. The Python/Rust parity and M316 exact-posterior gates have passed. No hidden rack, bag order, or Macondo private state is used.

## Frozen court

Both arms use NWL23 Macondo `macondo-simming`; Rust; depth 2; 12 root candidates from `equity_score_union`; 48 requested trials; 6,000ms end-to-end per-decision deadline; 250ms reserve; uniform root rack allocation; spread objective; max-score reply; legacy utility and transition; exact threshold 6; score-sacrifice guard on. Control opponent rack model is `uniform`; treatment is `observed_play_softmax_posterior`, with M316 batch backend enabled. Other settings remain unchanged.

Run treatment and control serially on the same seeds and seat schedule. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` and `PYTHONUNBUFFERED=1`. Record mean spread, W-D-L, score rate, per-game search time, total search time, deadline overruns, cap-hit fraction, rollout trials, posterior updates/ESS/fallbacks, and panel wall time. Use paired treatment-minus-control spread and a game-level approximate 95% interval. Pairing is by initial Mitsake seed and seat schedule; the Macondo CGP helper is separately launched for each opponent turn without an explicit opponent RNG seed, so identical opponent randomness across fresh reruns is not guaranteed.

## Seeds, budgets, advancement

- Paired screen: `20266219-20266223`.
- Conditional paired 20-game exploration confirm: `20266224-20266243`.
- Conditional treatment hasty guardrail: `20266244-20266248`.
- Fresh strength seed after reservations: `20266249`.
- Screen cap: two hours. Confirm cap: four hours. Guardrail is diagnostic only.
- Proceed to confirm only if both arms complete, treatment is not crushed (mean spread > -40 and score rate > .15), focused correctness/parity/release gates pass, and treatment/control mean Mitsake search compute is within +/-5%. If any condition fails, retire both unused conditional blocks; do not recycle seeds.

This five-game screen is exploratory. A positive result does not establish strength and cannot change champion defaults. Any future promotion still requires the separately preregistered significant-win confirm under frozen EX-182 (mean spread at least +8 with 95% CI lower bound above zero).

## Falsification and known risks

Reject the strength hypothesis if treatment is clearly harmful or if an eligible confirm fails to improve paired spread at matched compute. The screen is ineligible for confirm if measured compute misses +/-5%, regardless of observed mean. M316 speed data are fixed-position evidence only; they do not establish general strength. The M310 calibration cohort is small and comes from one opponent configuration. A batch can preserve exact likelihoods while leaving rare high-move-count rack states slow. The Macondo helper's unseeded per-turn invocation adds opponent randomness to paired games; retain actual per-game diagnostics and do not interpret replay scores as panel replication.

## Provenance

Sources: M314 live reply-choice fit; M315 EX-279 compute mismatch; M316 exact-output and timing comparison. No external implementation code is copied. See [M316 results](M-316_batched_softmax_timing_results.md), [EX-279 results](EX-279_normalized_live_choice_posterior_results.md), and seed registration in `docs/plan/benchmark-seeds.md`.
