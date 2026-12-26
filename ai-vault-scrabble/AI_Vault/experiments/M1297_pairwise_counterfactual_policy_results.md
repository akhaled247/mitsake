# M1297 pairwise counterfactual policy pilot: results

**Disposition:** closed at the registered training-label feasibility gate; no model fitted and no strength inference.

The recovery used the exact frozen public-state cohort (SHA-256 `4378d6628d7af55289f6743a642bffd32097d1dbe9bf41a09047f2d9e045bdc9`): 32 training views and 12 held-out views. All 352 registered view/world/continuation cells completed, producing 704 terminal action traces. Each within-cell root pair shared the same hidden assignment. The runner replay-checked each trace and passed its deterministic same-world repeat. Rollout wall time was 402.17 s. Structural/hash audit: `M1297_recovery_audit.json`.

Using the registered stable-label rule on training views only, 5/32 states qualified: 4 favored champion and 1 favored max-score. The preregistered minimum was 20 stable labels and at least 6 per class. Therefore fitting and held-out model evaluation did not run. No action-selection or strength result exists.

**Integrity deviation:** after the training gate failed, an ad hoc post-run audit command also computed and printed held-out stable-label summaries. This was outside the registered analysis path. The held-out summaries and all held-out outcomes are consequently quarantined and retired; they are not used to fit, evaluate, retune, or claim anything. The registered gates are unchanged. Do not reuse these held-out seeds or outcomes in another validation.

The public views were not recollected after the implementation error. Corrected face-value extraction passed a direct smoke on both frozen root actions. Recovery source freeze, copied views, progress, stdout/stderr, and original failed-run artifacts are preserved.
