# M1299 amendment 01: analysis-only recovery

**Recorded:** after the M1299 runner completed all registered rollouts and before recomputing aggregate values.

The runner wrote all 160 registered view/world/continuation records, performed inline trace replay checks and its deterministic same-world repeat, then failed while assembling the summary. The W/D bootstrap generated 20,000 draws correctly; the supporting spread bootstrap mistakenly generated only 20 draws and then indexed the 1,000th draw. No summary was written and no threshold or criterion was changed.

Preserve `M1299_source_freeze.json`, `M1299_views.json`, and `M1299_progress.jsonl` exactly. Correct only the spread bootstrap draw count during analysis. Recompute all registered aggregates from the existing complete progress artifact under a separate `M1299_recovery_summary.json`. Verify the frozen view/progress hashes and exact 160-cell coverage before analysis. Do not rerun hidden worlds, traces, or the deterministic repeat.
