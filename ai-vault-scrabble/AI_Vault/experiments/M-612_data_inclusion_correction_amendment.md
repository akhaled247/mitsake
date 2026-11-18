# M612 analysis correction amendment: include low-branch legal states

**Date:** 2026-11-14, before corrected analysis. The first runner skipped two uniquely replayed Macondo plays because each had 12 or fewer legal plays. The preregistration requires every eligible position to remain included; these rows were not ineligible, and the candidate selector already supports slates smaller than 12 by retaining all available legal plays.

Preserve `M-612_descriptor_cell_root_support_results.json` unchanged as an invalid 235-position first analysis. Re-run the unchanged registered metric and thresholds over all 237 uniquely replayed Macondo plays, including the two low-branch states. Use a distinct corrected-analysis script, freeze, and output path. Do not tune descriptor bins, selectors, baselines, or gates. The corrected complete-cohort result supersedes the first output for disposition.

