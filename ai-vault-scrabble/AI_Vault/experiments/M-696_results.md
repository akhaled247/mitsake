# M696 results: frozen phase model did not transfer across profiles

**Primary family:** Data, opponent characterization, or empirical behavioral models (substantive streak 1; M695 was Opponent action/reply policy). **Evidence class:** protocol-deviation predictive study, not fully preregistration-confirmatory. **No strength claim.**

## Protocol and integrity

M696 collected 20 fresh NWL23 games each against Macondo v0.13.9 `macondo-hasty` and `macondo-simming` (seeds 20296418-20296437 and 20296438-20296457), with Mitsake in each seat ten times/profile. The combined collection took 970.46s under the 3,600s cap. All 40 games were terminal; panel identity, seed map, alternating seats, actor/rack separation, tile conservation, and legal-move replay passed. Rack leaks were zero. The label-blind audit found 232 eligible HASTY plays (177 high-bag, 55 low-bag) and 241 SIMMING plays (187 high-bag, 54 low-bag); each phase occurred in 20 games/profile. All registered minimum-coverage gates passed.

Before any M696 likelihood was computed, two scorer schema assumptions failed against frozen artifacts: EX043's merged panel stores `lexicon: "nwl23"` rather than `lexicon_label`, and M632's confirmation map is stored as `frozen_temperatures` rather than `selected_temperatures`. Both failures stopped scoring before action likelihoods or model comparisons were calculated. The metadata-only repairs, focused tests, amendments, and chained scoring freezes are preserved. The preregistered model, support, metric, bootstrap, thresholds, and seeds did not change. Because the fixes were made after collection, this result is explicitly a protocol-deviation predictive study and must not be represented as fully preregistration-confirmatory.

## Primary result

The frozen treatment (T=6 when public bag count >=10; T=4 below 10) versus fixed T=4 had equal-profile mean gain **-0.1169 nats per eligible play**, with stratified game-cluster bootstrap 95% CI **[-0.1971, -0.0317]** (20,000 replicates). The preregistered evidence-against criterion was met: the interval's upper endpoint is below zero and all integrity and coverage gates passed.

The profile split is large and opposite in sign. HASTY mean gain was **-0.5023 nats/play** across 20 games and 232 eligible plays; SIMMING was **+0.2686 nats/play** across 20 games and 241 plays. This supports a style-specific predictive interpretation: the SIMMING result replicated directionally, while the M632 phase map performed substantially worse than T4 on HASTY. The equal-profile aggregate rejects general cross-profile transfer under this two-profile sample. This does not show that T4 or T6 improves Mitsake's decisions, rack inference, or match strength.

## Disposition

Reject the general-transfer hypothesis for this frozen phase model on the registered equal-weight HASTY/SIMMING distribution, qualified by the disclosed post-collection scorer corrections. Do not pool profiles, refit temperatures, tune on these games, or promote the model. Retire seeds 20296418-20296457 with no replacements. No production default, champion, EX-182, or ladder gate changed. Next unused Macondo seed is 20296458.

The main useful observation is profile heterogeneity: a single temperature map that helps predict SIMMING actions can be badly calibrated for HASTY. A follow-up should test whether online style uncertainty can be inferred without presuming the opponent profile, then measure decision value separately; the present action-prediction result alone does not justify integrating a learned opponent model into search.

## Reproduction and artifacts

The one-shot commands were `.venv/Scripts/python.exe scripts/m696_collect.py` and `.venv/Scripts/python.exe scripts/m696_score.py` from `mitsake/`. Do not rerun either on this retired cohort. The frozen panel/turn outputs, collection manifest, pre-score integrity audit, original implementation freeze, both schema amendments, both corrected scoring freezes, normalized turn streams, and analysis JSON are retained beside this record. The analysis JSON SHA-256 is recorded in `M-696_disposition.json`.
