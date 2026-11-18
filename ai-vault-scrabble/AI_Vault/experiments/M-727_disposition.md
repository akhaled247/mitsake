# M727 disposition: corrected rack-posterior decision-value feasibility

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 1 after M726 Root candidate support). **Disposition:** STOP_AT_WARMED_HIGH_BAG_RUNTIME_GATE. The strategic hypothesis remains untested; no target data were collected.

## Correctness outcome

The prior-work audit uncovered an inherited physical-prior error in the general residual-rack proposal path. M727 amendment 02 corrected it behind opt-in `physical_prior_correction`: complete pre-play rack physical multiplicity divided by residual proposal multiplicity, with the same correction used for the uniform prior and additionally multiplied by the frozen action likelihood for posterior treatment. Default behavior is unchanged.

The independent exhaustive physical-subset fixture (duplicate letters, blank, observed played tile, likelihood, and refill) matched the corrected sampled proposal measure exactly. The final focused regression command passed **24 tests** across M727 physical-prior/public-view/root-selection/data helpers and existing M642/M629/M676 posterior paths. Public SearchAgent snapshots and actual Macondo rack captures are now supported on separate turns, with a split/root-reconstruction layer and a label-blind selection API.

## Feasibility and protocol record

- Fixture 7270001 ran the uncorrected estimator cold (4.354s) and is latency-only; retire it.
- Corrected fixture 7270201, after warming native/Rust, took 69ms for 64 proposals. This single root alone did not establish a tail-runtime gate.
- Corrected fixture 7270701, also warmed, took **2,558ms** for 64 proposals on a different high-bag root, exceeding the preregistered 500ms hard per-root ceiling. Stop M727 before target collection. The fixture's 12-action candidate support was valid. Its one observed runtime is sufficient to trigger the preregistered stop; it is not a p95 estimate.
- The fixture's full decision/label diagnostic completed 3,072 native calls in 115.17s, within the 120s fixture cap and with equal registered arm counts. However, this value pass was not authorized by the seed-free protocol, which allowed feasibility-only measures. Its outputs (posterior-minus-uniform 0.000; oracle-minus-uniform -1.2665) are a disclosed **protocol deviation**, quarantined and excluded from inference, tuning, model selection, and any claim. The root was local GreedyAgent synthetic state, not Macondo data; no hidden label from a target cohort was opened. The root and all M727 fixture IDs are retired.

The 69ms/2,558ms disparity suggests strong state-dependent tail cost, consistent with prior M708 high-bag tail failures. The hypothesis of strategic decision-value benefit is not falsified; the registered 64-proposal implementation is not feasible under its latency gate. No exact-likelihood setting, threshold, or budget was relaxed.

## Promotion and data disposition

No Macondo seeds were reserved or spent. No M642/M680/M705/M725/M726 roots or labels were reused. No result supports playing strength, Macondo comparison, default/champion/EX-182 changes, or promotion. The current production path is unchanged; the new prior correction remains opt-in research diagnostics.

## Reproduction

From `mitsake/`, the final focused checks were:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m727_physical_rack_prior.py tests/test_m727_public_view_capture.py tests/test_m727_data.py tests/test_m727_decision_value.py tests/test_m642_leave_likelihood.py tests/test_m629_action_conditioned_rack_posterior.py tests/test_m676_exact_rack_belief.py -q
.\.venv\Scripts\python.exe -m py_compile scrabble_engine/opponent_belief.py scrabble_engine/m727_data.py scrabble_engine/m727_decision_value.py scrabble_engine/game.py scrabble_engine/macondo_match.py scripts/ex043_macondo_panel.py scripts/m727_prepare_roots.py scripts/m727_select_actions.py scripts/m727_score_labels.py
```

The 7270701 local fixture can be regenerated from its seed using the GreedyAgent/NWL23 transition and scoring functions. Its value output is not part of the evidence set and must not be rerun as an outcome experiment.

**Next:** use a fresh three-family slate. M727 does not authorize a target seed replacement or a same-evidence retry.
