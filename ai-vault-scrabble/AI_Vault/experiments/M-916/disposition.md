# M916 disposition: invalid root-selection execution

Status: **INVALID_FOR_STRENGTH_INFERENCE**. Retain all original logs and frozen calculations; supersede the original “crushed” screen label.

The experiment configured parallel depth-two rollouts with the uniform allocator and `equity_score_union`. In that source path, completed parallel results updated rollout totals but did not update `uniform_union_counts`. The final `direct_counts` preferred that nonempty zero-filled vector, so no candidate received a selectable count. Selection stayed at the static-equity fallback. M916 decision telemetry shows zero visits for all 2,264 candidate slots; selected index 0 for every one of 122 instrumented searched decisions. Panel telemetry separately records 18,112 full rollout calls and zero depth-one fallback calls across both arms. The adaptive arm's three depth-six decisions were affected by the same zero-count selection path.

This is an implementation/protocol defect, not a durable external blocker. Raw spreads, latency, and process metrics remain in the artifact as descriptive observations only. The preregistered treatment effect and crushed-screen rule are not interpreted; no 20-game confirmation is authorized from M916.

The source fix now counts completed and fallback parallel result jobs by root, uses those realized counts for selection, and reports them. Validation: release extension rebuilt; direct opening reproduction changed from all-zero counts/static-top selection to eight observed trials per candidate with finite means and mean-based selection; targeted root-selection test and adjacent parallel allocator/cap/accounting tests passed (4 passed).

Next gate before any fresh strength screen: add the telemetry assertion that per-root visits sum to full plus fallback calls, all visited means are finite, and the selected index agrees with the reported candidate values except when an explicit guard/fallback is recorded. Use a newly preregistered fresh seed block and frozen source/build.
