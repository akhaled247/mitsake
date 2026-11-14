# M586 results: cooperative movegen timing feasibility

**Disposition:** Preregistered ten-game timing/mechanism feasibility gate passed. No game outcome, action-support, throughput, or strength metric was computed.

## Gate outcome

All ten fresh games on seeds 20270088–20270097 completed in 504.07 seconds. The stream contains 255 contiguous turn rows, zero truncations or helper failures, and 41/41 frozen input hashes match. Mitsake made 126 decisions with no decision above 1,200 ms; the maximum was 832.532 ms. The cooperative movegen deadline interrupted move generation 88 times. All games reached terminal states, and no illegal-move or panic text appeared. Macondo rack telemetry was present; no Macondo decision exceeded 24 seconds.

The registered timing/integrity gate passed. This is a ten-game feasibility signal, not a bound on rare overrun probability. The action-support analyzer was not run and no playing-strength claim follows. Cooperative movegen and the M583 complete-root fallback remain opt-in; production defaults and champion are unchanged.

## Interpretation

M586 observed 88 cooperative movegen interruptions alongside zero decision overruns, with a maximum of 832.532 ms. This is consistent with cooperative interruption containing long native move-generation work, but the ten-game cohort does not establish that it caused the timing result or that it preserves playing strength. M577's completed-trial reduction remains a known cost.

The strict feasibility signal permits an independent action-support replication under this exact opt-in clock configuration. Such a result remains an opponent-policy support diagnostic only.

## Reproduction

- Preregistration: `M-586_cooperative_movegen_24s_400ms_feasibility_preregistration.md`.
- Frozen command and inputs: `M-586_implementation_freeze.json`.
- Integrity audit: `M-586_integrity_audit.json`.
- Panel, turn stream, and log: `M-586_panel.json`, `M-586_panel.jsonl`, `M-586_panel.log`.
