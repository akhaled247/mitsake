# M834 attempt 01: per-root runtime cap stop

The frozen first-turn cohort captured eight eligible roots on seeds 8340101-8340108. Root 0's full native bank and estimator calculations completed, but elapsed root time exceeded the preregistered 130-second cap. The runner then stopped before writing that root's metrics or evaluating other roots. No comparative outcome was persisted or reviewed. Retire the entire 8340101-8340200 seed frame and all generated values; do not rerun any root or world stream.

This is a resource-bound failure, not an algorithm result. The observed fact is only that the first eligible opening root exceeded the frozen 130-second cap. Keep the eight-root sample and all statistical gates unchanged. Before another capture, raise only the per-root and total resource caps, add completed-root progress persistence before cap classification, and use a fresh seed frame.
