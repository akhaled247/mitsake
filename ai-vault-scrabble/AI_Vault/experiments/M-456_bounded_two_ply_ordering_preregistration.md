# M456: Bounded-prefix two-ply root ordering

## Hypothesis and candidate family

M455's full two-ply root prepass reduced exact nodes by 34% geometrically but improved end-to-end time only 3.6% and helped 2/8 game groups. The failure points to prepass cost. M456 evaluates the same two-ply minimax value on a limited prefix of root actions, selected by immediate score favorable to the acting player, then appends all unevaluated actions in baseline order. Exact search still examines the complete legal list; this is ordering only.

Test a quality-diverse compute ladder on one fresh development cohort: K=8, K=16, and K=32 evaluated root actions, plus baseline and full two-ply. Hypothesis: at least one bounded K reduces end-to-end exact solve time while retaining useful node reduction, and lower K trades some node savings for less prepass overhead.

## Frozen development data and criteria

- Reserve ten fresh mobility-policy training games on seeds `20267635-20267644`, in two fixed five-game batches.
- Collect public states and slate widths only. After audit, include all bag-empty positions with combined rack size <=6 and slate>=16.
- Compare baseline mode 0, full two-ply mode 4, and bounded-prefix modes 5/6/7 for K=8/16/32. Alternate arm order by row. All arms use fresh solver tables and the same exact search after ordering.
- Correctness gate: each arm returns a legal move with the same exact utility as baseline for every row.
- Primary development gate for a K: geometric mean end-to-end wall ratio <=.90, at least 7/10 game groups improve, and no game group's macro wall ratio exceeds 2.0. Report exact node ratios, wall ratios, cost by group, and preprocessing timing if available. No threshold selection from outcomes beyond selecting a K for a later held-out confirmation.
- Total analysis cap: 1,200 seconds. No M450/M454 reuse, test data, strength claim, or production-default change.

## Falsification

If no bounded K meets the runtime/group gate, reject the bounded-prefix family or classify prepass overhead as still dominant. A promising K receives one fresh held-out confirmation; it is not promoted directly.

## Reproduction

Freeze the source collector, public auditor, supervisor, analyzer, this preregistration, seed ledger, current native/Python source/runtime, extension, and NWL23 lexicon. Run the frozen collection, public audit, and then exact ordering analysis.
