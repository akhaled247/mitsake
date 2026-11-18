# M693 disposition: warmed-worker low-bag prediction

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2). **Secondary:** runtime/correctness. **Disposition:** Tier 2 preflight failed the exact-call deadline; no source cohort was reserved or run; prediction hypothesis remains unadjudicated.

## Preregistered gates and attempt

M693 proposed exact action-conditioned versus 64-particle low-bag rack-composition predictions using long-lived workers. The worker loads the lexicon/native runtime once, sends READY, and accepts sequential public JSONL jobs. Source frame 6930201-6930240 was explicitly conditional on passing the isolated fixture 6930001 and full freeze; no source seed was reserved.

The initial fixture implementation used the observer's public state immediately before the opponent move, which is incompatible with the frozen M680 updater interface (the updater needs the observer's preceding view and own preceding play, then the current view after the opponent response). That invalid fixture is preserved as `M-693_fixture_6930001_initial_invalid.json`; it was rejected before its predictor output was evaluated. The corrected retry1 fixture uses the frozen interface and has root hash `9749b4869447bb96d470219ccbb4f5c16ba0b11de571b0b3392c450c18c7194d`.

The corrected fixture established worker READY within the 30-second startup allowance. Its direct exact and particle calls returned, but the first resident exact request reported **1,359.56ms**, exceeding the preregistered 1,200ms limit. The preflight stopped on this first request, killed the worker, and did not start the particle worker or send the remaining sequential requests. Therefore the five-request, hidden-field protocol, and full parity gates were not completed. No exact probabilities were persisted; no labels were accessed. This is a valid runtime-gate failure on the fixture, not a predictive result.

## Interpretation and restrictions

The resident worker removes the measured 1.65s lexicon startup from each inference call, but warm startup alone does not make the exact estimator fit the registered call cap on this fixture. Do not raise the cap, rerun seed 6930001, select another fixture, or use source seeds 6930201-6930240 for this M693 hypothesis. The M693 implementation is not frozen and the source block remains unreserved. M692 roots/seeds/labels remain retired and unopened; no Brier or competitive-strength inference exists. No Macondo seeds or production/default/champion/EX-182 changes.

Failure record: `M-693_preflight_failure.json` (artifact SHA-256 `b403c6edbce3f4427ebb8d4977bad2c0ad5b96fd35119040a2397eac9f44575e`). The corrected fixture is `M-693_fixture_6930001_retry1.json` (SHA-256 `C02AC92B59BC0BC6582BE376F5CF3286F92F156B75BED7086B0657A7953EE195`, root hash above). Worker and preflight source at disposition are `m693_prediction_worker.py` and `m693_worker_preflight.py`; see the recorded failed preflight traceback in the session log/checkpoint. The initial invalid fixture is retained to document the interface error.

## Next route

Belief-state substantive-family streak is 2. The required three-family slate is recorded in `M-693_post_disposition_three_family_slate.md`; it selects a fresh-cohort public-observation MCTS decision-value comparison in Search structure, using a quota cohort, equal simulations, heldout worlds, and explicit runtime counters. M694 must be preregistered before implementation or seed reservation. Do not continue M693 unchanged. Exact low-bag composition inference needs a new algorithm/runtime mechanism and a new preregistration before any future data use.
