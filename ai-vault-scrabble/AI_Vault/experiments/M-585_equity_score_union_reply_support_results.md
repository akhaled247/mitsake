# M585 results: support analysis blocked by timing integrity

**Disposition:** Collection completed, but the preregistered integrity gate failed. The action-support estimator was not run; no support, spread, or strength metric was computed.

## Integrity outcome

All 40 fresh games on seeds 20270048–20270087 completed in 1,876.30 seconds. The stream contains 977 contiguous turn rows, all 40 game indices and seeds, zero truncations or helper failures, and 37/37 frozen input hashes match. Macondo rack telemetry is present and no Macondo decision exceeded 24 seconds. Mitsake made 483 decisions; one exceeded 1,200 ms. The maximum was 1,251.756 ms, so M585 fails the strict zero-overrun gate.

The sole overrun occurred on seed 20270062, game 14, turn 14. Total decision time was 1,251.82 ms, including a 1,223.587 ms native search call; root move generation took 1.268 ms. The timing data localizes the event to inside the native search call after root generation, but does not identify the exact inner search stage.

## Interpretation and disposition

Per preregistration, the analyzer was not run. The equity/score union support hypothesis remains untested, and the entire seed block is spent with no replacements. The M585 failure shows that a 400 ms reserve did not eliminate rare over-limit decisions in this 40-game cohort. It does not establish an overrun rate or playing-strength effect.

The observed overrun was a long native call while root generation was brief. A follow-up timing-feasibility experiment can test the existing cooperative move-generation deadline path, which may interrupt costly nested reply/response generation. Its earlier local screen showed reduced completed work, so any timing success must remain separate from strength claims; the safe M583 full-root fallback stays active only when that opt-in mode is enabled.

## Reproduction

- Preregistration: `M-585_equity_score_union_reply_support_preregistration.md`.
- Frozen panel command and inputs: `M-585_implementation_freeze.json`.
- Pre-analysis integrity: `M-585_preanalysis_integrity.json`.
- Analysis freeze, marked sealed without analysis: `M-585_analysis_freeze.json`.
- Panel, turn stream, and log: `M-585_panel.json`, `M-585_panel.jsonl`, `M-585_panel.log`.
