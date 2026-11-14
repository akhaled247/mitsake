# M553 results: fresh-history action-value replication

**Status: preregistered directional gate failed.** The ten-game cohort completed in 773.7s (10/10 terminal games). Exact replay passed all 237 turns; zero truncations or decision deadline overruns. The frozen selector found nine eligible states (one game had none).

Both move selectors passed exact history parity on all nine states. The context-bound `SIMMING_INFER_BOT` treatment exceeded `SIMMING_BOT` on `own score - exact-rack best immediate reply score` in 2/9 states, below the 70% gate; the mean paired difference was -25.78. This is an independent fresh-game replication of M552's failed tactical direction.

Decomposition: treatment own score averaged -19.44 points vs control and was lower in 6/9 states. Treatment's exact-rack opponent reply score averaged +6.33 points vs control (negative means treatment suppressed replies) and was higher in 3/9 states. As in M552, the proxy loss is driven by own-score sacrifice without comparable reply suppression. These are descriptive components.

The metric is a one-ply tactical proxy with true hidden racks revealed only after both choices. It does not account for leaves, future draws, full-game utility, or opponent-policy uncertainty. No claim about overall Macondo or Mitsake playing strength follows. Do not tune this cohort or promote/change defaults.

Collection freeze: `M-553_collection_implementation_freeze.json`; replay audit: `M-553_trace_replay_audit.json`; evaluation freeze covers 36 inputs with 0 hash mismatches; raw paired calls: `M-553_fresh_action_value_replication.json`; integrity: `M-553_integrity_audit.json`.

Next: inspect Mitsake's existing opponent-rack belief and action-value integration, then formulate a materially different decision rule for fresh preregistered testing. External basis: Richards & Amir's Bayesian rack inference biases simulated opponent racks, but their 2007 Quackle evaluation does not establish value for current Macondo/Mitsake configurations; see the source note in `RESEARCH_LOG.md`.
