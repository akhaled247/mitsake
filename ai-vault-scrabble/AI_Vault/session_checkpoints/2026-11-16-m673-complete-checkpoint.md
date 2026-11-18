# M673 complete checkpoint / M674 continuation

## Verified M673 state

- M673 diagnostic: complete, **INCONCLUSIVE**. Heldout treatment-minus-baseline worst-case regret +0.553671 points; 95% stratified game-cluster bootstrap CI [-0.824667,+2.496680], 10,000 replicates, seed 9938605150261068685; 5/15 selectors disagreed.
- Development: mean -0.175540; 95% CI [-0.761456,+0.239598]; descriptive only.
- Integrity and exact call accounting passed at both stages (17,280 baseline; 17,280 treatment; 138,240 reference calls per stage). Collection: 30/30 eligible roots, 10/profile, 15/15 split. Collection used 911.2s/2700s; total evaluation 3859.5s/10800s.
- Source freeze: `ai-vault-scrabble/AI_Vault/experiments/M-673_implementation_freeze.json`, SHA `0ac34033a885ffcfc6556c2399bbc4e487b492504b00351f93de8dc6b9f4338d`.
- Cohort freeze: `ai-vault-scrabble/AI_Vault/experiments/M-673_cohort_freeze.json`, SHA `704a3e4a34570e717e064a0e9c3206dacde636fd1e06b284e980644d33ed0784`; cohort SHA `98578df1bad8886e16606b5a5ef89a6c8be056de45b99f80bcf9516c1b93d202`.
- Seeds 20296178-20296207 are retired. Next fresh seed: 20296208. No competitive strength stage, champion/default/EX-182 change, or promotion.
- Primary family Opponent action/reply policy, streak 1. No M673 heldout utility may be reused for tuning.

## Next authorized action

M674 was selected from a new three-family slate in Compute allocation: regret-bound racing over action-model pairs, at equal calls, compared against uniform allocation with an independent reference. It must be materially different from M648's failed width-conditional sequential-halving schedule.

1. Formalize the adaptive estimator, allocation rule, tie behavior, common rack-world sampling, exact call accounting, and independent reference before implementation.
2. Preregister falsifiable matrix and Scrabble-root gates; record source transfer and its limitations. NeurIPS 2017 BAI-MCTS source: https://proceedings.neurips.cc/paper_files/paper/2017/file/a6d259bfbfa2062843ef543e21d7ec8e-Paper.pdf.
3. Run only deterministic synthetic mechanism tests until the estimator is frozen. Do not inspect/tune against M673 heldout utilities.
4. Verify source/opponent availability, then reserve fresh seeds beginning at 20296208 only after preregistration and implementation feasibility.

## Key files

- `ai-vault-scrabble/AI_Vault/experiments/M-673_disposition.md`
- `ai-vault-scrabble/AI_Vault/experiments/M-673_post_disposition_three_family_slate.md`
- `ai-vault-scrabble/AI_Vault/experiments/M-673_heldout_analysis.json`
- `ai-vault-scrabble/AI_Vault/experiments/M-673_evaluation_manifest.json`
- `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, `EXPERIMENT_REGISTRY.md`, `RESEARCH_INDEX.md`, `HYPOTHESIS_BACKLOG.md`, `tasks/todo.md`, `tasks/plan.md`
