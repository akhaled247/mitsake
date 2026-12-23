# M1348 closeout — integrity-incomplete W/D/L screen

M1348 analyzed 24 fresh public roots and changed 19 selected actions. Its fixed-action proofs completed without timeouts; all 19 changed pairs had equal exact terminal categories, for observed MP delta 0.00 and bootstrap interval [0, 0]. Mean threshold-8 decision wall was 1,343.5 ms versus 7.8 ms for control; 12 candidate exact searches completed and 12 fell back.

The run did not freeze the loaded native `.pyd` hash before analysis. The recorded SHA-256 covered `scrabble_native/__init__.py`, which only imports the binary. The extension path and post-run file hash were recovered during audit, but they do not repair the missing pre-run freeze record. **Integrity incomplete; no confirmatory inference and no advancement.** The cohort is excluded from later evidence aggregation. M1349 uses disjoint seeds and freezes the loaded extension hash before processing roots.

Evidence: `M1348_fresh_completed_incumbent_wdl.json`, `M1348_run.process.json`, and captured stdout/stderr.
