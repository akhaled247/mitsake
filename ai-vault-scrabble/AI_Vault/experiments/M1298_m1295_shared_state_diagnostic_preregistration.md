# M1298 M1295 shared-state decision postmortem

**Scope:** exploratory diagnostics of the completed M1295 panel only. No new matches, seed reuse, candidate tuning, learner labels, or strength/adoption claim.

## Question

Did E4+S8 budget96 spend its extra game-total compute on decisions different from the 6x4 champion, when both panel arms reached the exact same actor-public state? This separates decision-cost growth from visible policy changes before paths diverge.

## Fixed data and procedure

Use only the frozen M1295 control and budget96 panel summaries and turn telemetry. Pair games by the existing `game_index` and require identical seed and `agent_a_starts`. Align turns from the start. A state is shared only when actor, full `public_view_before`, and other public turn state match exactly. Compare chosen move only at shared SearchAgent turns. Stop a paired game at the first action difference or first nonmatching state; do not align later divergent paths. Ignore hidden-rack fingerprints and never reconstruct hidden tiles.

Report shared games/turns/actor decisions, first divergence party/phase, exact SearchAgent action switches on shared states, bag-count phase, and elapsed-time distribution on shared decisions. Tie actual outcomes to arm/game only as descriptive context; no inferential subgroup claims or multiple comparisons. Preserve all observed disagreements; do not choose examples based on outcome.

The diagnostic cannot identify which action was better, establish that extra compute caused an outcome, authorize a source change, or validate a candidate. Any follow-up needs fresh development evidence and its own prospective design.
