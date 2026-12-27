# Archived-control bag-empty W/D/L diagnostic (2026-12-27)

**Stage:** exploration / mechanism development. Bounded public archived-state
diagnostic only; no official seeds, no new match panel, no champion default
change, and no strength claim.

## Key finding

Across 236 archived first-eligible bag-empty decisions where both the exact
reference root and the archived champion action's exact value resolved, there
were **5 minimax W/D/L crossings (2.1%)**: four exact wins that the champion
action turned into a loss and one exact win it turned into a draw. The timed
1,800 ms candidate captured **3/5** crossings; two crossings timed out (one
8-tile and one 9-tile root). Crossings are concentrated toward the public
margin boundary: 2/15 decisions with `|margin| <= 10`, 2/33 with
`11 <= |margin| <= 25`, and only 1/203 with `|margin| > 25`. Positive exact
regret is common (125/236; mean 6.15 points), but 120 of those 125 keep the same
minimax sign: this mechanism mostly improves margins in already-decided endgames.

## Method and coverage

Using the archived control panels M1474 + M1476 (320 games total), one decision
per game was selected by the public rule: first search decision with
`bag_count == 0` and combined rack tiles <= 10. All games remain in the
denominator; excluded categories are reported separately.

| Denominator category | Games |
|---|---:|
| included_first_eligible | 251 |
| excluded_bag_empty_but_above_tile_cap | 37 |
| excluded_no_bag_empty_search_decision | 32 |

| Eligible selected statistic | Count |
|---|---:|
| Selected first-eligible decisions | 251 |
| Reference exact complete (4,000 ms) | 236 |
| Reference exact unresolved | 15 |
| Champion action exact value complete (given reference complete) | 236 |
| Champion value unresolved (given reference complete) | 0 |
| Both reference + champion values resolved | 236 |
| Timed candidate complete (1,800 ms, all selected) | 229 |
| Timed candidate unresolved (all selected) | 22 |
| Timed candidate complete on reference-resolved | 229 / 236 (97.0%) |
| Timed candidate unresolved on reference-resolved | 7 |

The exact solver's `score_diff` includes the current game margin and is from
the archived search player's perspective. The current margin matched the
recorded archived `spread_search_before` for **251/251** selected rows.
Candidate solve completion is measured on the same public root under the
1,800 ms anytime budget; only a completed exact solve returns a move.

## Minimax W/D/L crossings (among both-value-resolved decisions)

- Optimal minimax signs: `{win: 120, draw: 0, loss: 116}`
- Champion-action exact signs: `{win: 115, draw: 1, loss: 120}`
- **Minimax crossings:** **5 / 236** resolved decisions (2.1%; 5/251 eligible = 2.0%)
- Crossing kinds: `{exact_win_vs_champion_loss: 4, exact_win_vs_champion_draw: 1}`
- **Candidate captures of crossings:** **3 / 5**
- Crossings with candidate timeout/non-move fallback: 2
- Mean exact regret (both-resolved): 6.1525 points
- Positive regret without minimax sign change: 120 / 236

| source | seed | game | turn | tiles | margin | opt_diff | champion_diff | regret | archived outcome | candidate captured |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| M1474_main_control_turns.jsonl | 20304348 | 29 | 21 | 9 | -7 | 9 | -7 | 16 | -1 | False |
| M1474_main_control_turns.jsonl | 20304372 | 76 | 20 | 8 | -56 | 1 | -31 | 32 | -1 | False |
| M1476_main_control_turns.jsonl | 20304471 | 31 | 21 | 8 | 14 | 23 | 0 | 23 | 0 | True |
| M1476_main_control_turns.jsonl | 20304472 | 33 | 21 | 8 | 10 | 1 | -7 | 8 | -1 | True |
| M1476_main_control_turns.jsonl | 20304549 | 187 | 19 | 9 | 11 | 9 | -2 | 11 | -1 | True |

## Public closeness strata (full eligible denominator retained)

Conditioned on pre-decision public margin; unresolved cases stay in each
stratum denominator.

| stratum | eligible | ref unresolved | ref resolved | champ unresolved | both resolved | crossings | captured | archived W/D/L |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| abs_margin_le_10 | 15 | 0 | 15 | 0 | 15 | 2 | 1 | 8/0/7 |
| abs_margin_11_25 | 33 | 1 | 32 | 0 | 32 | 2 | 2 | 15/1/17 |
| abs_margin_gt_25 | 203 | 14 | 189 | 0 | 189 | 1 | 0 | 98/0/105 |

