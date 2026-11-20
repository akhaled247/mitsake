# 2026-11-19 checkpoint: M742 disposition and M743 route

## Authority and preservation

- Repository is extensively dirty from preexisting user work. Preserve all unrelated work; no commits/pushes/resets were made.
- Champion remains `champion-guarded-legacy-depth1`; production defaults, EX-182 court, thresholds, and promotion gates are unchanged.
- User asked to keep routine progress updates out of chat; repository logs remain authoritative.

## M742 result

- Primary family: Search structure/endgame; family streak is 1 after M742.
- Tier 1 generic sequence-form solver: passed 5 focused tests, including the registered strategy-fusion counterexample, private-information split, action-support checks, and 100 PCG64 seeded finite extensive-form games checked against an independent normal-form LP. Source freeze and result are `experiments/M-742_implementation_freeze.json` and `M-742_tier1_results.json`.
- Tier 2 public legal NWL23 fixture: captured from seed 7420001 after 10 deterministic score-maximizing plies; 48 board tiles, bag 38, 191 legal root plays. The digest contains only public-state hash/counts; no actual source racks, ordered bag, moves, scores, or outcomes.
- First runner launch had an import-path failure before the child worker started. A source amendment corrected the launch before any Tier 2 algorithm execution.
- Corrected worker exceeded the registered 20-second parent cap and produced no worker report. No values, policies, regrets, or diagnostics were saved. Register `FAIL_PARENT_RESOURCE_CAP`; exact bottleneck is unidentified. Static repeated reply-generation cost is only a possible cause, not a finding.
- Do not rerun M742's fixture/runner unchanged. No Macondo seed was consumed; next fresh seed remains 20297080. Tier 2 failure is feasibility evidence, not strength evidence.
- Full result and reproduction: `experiments/M-742_disposition.md`; preregistration/amendments, source freezes, fixture freeze, and public digest sit beside it.

## Current selected hypothesis

Before M743 preregistration, source review replaced the broad mean-variance idea with a calibrated margin/tiles win-probability surface. M743 is preregistered in Evaluation and reserves 100 seat-swap seed clusters 20297080-20297179 (200 games) for model development, validation, and one sealed predictive test. This block is not a strength panel and is retired from future strength use. No data has been collected and no source has been frozen yet. See `experiments/M-743_selection_correction01_calibrated_win_surface.md`, `M-743_calibrated_win_probability_preregistration.md`, and `M-743_seed_reservation.json`.

## Next action

Implement and freeze the M743 panel/turn collector, public feature extractor, constrained probit fitter, integrity checker, and cluster bootstrap analyzer before invoking any reserved seed. Preserve M742 exclusions. After collecting the reserved block, fit only train clusters, freeze fitted parameters, then open the sealed test once. Next fresh Macondo seed after the reserved development block: 20297180.

## Files changed this cycle

M742 source/test/runner files, preregistration/amendments/freezes/results/disposition, current state and route logs, and M743 slate. `AGENT_CURRENT.md`, `tasks/todo.md`, `tasks/plan.md`, and `NEXT_ACTIONS.md` point to M743 preregistration.
