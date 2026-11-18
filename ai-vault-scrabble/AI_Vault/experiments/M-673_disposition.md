# M673 disposition: ambiguity-aware minimax-regret reply selection

**Date:** 2026-11-16. **Primary family:** Opponent action or reply policy (family streak 1); **secondary:** Compute allocation.

## Preregistered diagnostic and integrity

M673 compared the frozen current `max_score` selector with a minimax-regret selector over native reply modes `{max_score, score_top3_uniform, equity_softmax_all}`. Both selectors used the same 12 legal root actions and exactly 1,152 selection calls per root. Selection used 96 baseline worlds or 32 common worlds per treatment model; a separate 256-world common reference scored both choices. Four fixed workers were used. The cohort comprised 30 legal NWL23 roots from 30 source games: 10 each from HASTY, SIMMING, and ELITE profiles; 15 roots were development and 15 held out, balanced 5/profile in each split. ELITE is approximately backed by SIMMING_BOT on this Macondo version, so the profiles are heterogeneous and not three independent engines.

The source freeze is `0ac34033a885ffcfc6556c2399bbc4e487b492504b00351f93de8dc6b9f4338d`; cohort freeze is `704a3e4a34570e717e064a0e9c3206dacde636fd1e06b284e980644d33ed0784`; cohort SHA-256 is `98578df1bad8886e16606b5a5ef89a6c8be056de45b99f80bcf9516c1b93d202`. Both stages passed integrity and exact call accounting (baseline 17,280; treatment 17,280; reference 138,240 calls/stage). Development took 1,707.8s and heldout 2,149.1s; combined evaluation was 3,859.5s of the 10,800s cap. Collection completed in 911.2s under the 2,700s cap.

## Results

Development was descriptive only: treatment-minus-baseline mean worst-case regret -0.176 points; stratified game-cluster bootstrap 95% CI [-0.761, +0.240]; three selector disagreements. This did not meet the pass threshold and was not evidence against the mechanism. The development analysis and analyzer were frozen before heldout values were opened (freeze SHA `b40ffb0388fde952b4d5c490e59b6e736268475322bbed7459390fab0e0f8884`).

Heldout primary estimate: **+0.554 points**, stratified source-game bootstrap 95% CI **[-0.825, +2.497]** (10,000 replicates; seed `9938605150261068685`), with five selector disagreements among 15 roots. Per-profile deltas were HASTY +2.578, SIMMING -0.116, and ELITE -0.802. Treatment regret was higher than baseline regret on average under each reference reply model. The CI crosses zero, and the registered improvement condition (mean <= -1 and CI upper <0) failed; the evidence-against condition (CI lower >0) also failed. Disposition: **INCONCLUSIVE**.

## Interpretation and constraints

The frozen minimax-regret selector did not demonstrate out-of-sample regret reduction. Its observed mean was unfavorable, but the small heldout set does not establish harm. Profile heterogeneity and five selector changes leave the cause unresolved: policy-set mismatch, selection noise under 32 worlds/model, or genuine lack of value from worst-case regret are all still plausible. Do not tune on these heldout utilities, reuse this cohort, or claim match-strength improvement. The preregistered separate competitive strength stage was not authorized because the diagnostic did not pass. No champion, production default, EX-182, ladder, or promotion status changed. Retire all M673 source seeds 20296178-20296207; next fresh seed is 20296208.

## Reproduction and artifacts

Historical execution commands, from `C:\GitHub\scrabble\mitsake`: `python scripts/m673_run_collection.py`; `python scripts/m673_freeze.py cohort`; `python scripts/m673_run_evaluation.py development`; `python scripts/m673_run_evaluation.py heldout`. To recompute only the frozen diagnostics, use `python scripts/m673_analyze.py development` and `python scripts/m673_analyze.py heldout`. Source, cohort, and heldout outputs are immutable; do not rerun collection/evaluation on spent seeds. Primary artifacts: preregistration and amendments 01-04; implementation and cohort freezes; collection manifest and cohort; `M-673_development_utilities.json`, `M-673_development_analysis.json`, `M-673_heldout_utilities.json`, `M-673_heldout_analysis.json`; `M-673_evaluation_manifest.json`; and `M-673_parallel_adapter_probe.json`.
