# M674 disposition: uncertainty-directed regret racing

**Date:** 2026-11-16. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 1); **secondary:** Opponent action/reply policy.

## Integrity and compute

M674 compared fixed 32-world/model minimax-regret selection with preregistered two-stage uncertainty-directed racing over 12 legal root actions and three frozen native reply modes. Both arms used exactly 1,152 selection calls/root, the same ordered 384-world stream and shared evaluator RNG seeds for overlapping action/model/world samples. The independent reference used 256 common worlds, 12 actions, and three models. Four fixed root workers were used.

The 30-root fresh NWL23 cohort had 10 source games/profile (HASTY/SIMMING/ELITE), 15 development and 15 heldout roots, five per profile per split. Collection took 937.3s under 2,700s. Development and heldout passed root support, model set, exact call accounting, and integrity checks. Per stage totals were 17,280 control calls, 17,280 treatment calls, and 138,240 reference calls. Combined evaluation took 4,128.4s under the 10,800s cap.

Implementation freeze SHA: `e4009ef2c068d2eb1b7926e79207f63ad9b0dfcfadfb0eac56ad1ab64c162920`. Cohort freeze SHA: `1a6228842d01b6f43f48b2f86ae0b2d14e679556172af937a328da18b78355f1`. Cohort SHA: `805babb395b1321ad1649baa535f47a8bd1bf2d3d45dd653ace5771aaf1f43d2`.

## Results

Development was descriptive: treatment-minus-control mean worst-case regret -0.330 points, stratified game-cluster bootstrap 95% CI [-1.196,+0.381], with three selector disagreements. The analysis/analyzer were frozen before heldout values were accessed (development freeze SHA `5d0136857009a447aa7eee080eb66f0587245d4642878420379ebd00624d7d03`).

Heldout mean treatment-minus-control worst-case regret was **+0.530 points**; the preregistered 10,000-replicate stratified source-game bootstrap 95% CI was **[+0.057,+1.137]** (seed `13313746048718448713`). Five of 15 root actions differed. Profile means were all positive: ELITE +0.305, HASTY +0.489, SIMMING +0.794. Treatment increased average regret under `max_score` (0.864 vs 0.751) and `equity_softmax_all` (1.122 vs 0.545), while lowering it under `score_top3_uniform` (0.675 vs 0.937). The preregistered CI lower endpoint exceeded zero, meeting the **EVIDENCE_AGAINST** gate. The pass condition failed.

Disposition: **EVIDENCE AGAINST this fixed uncertainty-directed racing rule as an equal-call replacement for uniform robust selection on this cohort.** This falsifies the registered treatment comparison; it does not establish that every adaptive compute-allocation method is harmful. The heuristic's sample-standard-error proxy is not a valid confidence bound. Adaptive allocation may also bias its own unequal-count sample means; that limitation was preregistered and remains a plausible mechanism, not a post hoc correction. Do not tune or repeat this algorithm on the M674 roots or heldout outputs. Retire seeds 20296208-20296237; next fresh seed is 20296238.

No competitive strength inference, production/default/champion change, EX-182 result, or promotion. The separate strength stage was not authorized. Keep the global champion and official promotion gates unchanged.

## Reproduction and artifacts

Historical commands from `C:\GitHub\scrabble\mitsake`: `python scripts/m674_run_collection.py`; `python scripts/m674_freeze.py cohort`; `python scripts/m674_run_evaluation.py development`; `python scripts/m674_run_evaluation.py heldout`. Recompute only frozen analysis with `python scripts/m674_analyze.py development` and `python scripts/m674_analyze.py heldout`. Never rerun collection/evaluation on retired seeds. See the M674 preregistration and amendments, implementation/cohort/development freezes, manifests, utilities/analyses, and `M-674_tier1_mechanism_validation.md`.
