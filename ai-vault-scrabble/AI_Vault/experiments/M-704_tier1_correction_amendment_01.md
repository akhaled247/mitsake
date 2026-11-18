# M704 Tier1 correction amendment 01

**Date:** 2026-11-17. **Timing:** after the first Tier1 run and before any seed reservation or collection.

The focused pytest command passed all eight tests: four M704 profile-model tests and four existing M696 cross-profile scorer compatibility tests. The Tier1 validator incorrectly preregistered its expected count as six, so it marked the run failed despite a zero pytest return code and all tests passing. The actual count is determined from the frozen command's two test files, not chosen from outcomes.

Preserve `M-704_tier1_results.json` and its log as a failed validation artifact. Correct only the validator's expected count to eight, rerun the same seed-free correctness checks as retry1, and require every existing gate to pass. No code-under-test change, data inspection, seed use, threshold change, or experiment outcome has occurred. Any retry failure remains recorded and blocks collection.
