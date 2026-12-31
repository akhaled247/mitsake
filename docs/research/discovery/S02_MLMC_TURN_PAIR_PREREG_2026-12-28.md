# S02 multilevel Monte Carlo over complete turn pairs: preregistration

**Stage:** mechanism development under protocol P. Fresh local nonofficial
seeds; default-off public-only; no official blocks, default change, or
promotion. Frozen before any S02 panel outcomes. E04 and all prior closed
routes remain closed and unchanged.

## Mechanism

Opt-in `SearchAgent(mlmc_turn_pair=True)` (default `False`); CLI
`--search-mlmc-turn-pair`; panel runner
`docs/research/tools/early_rack_board_panel_dev.py --mlmc-turn-pair`.

Strict champion depth-1 court: Rust depth 1, `reply_eval=max_score`,
`rollout_utility=legacy`, uniform opponent rack, `candidate_pool=equity`,
candidates=6, trials=4, original score-sacrifice guard, exact endgame
unchanged; exclusive of all other value/late-game overrides. Active only when
`bag_count >= 20` and `opponent_rack_size > 0`; below scope the native champion
path is identical with no extra RNG or computation.

For the native top-six candidate plays, replace the rollout candidate value by
a multilevel Monte Carlo estimate over complete turn pairs:

1. **Coherent public deal, common across actions.** From pre-choice unseen `U`
   (bag + opponent rack) sample one opponent rack `O` of size
   `opponent_rack_size` without replacement, then a bag token order of the
   remaining `U - O` without replacement (prefix length 16; actual refill draws
   consume in order). A world is one such `(O, bag order)` deal. The same
   worlds are used for all six candidate actions. Internal deterministic
   SplitMix64 public stream seeded from game/decision public seed; no root RNG
   consumption and no true hidden-rack read.
2. **Level 1 cheap value (8 worlds).** For candidate action `a` on board `B1`,
   opponent reply `b1` is the unchanged max-score actor-local reply on `B1`
   using sampled rack `O`. Opponent post-move leave is `O - tiles(b1)`, our
   post-move leave is `rack - tiles(a)`.
   `V1 = score(a) - score(b1) + KLV(our_leave) - KLV(opponent_leave_after_b1)`.
   This is net cumulative spread plus end-of-horizon leave differential once.
3. **Level 2 matched path correction (2 worlds, first two level-1 worlds).**
   Continue the SAME path after `b1`:
   - Draw our refill of `len(a.placements)` tiles from the common bag order;
     opponent refill of `len(b1.placements)` tiles next; form `rack1` and
     `opp1` (disjoint without-replacement coherent deal).
   - Our second-pair move `c` is the max static-equity actor-local play on the
     post-`b1` board with `rack1` (`generate_plays_best_static_equity`).
   - Opponent second reply `d2` is the max-score actor-local reply on the
     board after `c` with `opp1` (`generate_plays_best`).
   - `V2 = score(a) - score(b1) + score(c) - score(d2) + KLV(our_leave_after_c)
     - KLV(opponent_leave_after_d2)`.
   - Matched correction for this path is `V2 - V1` (same world, same `b1`;
     leave differential appears once at each horizon, then cancels in the
     difference).
4. **MLMC estimator:** candidate value =
   `mean_{w<8} V1_w + mean_{w<2}(V2_w - V1_w)`. Selection takes argmax over
   candidates; original score-sacrifice guard is reapplied against static
   equity top. The legacy depth-1 value is replaced (not added to) for
   selection so the continuation term is not double counted. Complete-batch
   fallback: any time-budget exhaustion discards the whole MLMC batch and
   returns the native champion move with `mlmc_fallback=True`.

Constants frozen: level1 worlds = **8**, level2 worlds = **2**, bag prefix 16,
continuation policy ours=max static equity, opponent=max score. Deadline:
if remaining budget after native search <300 ms or native budget
(`remaining - 150 ms`) exhausts, complete-batch fallback returns native move.

Live telemetry: eligible/active/fallback, candidates, level1/level2 worlds,
changed-vs-native switches, non-equity-top selections, guard overrides,
selected value sum, per-level elapsed ms (level1_ms, level2_ms), total elapsed
ms, and realized bingos.

## Correctness/validation

- New focused tests `mitsake/tests/test_rust_mlmc_turn_pair.py` on fresh test
  seeds `1005000301-1005000305`: default-off/validation, active telemetry/
  determinism/clock, telescoping identity (`N1=N2 -> value == paired V2 mean`;
  formula `value == V1_mean + paired_V2 - paired_V1`), complete-batch fallback,
  bag<20 parity, and score-guard preservation. All **71/71** tests passed in the
  focused + related suites (`test_rust_mlmc_turn_pair`,
  `test_rust_bingo_access_residual`, `test_agents`, `test_bench_external`,
  `test_rust_counter_exposure_reply`, `test_rust_learned_guard`,
  `test_rust_deep_rollout`).
- Fresh local pre-panel static-opponent feasibility diagnostic (12 games,
  seeds `1005000201-1005000212`, non-panel, reserve 250 ms): 102 eligible /
  101 active, 29 changed vs native = **28.71% eligible switches** (all-turn
  18.35%), 1 fallback, max overrun **0.0 ms**, level1 11.6 s / level2 6.6 s /
  total nested 18.9 s over 12 games, 21 realized bingos. Panel seeds disjoint.

## Protocol P panel (frozen before outcomes)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime); `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds **`1006000001-1006000160`**
  (160 swapped-seat clusters; 320 games per arm, 640 total). Exact numeric
  boundary ripgrep across `docs`, `mitsake`, `ai-vault-scrabble`,
  `observability`: 0 hits. No official blocks; no seed reuse including replay.
- Matched hard **5,000 ms** total decision deadline and SIU movetime both
  arms, with identical **250 ms preventive reserve** inside both arms
  (`--search-decision-deadline-reserve-ms 250`, effective 4,750 ms),
  cooperative movegen deadline, seat-swap pairs, preserved racks, 2 panel
  worker tasks, SIU threads 4, ONNX threads 1, warmup on.
- Fixed 160 clusters in safe batches; initial batch unit 4 clusters (8 games
  per arm), chunks may be grouped while each arm task stays under 600 s based
  on timing only. All 160 clusters complete before final inference.
- Design: target +10 pp at conservative paired cluster SD 0.44; 160-cluster
  80%-power two-sided 5% MDE = `2.8 * 0.44 / sqrt(160) = 0.0974 MP`.
  Paired cluster bootstrap 95% CI (20,000 resamples, fixed seed).
- Gates (all required): all 160 clusters valid; paired delta MP >= +0.02;
  paired 95% CI lower > 0; mean spread delta >= 0; eligible switches
  (`changed_vs_native / active`) >= 10% (report all-turn coverage and
  denominators); clean clocks (max decision deadline overrun <= 1 ms);
  control/candidate config differs only in intended flag and identical
  reserve/headroom. Log switch counts, cost by level, realized bingos,
  actual time, MDE.
- Stop on invalidity or gate failure; no tuning, no official seeds, no default
  change, no promotion; failure closes route externally.
