# M593 results: candidate-aware E4+S8 trial budget

**Disposition:** Integrity and mechanism gates passed. Five games per arm are not a strength result. All variants remain opt-in.

## Correctness and integrity

The release extension rebuilt successfully. Four focused tests passed, including exact candidate pool/order identity between fixed E4+S8 and the adaptive mode, the 96-call budget formula for root counts 1?12, Python fallback allocation, Rust ranking parity, and native allocation. The 19 frozen implementation/helper/data hashes matched. All three arms completed 5/5 terminal games on seeds 20270208?20270212; zero truncations, helper/error log matches, illegal actions, or >1200ms overruns. Total runner wall time was 710.7s against the 7200s cap. See `M-593_integrity_audit.json`.

## Mechanism result

Fixed E4+S8 requested a constant eight trials per root. Across 56 recorded search decisions, it averaged 9.375 roots and 75.0 requested root trials per decision; it completed 3,526 full depth-2 trials over 57 decisions, or 61.86 per decision. Adaptive E4+S8 used 56 recorded decisions, averaged 8.96 roots and 97.54 requested root trials, and completed 4,422 full depth-2 trials over 59 decisions, or 74.95 per decision. The completed-trial increase was **+21.16%**, exceeding the preregistered +15% gate; median per-decision full trials also increased. Timing gate passed. This supports the causal mechanism that reallocating the shortlist's nominal root-evaluation budget into more trials per retained action increases completed work under the same clock.

## Descriptive game outcomes

Control `equity_score_union`: 2?0?3, mean spread +45.4. Fixed E4+S8: 2?0?3, mean +11.6. Adaptive E4+S8: 3?0?2, mean +54.4. Five games are too few for strength inference; do not treat these point estimates as improvement evidence.

## Next experiment

M594 preregisters an independent 20-pair three-arm confirmation on fresh seeds, with adaptive vs current control as the primary comparison and adaptive vs fixed E4+S8 as the mechanism-linked secondary comparison. This remains an exploration confirmation, not an official EX-182 rung clear.

## Reproduction

Preregistration: `M-593_candidate_budget_compensation_preregistration.md`; freeze: `M-593_implementation_freeze.json`; analyzer: `mitsake/scripts/m593_candidate_budget_screen.py`; integrity and results: `M-593_integrity_audit.json`, `M-593_results.json`; raw panel artifacts are `M-593_control_panel.*`, `M-593_fixed_panel.*`, and `M-593_adaptive_panel.*`.
