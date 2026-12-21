# M1178 closeout: invalid exact-face exchange diagnostic

**INVALID PUBLIC-INFORMATION DESIGN; NO ADVANCE.** M1178 preregistered a posterior conditioned on the exact tile faces exchanged and described those faces as public. That assumption is false under tournament Scrabble: players announce the number of tiles and place the unwanted tiles face down. The M1126 Quackle trace stores exact exchange faces from Quackle's private rack/action, so M1178 used hidden information unavailable to Mitsake.

The script reported 62 exchanges across 30 clusters, +0.422 nats/exchange and a cluster-bootstrap 95% interval [+0.199,+0.716]. An independent conditional-math audit reproduced the probabilities on 18 enumerable contexts, the interval, and all 160 input hashes. This verifies arithmetic **conditional on the private exact-face event**, not public rack inference. The reported gain is invalid for competitive use and must not support integration, root-transfer work, or a strength claim. No candidate was integrated and no match seeds or games were invoked.

The cluster-1 event was excluded as preregistered because one actual rack label was exposed during schema validation. That exclusion does not cure the exact-face privacy violation. The historical preregistration, result, and audit are preserved unchanged. The only potentially public exchange evidence is the exchange count; using it requires a distinct count-conditioned model and independent validation.

Artifacts: `M1178_exchange_conditioned_rack_logscore_preregistration.md`, `M1178_exchange_conditioned_rack_logscore_diagnostic.py`, `M1178_exchange_conditioned_rack_logscore_results.json`, `M1178_integrity_audit.json`.
