# M819 preregistration: root candidate support audit

**Primary family:** Root candidate generation and action support. **Status:** register before computing action ranks or candidate inclusion. This is an exploratory, post-hoc mechanism diagnosis over existing M816 states and cached Macondo decisions; it is not an independent evaluation.

## Question and hypothesis

M816 recorded eight legal bagless positions, Mitsake's default and bagless-horizon decisions, and pinned Macondo SIMMING decisions. M816/M817/M818 did not establish whether remaining action disagreements came from missing root candidates or valuation/search choices.

**Hypothesis:** at least some Macondo reference actions that differ from Mitsake's selected action are absent from the bagless SearchAgent's equity-score-union top-12 support. If reference actions are already in that support, the disagreements lie downstream of root support for those states. Macondo's move is a policy reference, not an exact oracle.

## Frozen procedure

- Use exactly the eight M816 serialized positions and the already recorded Macondo SIMMING action for each. Do not invoke Macondo, generate new states, reserve seeds, or inspect new game outcomes.
- Reconstruct Mitsake legal root plays and compute candidate membership/rank under `equity_score_union` at widths 12, 24, 48, and all legal plays. Also report ranks under the separately existing `equity` pool at width 12. Include pass as a legal candidate when appropriate. No candidate generation, evaluation, thresholds, or source changes are allowed during the audit.
- Before calculating the membership/rank rows, freeze this preregistration, runner, M816 position/result inputs, ranking source and loaded native extension hashes. Run once and write rows/artifact manifest once.
- Report per-position reference action rank, support membership by width, Mitsake default/treatment action equality, and legal candidate counts. Descriptive counts only; no p-values, tuning, or generalization inference at n=8.
- Integrity: recorded reference action must parse to a legal action in the serialized state; candidate ranking must not mutate state; every included action must be legal. Stop without result scoring if any integrity check fails.

## Interpretation and next step

Reference actions outside top-12 support show a candidate-coverage opportunity in those specific states; inclusion shows only that the action was available, not that Mitsake should have selected it. Do not infer superiority from agreement with Macondo. If support is generally adequate, return to search valuation and late-game integration; if support is frequently absent, design a new candidate-support experiment using fresh states and a competitive value path. This audit cannot alter champion/defaults or authorize a panel.

## Reproduction and boundary

Local Windows only. Inputs are the existing `external_runs/M816/m816_positions.json` and `m816_results.json`; no NWL23 cloud transfer, Macondo executable, official seed, or new match. Runner: `mitsake/scripts/m819_root_candidate_support_audit.py`. Output: `AI_Vault/external_runs/M819/`.
