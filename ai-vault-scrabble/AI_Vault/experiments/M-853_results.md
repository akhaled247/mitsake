# M853 disposition: capture eligibility implementation defect

**No strategy result.** The supervised capture used all 32 reserved local seeds, reached zero eligible roots, and exited after 126.9 seconds without timing out. No world sampling or comparison ran.

Source audit found the eligibility check used `game.turn >= 4`. In this engine, `game.turn` is the side-to-move identifier (0 or 1), not the ply count. The preregistered ?turn >= 4? must be implemented using the loop's ply index. This made the predicate impossible; the zero-root result is an implementation defect, not evidence that the target state stratum is unavailable.

Retire seeds **8530101-8530132**; do not reuse or replace within M853. Preserve the frozen source and zero-root capture artifacts. A correction requires a new local seed block and must be documented as a same-family correctness-repair exception under the diversity policy. No Macondo, official seed, cloud, strength, or production-default changes occurred.

See `M-853_results.json`, `M-853_source_freeze.json`, and `M-853_children/`.
