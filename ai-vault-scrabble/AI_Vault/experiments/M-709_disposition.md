# M709 disposition: public-information one-reply root ranking

**Date:** 2026-11-17. **Status:** exact development completed; heldout infeasible under expansion cap. **Primary family:** Search structure and endgame solving (streak 1 after M708 Belief). **No competitive-strength inference.**

## Integrity and freezes

Tier1 passed: five focused tests cover exact multiset rack-world probabilities against physical-index combinations, common-action expected-reply arithmetic, and native/Python legal move-set parity on a tiny fixture. All 40 fresh local games completed; 38 contributed a first eligible public root (31 development, 29 heldout candidates). Public-only selection froze the five lowest-complexity roots in each split before value evaluation. No opponent rack or bag order was serialized.

Collection seed frame 7090201-7090240 was used once and is retired. Collection source freeze v1: `f6732f4ecbe1fb53c36e1101207df569f1c283893153a6119886be0ed8783926`. After the cohort selector's initial import failure, amendment 01 corrected only its module path and froze v2 before root selection/value access: `187f1a426578dd8937cf9266603f4aabb0752021af96b03e88192a18dae4c054`. Cohort selection freeze: `97c7c2cff0124163c4cabd618b9fad1564cae76c2b78aad482ea932d28733b80`. No policy values were opened before the v2 freeze.

## Development

All five selected development roots completed within the 20-second / 100,000 world-reply expansion caps and matched the physical-index oracle exactly. Treatment minus static-equity expected one-reply spread gains were `[0, +0.125, 0, +2.125, +5.5]`; mean `+1.55`, positive on 3/5. These are development-only diagnostics. The exact values, outcomes, and analysis hash were frozen before heldout evaluation in `M-709_development_analysis_freeze.json`; heldout was unopened at that point.

## Heldout and disposition

Heldout roots 1-3 completed and passed the independent rack-marginal oracle: gains were `0`, `+6.0`, and `0` spread points. The fourth selected root stopped at 100,006 world-reply expansions (cap 100,000) after 9.17 seconds. The fifth root was not attempted. Only 3/5 heldout roots are complete, below the preregistered minimum 4/5; therefore the diagnostic is **infeasible/inconclusive**, regardless of the descriptive mean on the three completed roots. Do not pool development and heldout for a strength claim, do not replace the timed-out root, and do not compute the fifth heldout value. The first three heldout values are sealed from further tuning.

The main measured cost is a poor implementation match: for every root action and hidden rack, the runner materialized the full legal reply list with `native_list_plays`, then used only its maximum score. The repository already exposes `native_max_play_score_batch`, which returns exact maximum scores/counts without materializing every reply. This is a concrete, previously untested performance hypothesis, not yet evidence of a speedup.

## Data and promotion disposition

- Retire local seed frame 7090201-7090240. Do not rerun the collector or open heldout root 5.
- No Macondo seeds, game labels, or competitive opponent outcomes were used; next fresh Macondo seed remains 20296618.
- No production/default/champion/EX-182 change. M709 is a bounded one-reply decision diagnostic only.
- Preserve development and the three completed heldout rows exactly; the incomplete root is a resource failure, not a negative strategic result.

## Reproduction

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m709_one_reply.py -q
.\.venv\Scripts\python.exe scripts/m709_freeze.py verify
.\.venv\Scripts\python.exe scripts/m709_freeze_v2.py
.\.venv\Scripts\python.exe scripts/m709_freeze_cohort.py
.\.venv\Scripts\python.exe scripts/m709_run.py development
```

The local seed frame and both split runners are one-shot; commands above document reproduction only. The cohort selector must not be rerun over a new or modified cohort, and heldout root 5 must remain unopened.
