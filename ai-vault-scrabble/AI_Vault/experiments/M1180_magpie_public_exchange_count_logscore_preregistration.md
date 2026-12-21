# M1180 independent public exchange-count rack log-score validation

## Question

Does the fixed M1179 count-only posterior improve post-exchange rack log score on an independent pinned MAGPIE trace set? M1179's Quackle development result was near zero; no model parameter or policy is fitted here.

## Frozen data and privacy

- Use the completed M1088 MAGPIE v0.2.0 / official-table panel trace, seeds 20301721–20301760, with NWL23/WESPA rules. No games or seeds are invoked or reused for strength inference.
- Exclude seed clusters 20301721–20301723. During schema checking, six exact exchange strings from those clusters were displayed. Clusters 20301724–20301760 are the independent primary cohort; do not inspect or report the excluded rack labels.
- Input feature is only the announced exchange count. Although the archival trace stores the actor's exact exchange faces, the diagnostic may use only the string length after the `EXCH ` marker; do not pass, retain, or output those faces.
- The immediate next Mitsake public view supplies unseen tiles; the subsequent MAGPIE own-rack view supplies an offline held-out label only. Require complete turn ordering, legal exchange size, public inventory conservation, and nonzero probabilities.

## Frozen model and metric

- Baseline: uniform physical 7-tile rack from the unseen multiset.
- Candidate: M1179 exact count-conditioned posterior under a uniform prior over physical old racks and a policy uniform over distinct legal exchange multisets, marginalizing the exchanged tile identities and applying draw-before-return.
- Per-exchange gain: `log(P_count_posterior(actual rack) / P_uniform(actual rack))` in nats. Primary summary is the event-weighted mean; report the paired seed-cluster bootstrap 95% interval (20,000 resamples, fixed RNG seed 11800001), both seat assignments, arm rates and all eligible event score rows.
- Decision: advance only to a new, separately preregistered root-transfer diagnostic if the primary interval's lower bound is above 0. A pass would support rack prediction under this model on this MAGPIE distribution only; it would not establish root utility or strength. Otherwise close with no advance.

## Provenance and limitations

The M1088 training table was official MAGPIE-DATA 20260925 (CSW24 training); game play used NWL23. This is a held-out opponent/data-distribution validation, but the cluster excludes noted above are not included. Exchange counts are public under WESPA procedure. Exact exchange faces are hidden. Trace hashes and source hashes must be recorded. Keep all NWL23 artifacts local.
