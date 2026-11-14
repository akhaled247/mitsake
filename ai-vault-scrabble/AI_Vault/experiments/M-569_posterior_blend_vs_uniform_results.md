# M569 results: fixed shrunk posterior versus uniform

**Disposition:** inconclusive. The blend had a favorable point estimate against uniform, but the registered confidence gate was not met. No strength or production inference.

## Cohort and integrity

- 40/40 fresh NWL23 games completed without truncation, seeds 20269898-20269937; Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context.
- Exact replay verified 40 terminal games and 1,013 turn rows, including board, scores, bag, rack sizes, and post-choice hidden-rack telemetry. No rack leakage.
- All 40 games had an eligible state; 40 states were analyzed, one per game. All 30 pre-run hashes and 5 analysis-freeze hashes matched.

## Primary result

Mean paired Brier(blend) - Brier(uniform) was **-0.00005800**. The 20,000-replicate game-bootstrap 95% CI (seed 569) was **[-0.00019670, +0.00005468]**. It crosses zero and does not meet the preregistered support rule (upper bound < -0.00001).

Mean Brier was 0.00424335 for the blend, 0.00430135 for uniform, and 0.00435029 for raw T4. These are descriptive cohort means; they do not establish superiority. T4 inference updated in 30/40 states; uniform fallback was used otherwise.

## Interpretation

M568 showed the blend reliably beats raw T4 but remains worse than uniform in that cohort. M569's mean favors the blend over uniform, but the interval spans both directions. Together, the fixed blend repairs the raw posterior relative to T4, while its incremental value over uniform remains unresolved and appears position/cohort-sensitive. Do not change deployed posterior behavior.

## Reproduction

    .\mitsake\.venv\Scripts\python.exe mitsake/scripts/m569_posterior_blend_vs_uniform.py

Results JSON: M-569_choice_likelihood_rack_brier_results.json. Frozen inputs are listed in M-569_implementation_freeze.json and M-569_analysis_freeze.json.
