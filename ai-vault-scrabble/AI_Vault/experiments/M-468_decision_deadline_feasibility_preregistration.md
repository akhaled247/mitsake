# M468: Fixed-state total-decision deadline feasibility

## Hypothesis

M467's repeated 1,200 ms overruns are caused mainly by search setup and native call overhead that is not covered by the native rollout allowance. The existing `search_decision_deadline_reserve_ms` should reduce the native allowance enough to keep full SearchAgent wall time within 1,200 ms. This is a timing-feasibility claim only; it makes no move-quality or strength claim.

## Frozen treatment and control

- Control reserve: 0 ms, matching M467.
- Treatment reserve: 250 ms, with all other SearchAgent settings fixed to M467: Rust, depth 2, 12 candidates, 8 trials, `equity_score_union`, `max_score`, legacy utility/transition, uniform rack sampling/allocation, spread objective, exact threshold 6, root order 0, completed-action preservation, 1,200 ms rollout cap and total decision deadline.
- Both arms evaluate the same eight deterministic early/midgame public views generated from diagnostic seed `20268130` by two greedy agents. Each view is evaluated twice per arm; paired order alternates deterministically. Search RNG seed is matched within each state/repetition pair.
- Capture total chooser wall time and the existing root-movegen, native-call, effective-cap, exact-solve, and deadline-overrun diagnostics.

## Procedure and budget

One fixed-state cohort, 16 decisions per arm, 32 total SearchAgent calls. Maximum intended runtime 180 seconds. Stop on an exception, illegal action, output mismatch, or 180 seconds. Preserve every completed row; do not retry or replace states. The diagnostic seed is not a strength-panel seed and is not used for opponent evaluation.

## Decision criteria

Primary feasibility metric is the count of calls with measured `SearchAgent.choose` wall time greater than 1,200 ms. The reserve hypothesis passes this small mechanism check only if control has at least four overruns and treatment has zero, with maximum treatment wall time at or below 1,200 ms. Otherwise the hypothesis fails or remains inconclusive; inspect component timings and do not adjust the reserve on these same states. No statistical strength inference or default change is permitted.

## Falsification and limits

If control does not reproduce overruns, M467's overrun may depend on states absent from this small cohort. If treatment still overruns, 250 ms is insufficient or the dominant cost is outside the reservable native budget. Even a pass is only fixed-state feasibility; it does not establish an equal-budget Macondo screen or justify promotion.

## Seed and implementation provenance

The diagnostic-only seed reservation is in `M-468_seed_reservation.md`. Freeze the diagnostic runner, SearchAgent/native implementation, Rust release DLL, and NWL23 lexicon in `M-468_implementation_freeze.json` before running. Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m468_decision_deadline_feasibility.py --seed 20268130 --json-out ai-vault-scrabble/AI_Vault/experiments/M-468_fixed_state_timing.json` with `SCRABBLE_ENGINE=rust`.
