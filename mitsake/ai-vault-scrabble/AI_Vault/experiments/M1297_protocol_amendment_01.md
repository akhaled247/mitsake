# M1297 protocol amendment 01: recover before rollout

**Recorded:** 2026-12-22, before any M1297 terminal rollout or label was generated.

The initial M1297 execution selected and wrote the registered public-only view cohort, then stopped during feature construction with `AttributeError: 'Tile' object has no attribute 'points'`. `M1297_progress.jsonl` is zero bytes; no hidden-world assignment, terminal outcome, spread, or label was produced. The failure is an implementation defect, not a result.

Preserve the original views as-is. Their SHA-256 is `4378d6628d7af55289f6743a642bffd32097d1dbe9bf41a09047f2d9e045bdc9`; the frozen cohort has 32 training and 12 held-out views with the original registered seed IDs. Do not recollect states or replace any seed. Correct face-value access to use the existing `face_value` tile utility. Then run only the previously unstarted paired-rollout and fixed analysis stages from an exact byte copy of this frozen artifact, under `M1297_recovery_*` output names.

All original sample sizes, model features, rollout policies, training procedure, bootstrap, gates, and interpretation remain unchanged. The recovery source freeze must bind the exact views hash. Any recovery execution error leaves its outputs and seed use intact and is not permission to rerun the cohort. This amendment does not authorize model tuning, external strength claims, or a default change.
