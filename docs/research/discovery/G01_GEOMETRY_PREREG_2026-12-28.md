# G01 same-score/same-tile board geometry selector: preregistration

**Stage:** mechanism development under protocol P. Fresh local nonofficial
seeds; default-off public-only; no official blocks, promotion, or default
change. Frozen before any G01 panel outcomes. Prior closed routes unchanged.

## Mechanism (frozen)

Opt-in `SearchAgent(g01_same_score_geometry=True)` (default `False`); CLI
`--search-g01-same-score-geometry`; panel runner
`docs/research/tools/early_rack_board_panel_dev.py --g01-geometry`. Strict
champion depth-1 court; exclusive of other value/late-game overrides; active
only at `bag_count >= 20` and `opponent_rack_size > 0`, **after the guarded
base choice**.

1. Take the guarded base play and its physical spent tile multiset (letters
   and blanks; blanks counted as physical `?`), plus base raw score.
2. Reopen **all** legal placements of that exact physical tile multiset using
   the spent-tile subrack (`generate_plays_all`), including placements beyond
   the top-six static shortlist. Keep only plays using all spent tiles
   (`placements.len() == spent_total`) with **identical raw score**. Score,
   leave, turnover, and guard semantics are unchanged.
3. Apply each retained placement to the board and deduplicate full resulting
   boards under the 8 true D4 board symmetries (canonical byte-array minimum).
   Any placement producing the incumbent board modulo symmetry is discarded;
   deterministic lexicographic placement tie keeps one representative per
   distinct alternative board.
4. Sample **32 generous common public opponent racks** of size
   `opponent_rack_size` uniformly without replacement from pre-choice unseen,
   using an internal deterministic SplitMix64 public stream seeded from
   game/decision public seed (no root RNG consumption, no hidden rack read).
   For incumbent and each distinct alternative board, score every common rack
   with native max opponent reply score (immediate opponent reply points).
5. For each alternative board compute paired improvement
   `incumbent_score(w) - alternative_score(w)` over the 32 racks; shrink toward
   incumbent by subtracting fixed `0.25 * paired_standard_error`
   (`G01_SHRINK_Z = 0.25`). Select the alternative with largest shrunk
   improvement; switch only if it is `> 0`; otherwise keep incumbent.
6. Deadline fallback: complete-batch fallback returns the native guarded base
   move; native budget is remaining budget minus 150 ms after checking
   <220 ms remaining. Default-off path is unchanged.

Frozen constants: 32 common rack draws, shrink z=0.25. Opening bucket =
current board tile count <= 7 (first round/opening reply); subsequent = >7.
Live telemetry: eligible/active/fallback, other-placement availability,
distinct alternative boards, switches overall/opening/subsequent, incumbent
and selected immediate opponent reply means, improvement/shrunk improvement,
rack draws, elapsed ms, realized bingos.

## Correctness validation

New focused tests `mitsake/tests/test_rust_g01_geometry.py` on fresh test seeds
`8830000401-8830000463`: default-off/validation, active equivalence (same raw
score and physical spent tile signature), determinism/RNG parity, clock/no
overrun, bag<20 parity, deadline complete-batch fallback. Related
`test_agents` and `test_bench_external` passed: **52 passed**.

Pre-panel fresh static-opponent feasibility (12 games, seeds
`8830000301-8830000312`, non-panel, reserve 250 ms): 93 eligible / 93 active,
other-placement available 14/93 = 15.05% (18 distinct alternative boards),
6/93 = **6.45% eligible switches** (opening 1/14, subsequent 5/79), 0
fallbacks, max overrun 0.0 ms, incumbent/selected reply means 548.06/541.56,
improvement sum 6.5, nested elapsed 2.86 s over 12 games (~0.24 s/game).
Panel seeds disjoint.

## Protocol P panel (frozen before outcomes)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds **`1009000001-1009000160`**
  (160 swapped-seat clusters; 320 games/arm, 640 total). Exact
  numeric-boundary ripgrep across `docs`, `mitsake`, `ai-vault-scrabble`,
  `observability`: 0 hits. No official blocks; no replay/seed reuse.
- Matched hard **5,000 ms** decision deadline and SIU movetime both arms,
  identical **250 ms preventive reserve** (`--reserve-ms 250`; effective
  4,750 ms), cooperative movegen deadline, warmup, seat-swap pairs, preserved
  racks, 2 panel worker tasks, SIU threads 4, ONNX threads 1.
- Fixed 160 clusters in safe batches; initial unit 4 clusters (8 games/arm),
  chunks may be grouped only while each arm task remains under 600 s timing.
- Design target **+5 pp at paired cluster SD 0.22**; predeclared MDE at SD 0.22
  for 160 clusters = `2.8 * 0.22 / sqrt(160) = 0.0487 MP`; actual observed-SD
  MDE will be reported. Paired cluster bootstrap 95% CI (20,000 resamples,
  fixed seed).
- Gates (all required): all 160 clusters valid; paired delta MP >= +0.02;
  paired 95% CI lower > 0; mean spread delta >= 0; eligible switches
  (`switched / eligible bag>=20`) >= 4% (report opening/subsequent and
  all-turn/availability denominators); clean clocks (max decision overrun
  <= 1 ms); config differs only intended flag with identical reserve/headroom.
- Stop on invalidity or gate failure; no retuning, official seeds, promotion,
  or default change; failure closes route externally.
