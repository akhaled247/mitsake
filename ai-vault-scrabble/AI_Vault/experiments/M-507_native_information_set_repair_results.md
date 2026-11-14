# M507 native information-set repair: mechanism and feasibility results

**Date:** 2026-11-13. **Disposition:** mechanism and fixed-state feasibility pass; no competitive-strength inference.

## Results against the frozen gates

- The independent synthetic oracle matched exhaustive expected-response selection on 101/101 fixtures at tolerance `1e-9`.
- The fixed two-world example returned 50 for the information-set response and 0 for the clairvoyant response. Across the 100 generated fixtures, 81 had a positive clairvoyance penalty; the mean was 19.0507 payoff units.
- The source-order audit confirmed the legacy `counter_search` leak: it draws the root's hypothetical refill before selecting the simulated opponent reply. The new opt-in mode chooses one reply over eight shared residual-bag worlds, drawing the opponent's refill before the root's counter rack, and then continues from the untouched trial bag.
- The expected-mode legal-move/court checks passed. A fixed opening-derived state completed two full depth-2 trials, with no fallback or cap hit, in 1.417 seconds wall time (1.417 seconds native rollout time).
- `cargo check --release` and `maturin develop --release` passed during implementation. `cargo fmt -- --check` is not a usable clean gate because the pre-existing working tree has broad formatting differences; no repository-wide formatting was applied.

## Interpretation

M507 demonstrates a real information-set defect in the legacy EX-224 counter-search path and verifies that the new opt-in selector implements the registered finite-world response rule. The fixed-state smoke establishes feasibility on one position only. Eight worlds are an approximation, and no strength panel has been run. This is not evidence that the new mode improves play or should replace any default.

The earlier zero-millisecond timeout test still fails for both legacy and expected counter-search because the shared depth-2 search exits before completing a trial. The gate was preserved; the candidate's targeted positive-budget legality and runtime checks pass. Do not reinterpret the timeout behavior as a candidate-specific defect or weaken its test.

## Artifacts and reproduction

- Preregistration: `M-507_counter_search_information_set_repair_preregistration.md`
- Synthetic oracle: `M-507_oracle_results.json`, `M-507_oracle_results.md`
- Source audit: `M-507_source_audit.json`
- Fixed-state smoke: `M-507_expected_counter_smoke.json`
- Input freeze: `M-507_implementation_freeze.json`
- Commands from `mitsake/`:

```powershell
`$env:PYTHONPATH='.'
.\.venv\Scripts\python.exe scripts\m507_information_set_oracle.py
.\.venv\Scripts\python.exe scripts\m507_counter_search_source_audit.py
.\.venv\Scripts\python.exe -m pytest tests\test_counter_search.py -q -k "expected_counter_search_agent_returns_legal_move or counter_search_rejects_unsupported_courts"
.\.venv\Scripts\python.exe scripts\m507_expected_counter_smoke.py
```

The native extension must be built from the frozen Rust sources before the smoke command. Do not include M506 or EX-224 match outcomes as confirmation data. Any competitive screen requires a new preregistration, fresh seeds, compute matching, and the authoritative promotion court.

## Next experiment

Before spending on a strength panel, profile the expected selector over representative public states and compare its eight-world estimates to a larger fixed-world reference. Preregister a bounded runtime/error diagnostic with fresh state provenance. If the approximation is accurate enough and fits the decision budget, preregister a compute-matched exploratory Macondo screen on unused seeds; keep the mode opt-in unless the official promotion gate passes.

## Preregistered native parity gate deferred

The preregistration called for native reply/value parity on fixed synthetic Scrabble positions before any strength panel. The completed native check validates legal root output, full-trial accounting, and feasibility; the exact 101-fixture value comparison is a separate Python oracle and does not call the native expected-reply selector. Therefore the native reply/value parity gate is **not passed**. No competitive screen is authorized from this result. Next implement a deterministic native test seam for fixed residual-bag worlds (or an equivalent reproducible native oracle), compare selected reply and expected value against exhaustive enumeration, then update this disposition before public-state approximation work.

## Native fixed-world parity gate closed (2026-11-13)

The previously deferred gate now passes. A deterministic diagnostic invokes the same native fixed-world evaluator and selection helper used by production. On the frozen CAT/CS/ART fixture, two native reply values across three explicit residual-bag orders matched independent Python legal-move enumeration within 1e-9; native and reference selected reply index 0 (expected value 2.0). Targeted tests passed, and the post-refactor fixed-state rollout smoke again completed two full trials with no fallback/cap hit. Details: `M-507_native_reply_parity_results.json`; current source/test hashes: `M-507_native_parity_freeze.json`. The earlier deferred-gate note above is superseded by this result. No strength evidence.

## Root-refill chronology correction (2026-11-13)

First-principles review found a temporal bug in the prior expected-response implementation: candidate-specific opponent replenishment was drawn before the root's post-play refill. The prior native parity result and M508 v3 zero-error estimator result are superseded. M507 amendment `M-507_root_refill_order_amendment.md` fixes the rule: each shared world draws the root's missing tiles first; all candidate replies use that same root rack realization. Production selects one reply from the expectation, then draws the actual root refill from the untouched trial bag before applying the opponent move.

The corrected fixed CAT/CS/ART test now verifies world-dependent counter values, all native per-reply means against independent Python enumeration within 1e-9, and identical minimizing reply selection. Source-order audit, release build, editable extension install, focused court/legal tests, and fixed-state full-trial smoke pass. This is transition correctness and feasibility evidence only. No Macondo strength panel; mode remains opt-in. Current artifacts: `M-507_native_reply_parity_results_v2.json`, `M-507_native_parity_freeze_v2.json`.
