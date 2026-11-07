# EX-236 preregistration: history-ordered exact-endgame actions

## Hypothesis

The exact empty-bag solver currently visits legal actions in move-generator order. A chess-style history heuristic will move actions that have caused alpha-beta cutoffs earlier at later nodes, reducing exact-search work. Faster exact searches may let the fixed threshold-six solver resolve more late-game choices reliably within the existing simming decision cap.

## Single primary intervention

Add a per-solve history table to the Rust exact endgame alpha-beta solver. Key entries by acting player and stable Scrabble action signature (placements, orientation, main word). On a beta or alpha cutoff, add the squared remaining-rack-tile count to that action's history score. Order subsequently generated actions by descending score with stable generator order for ties. Use the same history table throughout one exact solve.

Do not alter alpha-beta windows, EX-235 bound typing/probing, state keys, evaluation, legal actions, root utility, exact-endgame threshold 6, rollout search, candidate selection, clock policy, or the EX-182 court kwargs. No iterative deepening, killer table, hash-move ordering, or second intervention.

## Correctness and quality gates

- Compare exact values and selected root value with the full-window reference minimax on tiny bag-empty positions; ordering must not change minimax values.
- Verify cutoff rewards reorder later actions, and stable ties retain legal generator order.
- Record exact solves, nodes, and elapsed time in the existing panel diagnostics.
- Run pre-change full pytest, then focused Rust/Python endgame checks, `maturin develop --release`, and full post-change pytest. Do not lower any floor or run pytest concurrently with a panel.
- Run the EX-182 Rust court against rung 13. A non-crushed screen permits the registered 20-game confirm. Replay every completed game with matching court settings and keep panel JSON authoritative under divergence.

## Court and seeds

- Opponent: `macondo-simming` (rung 13)
- Court: Rust depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score replies, legacy transition, spread objective, uniform rack model and allocator, exact threshold 6.
- Screen: five games, seeds `20264281`–`20264285`.
- Confirm: twenty games on seeds `20264281`–`20264300` if the screen is not crushed.
- Diagnostic hasty guardrail: five games, seeds `20264301`–`20264305`.
- These blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation.

## Gates

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; no confirm promotion.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; keep working on rung 13.
- Otherwise ambiguous; do not advance. The five-game screen never clears the rung.
- Do not reuse seeds or add another search mechanism after observing results.

## Provenance

Mechanism source: Jonathan Schaeffer, [“The History Heuristic,” *ICGA Journal* 6(3), 1983](https://journals.sagepub.com/doi/10.3233/ICG-1983-6305). This is an original Scrabble adaptation of dynamic alpha-beta cutoff move ordering; no source code or game data is copied.
