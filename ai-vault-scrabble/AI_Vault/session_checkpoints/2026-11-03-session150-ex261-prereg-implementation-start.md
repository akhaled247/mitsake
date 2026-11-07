# Session 150 — EX-261 preregistered; implementation starts

**Date:** 2026-11-03  
**Initiative:** `NWL23-MACONDO-ELITE`  
**State:** Rung 13 remains BLOCKED. EX-260 is fully disposed. M-276 surveyed and preregistered the next exploration package; M-277 is active.

## Prior experiment disposition

EX-260's treatment (UCB-V allocation over the draw-conditioned rack model) completed a 20-game confirm at −48.75 spread (95% CI −88.96..−8.54), 4–16. Its uniform-allocation matched control was −22.95 (−61.37..+15.47), 6–14. Treatment-control was −25.8 (approx. Welch CI −81.41..+29.81). The treatment is a significant loss against Macondo; its comparative difference against the control is ambiguous. No promotion, champion change, or knob retuning.

Both 20-game confirms ran serially in 8,624 seconds, within the registered four-hour combined panel limit. Treatment fidelity was 204/217 full particle updates (94.01%), mean search time 2,356ms/decision, cap hit .0252. Control fidelity was 209/219 (95.43%), mean 2,131ms/decision, cap hit 0. Both arms passed the preregistered update and compute gates; no games were truncated.

All 50 EX-260 panel games were replayed. Confirm exact final spread agreement was 6/20 treatment and 7/20 control, with mean absolute divergence 52.9 and 47.2. See [`EX-260 results`](../experiments/EX-260_ucbv_draw_conditioned_allocation_results.md). Conditional hasty guardrail seeds `20265261–20265265` were not used because treatment met the significant-loss gate; they remain reserved.

## Exploration-policy goal update

For hypotheses after EX-239, use the owner-approved [`RESEARCH-EXPLORATION-POLICY.md`](../../../docs/spec/RESEARCH-EXPLORATION-POLICY.md): coherent multi-part packages are allowed, with up to 6,000ms per Mitsake decision, an 8-hour effort budget per hypothesis, two-hour screen-arm caps, and a four-hour paired-confirm cap. Focused correctness tests, relevant parity, release builds, quality floors, provenance, seed registration, and result artifacts remain required. Exploration cannot clear a rung. Formal promotion remains the frozen EX-182 court and requires mean spread ≥ +8 with a 95% CI lower bound > 0.

## M-276 and EX-261

M-276 surveyed Richards and Amir's [*Opponent Modeling in Scrabble*](https://ijcai.org/proceedings/2007/239) and Beal's [*A Generalised Quiescence Search Algorithm*](https://doi.org/10.1016/0004-3702(90)90072-8). The proposed untried transfer is a predictive, action-conditioned bingo-threat extension: after a simulated opponent reply/refill, if the sampled rack has a legal bingo on the resulting board, extend once through our next move and the opponent's next reply. This differs from EX-231's extension after an actual bingo and EX-234's board-conditioned rack sampling.

EX-261 is preregistered before code. Treatment/control use the same draw-conditioned 128-particle model, Rust depth 2, 12 candidates, 48 trials, and a matched 6,000ms cap; only treatment enables the selective extension. Required diagnostics include threat trigger frequency, extension/ply counts, whether our intervening move closes all bingo options, cap/fallbacks, compute, particle fidelity, legal state, replay divergence, and loss patterns. See [M-276 survey](../experiments/M-276_predictive_bingo_threat_extension_survey.md) and [EX-261 preregistration](../experiments/EX-261_predictive_bingo_threat_extension_preregistration.md).

Registered seeds: treatment screen `20265266–20265270`, control screen `20265271–20265275`, treatment confirm `20265276–20265295`, control confirm `20265296–20265315`, conditional guardrail `20265316–20265320`. All were reserved in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md) before preregistration. Next fresh seed: `20265321`.

## M-277 required loop

Implement the single EX-261 extension, then run focused tests for legal bingo detection, blank/cross-word handling, world/tile conservation, one-cycle depth limit, four-ply legality, cap fallback, and disabled-control parity. Run Rust release tests, maturin release build, and the required Python quality floor before any panel. Keep screens and confirms serial and within their preregistered caps. No test suite may overlap a Macondo panel. Continue to a new surveyed package after EX-261 disposition unless a rung is cleared on a separately preregistered EX-182 confirm.
