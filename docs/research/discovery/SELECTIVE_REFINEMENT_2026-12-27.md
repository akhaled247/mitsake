# Veto-triggered refinement exact finite-model diagnostic (2026-12-27)

**Status: preregistered before execution; deterministic offline diagnostic;
no official seeds, engine edits, or default change.**

## Question and evidence

The Astra plateau analysis (`PLATEAU_2026-12-27.md`, "What additional search
buys") computed the exact finite-population legacy decision law on all 213
released M1476 control Search plays with bag 1-6. On that model, increasing
4 to 16 trials lowered aggregate legacy loss by 57.48 points across 213 decisions,
but the score-sacrifice guard vetoes 29.08% of 4-trial decisions and can
discard improved estimates; M1465's uniform 6x16 external screen failed.
This diagnostic tests the natural selective-compute intervention: keep the
current 4-trial guarded decision, but when the 4-trial raw rollout winner is
vetoed by the score guard, spend a fresh 16-trial guarded decision and use it
instead. It reuses the exact model, all 213 roots, and the original definitions
without retuning.

## Frozen evaluation

- Root set: every M1476 control Search play with `0 < bag_count < 7` and
  `move_kind=play` (expected 213; same hash and support/identity assertions as
  `selector_distribution.py`).
- Exact model: uniform hidden split, independent iid trials, complete work;
  exact closed-form utility histograms via the existing `ReplyRacks`,
  `score_laws`, `win_counts`, `decision` functions.
- Arms:
  - Current: 4-trial legacy guarded policy `p4`, with infeasible raw winners
    reverted to static rank one (`loss4`).
  - Veto-refine: when the 4-trial raw winner is vetoed (probability `v4`),
    replace the anchor output with a fresh 16-trial legacy guarded policy
    `p16`; otherwise keep the 4-trial decision. Expected loss per root:
    `loss4 + v4 * (loss16 - (oracle_mean - anchor_mean))`.
- Also report, without using for the gate, the always-constrained 4-trial
  policy `q4` and current 16-trial policy `p16` losses for context.

## Gate and disposition

Primary: aggregate expected legacy loss over all 213 roots (lower is better)
for veto-refine versus current p4; report exact difference, roots improved /
worsened, and trigger-veto count. Because this is an offline proxy, no strength
claim follows. If veto-refine fails to improve aggregate expected legacy loss
or worsens more roots than it improves, close it. If it improves aggregate
loss, record it as a bounded candidate requiring a separately preregistered
local terminal/preflight test on fresh roots before any engine/default route.
No changes to existing roots, model assumptions, or thresholds.
