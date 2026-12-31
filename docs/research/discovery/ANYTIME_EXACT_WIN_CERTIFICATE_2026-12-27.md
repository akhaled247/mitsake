# Win-certificate probe on the five archived crossings (2026-12-27)

**Stage:** exploration / mechanism development. Bounded local public-state
diagnostic only; no official seeds, no new match panel, no defaults/engine
change, and no strength claim.

## Question

Can a threshold/win-certificate path cheaply recover the two bag-empty
crossings that the 1,800 ms full-spread anytime candidate missed, and can both
fast-spread and threshold winning actions be independently verified on the
actual opponent-to-move child with correct score perspective?

## Method

For all five archived minimax crossings in
`ANYTIME_EXACT_WDL_FIRST_ELIGIBLE_2026-12-27.json`:

1. Reconstruct the public pre-decision state and verify the current margin
   matches `spread_search_before`.
2. Reproduce the 1,800 ms fast exact-spread result (candidate timing). Record
   whether completion occurred and whether any returned move is certified.
3. Run the 4,000 ms fast exact-spread reference to obtain the winning action.
4. Apply that action to a fresh child, verify child turn and score perspective,
   and verify the child independently with the legacy
   `legacy_prove_outcome_value_bounded` threshold path (1,800 ms, falling back
   to 12,000 ms only if incomplete) or direct terminal score if the action ends
   the game.
5. Run the legacy threshold root solver `legacy_solve_outcome_bounded` at the
   same 1,800 ms realistic budget. If it certifies a win, apply its action to
   a fresh child and verify that child with the distinct fast exact-spread path
   (4,000 ms, 12,000 ms fallback) or terminal score.

`score_diff` and all child margins are from the original archived search
player's perspective and include the current game margin. For a nonterminal
child, `root_player` is the original search player while the child turn is the
opponent. For a rack-out terminal action the child is over and the final score
includes the game-end settlement bonus; no opponent turn exists.

## Results (all five crossing actions verified)

| Source | Game | Tiles | 1.8 s fast spread | Fast ref diff / time | 1.8 s threshold root | Threshold time | Action match | Child verification |
|---|---:|---:|---|---:|---|---:|---|---|
| M1474 | 29 (seed 20304348) | 9 | incomplete | +9 / 2.37 s | category +1 complete | 343 ms | same action | nonterminal child margin 25; legacy proof +1 in 313 ms; fast-child exact +9 in 5.4 ms |
| M1474 | 76 (seed 20304372) | 8 | incomplete | +1 / 2.71 s | category +1 complete | 3 ms | same action | terminal child final margin 1 (+25 play, -56 root margin, +32 rack-out settlement) |
| M1476 | 31 (seed 20304471) | 8 | complete (+23) | +23 / 3.6 ms | category +1 complete | 2.7 ms | same action | nonterminal child margin 42; legacy proof +1 in 2.1 ms; fast-child exact +23 in 1.3 ms |
| M1476 | 33 (seed 20304472) | 8 | complete (+1) | +1 / 149 ms | category +1 complete | 166 ms | same action | nonterminal child margin 38; legacy proof +1 in 161 ms; fast-child exact +1 in 9.8 ms |
| M1476 | 187 (seed 20304549) | 9 | complete (+9) | +9 / 20 ms | category +1 complete | 6.8 ms | different winning action | child margin 17 (fast action); legacy action child margin 26 and fast-child exact +3 in 1.4 ms |

Aggregate:
- Fast reference winning action verified on actual child: **5/5**.
- Legacy threshold root certifies a win at 1,800 ms: **5/5** (max elapsed
  **343 ms**, max wall **346 ms**; no fallback needed).
- Legacy threshold action verified on actual child: **5/5** (4 nonterminal via
  fast exact child, 1 terminal score).
- Actions identical on **4/5**; game 187 has a different threshold winning
  action (fast diff +9 vs threshold action value +3) that still certifies a win.
- The timed fast exact-spread path completes on 3/5 crossings; the legacy
  threshold path completes on 5/5 at the same budget.
- All winning actions are plays (`move.kind == "play"`); no pass action occurs.

## Evidence corrections

- In the prior diagnostic JSON, `optimal_is_pass` was invalid because it tested
  `move is None`, while `native_bridge.py` maps passes to `pass_move()`. Original
  always-false values are preserved as
  `optimal_is_pass_historical_invalid`; the field is nulled with a top-level
  correction entry. This probe checks `move.kind == "pass"` directly.
- All 22 incomplete candidate returns in the prior artifact carry a legal
  fallback move from the bridge, not a proven optimal move. `candidate_has_move`
  is clarified accordingly; `candidate_captures_crossing` was already gated on
  `candidate_complete`, so no incomplete return was counted as a capture.
- All prior artifact numeric values remain unchanged except the explicit
  `optimal_is_pass` correction.

## Limits and recommendation

This is a targeted five-crossing diagnostic, not a broad sweep: it tests only
states already known to be exact minimax wins that the champion action failed
to preserve. It does not estimate threshold-proof coverage on non-winning or
unresolved bag-empty states, and legacy threshold search may return a winning
action with lower spread (`+3` vs `+9` in game 187). The legacy solver's
dictionary/threshold implementation is distinct from the compact solver and
was cross-checked by mutual action verification; no correctness disagreement
was found.

**Recommendation:** pursue a narrowly bounded threshold win-certificate
fallback/hybrid experiment on bag-empty states (override only on complete win
certificate; preserve incumbent on unknown/timeout). Do not start official
seeds, a broad panel, or any default change yet. The endgame probe itself still
has low yield (5/251 first-eligible decisions); the next decision should be
whether a hybrid policy can recover these two misses at low clock cost without
regressing the 229 fast-spread completions.

Artifacts:
- `ANYTIME_EXACT_WIN_CERTIFICATE_2026-12-27.json`
- `docs/research/tools/anytime_exact_win_certificate_probe.py`
- Run under workspace revision `74d750b5` (engine code commit `568ab797`).
