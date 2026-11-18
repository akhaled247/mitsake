# M669 disposition: symbolic quality-diversity value search

**Primary family:** Evaluation, utility, and learned value models. **Family streak:** 1; M668 was infrastructure-only. **Status:** registered diagnostic advancement gate passed. No production integration, strength claim, champion/default change, or EX-182 result.

## Preregistered result

The frozen MAP-Elites and single-objective GP arms each evaluated 2,048 unique programs on 93 development positions. The QD archive occupied all 9 registered cells. Total evolution took 254.40 seconds, below the 1,800-second cap. Both methods reached development mean exact regret 1.538 points.

On 87 held-out game groups, QD mean exact root-action regret was **1.943**, single-objective GP **1.874**, and static equity **4.885**. QD reduced regret versus static equity by **2.943 points**, with the preregistered 10,000-resample game-cluster bootstrap 95% interval **[1.816, 4.207]**. The single-objective control reduced regret by 3.011 points. QD was 0.069 points worse than that control on the point estimate, within the registered 1.0-point guardrail. The minimum of 25 held-out game groups and 4 occupied cells was met. Thus the registered gate for advancing the frozen QD program to a separate strategic diagnostic passed.

The frozen QD winner was `move_score - ((leave_tile_points / leave_count) + leave_tile_points + leave_tile_points)` under the registered normalized features and protected-division rule. The single-objective winner was a different expression. Each QD cell retained its program, descriptor, fitness, complexity, operator, and parent IDs.

## Interpretation and limits

This supports a narrow claim: on this local NWL23 distribution of bag-empty positions with at most six combined rack tiles, the selected symbolic action ranker chose lower-regret root actions than static equity on held-out groups. It does **not** show that MAP-Elites outperforms single-objective GP; the control's point estimate was slightly better, and no registered CI comparison between those arms was specified. Diversity was successfully retained (9/9 cells), but diversity did not produce a measured edge over the control here.

The task is diagnostic rather than direct playing strength. The evaluated states fall within the engine's exact-solver eligibility, so this does not establish a policy gain for the normal engine. Transfer to time-limited or larger endgames remains a hypothesis. The result cannot be generalized to the NWL23 Macondo ladder, other opponents, or CSW/WESPA play. No production defaults, champion, ladder status, or benchmark criteria changed.

## Correctness, provenance, and protocol record

Development labels cover all 93 frozen development states and 7,541 legal root actions. The label file was written only after the first ten seed-ordered development states passed native/Python legal-action-set parity and independent Python exact-search best-value/action checks. Held-out labeling covered all 87 frozen states and completed in 210.93 seconds. Development and held-out position hashes, both source freezes, and output checksums are recorded under `M-669_data/`.

The initial BOM failure, retired collection block, unregistered per-action Python oracle cap, and source-freeze routing failure before held-out access are preserved in their correction notes. The routing failure occurred before the held-out cohort was read; the dedicated label freeze and refreshed program-source freeze were verified before the successful held-out run. No criteria, cohort, feature, or outcome was changed after held-out inspection.

The preregistered resource report requested peak memory, but the runners did not capture it. This is unavailable after process exit and is documented as a reporting deviation; no memory gate existed, and no repeat run will be made for telemetry. See `M-669_resource_reporting_correction.md`.

## Reproduction and artifacts

The original evolution and held-out labeling are frozen one-shot stages; do not rerun them. A score replay requires the archived source snapshot matching both M669 freezes. The current checkout includes the later M670 bounded-search diagnostic changes, so the frozen source guard will reject a replay here. Use the archived `heldout_results.json` and hashes for this disposition; do not bypass the guard or regenerate labels. From the matching archived source snapshot only:

```powershell
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe -m pytest -q -o addopts= tests\test_m669_qd.py
.\.venv\Scripts\python.exe scripts\m669_qd.py score
```

Primary records: `M-669_symbolic_qd_value_search_preregistration.md`, `M-669_program_source_freeze.json`, `M-669_label_source_freeze.json`, `M-669_data/program_freeze.json`, and `M-669_data/heldout_results.json`. `M-669_artifact_manifest.json` records the output hashes and headline metrics; correction notes accompany these artifacts.

## Next experiment

The post-M669 three-family slate selects a Search-structure diagnostic that tests whether the frozen symbolic ranker improves the quality of a bounded exact solver's returned action when the solve times out. It must use a fresh reachable-state cohort and exact-value confirmation, and first pass a feasibility audit at the registered rack-size/clock regime. This is a separate experiment; M669 held-out positions and labels are closed to tuning.
