# M692 disposition: local exact low-bag rack prediction

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1 after M691 Compute allocation streak 2). **Disposition:** cohort collection succeeded; frozen prediction runner failed before producing any predictions; labels remain sealed; predictive hypothesis unadjudicated.

## Pre-data gates

Initial Tier 1 attempt: 10 passed, 2 failed because hidden-field rejection occurred through a generic schema error. The result parser also mislabeled the failure count as the observed test count; `M-692_tier1_initial_result_audit.md` corrects that interpretation. Correction-only retry 1 passed 12/12. After adding explicit coverage, hard-cap, and Brier-scale tests, expanded retry 2 passed 15/15 (`M-692_tier1_retry2_results.json`, result SHA `7a8720c9ddd8eb406de98d13e53d680abc6d1dc3aa7d23c099fab7df9d280a37`). No game source seeds or rack labels were used in tests.

The implementation/native/lexicon freeze covered 68 inputs and the loaded `scrabble_native.cp313-win_amd64.pyd`. Freeze SHA-256: `2c4667fafb842bfba55edb24581c2ed760d4ac611aae6864d6168b718f6ab6a7`; loaded native SHA-256: `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`. Direct verification passed every frozen input and native binary hash before source collection and the prediction run.

## Collection and frozen prediction attempt

The one-shot public collector attempted all 40 reserved local NWL23 RandomAgent games (6920201-6920240); all 40 completed and 37 distinct eligible low-bag public transitions were collected. The cohort artifact contains only public views/moves, seed/turn/seat identity, and hashes; it records no opponent rack, bag order, predictions, or labels. Cohort SHA-256: `cf74dcfc1d7008b030c7306489632b1e9cf7d67881a82ead29dff3aa6c4b8632`.

The frozen predictor attempted exact and particle workers once on all 37 public states. Every one of the 74 subprocess calls hit the 2-second parent watchdog; **0 exact**, **0 particle**, and **0 complete paired predictions**. The one-shot prediction artifact contains status/identity/timing only, with null probability vectors; it contains no prediction values. Prediction payload SHA-256: `6895e434844a9e6eca5d3da44078ed7e08d08584d4c8ef3d384248977afbd106`; pre-label freeze SHA-256: `9d0c3d87b8ed3fe1fe9fd84ee89bcbbf29e8ef6da80acdead0b692b5eb8cafd5`.

## Diagnosis

All workers were restarted for every state and arm. Each worker imports the Scrabble stack and loads the NWL23 lexicon before its predictor timer starts. A separate read-only startup diagnostic measured Python lexicon-module import at 33.83ms and `get_cached_lexicon` load at 1,652.32ms. This accounts for most of the 2-second parent watchdog before either inference can run; the frozen runner therefore measured process initialization together with an in-process call cap. The data support a runner/harness feasibility failure, not a slow exact posterior or a predictive result. No per-arm updater completed, so M692's prediction hypothesis remains untested.

The prediction freeze was created before label release, but the release program correctly refused to open labels because there were zero completed paired groups. The label artifact and scorer were not run. Keep all actual rack labels unreleased; do not rerun the frozen one-shot cohort, extend timeouts, or tune on the public roots. Retire the entire local seed block **6920201-6920240**. No Macondo seeds, predictive Brier values, strength inference, or production/default/champion/EX-182 change.

## Artifacts

- Preregistration and amendments 01-05: `M-692_exact_low_bag_local_prediction_preregistration.md`, `M-692_preregistration_amendment01.md` through `05.md`
- Interface audit: `M-692_interface_audit.md`
- Tier 1: initial FAIL, correction retry 1 PASS, expanded retry 2 PASS artifacts and logs
- Freeze: `M-692_implementation_freeze.json`
- Public cohort: `M-692_public_cohort.json`
- Label-blind attempt: `M-692_predictions.json`, `M-692_prediction_freeze.json`
- No `M-692_labels.json` or Brier results exist; labels remain unopened.

## Next research route

The relevant failure is process-start cost contaminating per-update deadlines. A fresh protocol needs a warmed resident worker: load Python/native/lexicon once, signal readiness, then receive one public transition at a time while the parent times only the predictor call and kills the worker at the absolute cap. Validate ready-handshake and watchdog behavior on synthetic public fixtures before registering fresh data. The original M692 cohort is retired. A new low-bag predictive experiment may use only a new seed frame, preregistered and frozen after the resident-worker path is verified. The next slate is recorded in `M-692_post_disposition_three_family_slate.md`.
