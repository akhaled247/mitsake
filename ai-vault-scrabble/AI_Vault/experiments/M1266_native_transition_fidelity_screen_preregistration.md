# M1266: native depth-2 transition fidelity screen

Date: 2026-12-21

## Question

Does the native legacy depth-2 transition choose roots with lower value under
the existing `legal_state` transition on separate public M1126 positions?

## Frozen design

- Freeze one median playable view from game 1 of each M1126 control cluster
  (40 positions), with public view, trace line, and SHA-256 source hashes.
- Rank the same six equity roots in every state. Evaluate every root under
  `legacy` and `legal_state` using 16 common discovery racks and common
  evaluator seeds. Select one root per transition on these worlds. Evaluate
  both selected roots under `legal_state` on 32 fresh common held-out racks.
- For each position, select one root by each transition's 16-world mean.
  Primary value is the held-out `legal_state` value of the legal-state-selected
  root minus the held-out `legal_state` value of the legacy-selected root.
- Bootstrap positions by source cluster with 20,000 resamples.

## Gate and limits

Advance only if the mean held-out value difference is positive, the two-sided
95% cluster-bootstrap lower bound is above zero, the transitions select
different roots on at least 8/40 positions, and all planned calls complete.
Otherwise reject the claim that this transition mismatch is a demonstrated
root-value loss on this cohort. This is a diagnostic against the native
`legal_state` evaluator, not authoritative game-outcome or strength evidence.

Seeds: discovery racks/evaluator 126601021; held-out racks/evaluator
126601121; bootstrap 126601221. No match seeds or game outcomes are used.
