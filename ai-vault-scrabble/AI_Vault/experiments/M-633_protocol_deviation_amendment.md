# M633 protocol deviation amendment

**Date:** 2026-11-14. **Status:** prospective correction before confirmatory rerun.

The initial four-condition, 100,000-draw sampler check was run before writing the preregistered source/fixture hash manifest. It passed, but it is classified as an unfrozen development check and will not serve as the registered distribution result. No runtime or strength outcomes were collected from that run.

The distribution test now emits its per-condition total-variation values as diagnostic output. This reporting-only change and the unmodified M603 fixture/protocol are included in a new implementation freeze. After recording that freeze, rerun the complete distribution test against the frozen source. Only that rerun is eligible for the M633 correctness gate. The thresholds, draws, conditions, fixtures, and runtime criterion are unchanged.

The deviation was detected before any runtime benchmark or game panel. If the frozen rerun passes, proceed to the unchanged 12-position M603 timing protocol using an M633-specific results path so historical M603 artifacts remain untouched.

The first augmented timing run reported a 23.23% median T4 reduction, with all 12 fixtures faster, but its descriptive T6 calls were interleaved after each T4/full-support pair. Treat that result as preliminary. To preserve the original paired timing order for the registered gate, an exact byte copy of the M603 harness was made with only the output filename changed; this T4-only harness receives a separate runtime freeze and will determine the gate. The augmented T4/T6 measurements remain descriptive only.
