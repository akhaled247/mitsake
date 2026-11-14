# M606 bounded Macondo inference helper feasibility

**Disposition: helper controls verified; no clock-feasible inference setting selected; no strength panel.** Both probe blocks used already-opened M530-derived development positions. No competitive seeds, champion settings, or production defaults changed.

## What was tested

An isolated Macondo v0.13.9 helper exposes the existing inference leaf budget, mini-sim count, exhaustive-enumeration threshold, tau, and optional inference time. The helper emits per-decision timing and posterior-count telemetry. Its source and binary are separate from the existing helper. The corrected build inherits the history replay and exact public-state parity checks from the M539 development helper.

## Initial block: invalid for inference

The first frozen probe used the M531 CGP snapshot, which contains no move history. The original and isolated `SIMMING_BOT` helpers returned the same move in five of six pairings; the strict parity gate failed once. All nine inference-configured calls reported zero inferred racks. This block is preserved but classified **invalid for testing inference** because the input did not contain the observations required by the inference model. Do not pool its rows with the corrected block or interpret the zero counts as an algorithm result.

## Corrected history-aware block

The corrected block used the previously opened M539 `seed20269678_game0` CGP+GCG pair. All nine history preflights matched the expected board, score, side to move, and bag state. The requested inference simulations completed in all nine calls, and all nine returned nonempty posterior support (266–267 racks). The fixed enumeration threshold was 1; mini-sim iterations were 200; tau was 0.05.

| Leaf budget | Inference time, three repeats | Simulations completed | Decision deadline expired |
|---:|---:|---:|---:|
| 1 | 0.696–0.864 s | 1/1 each | 3/3 |
| 5 | 2.986–3.440 s | 5/5 each | 3/3 |
| 10 | 6.297–6.942 s | 10/10 each | 3/3 |

Every process returned within the 12-second outer cap. However, all nine exceeded the registered 3-second decision context; a returned fallback after deadline does not count as a clock-feasible move. Therefore, no compute-matched inference budget was selected, and the planned fresh multi-opponent comparison was not preregistered or run. The small single-position results say nothing about playing strength.

## Integrity and reproduction

Both pre-execution freezes passed their hash audits. The corrected 22-file freeze includes the helper source and binary, the M539 history-aware source lineage, exact CGP/GCG fixture, pinned Macondo/ONNX runtime, and runner. The first and corrected raw outputs remain separate.

- Initial freeze and invalid block: `M-606_implementation_freeze.json`, `M-606_bounded_inference_probe.json`
- Fixture correction: `M-606_fixture_correction_amendment.md`
- Corrected freeze and raw data: `M-606_history_implementation_freeze.json`, `M-606_history_bounded_inference_probe.json`
- Combined audit/summary: `M-606_bounded_helper_feasibility_results.json`
- Reproduction: from `mitsake/`, run `scripts/m606_freeze_history_probe.py` before collection in a fresh artifact namespace, then `scripts/m606_bounded_history_inference_probe.py`; analyze with `scripts/m606_analyze_helper_feasibility.py`.

**Next:** keep Macondo inference out of compute-matched strength panels until a policy can usefully complete within the fixed decision budget. The next experiment should test whether a small context-bound inference budget adds predictive value while leaving meaningful time for move search, using the five history-aware M539 fixtures as development data. Any strength comparison needs its own fresh-seed preregistration.
