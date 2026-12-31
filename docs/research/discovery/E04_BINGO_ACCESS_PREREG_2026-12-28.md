# E04 early/midgame bingo-access residual: preregistration

**Stage:** mechanism development under protocol P. Default-off public-only;
fresh local nonofficial seeds; no official blocks, promotion, or default change.
Frozen before any E04 panel game outcomes. O02/E03 routes remain closed and
unchanged.

## Mechanism

Opt-in `SearchAgent(bingo_access_residual=True)` (default `False`); CLI
`--search-bingo-access-residual`; panel runner
`docs/research/tools/early_rack_board_panel_dev.py --bingo-access`.

Strict champion depth-1 court: Rust depth 1, `reply_eval=max_score`,
`rollout_utility=legacy`, uniform opponent rack, `candidate_pool=equity`,
native shortlist of six, trials 4, original legacy root utility and original
score-sacrifice guard unchanged; exclusive of other value/late-game overrides.
Active only when `bag_count >= 20` and `opponent_rack_size > 0`; below scope
exactly the native max_score path with no extra RNG or computation.

For each top-six candidate play `a` (never exchange; non-play aborts to native
move):

1. Apply `a` to the current board `B1`; leave `L = rack - tiles(a)`; refill
   draw size `d = len(a.placements)` so next rack `L + D` has seven tiles.
2. Use the pre-choice unseen multiset `U = view.unseen` (bag + opponent rack).
   Sample **4 common public-world opponent racks** `O_w` uniformly without
   replacement from `U` using an internal deterministic SplitMix64 stream
   seeded from the game/decision public seed (does not consume root opponent
   RNG). For each world, simulate the unchanged max-score opponent reply on
   `B1` with `O_w` to obtain surviving board `B2`.
3. Sample **8 common refill token-order draws** from `U - O_w` per world
   (4 x 8 = 32 draw samples per candidate); a candidate taking `d` tiles uses
   the first `d` tokens of each common permutation, so each draw is counted
   once and candidates share draw randomness.
4. For each resulting seven-tile rack `R_next = L + D`:
   - `access = 1` iff `R_next` has at least one legal seven-placed bingo on
     `B2` with main word length 7 or 8 (native exact lane detector; each
     draw/world contributes one Boolean even if multiple words/lanes exist).
   - `prior = 1` iff `R_next` can form any seven-letter lexicon word ignoring
     the board (rack-only prior; blanks allowed).
   - `incremental = access - prior` (paired, counts each draw once).
5. Candidate residual = mean increment over the 32 draw/world samples (raw
   probability difference `P_access - P_prior`, in [-1, 1]). Add
   `50.0 * residual` (fixed standard bingo bonus) to the candidate's native
   depth-1 rollout mean. No raw next-turn score is added; the pre-choice KLV
   leave rebate and root utility are unchanged and only the incremental
   bingo-access term beyond the rack-only prior enters.
6. Pick the maximum adjusted mean; preserve the original guard: if
   `reject_score_sacrifice_override` and selected raw score < static-equity
   top raw score, select the static-equity top move. Exact endgame dispatch
   remains native.

Public-information only: inputs are board, own rack/leave, pre-choice unseen,
and sampled public-world opponent replies; no true opponent rack or future
draw is read. Deadline fallback: if remaining budget after native search is
<160 ms, or native residual time budget (`remaining - 120 ms`) is exhausted,
return the native move and record fallback. All internal counters are
recorded live (eligible/active, fallback, candidates, worlds, draws per world,
draw samples, changed-vs-native switches, non-equity-top selections, guard
overrides, selected residual sum, elapsed ms, realized bingos).

Estimator constants frozen: `worlds=4`, `draws_per_world=8`,
`bingo_value=50.0`, `access main word length in {7,8}`, `prior = any legal
7-letter lexicon word ignoring board`.

## Correctness and clock validation

- New focused tests `mitsake/tests/test_rust_bingo_access_residual.py` on
  fresh test seeds `1003000501-1003000506` (7 passed): default-off/validation,
  active telemetry/determinism/clock, default-off no-activation parity,
  score-guard preservation, deadline fallback, bag<20 parity, and fast lane
  detector parity against the existing batch bingo detector.
- Related suites `test_agents`, `test_bench_external`,
  `test_rust_counter_exposure_reply`, `test_rust_learned_guard`,
  `test_rust_deep_rollout` passed (65 passed total including new tests).
- Fresh local pre-panel feasibility diagnostic (static-equity opponent, 12
  fresh games seeds `1003000701-1003000712`, non-panel): 95/95 eligible active
  decisions, **8 changed vs native = 8.42% eligible switches** (all-turn
  8/148 = 5.41%), 0 fallbacks, max decision overrun **0.0 ms**, nested elapsed
  19.2 s over 12 games (~0.20 s per active decision), 20 realized bingos.
  Panel seeds disjoint.

## Protocol P panel (frozen before outcomes)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1004000001-1004000160`**: 160 swapped-seat clusters (320 games per arm,
  640 total). Exact numeric-boundary ripgrep across `docs`, `mitsake`,
  `ai-vault-scrabble`, `observability`: 0 hits. No official blocks; no seed
  reuse including replay.
- Matched **hard 5,000 ms** total decision deadline and SIU movetime both
  arms, with identical **100 ms preventive headroom** inside both arms
  (`--search-decision-deadline-reserve-ms 100`, effective search budget
  4,900 ms), cooperative movegen deadline, seat-swap pairs, preserved racks,
  2 panel worker tasks, SIU threads 4, ONNX threads 1, warmup on.
- Fixed 160 clusters in safe batches. Initial batch unit: 4 clusters (8 games
  per arm); chunks may be grouped in a shell call only while each arm task
  stays under 600 s based on timing, never on outcomes. All 160 clusters
  complete before final inference.
- Design: target +10 pp at conservative paired cluster SD 0.44; 160-cluster
  80%-power two-sided 5% MDE = `2.8 * 0.44 / sqrt(160) = 0.0974 MP`.
  Paired cluster bootstrap 95% CI (20,000 resamples, fixed seed).
- Gates (all required): all 160 clusters valid; paired delta MP >= +0.02;
  paired 95% CI lower > 0; mean spread delta >= 0; eligible switches
  (`changed_vs_native / active decisions`) >= 5% (report all-turn coverage
  and denominators); clean clocks (max decision deadline overrun <= 1 ms);
  control/candidate config differs only in the intended flag (identical
  reserve/headroom). Log live switches, realized bingos, actual time, MDE.
- Stop on invalidity or gate failure; no threshold/model tuning, no official
  seeds, no default change, no promotion; failure closes route externally.
