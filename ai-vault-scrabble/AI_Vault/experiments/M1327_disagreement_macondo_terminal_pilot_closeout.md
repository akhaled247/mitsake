# M1327 closeout — integrity failure after terminal replays

The frozen M1327 runner completed all paired terminal games and replay checks, then raised while assembling timing summaries because it indexed a nested pair record as if it were top level. It wrote no summary artifact and emitted no outcome metrics. The process had computed W/D/L and spread fields in memory, so the M1327 cohort is retired and will not be reused for inference. No result values were inspected or used to alter a criterion.

M1327 is **CLOSED / INTEGRITY FAILURE / NO ADOPTABLE INFERENCE**. The score validator correction is recorded in protocol amendment 01. A new pilot, M1328, uses a fresh root/world seed namespace and the same unchanged question, policies, clocks, thresholds, and analysis. Its only implementation correction is to index game timing under `sample["pair"][action]` when forming aggregates. M1327 is excluded from M1328.
