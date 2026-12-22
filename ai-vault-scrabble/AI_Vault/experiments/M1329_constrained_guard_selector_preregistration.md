# M1329 preregistration — constrained score-guard selector activation

## Question

When the current native 6-candidate × 4-trial depth-one search's raw rollout winner violates the existing static-rank-one immediate-score floor, how often would the best *already-evaluated* score-feasible runner-up replace the current guard's static fallback? This is an outcome-blind activation screen for one exact selector mechanism. It is not a value or strength test.

## Fresh public cohort

Generate 40 fresh max-score self-play development games using seeds 13290001–13290040. Take the first player-0 public state in each with bag count 20–45 and at least 10 board tiles. Do not screen by play outcome, board quality, guard result, or the later analysis. Use local NWL23 only. No hidden rack, future bag, terminal outcome or official benchmark seed is used.

At each state run the exact existing native SearchAgent depth-one path: equity candidate pool, six ranked roots, four *independent per-root* opponent-rack samples, existing sampling/seed contract, hard 2,000ms decision cap and the current score-sacrifice guard. Do not enable paired/common-rack sampling. Record actual completed work, per-root score and full-trial estimate; preserve candidate ordering. If any root is incompletely sampled, mark the state incomplete and exclude it from selector comparison while reporting it in the denominator.

## Frozen comparison

Control is the current raw-rollout winner followed by the current optional equity-lead floor (none in this registered production configuration), then the existing score guard: a lower-score raw winner falls back to static rank one. Treatment is a diagnostic-only constrained argmax over the same six roots and same completed estimates, retaining only moves whose immediate score is at least static rank one's score; choose the maximum estimate with existing first-in-ranked-order tie behavior. Apply the existing lead floor relative to static rank one after selecting the constrained winner. Never admit a lower-scoring move. Do not change or enable a production default.

For full-work states, independently reconstruct the control action from recorded estimates and require exact equality with the native action before counting treatment differences. Report candidate score-feasible cardinality, raw vetoes, states with a non-static feasible runner-up, control/treatment differences, completed/incomplete roots, measured root time and hashes. Persist no word-bearing move identities or hidden information.

## Decision gate

If fewer than 30/40 states have complete six-root estimates, or if the constrained selector differs from current control on fewer than 4 complete states, stop as infeasible/no useful activation. Otherwise this permits only a separately preregistered fresh terminal-value test on distinct root/world seeds. The observed development estimates themselves are not value evidence and cannot be reused as outcome labels. No gate, floor, support, sampling, tie behavior, or work budget may be retuned after results.

## Implementation and integrity

Expose the existing native per-root full-trial means without changing selection behavior. On deadline/partial fallback, return no complete-estimate vector. Add a pure selector helper for the diagnostic and mirror its edge semantics in Python; do not route production decisions through it in M1329. Focused selector/API parity tests plus required route-specific correctness checks apply. Keep NWL23, KLV2, racks, boards and word-bearing traces local. No cloud calls or opponent strength claim.

## Rationale and prior work

M1270 showed the guard changed 37.66% of raw choices and improved its selected roots over raw on a common depth-two proxy, while M1272 found no external-strength gain for guard versus raw. M1312 showed leave/reply perturbations were often vetoed. M1319 found static rank one was the only score-feasible root on 8/16 fresh states, leaving a plausible runner-up opportunity on the rest. No prior result compared the best eligible rollout runner-up against the static fallback with the same actual independent root samples. The mechanism comes from the explicit constrained-choice gap in LUNA_ENGINE_IDEAS_05.md.
