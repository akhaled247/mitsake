# M1245 descriptive bag-phase contribution diagnostic

Status: registered before M1245 invocation. This is a descriptive follow-up to the M1245 Macondo v1.0.8 strength panel. It does not change the panel's primary W/D/L outcome, clock or integrity gates, bootstrap, or adoption criteria. It cannot establish that a phase caused a loss or authorize a policy change.

## Inputs and eligibility

- Run only after all 200 M1245 games complete and the independent M1245 audit reports `integrity_pass_strength_summary_complete`.
- The local `M1245_phase_diagnostic_after_audit.ps1` watcher may wait for the registered panel launcher and invoke the analysis only after that audit passes.
- Use the audited panel summary and public turn JSONL. Do not use private racks or reconstruct tile identities.
- Require exactly the registered 200 game indices, a nonempty turn history for each, valid public bag counts, both actors' decision times, and no rack-valued or public-view fields in turn records.
- The panel audit remains authoritative. Any integrity failure stops this diagnostic and produces no phase summary.

## Fixed descriptive quantities

Group each completed decision by `bag_count_before`:

- `empty`: 0 tiles in bag
- `one`: 1 tile
- `low`: 2–7 tiles
- `mid_high`: 8 or more tiles

For each band, report decision counts and mean, median, and 90th percentile end-to-end decision wall time separately for Mitsake and Macondo. Median is the central value for odd sample sizes and the mean of the two central values for even sizes; p90 uses nearest rank `ceil(0.9 n)`. For Mitsake decisions, also report exact-endgame and bagless-horizon fallback counts from persisted provenance when present.

For each game and band, sum the observed change in Mitsake-relative spread across all decisions in that band (`spread_search_after - spread_search_before`). Report the number of games with positive, zero, and negative phase contribution, plus the mean across all 200 games, including zero contributions. Verify that a game's phase contributions sum to its audited final spread within 0.01 points. Preserve per-game values and input SHA-256 digests so the descriptive summary can be independently recomputed.

## Interpretation boundary

Bag bands overlap across games and are selected by gameplay. Phase contribution is accounting of observed score changes, not a counterfactual measure of move quality. Do not attach inferential intervals, run post-result threshold tests, or use these values to revise the M1245 registered result. Any phase-specific algorithm or strength claim needs a separate prospective experiment with fresh seeds.
