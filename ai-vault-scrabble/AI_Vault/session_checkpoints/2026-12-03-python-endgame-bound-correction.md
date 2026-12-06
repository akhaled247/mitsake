# Python exact endgame transposition correction

Owner resumed the goal on 2026-12-03, prioritizing established Scrabble techniques and original Scrabble-specific reasoning. Long comparisons remain authorized; the interrupted M-925 is not automatically resumed and its outcomes remain uninspected.

## Diagnosis and change

`mitsake/scrabble_engine/endgame.py::solve_exact` stored every alpha-beta return as an exact integer in its caller-owned memo. Fail-high and fail-low returns can be bounds. A later path can reuse a bound as exact and select a suboptimal root.

The regression's root alternatives have exact utilities A=5, B=8, C=7. A narrow-window visit to shared S returns a lower bound of 6, though S=10. The old code reuses 6 in B and chooses C=7. The corrected code searches B correctly and chooses B=8, including when the caller reuses the memo.

The correction keeps the integer exact-value memo API: store nonterminal results only when strictly inside the original alpha-beta window. Terminal utilities remain exact and cacheable. This sacrifices bound reuse for correctness; a typed bound table would require a separate compatibility/design change.

## Source grounding

Established Scrabble endgame alpha-beta and transposition table methods are documented in the pinned Macondo v0.13.9 endgame audit in `docs/plan/mitsake-integration-efficiency-gap-matrix.md` (bounded low-bag dispatch audit). Mitsake's own Rust implementation provides a directly inspected reference: `mitsake/scrabble_native/src/endgame.rs::classify_bound` and `probe_entry` distinguish Exact, Lower and Upper. No external source was copied.

## Evidence and limits

Before correction, the targeted regression failed with C=7 instead of B=8. After correction, all 11 tests in test_endgame.py, test_search_endgame.py and test_m665_endgame.py passed. git diff --check passed. This is a constructed transposition regression and existing endgame coverage, not a diagnosed NWL23 competitive position or match-strength measurement. Python fallback is affected; the native table already handles bounds correctly. No default search policy was promoted. Additional recomputation may cost time.

## Next work

Prioritize real bag-empty public positions and independently exhaustive small-rack reference values before endgame expansion. Freeze old/corrected Python source, NWL23 assets and board/rack fixtures before measuring paired correctness, selected-move utility, nodes and total solve time. A timed-out solve is a failure, never an exact result. Use fresh fixtures for confirmation after any tuning. Only proceed to a preregistered matched-game comparison if the deployed route actually uses the changed Python solver; do not attribute native-search speed or strength to this correction.
