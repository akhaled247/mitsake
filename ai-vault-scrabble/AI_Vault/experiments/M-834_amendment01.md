# M834 amendment 01: fresh frame and resource bounds after attempt 01

**Before opening any comparative metrics.** Attempt 01 captured eight roots, computed the first root's full value batch and estimator metrics in memory, then crossed the 130-second per-root cap before persisting or displaying the metrics. Retire all seeds 8340101-8340200, positions, and world/evaluator streams; no values from that frame may enter a later analysis.

For a fresh frame, raise the total cap from 900 to 2,000 seconds and the per-root cap from 130 to 250 seconds, based solely on the observed cap overrun. Keep the eight-root target, three replicates, 64-world arm budgets, 256-world reference, thresholds, and all outcome criteria unchanged. Version the runner and source freeze. Persist each completed root's diagnostics before classifying a per-root resource stop. If another cap fires, retain the partial progress and stop without aggregate gate analysis.
