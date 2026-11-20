# M739 development: cross-fitted conditional reply choice

**Date:** 2026-11-19. **Primary family:** Opponent action/reply policy (streak 1). **Status:** FAIL TO ADVANCE; confirmation was not collected. **Scope:** offline action-choice prediction only.

## Frozen cohort and integrity

The preregistered development stage completed 20 games each against Macondo v0.13.9 HASTY (seeds 20297000-20297019) and SIMMING (20297020-20297039), in 948.92 seconds total, below the 3,600-second cap. The frozen collector used NWL23, paired EX043 configuration, alternating Mitsake seat, and actor-rack-only telemetry. The complete-game cross-fit scorer verified panel and turn hashes, version/lexicon/profile identity, terminal coverage, unique legal replay, move scores, tile/rack conservation, and zero search-seat rack leaks. It scored 227 HASTY and 221 SIMMING legal choices from all 40 games. Fit/heldout game indices were disjoint in each of four folds. The immutable machine analysis contains the complete fold schedule, selected control temperatures, per-game means, and input digests.

## Registered result

The pooled treatment minus training-selected fixed equity-softmax mean was **-0.45495 nats per choice**; the exploratory stratified game-cluster 95% interval was **[-0.55699, -0.35904]**. This is far below the preregistered +0.02 development advancement point threshold, so confirmation is forbidden under the protocol.

| Profile | Treatment gain (nats/choice) | Descriptive 95% game-cluster CI | Fold-selected control temperature | Treatment-minus-control Brier |
|---|---:|---:|---:|---:|
| HASTY | -0.76138 | [-0.85676, -0.66018] | 2 in all folds | +0.24232 |
| SIMMING | -0.14852 | [-0.32888, +0.01211] | 6 in all folds | +0.01959 |
| Equal-profile pooled | -0.45495 | [-0.55699, -0.35904] | profile-specific controls | descriptive |

The conditional model was consistently worse than the stronger profile-specific fixed-temperature controls. In particular, one pooled set of coefficients did not transfer across opponent profiles; its HASTY loss was large and its multiclass Brier score also worsened. This result is **evidence against advancing this exact pooled six-feature model**, not evidence that all conditional choice models are useless. No claim about decision quality or playing strength follows.

## Disposition and preserved data

Close the registered M739 development hypothesis as `FAIL_DO_NOT_COLLECT_CONFIRMATION`. Retire the used source frame 20297000-20297039 with no replacements. The preregistered confirmation proposal 20297040-20297079 was never reserved or invoked and is retired unused after the failed development gate. Do not tune, refit, or select features on these opened labels. Preserve the raw panel/turn streams sealed as source artifacts and the frozen scorer output as the sole registered analysis. No champion, production defaults, Macondo ladder, EX-182, or promotion criteria changed.

## Reproduction and next action

From `mitsake/`, the frozen reproduction commands are:

```powershell
.\.venv\Scripts\python.exe scripts/m739_collect.py development
.\.venv\Scripts\python.exe scripts/m739_score.py development
```

The seed frame is retired, so these commands are archival and must not be rerun. Primary artifacts: `M-739_implementation_freeze_v02.json`, development reservation/amendment/audit, collection event journal/manifest/summary, profile panel/turn/log files under `bench-external/`, and `M-739_development_analysis.json`.

Next create a fresh three-family slate. A useful follow-up question is whether profile heterogeneity is the dominant failure mechanism, but do not refit or tune M739 on this cohort. Any new hypothesis must use fresh data, preserve current promotion gates, and first separate model misspecification from profile shift with a preregistered test.
