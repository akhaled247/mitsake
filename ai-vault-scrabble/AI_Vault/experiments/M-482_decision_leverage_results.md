# M482 results: 8-world decision-leverage pilot

## Disposition

**Screen gate failed.** This development screen does not support using the preregistered 8-world pilot as a posterior-compute allocation signal. No playing-strength, production-default, or champion inference follows.

## Protocol and integrity

The five-game public-state panel used fresh seeds 20268178-20268182 against pinned NWL23 Macondo v0.13.8. Collection completed in 636.7 seconds. The M310 audit selected and completed all 20 scheduled positions with no exclusions or integrity errors; the frozen 12-candidate pool matched all 20 positions. Five opening states lacked an observed opponent move and were ineligible for posterior analysis. The corrected analysis therefore evaluates 15 states in five game groups.

Attempt 2 completed the posterior and pilot/reference action-value calculations. Its first summary mistakenly passed the five openings into grouped cross-validation. The raw file is retained unchanged; `M-482_execution_addendum2.md` documents the eligibility error. A checksum-guarded, frozen reanalysis recomputed only the CV using the preregistered eligible rows and did not resample racks or change thresholds. The corrected result supersedes only the raw file's `cross_validation` summary.

## Results

- Eligible sample: 15 public states, 5 held-out game groups.
- LO game-out RMSE skill versus fold-mean predictor: **-0.1216** (required >= 0.20).
- Spearman pilot/reference leverage: **0.3509** (required >= 0.40).
- Pilot evaluation runtime: **595.31 ms median**, **1,996.67 ms p90** (limits <250ms and <500ms).
- Prediction gate: fail. Runtime gate: fail. Overall outcome: `SCREEN_GATE_FAIL`.
- The pilot selected different actions in 2/15 states; the independent full reference differed in 1/15. Descriptive only.

## Interpretation and next work

The pilot is both too expensive for the intended control signal and too noisy to predict full-reference model-conditional leverage on held-out games. This does not establish that posterior information has no value; it rejects this 8-world proxy under the frozen one-reply evaluator and this five-group sample. The very low frequency of reference action changes also indicates a sparse target, while pilot leverage can be nonzero on a state whose reference leverage is zero.

Do not tune pilot sample counts or thresholds on these states. Next preregister a fresh-state diagnostic that tests whether inexpensive public descriptors (including bag phase, legal-slate structure, and posterior concentration when already available) predict posterior-versus-uniform action changes/reference leverage, with game-group holdout and a predeclared sparse-target metric. Keep descriptor development and confirmation separate, and explicitly account for posterior construction cost. Do not adapt production behavior or claim strength from the diagnostic.

## Reproduction and artifacts

- Corrected analysis: `M-482_decision_leverage_corrected_results.json`
- Original complete attempt (preserved): `M-482_decision_leverage_attempt2_results.json`
- Corrected analysis freeze: `M-482_corrected_analysis_freeze.json`
- Reanalysis implementation: `mitsake/scripts/m482_opening_exclusion_reanalysis.py`
- Public collection and M310 audit: `M-482-panel/`
- Protocol and corrections: `M-482_decision_leverage_pilot_preregistration.md`, `M-482_execution_addendum.md`, `M-482_execution_addendum2.md`, `M-482_attempt1_failure.md`

Reproduce the corrected CV from repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m482_opening_exclusion_reanalysis.py --input .\ai-vault-scrabble\AI_Vault\experiments\M-482_decision_leverage_attempt2_results.json --output .\ai-vault-scrabble\AI_Vault\experiments\M-482_decision_leverage_corrected_results.json
```

The script verifies the raw attempt SHA-256 `5036b42c085782b8976963fbfb31164fbba2ad0fd664ce7af23820900f623428` and refuses to overwrite the corrected output.
