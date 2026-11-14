# M584 results: 400 ms reserve feasibility

**Classification:** Preregistered timing and collection-feasibility gate passed. No strength or action-policy inference.

## Gate outcome

The ten fresh NWL23 games on seeds 20270038–20270047 completed in 488.38 seconds. All ten games reached terminal states, with 246 contiguous turn rows, zero truncations, zero helper failures or panics, and 35/35 frozen input hashes matching. Mitsake made 122 decisions; none exceeded 1,200 ms, and the maximum decision time was 959.686 ms. Macondo rack telemetry was present and no Macondo helper decision exceeded the 24-second cap.

The registered feasibility and integrity gates passed. Analysis was restricted to timing, completion, seed coverage, telemetry, and hashes; no spread, action-support, or strength metric was computed. Seeds are spent. The 400 ms reserve remains an experiment setting; no production default, champion, or EX-182 promotion gate changed.

## Interpretation

This is a ten-game feasibility signal for the 400 ms reserve under the pinned Macondo v0.13.9/24-second setup. Relative to M575's 300 ms reserve cohort, the registered timing gate now passes, but reserve and cohort both differ; this result does not establish why the prior two overruns occurred or prove a rare-overrun rate of zero. It permits a newly preregistered, independent action-support diagnostic using the 400 ms reserve. M575's support outcome remains unmeasured.

## Reproduction

- Preregistration: `M-584_macondo_24s_400ms_reserve_feasibility_preregistration.md`.
- Frozen command and inputs: `M-584_implementation_freeze.json`.
- Integrity audit: `M-584_integrity_audit.json`.
- Panel, turn stream, and log: `M-584_panel.json`, `M-584_panel.jsonl`, `M-584_panel.log`.
