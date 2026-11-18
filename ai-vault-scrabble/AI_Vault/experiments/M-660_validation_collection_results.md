# M660 validation collection result

**Status: PASS for collection integrity only.** This is not model evidence.

The frozen collector ran pinned Macondo v0.13.8 at commit `d69baf9821d3a954c6da968e5daca20d8e20f07d` for 300 deterministic NWL23 HASTY_BOT-vs-HASTY_BOT games on validation seeds 20293228-20293527. It completed in 0.702 seconds, exited 0, acknowledged autoplay, and produced exact unique coverage for all 300 expected game IDs plus 6,890 turn rows. The validator read only game IDs, turn IDs, headers, and row count. `outcomes_read=false`; move/rack/score decision columns have not been opened for model evaluation.

Artifacts are under `M-660_validation_data/`: pre-collection config/seed/source freeze, raw Macondo logs, and `collection_result.json`. The entire validation seed block is retired after this one collection attempt. Turn-log SHA256: `72acededcaded990e9bab58ceb36349104a12123b90741620800b8422778d528`; game-log SHA256: `516c35a7a0a815019c9e01ae3f3d38450caceb5071d50a029060f8897096435d`.

The 10,000 M658 pilot games remain training-only. M660's future sealed test block 20293528-20293827 is unreserved, uncollected, and unopened; reserve it only after the selected checkpoint and analysis code are frozen following validation. Next work is implement and freeze the streaming training/evaluation pipeline, then execute the preregistered validation-based selection. No model has been trained; no strength/default/champion/EX-182 claim or change.

## Subsequent use amendment (2026-11-15)

The preceding statements describe the collection-integrity checkpoint only. Before the v14 training attempt, a one-root/one-action validation correctness smoke exercised legal-action mapping and finite scalar output; it did not calculate or retain a validation score/metric. The later v14 Colab process exceeded the connector's two-hour RPC ceiling and returned no artifacts, so it is unknown whether it loaded/scored the full validation block. Retire seeds 20293228-20293527 from any future model selection and make no metric claim. The v14 session was stopped successfully through the official WSL Colab CLI; no active assignment was listed. Test seeds 20293528-20293827 remain uncollected and unopened. See `M-660_training_attempt_disposition_v14.md`.

### v14 execution clarification (2026-11-15)

The recovered v14 notebook history has only session creation and input upload, with no remote execution cell. The recovered session was IDLE, and `/content` had no extracted work directory or training output. Official CLI and plugin session listings now both show no active assignment. Therefore v14 did **not** load or score the validation block and did not train. The earlier validation correctness smoke still accessed one validation root/action for mapping and finite-output verification, so the block remains retired from future selection as a conservative contamination safeguard. No metric was computed or retained. The sealed test block remains uncollected and unopened. M660's algorithmic hypothesis remains untested; classify the v14 failure as pre-execution infrastructure/transport only.

### Replacement validation v2 (2026-11-15)

The fresh split amendment reserved seeds 20293828-20294127. The frozen collector passed on all 300 games and 6,926 turn rows in 0.642s; `outcomes_read=false`. The ID-only result and hashes are recorded in `M-660_validation_v2_collection_results.md` and the per-collection freeze. This block is retired after its single collection attempt and is the sole eligible validation block for any future M660 epoch selection. The prior 20293228-20293527 block remains retired because of the one-root/action correctness smoke. The sealed test block 20293528-20293827 is unchanged. No validation metric or model output has been computed.