# Session 217 — M-383 nested timing instrumentation

## Verified baseline

- Current champion and EX-182 remain unchanged; rung 13 remains blocked.
- M-381: one treatment decision capped at 143/144. Its registered `1.408` compute sum overlaps full `_choose_impl` wall time with the entire PyO3 search call; valid full-decision ratio was 1.346, outside the target band. No matched-compute strength inference. Confirm seeds `20266799-20266818` remain retired.
- M-382: 10 public same-state timing runs. Only full-decision ratios are valid: paired96/uniform96 `1.031` (bootstrap 95% `[0.919,1.231]`), paired144/uniform96 `1.450` (`[1.115,1.765]`). Both `rollout_ms` and `root_gen_ms` are mislabeled stage counters.

## M-383 complete

Added Rust `root_movegen_ms`, Python `native_search_call_ms`, full `SearchAgent.choose` wall time, and panel residuals `native_post_root_ms` / `python_and_outer_ms`. Preserved the existing PyO3 tuple shape by reading root-movegen time from a thread-local getter. Legacy fields and panel keys retain their values/meaning.

Verification passed: release wheel build; Rust library suite 75/75; focused Python suite 81/81; full Python suite 582 passed, 1 skipped; `cargo fmt --check`. Native integration covered uncapped and capped choices with 12 stable roots, synthetic aggregation checked residual arithmetic and overlap tolerance, and external merge retained the fields. No timing panel, new seed, or strength data was collected.

Artifacts: `experiments/M-383_nonoverlapping_search_timing_results.md`, `.json`, and `M-383_implementation_freeze.json`. Implementation remains uncommitted in the shared dirty workspace; preserve all preexisting changes.

## Active continuation — M-384

M-384 is preregistered in `experiments/M-384_held_state_nested_timing_preregistration.md` and `.json`. It uses up to 10 public full-rack bag-positive states from the M-310-passing M-377 observation trace, excluding M-381/M-382 states. Three arms: uniform96, paired96, paired144; three repetitions per state/arm, balanced order; only explicit M-383 timers, residuals, root IDs, call counts, and cap status.

Next steps:

1. Run `python -m py_compile scripts/m384_held_state_nested_timing_diagnostic.py` from `mitsake`.
2. Refresh the M-383 freeze hash after any source edits, then create `M-384_implementation_freeze.json` hashing the M-377 source trace and audit, M-384 scripts/protocol, M-383 sources and release extension, and NWL23 lexicon.
3. Verify the trace/audit identity and selector returns eligible states; do not inspect selected moves, values, outcomes, or hidden information.
4. Only after the freeze is written, run the M-384 diagnostic and preserve every row/cap.
5. Analyze only the preregistered timing ratios with state bootstrap; no strength inference. Then decide whether a fresh-seed compute-matched strength preregistration is justified.

No game seeds are reserved; the next fresh strength seed remains `20266819`. No commits, pushes, production default changes, champion changes, or promotion actions.
