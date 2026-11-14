# M465 pre-analysis gate-key erratum

Recorded before opening actions, utilities, completion comparisons, or primary outcomes.

The frozen public auditor reports alidation_gate.open_m465_root_pvs_analysis, while the frozen analyzer checks open_m465_bounded_pvs_analysis. m465_public_audit.py exited successfully with 45 eligible validation groups, but the frozen analyzer stopped before loading rows because of this key-name mismatch. The correction changes only the analyzer's gate lookup to the actual frozen auditor key. Cohort, eligibility, outcomes, budgets, exact solver calls, statistical tests, thresholds, and output schema are unchanged. The original frozen analyzer and freeze file remain untouched and are still integrity-checked by the corrected copy.

Corrected runner: mitsake/scripts/m465_bounded_pvs_validation_analysis_corrected.py
SHA-256: $h
The corrected runner's full preflight will be run before the outcome analysis; its analysis retains the preregistered 3,600-second cap.
