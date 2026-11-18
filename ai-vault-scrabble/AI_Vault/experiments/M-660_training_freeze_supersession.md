# M660 training freeze supersession

**Date:** 2026-11-15. This preserves a source-freeze correction without altering the earlier manifests.

Freeze v13 was generated before the final v13 training-input note was appended to `M-660_implementation_freeze_amendment.md`. That post-freeze documentation edit changed a hashed source. A direct digest comparison showed the v13 frozen amendment hash `e6247c8011e06755d24c1174faaed79156794367660a9fe7a694f17a5e1a784a` differed from the current source hash `75c618344a48fb1fc40c026b03e79b61077c92de4553738dc063b55abfac917d`. Freeze v13 and input archive v14 are preserved but **superseded and ineligible for training**. No model labels or outcomes were opened during this correction.

The Colab entry was updated to use freeze v14. Freeze v14 was then generated from the final current trainer/entry/amendment sources and fresh validation v2 inputs, with status `FROZEN_BEFORE_LABEL_READ`, 12 source hashes, four input hashes, and unchanged 14,400-second compute cap. Input archive v15 passed CRC and byte-for-byte verification of all frozen sources and data. It excludes retired validation v1 and all sealed test data.

- Freeze: `M-660_training_freeze_v14.json`
- Archive: `M-660_training_input_v15.zip`
- Archive SHA256: recorded in the local `M-660_training_input_v15_audit.json`; that audit is not included in the archive to avoid a self-referential digest.
- Archive audit: `M-660_training_input_v15_audit.json`

Local source compilation, collection ID validation, and trainer `verify_freeze` are required before future training. The Colab execution/artifact gate must also pass on a newly preregistered no-data probe after the HTTP 503 allocation failure has independently cleared. No training, validation metric, strength inference, or production change has occurred.
