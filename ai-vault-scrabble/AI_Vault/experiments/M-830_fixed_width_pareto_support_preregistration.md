# M830 preregistration: corrected fixed-width Pareto support diagnostic

**Date:** 2026-11-22. **Family:** Root candidate generation and action support. **Status:** fresh one-shot follow-up after M829 infrastructure stop. No Macondo, official seed, match-strength claim, or production promotion.

## Correction and hypothesis

M829 stopped before any hidden-rack sampling: its M736 parity helper returned only the first 12 actions while the registered full `equity_score_union` support held 15 on the first captured root. A post-stop, value-free audit confirmed native and Python full supports match in count and order (15/15); the original runner's comparison was invalid. M829 roots and frame are retired and are not M830 test data.

M830 asks the same unresolved scientific question with corrected support accounting. At equal full support cardinality, does nondominated ranking over immediate score, current rack leave, and newly exposed triple-word squares yield higher held-out depth-two value than the full `equity_score_union` support? Motivation remains M819's two cached Macondo choices outside top-12 and M821's width-24 alignment/cost diagnostic. M744 never measured action values. These observations motivate but do not confirm the treatment.

## Preregistered procedure

- Before fresh seed capture, run a deterministic seed-free NWL23 opening fixture (empty board, rack `AEIRST?`, standard unseen tile multiset) and require full native/Python `equity_score_union` support parity, exact support cardinality, treatment/control cardinality equality, unique legal actions, and repeat determinism. Persist the preflight JSON. This fixture is correctness-only and is not strength data.
- Use local NWL23-vs-Random seeds 8300101-8300200 in order. Capture the first public decision per game with rack size 7, opponent rack positive, bag 1-20, and legal-play bands 12-99, 100-299, or >=300. Retain two roots per band from distinct games; on quota shortfall, do not evaluate partial strata.
- Control is the **full, untruncated** Python `equity_score_union` output with parameter 12 (the unique union can exceed 12). Confirm full native/Python order parity. Treatment is `pareto_score_leave_exposure` with parameter 12 and must have exactly the control's unique support count. It applies nondominated fronts to the complete legal move set and deterministic equity/score/tie ordering within fronts.
- Freeze 256 common uniform without-replacement opponent-rack worlds per root. First 64 choose the maximum-mean action independently within each support; last 192 form an independent held-out value estimate. Batch-evaluate the deduplicated union of both supports with common evaluator seeds. All shared actions reuse identical values. No feature or support tuning.
- Primary metric: six-root equal-weight mean of treatment-selected minus control-selected held-out depth-two value. Report all root differences, treatment wins, support overlap, selection costs, and branch strata. The 192-world reference is noisy Monte Carlo, not exact.
- Advancement signal requires mean delta >= +1.0 evaluator point/root and treatment wins >=4/6. Guardrails require exact equal support cardinality, 100% legal unique actions, no public-view mutation/nonfinite values, selection-time ratio <=1.25 and treatment p95 <100ms. Six roots do not establish statistical significance or playing strength.

## Budgets and stop conditions

Freeze the code, NWL23 local input, runtime, and native binary before running the seed-free preflight and any capture. Run locally only; do not transfer licensed lexicon assets to cloud services. Hard cap 600 seconds total and 120 seconds/root. Any parity, quota, integrity, or resource failure stops the run; preserve partial outputs and retire the whole seed frame. No M744/M819/M821/M829 positions, games, or seeds are reused. No production-default, champion, benchmark, or promotion changes.

## Reproduction

From repository root run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m830_fixed_width_pareto_support.py`. The runner first executes seed-free preflight, then the frozen one-shot cohort, and writes M830 artifacts beside this preregistration.