## Archived actual opponent play (descriptive, not causal replay)

- Archived outcomes on both-resolved decisions: `{win: 115, draw: 1, loss: 120}`
- Archived outcome sign equals exact optimal minimax sign: 231 / 236
- Archived outcome sign equals champion-action exact sign: 236 / 236
- Archived loss despite exact optimal win: 4 (all 4 are the champion-dropped
  minimax-win crossings)
- Archived win despite exact optimal loss: 0

This is descriptive archived play under Macondo, not a replay of modified
games. The exact agreement of archived final sign with the champion action's
minimax value means this sample contains no archived win/loss divergence that
could be attributed to later actual opponent deviation; it does not prove that
replaying the exact move would preserve those outcomes.

## Prior 28-state regret artifact perspective check

The prior 32-row sample (`ANYTIME_EXACT_REGRET_28STATES_2026-12-27.json`) has
28 rows with both `opt_diff` and `champion_diff`: 15 exact wins and 13 exact
losses, with 0/28 minimax sign changes. 22/28 have `|opt_diff| > 25`, 5/28 are
in 11-25, 1/28 is in 6-10, and 0/28 are within 5 points. The exact scores include
the current game margin (verified for all 251 rows against archived
`spread_search_before`; e.g., 6H WHAT has current margin -63 and exact optimal
value -25), so the absence of sign changes there reflects decided margins, not
a sign/denominator bug. Across the 31 overlapping rows, 27 had both exact values
recomputed here; **27/27 `opt_diff` and 27/27 `champion_diff` matched exactly**.

## Limits and recommendation

- This is minimax on public bag-empty states, not a strength claim or a new
  opponent match. Archived outcomes cannot establish causal win recovery
  without modified-game replay.
- Residual unresolved states are reported separately and not silently excluded:
  15 reference timeouts at 4,000 ms and 7 candidate timeouts among the 236
  reference-resolved decisions. They may hide additional crossings, but
  candidate already leaves 15 unresolved even with a longer reference budget.
- **Limiting factor:** minimax W/D/L crossings are sparse because almost all
  champion endgame decisions already preserve the minimax outcome (231/236
  optimal-sign agreement; 120/125 positive-regret decisions keep the same
  sign). Even perfect capture of all 5 crossings is only 5/251 selected
  decisions (2.0% of eligible games) under minimax; 3/5 are captured by the
  current candidate. The two missed crossings are 8- and 9-tile roots where the
  1.8 s candidate clock timed out.
- **Stop scaling this exact-regret probe as a promotion path.** Keep the
  anytime exact feature opt-in/default 0; do not start official confirmation or
  adoption from this evidence. If continuing this line, focus narrowly on
  boundary-state solver completion/ordering (especially 8-9 tile roots) or move
  to earlier-game decision quality; further mining of already-decided bag-empty
  margins has low expected match-point yield.

## Corrections (2026-12-27, explicit; original fields preserved)

- **`optimal_is_pass` was invalid.** The diagnostic computed it as
  `ref_res.move is None`, but `native_bridge.py` returns `pass_move()` for pass
  results, so `move` is never `None` and the field was always `false` (236
  resolved rows). The original values are preserved as
  `optimal_is_pass_historical_invalid`; `optimal_is_pass` is now `null` and
  the correct predicate is `move.kind == "pass"`. The five crossing winning
  actions were independently rechecked as plays in
  `ANYTIME_EXACT_WIN_CERTIFICATE_2026-12-27.json`; no pre-move pass count is
  inferred for the other rows.
- **Incomplete candidate returns carry legal fallback moves, not certificates.**
  The 22 incomplete selected candidate returns all have a legal fallback move
  from the bridge (immediate-score fallback or `pass_move`); `candidate_has_move`
  is not evidence of exact completion. `candidate_diff` stays `null` and
  `candidate_captures_crossing` already required `candidate_complete`, so no
  incomplete return was counted as a capture. All numeric results above are
  unchanged.

## Artifacts

- Diagnostic data: `ANYTIME_EXACT_WDL_FIRST_ELIGIBLE_2026-12-27.json`
- Win-certificate follow-up:
  `ANYTIME_EXACT_WIN_CERTIFICATE_2026-12-27.json` and `.md`
- Reproducible scripts:
  `docs/research/tools/anytime_exact_wdl_diagnostic.py`,
  `docs/research/tools/anytime_exact_win_certificate_probe.py`
- Engine revision: `568ab797978170769eab43a6065efb69a91f0b2f`; input panel/turn
  SHA-256 hashes are recorded in the JSON `input_provenance`.
