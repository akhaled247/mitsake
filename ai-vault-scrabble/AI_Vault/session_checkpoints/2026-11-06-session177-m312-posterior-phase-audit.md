# Session 177 — M-312 posterior phase audit (2026-11-06)

## Disposition

The preregistered offline feasibility analysis completed on all 80 M-310 selected positions with zero reconstruction errors. The low-bag observed-play posterior was broad and expensive; the preregistered feasibility gates for a new phase-gated posterior strength package were not met. No strength panel, implementation change, or champion promotion followed. EX-182 remains the rung-13 court.

## Evidence

- Bag `0-14`: 20/20 successful updates; median ESS 166.81/256 (65.2%), median 237 unique racks, median top-rack mass .0129, median sampling 3.38s, p90 8.98s.
- Bag `15-30`: 19/20 updates; median ESS 178.05/256 (69.6%), median sampling 3.71s, p90 6.24s.
- Bag `31-60`: 20/20 updates; median ESS 167.23/256 (65.3%), median sampling 3.70s, p90 4.84s.
- Bag `61+`: all 20 opening states had the registered `no_previous_action` fallback.
- Thresholds were fixed in the M-312 preregistration: need ESS < 50% and median inference cost <1s, along with >=70% successful updates, to justify a new strength screen. Low-bag misses concentration and cost criteria; reject this package before panel use.
- One initial script check confused terminal score delta with raw placement score. The trace stores endgame rack settlement in `move_score`, while move notation holds raw placement score. Script now checks these fields separately; rerun finished with zero errors.

## Artifacts and continuation

- Preregistration: `experiments/M-312_posterior_phase_audit_preregistration.md`.
- Result: `experiments/M-312_posterior_phase_audit_results.md`.
- Data: `experiments/M-312_posterior_phase_audit_20266169.json`.
- Reproduction: `mitsake/scripts/m312_posterior_phase_audit.py`.
- Next M-313: audit whether M-310's 238 observed live Macondo replies can support a public-only response-model calibration, addressing M-215's replay-label deficiency. Do not infer hidden racks or train/test on replay outcomes. Require sufficient grouped coverage before proposing a strength intervention.
