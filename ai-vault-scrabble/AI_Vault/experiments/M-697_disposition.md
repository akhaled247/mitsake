# M697 disposition: exact joint rack/style calibration feasibility

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 1 after M696 Data). **Disposition:** close this implementation route for now after three retired feasibility attempts; retain the predictive hypothesis as untested.

## Hypothesis and evidence

M697 asked whether a finite joint posterior over low-bag hidden racks and a two-type T4/T8 action policy improves heldout rack-composition calibration over fixed T4. No heldout score was computed, so neither the calibration hypothesis nor real-opponent transfer was tested.

Four collection attempts consumed only local data and were retired under their registered rules:

| Attempt | Failure | Disposition |
| --- | --- | --- |
| 0 | Quota selector overfilled completed bag-phase quotas | Retired both 500-seed blocks; sealed partial labels; fixed selector and progress logging |
| 1 | First dev posterior 2,999.47ms >2,000ms cap | Retired both 500-seed blocks; no score or heldout prediction |
| 2 | Exact tile-support contraction still yielded 2,931.77ms >2,000ms | Retired both 500-seed blocks; no score |
| 3 | Shared multi-temperature kernel still yielded 2,965.74ms >2,000ms | Retired both 500-seed blocks; no score |

Attempt 1's 120-to-1 deterministic support-contraction fixture had exact posterior parity and a 0.0193 median native-likelihood runtime ratio; amendment 07 classifies that timing as exploratory because an initial probe preceded its registration. The native multi-temperature kernel matched two existing T4/T8 calls exactly on 120 rack hypotheses (maximum probability delta 0; zero legal-count mismatches) and had a 0.537 median latency ratio. This deterministic fixture result is mechanism/feasibility evidence only. Neither optimization made the registered low-bag development updates clear the hard cap.

All partial public states, observations, predictions, and private labels are preserved in `M-697_attempt0_retired/`, `M-697_retry1_retired/`, `M-697_retry2_retired/`, and `M-697_retry3_retired/`. Do not open labels or reuse any row, seed, or partial prediction. The non-retired fixture artifacts are `M-697_support_contraction_fixture_results.json` and `M-697_multi_temperature_fixture_results.json`. Seven focused tests pass, including posterior oracle, physical multiplicities, quota guard, support-contraction parity, and native multi-temperature parity.

## Scientific classification

This is a **computational feasibility failure**, not evidence against joint rack/style calibration. The exact posterior remains mathematically sound on tested fixtures. The tested implementation spends too much time materializing/evaluating the low-bag legal-move union, and the registered hard tail is not met. Do not continue M697 by threshold relaxation, code retuning on its development rows, or replacement seeds. A future return requires a materially different computational representation and a fresh preregistration/seed cohort.

## Integrity and impact

Attempt 0, 1, 2, and 3 source blocks are fully retired: 6970201-6970700 / 6971001-6971500; 6972001-6972500 / 6973001-6973500; 6974001-6974500 / 6975001-6975500; 6976001-6976500 / 6977001-6977500. Attempt 0 overfilled its quotas; retries 1-3 each reached the registered 40/60 state counts before failing the runtime gate. The synthetic-action generator used the private source rack to create paired T4/T8 actions as registered. No private rack/action label was supplied to the predictor or opened by the scorer; no Brier score was computed. No Macondo seeds or Macondo outcomes were used. No predictive, opponent-calibration, or playing-strength claim. No default, champion, EX-182, benchmark, or ladder change.

## Family route

M696 was Data family (streak 1); M697 was Belief family (streak 1). The next substantive experiment must be selected from a documented three-family slate. M697's repeated feasibility failure motivates a paradigm shift toward a strength-relevant search mechanism while preserving the exact posterior and native multi-temperature kernel as archived stepping stones.
