# O02 counter-exposure opponent reply reranking: preregistration

**Stage:** mechanism development under protocol P (fresh local nonofficial
seeds, default-off public-only, no official blocks, no promotion/defaults).
E03 remains closed; its guard is untouched. This preregistration is frozen
before any O02 panel game outcomes.

## Mechanism

Opt-in `SearchAgent(reply_counter_exposure=True)` (default `False`), native
Rust depth-1 court only; CLI `--search-reply-counter-exposure`; panel runner
`docs/research/tools/early_rack_board_panel_dev.py --counter-exposure`.

Root shortlist (6 equity candidates), root utility
`our_score - reply_score + leave` (legacy), score-sacrifice guard, exact
endgame handling, trials=4, and opponent rack sampling are unchanged. Only the
opponent reply chosen inside each depth-1 trial changes.

For each trial public-world opponent rack `O` drawn from root unseen, when
`bag_before >= 20` and opponent rack size > 0 (early/midgame scope; below bag 20
the policy is inactive and identical to max_score):

1. Generate the top **K=4** competitive replies by static equity
   (`generate_plays_topk_static_equity`; score + active KLV2 leave).
2. Form the opponent information-set pool
   `W = total_inventory_counts - board_after_root_move - opponent_rack_counts`
   using only total inventory, the visible board after our move, and the
   opponent's own sampled rack. This never reads our private leave/refill
   partition.
3. Draw **M=2** common counter racks of 7 tiles without replacement from `W`
   using an internal deterministic SplitMix64 public-info stream seeded from
   game seed + board_after bytes + total_counts + opponent rack counts. The
   internal stream does not consume the root opponent-rack Python RNG; the same
   two counter racks are shared across all 4 reply candidates for that trial.
4. For each reply candidate `b`, score
   `static_equity(b) - 1.0 * mean_over_counter_racks(max_play_score(board_after_b, counter_rack))`,
   where max_play_score is raw native max score. Choose maximum; strict `>`
   preserves deterministic earlier top-k order on exact ties.
5. Trial utility stays legacy and uses the chosen reply's raw score. A paired
   baseline shadow using the same sampled opponent racks and the unchanged
   max_score reply computes the baseline root action and guard for switch
   telemetry.

Rationale: limit nested opponent value leakage into root; expose reply
selection to opponent counter-score risk with common public-info counter racks.

## Telemetry (recorded during play)

Per decision and accumulated per game: active decisions, reply trials,
reply switches (selected reply != baseline max_score reply), root comparisons,
root switches (chosen root action != baseline-shadow root action after guard),
counter racks sampled, nested elapsed ms, deadline/interrupt fallbacks. Existing
decision wall, deadline overrun, simulation and clock telemetry retained.

## Correctness/clock gates before panel

Focused tests (`mitsake/tests/test_rust_counter_exposure_reply.py`) on fresh
test seeds `1001000521-1001000524`:

- default off and strict-court validation;
- default-off determinism/RNG-state parity;
- inactive below bag 20 parity with max_score;
- deterministic repeat for active candidate;
- deadline fallback returns legal move with fallback recorded;
- private-rack partition invariance at identical opponent information
  (`diagnostic_counter_exposure_reply`; two different private leave/refill
  allocations with same total inventory, board after move, opponent rack and
  seed return identical reply policy).

Pre-panel fresh local feasibility diagnostic (static-equity opponent, fresh
seeds `1001000400-1001000411`, non-panel): 12/101 eligible roots switched
(11.88% eligible, 7.89% all 152 decisions), 1367/2416 reply switches (56.6%),
0 fallbacks, max deadline overrun 0.0 ms. Panel seeds are disjoint.

## Panel protocol (protocol P, frozen before outcomes)

- Opponent: pinned `macondo-zig-auto` v1.0.8 + NWL23 (`macondo-tf` SIU,
  5,000 ms movetime), NWL23 lookup, `macondo-zig-v1.0.8+NWL23`.
- Fresh collision-checked local nonofficial seeds
  **`1002000001-1002000160`** (160 swapped-seat clusters; 320 games per arm,
  640 total). Range checked with ripgrep exact numeric boundaries across
  `docs`, `mitsake`, `ai-vault-scrabble`, `observability`: 0 hits. No official
  blocks and no retired RNG reuse; panel files will not be replayed as seeds.
- Matched clocks both arms: 5,000 ms total decision deadline, 20 ms reserve,
  cooperative movegen deadline, seat-swap pairs, preserved racks, 2 panel
  worker tasks, SIU threads 4, ONNX threads 1, warmup on.
- Fixed 160 clusters in safe batches. Initial batch plan: chunks of 4 clusters
  (8 games per arm), 40 chunks over multiple cycles, each arm task expected
  under 600 s; chunk size may only be reduced based on elapsed timing, never
  changed based on outcomes. All chunks complete before final inference.
- Design: target +10 pp at conservative paired cluster SD 0.44. With 160
  clusters, 80% power two-sided 5% MDE =
  `2.8 * 0.44 / sqrt(160) = 0.0974 MP`. Paired cluster bootstrap 95% CI
  (20,000 resamples, fixed seed).
- Gates (all required): all 160 clusters valid with clean clocks (max decision
  deadline overrun <= 1 ms, no invalid/aborted cluster); paired delta MP
  >= +0.02; paired 95% CI lower > 0; mean spread delta >= 0; eligible root
  switches >= 8% of root comparisons (report all-turn coverage and reply
  switch rate); no candidate/control config difference except the intended
  flag.
- Stop on invalidity or gate failure; no threshold/model tuning, no official
  seeds, no default change, no promotion. Any failure closes the route for
  external advancement. Artifacts stored under
  `docs/research/discovery/O02_*` and local panel output directory; raw seeds
  are not reused for replay.
