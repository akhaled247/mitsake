# EX-235 preregistration: bound-aware exact endgame transposition table

## Hypothesis

Mitsake's exact Scrabble endgame solver currently caches every alpha-beta return as an exact value, including results from cutoff nodes. A later transposition reached under a different alpha-beta window can reuse a one-sided bound as though it were exact, potentially changing the chosen endgame move. Storing and probing explicit exact/lower/upper bounds should preserve minimax correctness across transpositions and improve late-game move choice against Macondo simming.

## Single primary intervention

Replace the exact endgame solver's `HashMap<StateKey, i32>` entries with typed transposition entries (`Exact`, `Lower`, `Upper`). On probe, return exact values directly, use a lower bound only to prove a beta cutoff or raise alpha, and use an upper bound only to prove an alpha cutoff or lower beta. On store, classify the node result against its original alpha-beta window. Preserve the current full position key, solver, action generation, root ordering, utilities, and threshold.

This is the only strength intervention. Do not add aspiration windows, iterative deepening, hash-move ordering, move-order changes, clock changes, or evaluator changes. Keep `search_exact_endgame_tile_threshold=6`; do not adopt EX-221's threshold 10. The ordinary EX-182 Rust depth-2 court remains unchanged outside correcting TT bound semantics in exact endgames.

## Pre-panel correctness gates

- Compare the typed alpha-beta solver to a reference full-window minimax on tiny bag-empty Scrabble states that include transpositions.
- Test that exact entries return directly; lower bounds only fail high; upper bounds only fail low; non-cutting bounds tighten the window and search continues.
- Run Rust tests, release `maturin develop`, focused endgame tests, and full pytest. Do not lower any existing floor.
- Record exact-solve, node, and elapsed-time diagnostics in panel and replay data.

## Court and seeds

- Opponent: `macondo-simming` (rung 13)
- Base court: EX-182 Rust depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score replies, legacy transition, spread objective, uniform root allocator, exact threshold 6.
- Screen: five games, seeds `20264256`–`20264260`.
- Confirm: twenty games on seeds `20264256`–`20264275` if screen is not crushed.
- Diagnostic guardrail: five games vs `macondo-hasty-cgp`, seeds `20264276`–`20264280`.
- Seed ranges were added to `docs/plan/benchmark-seeds.md` before this preregistration and before implementation.

## Gates

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; no confirm promotion.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; keep working on rung 13.
- Otherwise ambiguous; do not advance.
- A five-game screen never clears a rung. Do not reuse seeds or tune based on a panel result.
- Replay all completed games with identical court settings. Record panel/replay divergence, exact solves/nodes/time, cap hits, and three to five loss patterns. Panel JSON is authoritative.

## Provenance

Mechanism source: T. Anthony Marsland, [*Relative Efficiency of Alpha-Beta Implementations*](https://ijcai.org/proceedings/1983/184), IJCAI-83, pp. 763–765. The paper describes exact/lower/upper bound information in chess transposition-table entries. Only the published mechanism is transferred; no code or data is copied.
