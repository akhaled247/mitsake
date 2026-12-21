# M1124 direct native depth-one common-rack evaluation — closeout

**Decision: stop before holdout; no champion-default change.**

On eight frozen M1115 public views from distinct seed clusters, independent-world and common-world native depth-one each completed all 24 evaluations (six roots × four trials); all frozen root lists had six legal actions. Common-world sampling changed the selected action on **1/8** views. Search wall geometric mean ratio was **0.8104** (paired view ratios 0.354–1.325), a 19% geometric reduction at equal trial count.

The preregistered 64-world full-game holdout was not run. On the seven views with identical selected root actions, identical hidden worlds and deterministic continuation seeds imply exactly zero treatment-control outcome delta. With one potentially nonzero seed cluster, the chance that an eight-cluster bootstrap resample contains no changed-action cluster is `(7/8)^8 = 0.3436`; therefore the registered 95% interval's lower endpoint cannot be above zero. The primary advancement gate was mathematically unattainable on this frozen action set. No W-D-L, spread effect, external strength, or promotion claim is made.

This direct implementation avoids M1123's generic depth-two wrapper cost and saves compute at equal work. Keep it behind the existing explicit `pair_trial_samples=True` option for a distinct fresh screen that converts the measured savings into one additional trial/root under the same decision deadline. Do not change defaults or retune these eight positions. No match seeds were reserved or used.

Validation before screen: native release build succeeded; focused pytest **9 passed**; Rust release suite **177 passed, 4 ignored**. The candidate remains uncommitted pending the next registered comparison and route-required full retention gate.

Artifacts: `M1124_depth1_native_common_racks_preregistration.md`, `M1124_frozen_actions.json`, and `mitsake/scripts/m1124_depth1_native_common_racks.py`.
