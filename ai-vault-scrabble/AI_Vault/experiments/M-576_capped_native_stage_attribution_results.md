# M576 results: capped native stage attribution

**Disposition:** valid timing diagnostic; response generation is substantial but the preregistered response-dominance prediction is mixed. No strength or action-policy inference.

All eight preregistered M341 high-response states completed, with three measured samples per state (24 calls). Stage sanity passed; there were zero decision-deadline overruns. Every call hit the internal depth-2 cap. The median trial body was 866.9 ms, median native call 909.8 ms, and median response-generation share 62.8%.

Four of eight states met the registered >=60% response-generation share threshold; none were below 30%. The exact per-state response shares were 70.3%, 85.4%, 79.2%, 74.5%, 55.2%, 44.5%, 52.5%, and 49.9%. On the first four states, response generation was the clear largest stage. On the latter four, opponent reply generation consumed 44-55% of trial time and response generation 44-55%; refill and cross-mask costs were each small. Thus the dominant cost varies materially by state. This does not identify the specific cause of M575’s two decisions because those private-rack positions were not replayed.

Root action was not stable across the three repeated capped calls in every state, consistent with time-limited search not completing the same work each time. No action value or outcome was analyzed. The result supports testing cooperative movegen as a bounded-work mechanism, while its expected benefit should be strongest on response-heavy states; it does not establish that the mechanism prevents live deadline overruns.

Reproduction: `mitsake/.venv/Scripts/python.exe scripts/m576_deadline_stage_profile.py --output-json ../ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json` from `mitsake/`.

Artifacts: preregistration, implementation freeze, script, raw JSON. Source hashes are in `M-576_implementation_freeze.json`; trace and M341 profile hashes are embedded in the result.
