# M557 preregistration: exact score-spread tail feasibility

**Date:** 2026-11-13. **Class:** exact-oracle feasibility diagnostic; no strength claim.

## Motivation

M556 verified the legal chance and observation prefix but produced no utility leaves. The source's win/tie/loss matrix cannot stand in for Mitsake's actual score-spread objective. After the actual MKNOSYZ rack plays either DITZ location, one of D/E is drawn; the opponent replies JELL at N2 or 14B and draws the last tile. The bag is then empty and Mitsake's existing exact endgame search can, in principle, compute settled final spread with full rack knowledge.

## Hypothesis

For each of the eight actual-rack DITZ × draw × JELL branches, the current native bounded endgame solver can exactly solve the resulting 12-total-rack-tile state within 2 seconds, and the independent Python exact solver will agree. If so, these values can serve as truthful spread-valued leaves for a restricted imperfect-information signaling subgame.

## Frozen procedure

1. Reconstruct the M554 board and actual state exactly: scores 344-476, root rack MKNOSYZ, opponent rack FJLLLQW, bag D/E, player 0 to move.
2. Enumerate both DITZ placements, both physical draws, and both legal JELL replies; use real `Game.apply` transitions and require bag empty, tile invariant valid, and total rack tiles 12 at each exact-search root.
3. Run Rust `native_solve_exact_bounded` with `max_rack_tiles=12` and `time_budget_ms=2000` on every branch. Record completion, score difference from root player perspective, best move, nodes, and elapsed time.
4. For every completed native solve, run Python `solve_exact(tile_threshold=12)` in an isolated subprocess with a 10-second wall limit. Require exact score-difference and best-action parity. A Python timeout is an oracle-feasibility failure, not a strength result.
5. No branch may be dropped or replaced. Do not solve an equilibrium or tune the search from observed branch values.

## Gate and interpretation

Pass only if all eight branches are legal, all eight native solves complete within their 2-second budgets, and all eight Python/native values and best actions agree. Any timeout, incomplete solve, illegal transition, or parity mismatch fails the exact-tail feasibility gate. Preserve partial results and diagnose; no sequence-form or strength panel follows a failed gate without a new preregistration.

This uses Mitsake's exact endgame implementation as a candidate oracle; cross-implementation parity on these states is required but does not independently prove the search algorithm's minimax semantics beyond the registered checks. No benchmark seeds, production code, defaults, champion, or EX-182 criteria change.
