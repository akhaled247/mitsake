# M-432 results: fresh-group replication of anytime exact endgame selection

## Disposition

**Validation feasibility failed; no replication result.** The collector completed all ten preregistered games in 2,855 seconds (67 training and 57 validation decisions). The public-state audit passed seed coverage, split separation, trace hashes, and privacy-key checks without opening any test split.

Six bag-empty states met the exact solver's combined-rack threshold of six tiles, but they occurred in only three training games. Validation had five bag-empty rows and **zero eligible states**: their combined rack sizes were 7–10 tiles. The preregistered validation criterion therefore could not be evaluated. Validation move choices and candidate values were not inspected.

## Training-only diagnostic

The allowed one-shot training diagnostic evaluated all six eligible states. Baseline and treatment both completed exact solving on all 12 decisions, selected identical actions, and had zero exact continuation regret. Mean paired regret change was 0 points. These positions were not hard enough to exercise the timeout-incumbent path; this does not falsify M431's conditional mechanism.

## Limits and next step

M432 provides no independent validation of the M431 signal and no strength evidence. The issue was phase eligibility: five validation games reached an empty bag, but none reached six or fewer combined rack tiles before game end. M433 is preregistered to focus evaluation on public exact-eligible states with larger candidate slates, using fresh game groups; it keeps the M431 feature opt-in and the EX-182 promotion court unchanged.

## Artifacts and reproduction

- Collection freeze: `M-432_implementation_freeze.json`
- Analysis freeze: `M-432_analysis_freeze.json`
- Collection manifest and batch manifests: `M-432_collection_manifest.json`, `M-432_training-01_manifest.json`, `M-432_validation-01_manifest.json`
- Train/validation-only eligibility audit: `M-432_public_trace_audit.json`
- Training-only raw diagnostic: `M-432_training_diagnostic_results.json`
- Summary JSON: `M-432_anytime_endgame_results.json`
- Runner: `mitsake/scripts/m432_anytime_endgame_training_diagnostic.py`
- M432 validation values and all test splits were not opened. Seeds 20267255–20267264 are consumed; no retries or replacements.
