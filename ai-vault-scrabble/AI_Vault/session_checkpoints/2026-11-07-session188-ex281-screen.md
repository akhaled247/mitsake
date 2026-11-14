# Session 188 — EX-281 screen disposition and continuation

## EX-281 result

The wide-GADDAG posterior treatment completed five games on `20266249-20266253`: 0-5 WDL, mean spread -71.8 (approximate 95% interval [-133.3,-10.3]), measured search time 4,071.2 ms/decision, and mean root generation 3,855.0 ms/decision. It failed the registered non-crushed gate (mean must exceed -40 and score rate >.15), so no confirm was eligible.

The paired uniform control was interrupted after two complete games (-67, +43) and a third partial game. The Macondo CGP helper continued consuming CPU after Mitsake turn 21. The panel was stopped for bounded resource use before its configured 1,200-second helper timeout; Ctrl-C left the child alive, which was then explicitly terminated. The partial JSONL is diagnostic only, no summary JSON exists, and no arm or paired strength/compute estimate can be calculated. Record this as an incomplete run and process-cleanup limitation, not a timeout failure. No remaining seeds were run.

Artifacts: [EX-281 preregistration](../experiments/EX-281_wide_gaddag_posterior_preregistration.md), [results](../experiments/EX-281_wide_gaddag_posterior_results.md), treatment JSON/JSONL, incomplete control JSONL. No defaults/champion/promotion court changed. EX-182 remains frozen; rung 13 blocked. Retire all screen seeds `20266249-20266253`; next fresh seed `20266254`; no confirm or guardrail seeds were reserved.

## Continuation

Continue M-333's adaptive posterior compute research on independent held-out states. Inspect the expensive Macondo response and profile the live root-generation component exposed by EX-281's 3.86s mean; harden child cleanup on interruption before another panel. Keep the bounded opponent-call timeout and treat incomplete games as unusable. Do not rerun EX-281 seeds or claim a matched-compute result.
