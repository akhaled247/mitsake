# M-332: wide-GADDAG posterior particle curve

## Hypothesis

M-331 established an exact ~34% likelihood-generation speedup. Hypothesis: spending this saved compute on 96 or 128 particles will make the public-only observed-play posterior more decision-stable than the 64-particle reference, while keeping the update no slower than the former 64-particle streaming baseline on the M-315 states. This is a diagnostic on reused M-315 data, not a strength claim.

## Treatment and control

- Control: 64 posterior particles using the isolated wide GADDAG.
- Treatments: 96 and 128 particles using the same wide GADDAG.
- All arms use identical selected M-315 states, posterior temperature 3.0, deterministic state seed, normalized all-legal softmax, SearchAgent settings (12 candidates, 64 trials, 6,000ms cap, `equity_score_union`, depth 2), and root-action evaluator.
- Alternate arm execution order by state; run arms serially.

## Measures and fixed interpretation

For each budget record posterior-update median/p90/max, ESS, total decision time, posterior total-variation distance from the 64-particle reference, and root-action agreement with that reference. Require complete 20-state execution, no fallback/errors, and record actual compute. A higher budget is a useful candidate only if its update median and p90 are no worse than the observed M-331 64-world control (219.4ms / 2,063.0ms), and it produces at least 17/20 root-action agreement with 64 while increasing mean ESS. These thresholds are fixed before execution; failure is diagnostic and does not trigger strength seeds.

The same trace and states were used by M-324's 8/16/32 budget sweep, but this is a substantively different mechanism: M-331's exact wide GADDAG changes per-particle cost and now permits larger budgets. Do not retune thresholds or infer predictive fit from this test. If a larger budget clears the screen, register a new fresh-seed, compute-matched exploration hypothesis before any strength panel. Next fresh strength seed remains `20266249` and is not allocated here.

## Reproduction

Use `mitsake/scripts/m332_wide_particle_curve.py` against the frozen M-315 trace with the release native extension, Rust backend, and authorized NWL23 lexicon. Artifacts remain under `AI_Vault/experiments/`.
