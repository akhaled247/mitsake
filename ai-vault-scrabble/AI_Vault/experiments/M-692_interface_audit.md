# M692 interface and label-isolation audit

**Date:** 2026-11-16. **Status:** Pre-implementation source audit; no M692 games or seeds used.

## Exact treatment interface

`mitsake/scrabble_engine/m680_composition_belief.py::exact_composition_from_public_transition` receives `previous_view`, `previous_move`, and `current_view`. It reconstructs the public board delta, validates the observer rack/unseen/bag transitions, enumerates residual rack support, evaluates the frozen T6 action likelihood through M679 shared super-rack move generation, then returns a normalized 27-type expected composition. It does not receive a `Game` instance or read `game.racks`, ordered bag, actual opponent rack, or a seed. The function's computation inputs are public views and the observed public move. M680 Tier 1 separately compared the corrected full-old-rack prior/refill expectation with an independent physical-subset oracle.

## Particle control interface

The current particle updater is `opponent_belief.update_rack_posterior(previous_view, previous_move, current_view, ...)`; M680's `predict_state` fixes 64 particles, temperature 6, leave coefficient 1, normalized/batch-normalized softmax, 500ms inference cap, and deterministic `random.Random(proposal_seed)`. M692 retains these settings and compares normalized 27-type rack composition. The control and exact functions both use public transition objects only.

## Local replay feasibility

M680's local source runner used `Game.new(lexicon, seed)` and two `RandomAgent(seed=seed*2+seat)` instances. At each agent turn, it passed `game.public_view()` into `choose`; the probe retained only that seat's previous public view and chosen move for inference. This is a deterministic basis for M692's separate label release, but the old runner did not freeze actual prediction vectors or score Brier and is not being reused as an outcome artifact.

M692 can keep hidden labels out of prediction generation by splitting operations:

1. Collector runs frozen local self-play and persists public transition records only: seed, acting seat/turn, previous/current public-view fields, public move placements, public game history needed for replay, and eligibility/integrity fields. It persists neither actual rack contents nor bag order.
2. Predictor loads only that public cohort, computes exact/particle/uniform predictions, and writes all predictions and input/code hashes. Freeze the resulting prediction file before label release.
3. A distinct one-shot deterministic replayer accepts only the reserved seed list, frozen game/agent seeds, and frozen selected `(seed, turn, seat)` IDs; it regenerates each game and writes only the selected opponent rack's 27-type composition and replay identity. It runs only after prediction freeze. The scorer verifies one-to-one IDs and both hashes, then calculates the preregistered Brier statistics once.

The predictor and scorer must run in different commands/processes. The prediction command must not import the label-release module. The collector/replayer's `Game` object necessarily contains hidden state, so any code that computes predictions inside the collector is disallowed. A timeout or inability to reproduce a selected transition invalidates/retire the full cohort; no replacement game or position.

## Scope and unresolved implementation work

- Existing source seeds 6800001-6800040 and 6800101-6800140 are spent/retired and forbidden. The failed Macondo seed block 20296238-20296417 and its partial label stream remain sealed. No prior M642/M676 labels or heldout outcomes.
- The new collector must independently validate board/rack-size/bag/unseen conservation and deterministic game replay before outputting the public cohort. Candidate source block is 40 games; no M692 seeds are reserved yet.
- The existing M680 predictive script consumes Macondo logs whose rack labels are present in source traces. Do not adapt its input path or read those files. Reuse only the audited public-view predictor interfaces, with fresh local public data.
- Freeze the actual loaded native extension, NWL23 lexicon, KLV2/leave data if used, Python runtime, and all M692 scripts/tests before any source seed invocation. Keep exact and control per-state deadlines at 1,200ms and 500ms; treatment fallback and control fallback are coverage failures under amendment 01.

This audit supports implementation feasibility but is not correctness or predictive evidence. M692 amendment 03 now fixes Brier scaling to the exact M680 convention, `sum squared 27-type composition error / 27`, before any outcomes. Next implement the isolated three-stage collector/predictor/label-release path and Tier 1 replay/leakage tests, then freeze before seed reservation.
