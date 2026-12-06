# M944 preregistration: M936 terminal fix on the production depth-two path

## Question

On fresh reachable NWL23 bagless positions with at least one legal outplay, does the M936 terminal correction change the selected root action when candidates are evaluated through the production legacy depth-two rollout path? Does the corrected value equal the exact terminal settlement for every outplay and preserve every non-outplay value?

M942 exposed that the prior batch diagnostic bypasses this production path. M944 adds a batched, fixed-world diagnostic that calls the same `depth2_trial_value` implementation used by SearchAgent and toggles only the new terminal early return. This is position-level mechanism evidence, not a match-strength study.

## Frozen conditions

- One frozen Rust/Python build and one native binary. Control invokes the exact same legacy depth-two function with `terminal_outplay_exact=false`; treatment uses `true`. No source, binary, candidate list, or compute setting differs between conditions.
- Use fresh NWL23 Greedy-vs-Greedy games with seeds `9441001-9441100`, max 160 plies/game, 1,800 second total cap.
- At a bag-empty state with more than six combined rack tiles and at least one legal outplay, enumerate all legal plays and evaluate them on the actual opponent rack as one common fixed world. Both toggle modes receive the same board, rack, legal roots, opponent rack, and RNG state.
- Both toggle evaluations run sequentially inside one process on one core. The measured time is diagnostic native evaluation time only.

## Safeguards and outcomes

Before action selection is analyzed: require all 100 games, at least 20 paired outplay states, exact seed list and loaded binary hash; every treatment outplay value must equal root score plus twice opponent rack face value within `1e-6`; every non-outplay value must match control within `1e-6`; all action identifiers and score vectors must be well-formed. Any failure stops and suppresses the selected-action comparison.

Primary descriptive endpoint: treatment-minus-control change in the fraction of reachable outplay states where the selected action is an outplay, summarized with a two-sided 95% Student-t interval clustered by game seed. Also report best-action disagreement and diagnostic evaluation wall time by toggle. No production change or competitive claim is authorized by this experiment. A changed action requires a separate fresh matched-game strength study before promotion.
