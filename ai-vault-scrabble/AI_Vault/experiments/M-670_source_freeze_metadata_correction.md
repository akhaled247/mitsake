# M670 source-freeze metadata correction

`M-670_source_freeze.json` was frozen before collection and includes `collection_status: "not started"`. That lifecycle field was not refreshed after collection. It is stale metadata, not the data result: seed collection and cohort integrity are recorded in `M-670_data/collection_manifest.json` and `M-670_data/cohort_freeze.json`; development labeling is recorded in `development_label_manifest.json` and `M-670_disposition.md`.

The source hash list itself remains the preregistered code/input freeze and is not edited. This correction does not change the feasibility gate, seed block, or held-out access status.
