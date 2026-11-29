# M830 amendment 02: consume completed seed-free preflight

The amended seed-free support preflight passed and wrote `M-830_preflight.json` before the one-shot runner was invoked. The runner then treated the already-completed preflight artifact as evidence of an existing experiment run and refused to continue. No cohort seed or hidden-rack/value evaluation occurred.

Correct the runner lifecycle to validate and consume the existing PASS preflight without overwriting it; if absent, run and persist it once. Keep the M830 treatment, fresh seed frame, support accounting, outcomes, gates, and budgets unchanged. Re-freeze the amended runner before any capture. This is an artifact-lifecycle correction only.
