# Session 221 ? M-387 evaluator-transition robustness (2026-11-09)

## Completed

M-387 was frozen before evaluator calls and ran on the 40 eligible M-386 public roots, without loading the M-386 panel/root-result file or using match outcomes/hidden racks. Thirty-one roots completed both transition arms; nine hit the frozen 240-second root cap, with no retries/replacements. M-310 integrity and frozen input hashes passed. Four allocation methods used exact 96 calls each under both `legacy` and `legal_state`; holdout used 256 shared worlds per transition/root.

Primary legacy paired-sequential minus independent-uniform holdout regret: ?3.847 points, root-bootstrap 95% CI [?6.318, ?1.633], 10,000 resamples, seed 3870001. The unchanged mean??2 / upper-CI<0 gate passed. Legal-state descriptive contrast: ?1.851. Transition interaction: ?1.997, bootstrap 95% CI [?5.099, 0.782], inconclusive. This is same-state move-identification evidence only. It does not explain M-380's adverse online screen; keep the M-380 tested configuration stopped. No game seeds, promotion, default change, or commit.

## Research interpretation

This is fixed-budget best-arm identification over candidate moves with sampled rack/draw worlds as noisy returns. Sequential halving is established; paired common-world sampling is the tested adaptation. The simple-regret result is conditional on the fixed 12-move shortlist and cannot detect a better omitted legal move. Next M-388: preregister a capped public-state candidate-support audit, broadening legal move candidates and scoring them on independent fixed-world holdout. Do not use game outcomes or hidden racks. Fresh competitive seed remains 20266859.

## Artifacts

- `experiments/M-387_transition_robustness_preregistration.md/.json` and `M-387_implementation_freeze.json`
- `experiments/M-387_transition_robustness_results.json` and adjacent progress journal
- `experiments/M-387_transition_robustness_results.md` and `M-387_transition_robustness_analysis.json`
- Runner: `mitsake/scripts/m387_transition_robustness.py`; focused tests and bridge extension

## Reproduction

From `mitsake/`, with frozen extension on `PYTHONPATH`: run `python scripts/m387_transition_robustness.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-387_transition_robustness_results.json`. It refuses to overwrite the result.
