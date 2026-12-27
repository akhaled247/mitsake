# M1484: leaf-endgame enumeration feasibility diagnostic (T09)

**Status: preregistered before execution; feasibility-only; no official seeds.**

## Question and evidence

T09 (Macondo PR #604/#625, verified 2026-12-27) reports that near-empty-bag
leaf endgames can be enumerated exactly instead of using static playout. This
diagnostic applies the T09 cheapest falsification to Mitsake's current solver:
on 20 fresh `bag=1-3` public roots, can a bag-emptying candidate play have all
possible hidden bag/opponent-rack splits solved within the 2,000 ms decision
budget using the existing bounded endgame solver?

## Cohort and enumeration

- Generate fresh local NWL23/WESPA-double games with GreedyAgent self-play
  from local seeds `914804001-914804060`; for each distinct game retain the
  first state with `1 <= bag <= 3` that has at least one legal play using
  `k >= bag` tiles (so drawing replacements empties the bag), until 20
  distinct-game roots are collected. No outcome fields are read for root
  selection.
- At each root select the highest-static-equity such bag-emptying play (KLV2
  leave; ties by tie key). Enumerate every distinct multiset of `bag` tiles
  from the public unseen multiset as the hidden bag contents; the remaining
  unseen tiles are the opponent rack. For each split construct the resulting
  bag-empty `Game` after the selected root play and its `bag`-tile draw
  (board, racks, scores, turn, no bag) and assert tile conservation.
- For each split call the existing
  `native_solve_endgame_outcome_bounded(game, time_budget_ms=min(200,
  remaining_root_ms), root_player=1-view.player, max_rack_tiles=14)` in a
  deterministic sorted order. Stop a root when its accumulated solver wall
  reaches 2,000 ms or all splits are processed. A root is **complete** only
  if every split was processed and returned `complete=true` within 2,000 ms.

## Gate (feasibility only)

Report complete-root count, total split counts, coverage, per-root wall, and
whether 80% (16/20) of roots can enumerate all splits within 2,000 ms. If
complete-root rate <80%, close the T09 enumeration route on the current
threshold-6/outcome-bounded solver as infeasible on this cohort; no native
implementation, official seed reservation, engine/default change, or strength
claim follows. No retuning of per-split or root budgets.
