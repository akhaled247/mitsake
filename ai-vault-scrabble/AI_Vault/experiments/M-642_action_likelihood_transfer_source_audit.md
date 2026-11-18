# M642 source audit: candidate-rack action likelihood

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, hidden-information modeling. **Status:** source audit only; no M642 data, labels, or seeds used.

## Existing mechanism

`opponent_belief.update_rack_posterior` samples candidate pre-action opponent racks by placing the observed played tiles into each proposal and sampling the unobserved leave from the public residual multiset. It also models the public refill transition. For each candidate rack, the observed action is scored against that rack's full legal action set. Proposals that do not support the observed action receive zero likelihood.

The current `_move_likelihood` and `_move_likelihood_batch` use a softmax over static equity (`equity(board, rack, move) / temperature`). The normalized-softmax path can dispatch to native scalar, batched, and deadline-budgeted implementations. There is no existing parameter for a separate leave coefficient. M642 cannot be implemented by changing only the Python posterior call's temperature.

## Required treatment implementation

Implement an opt-in research likelihood whose per-move utility is `score + gamma * leave_value`, with gamma frozen at 1.25 and temperature 6. Keep the gamma=1.0 baseline equivalent to the existing NWL23 KLv2 equity softmax. Treatment must use the same proposed racks, refill draws, RNG streams, deadlines, candidate legal-action support, and particle weighting as control. Keep production defaults and existing call sites on gamma=1.0.

Audit all three paths before collection:

1. Scalar `_move_likelihood` calculation.
2. Batched native likelihood used by normalized softmax.
3. Deadline-budgeted batch and partial-batch handling.

For each candidate rack, compare probabilities against an independently computed reference that explicitly enumerates all legal moves and evaluates `score + gamma * leave_value`. Verify gamma=1.0 parity with existing equity probabilities, gamma=1.25 parity with the Python reference, zero probability for unsupported actions, finite normalized distributions, and exact rack/transition invariants. Measure 64-particle inference cost before preregistering the game cohort; the prior 500ms cap is not presumed feasible for the new native path.

## Data and label discipline

M641 turn streams/results are closed and are not M642 inputs, including for parameter selection. A synthetic legal board/rack fixture or newly generated excluded feasibility fixture may be used for implementation/parity/runtime checks, but any new Macondo seed used for a pilot is consumed and retired before reserving the actual preregistered cohort. Freeze public predictions before opening rack labels. Compare rack-composition Brier by game against gamma=1 using common proposal randomness and the registered held-out procedure.

**Key risk:** M641 confirms the likelihood on the observed actual rack, while posterior importance weights depend on probabilities across many hypothetical racks. A better likelihood on the actual rack need not improve posterior Brier; particle degeneracy or budget fallbacks can erase the gain. This is the principal falsification target.
