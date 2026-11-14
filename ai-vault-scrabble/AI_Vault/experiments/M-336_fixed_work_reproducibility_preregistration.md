# M-336 preregistration: fixed-work action reproducibility

## Question

Did M-335's two same-state/same-RNG action changes arise from wall-time stopping at different trial counts, or is there another source of nondeterminism in the Rust decision path?

## Hypothesis

H336a: with a fixed completed-work budget (8 depth-2 trials) and a generous 60,000ms cap, identical state and RNG inputs produce identical selected actions on all 20 M-335 states. This predicts M-335's mismatches were caused by coarse time-cap truncation, because those states completed different trial counts across repeats.

## Method

Use the same 20 local NWL23 states and same release native engine. Run 12 candidates, 8 trials, cap 60,000ms; one warm-up plus two measured calls per state. Reset the SearchAgent RNG to the same seed before each measured call. No posterior, strategy, or default changes. Capture exact selected action, completed trials, cap status, full-call elapsed, and stage timers.

## Gates and falsification

Pass H336a if all 20 states complete both measured calls, each call completes exactly 8 trials without a cap hit, and exact action identity matches within every state. Falsify if any state differs despite identical inputs and full fixed work, or if relevant call state is not actually held constant. If fewer than 20 complete within a five-minute budget, report incomplete without threshold changes.

This diagnostic has no strength claim and uses no competitive seeds. The states are reused solely to explain M-335 runtime variability; they are not training or held-out strength data. No promotion or production-default impact.

Registered before M-336 code changes and results, 2026-11-07.
