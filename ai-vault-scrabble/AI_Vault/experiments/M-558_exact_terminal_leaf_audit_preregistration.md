# M558 preregistration: enumerate exact Scrabble terminal leaves

**Date:** 2026-11-13. **Class:** terminal payoff extraction diagnostic; no strength claim.

## Motivation

M557 failed to produce any exact minimax values for the eight actual-rack post-JELL states, even at 6 seconds each. Before abandoning the information-set line, determine whether the game contains useful terminal leaves that can be evaluated exactly without solving every continuation. At bag zero, any legal play using the whole root rack ends the game; Mitsake's `Game.apply` then settles the exact final spread.

## Hypothesis

Some of the 96 registered type × DITZ × physical draw × JELL states have legal immediate go-out plays. Their exact final spreads can be compiled from legal move generation and `Game.apply` without using the source's payoff table. If terminal leaves are common and their values differ by type/signal/reply, they may provide exact anchors for a later interval-valued extensive-form analysis. Nonterminal branches remain unknown.

## Frozen procedure

1. Reuse M556's reconstructed board, 12 critical racks, physical two-tile bag complements, and NWL23 transition source.
2. Expand exactly 12 racks × 2 DITZ placements × 2 physical draws × 2 JELL replies = 96 states. Apply every move through `Game.apply`; require empty bag and valid tile invariant at the final root turn.
3. Generate all legal root plays from each final rack. For each play consuming the entire rack, apply it to a cloned game. Record score, placement, game-over flag, end reason, and settled final spread from root-player perspective.
4. For states without an immediate terminal move, record `no_immediate_go_out`; do not infer a loss or substitute a heuristic value.
5. Do not solve the resulting game-theoretic policy or tune from this position.

## Gate and interpretation

Pass the terminal-leaf extraction gate only if all 96 states reconstruct legally and every recorded go-out is accepted by `Game.apply` and ends in `playout` with a settled score. This verifies exact values only for enumerated terminal actions. Any state error fails. A pass does not establish equilibrium, complete payoff coverage, or playing strength.

No external seeds, production code, benchmark court, defaults, or champion are changed. No source payoff values are used.
