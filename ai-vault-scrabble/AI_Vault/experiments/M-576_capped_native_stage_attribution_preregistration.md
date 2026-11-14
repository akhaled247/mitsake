# M576 preregistration: capped native stage attribution

**Status:** frozen before collection. **Type:** local mechanism diagnostic; no strength, action-policy, or promotion claim.

## Question and competing explanations

M575 exceeded the 1,200 ms Mitsake decision limit twice, with the larger event inside the native search call after root generation. Its trace did not include native substage timing. M576 asks which measured depth-2 stages consume time under the same cap and 300 ms reserve.

The leading prediction is that acting-player response generation accounts for at least 60% of capped trial-body time in at least 6 of 8 selected states, consistent with the high-cost M341 development-state profile. The competing explanation is that reply generation, setup, refill, cross-mask maintenance, or uninstrumented native work dominates under a short cap. This cohort cannot establish the cause of either M575 decision because the underlying M575 Mitsake private racks are not reconstructed here.

## Frozen selection and treatment

- Source corpus: `M-335_local_softmax_states_333040.jsonl`, reused local legal states.
- Selection: the eight M341 rows with the largest recorded `median_response_ms`, descending, before looking at M576 measurements.
- Per state: warm once, then make three measured choices with RNG reset to the same state seed each time.
- SearchAgent: 12 candidates, 8 trials, depth 2, 1,200 ms native cap, 1,200 ms decision deadline, 300 ms reserve, `equity_score_union`, uniform opponent rack model.
- Cooperative movegen deadline is disabled. Native stage timing is enabled. No algorithm or production default changes.
- Record full decision wall time, native call time, capped-trial stage timers, cap hits, full trials, deadline overruns, and root-action stability.

## Gates and falsification

All eight selected states must be present and complete, all three samples per state must report nonnegative stage timers, and stage sums must satisfy the registered timing sanity checks. Otherwise the run is incomplete and no attribution conclusion is made.

Conditional on a valid run, response-generation attribution is supported if at least 6/8 states have response-generation time at least 60% of trial-body time. It is contradicted for this selected-state distribution if at least 6/8 are below 30%. Other outcomes are mixed and motivate inspection of the stage vector, without changing thresholds. Root-action stability is descriptive; capped searches can legitimately have different completion levels.

This is a targeted reused-state mechanism screen. It has no independent game sample, does not estimate ordinary-play prevalence, and does not authorize replaying M575's action-support analysis or changing the 1,200 ms integrity gate.

## Reproduction

From repository root:

```powershell
python -m py_compile mitsake/scripts/m576_deadline_stage_profile.py
python mitsake/scripts/m576_deadline_stage_profile.py --output-json ai-vault-scrabble/AI_Vault/experiments/M-576_capped_native_stage_attribution.json
```

The script records SHA-256 hashes of the trace, prior profile, and stage implementation inputs. Its source hash at freeze: `8854eaae0a8dad337e69f61984ce6807519cd8352abf2ff981b31b58b9dc7453`.

