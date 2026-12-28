# Native depth-1 max-equity opponent reply: development panels and replication

**Stage:** exploration / mechanism development. Fresh local seeds only; no
official seeds, default change, promotion, or strength claim. Champion default
remains `reply_eval="max_score"`.

## Mechanism and implementation

Previously `SearchAgent(reply_eval="max_equity")` used the slower Python
fallback; on a fresh local opening/midgame view it took 6,435 ms and missed the
deadline. The Rust depth-1 `search_choose_legacy` path now supports an opt-in
`reply_equity` mode:

- Opponent reply for each sampled rack is selected by maximum KLV static
  equity (`generate_plays_best_static_equity`) instead of maximum raw score.
- Candidate value is `equity(our_move) - equity(opponent_reply)`: charges both
  sides' leave values and treats the opponent as an equity/leave maximizer.
- Default `reply_eval="max_score"` path is byte-for-byte unchanged; the new
  Rust branch activates only for depth-1 legacy uniform single-arm
  `max_equity` calls. Native decision latency on the same view dropped to
  ~96 ms with 0 overrun.
- `mitsake/tests/test_search_reply_eval.py` gained a native-path determinism
  and clock test; focused/reply-related suites passed.

## Fresh-local matched-clock Macondo panels

Pinned `macondo-zig-v1.0.8+NWL23` (`macondo-tf` SIU), paired seat-swap, both
arms matched at disclosed **2,000 ms total decision deadline** and **2,000 ms
SIU movetime**. Control is unchanged champion depth-1 6x4 `max_score` reply +
legacy utility. Candidate uses `--search-reply-eval max_equity`. All batches
completed under 600 s per arm task and had **0.0 ms max deadline overrun**.

| Segment | Seeds | Clusters | Control MP | Candidate MP | ΔMP (95% CI) | ΔSpread (95% CI) | Search ms/pair (ctrl/cand) |
|---|---|---:|---:|---:|---|---|---|
| Initial panel | `987000001–10` | 10 | 0.375 | 0.600 | **+0.225** `[+0.05,+0.45]` | +15.95 `[-27.05,+56.30]` | 1,583 / 1,756 |
| Independent replication | `988000001–20` | 20 | 0.350 | 0.425 | **+0.075** `[-0.10,+0.275]` | +16.475 `[-19.45,+52.175]` | 2,557 / 3,319 |
| Expansion | `989000001–20` | 20 | 0.425 | 0.375 | **-0.050** `[-0.20,+0.10]` | -12.40 `[-42.60,+17.275]` | 1,752 / 2,143 |
| Pooled all 50 | above | 50 | 0.390 | 0.445 | **+0.055** `[-0.05,+0.165]` | +4.82 `[-16.13,+25.73]` | — |
| Replication + expansion | `988…`, `989…` | 40 | 0.3875 | 0.400 | **+0.0125** `[-0.1125,+0.1375]` | +2.0375 `[-21.7625,+25.275]` | — |

## Follow-up: max-equity reply with legacy utility (no opponent-leave charge)

Because EX-206/207/208 identified charging opponent post-draw/retained leave as
harmful, a second opt-in variant keeps the max-equity opponent reply policy but
scores `move.score - reply.score + our_leave` (`rollout_utility="max_equity_reply_legacy"`).

Fresh local seeds `990000001–990000010` and `991000001–991000010` (20 clusters,
4 sub-600 s batches, matched 2,000 ms decision/SIU clocks, max overrun 0.0 ms):

- Control MP `0.4500`, candidate `0.4250`; **ΔMP `-0.0250`**, CI `[-0.1250,+0.0750]`.
- ΔSpread `+6.05`, CI `[-13.575,+26.30]`.
- Pooled evidence therefore remains non-positive; this variant is also closed
  for external advancement and stays opt-in/default off.
- Artifact: `REPLY_EQUITY_LEGACY_UTILITY_20_2026-12-28.json`.

## Disposition

The initial 10-cluster panel showed a clear positive development interval
(`+0.225 MP`, CI lower `+0.05`) and a strong spread point estimate, so it was
independently replicated on 20 fresh clusters. The replication remained
positive but its interval crossed zero (`+0.075`), and a further 20-cluster
expansion turned negative (`-0.050`). On the 40 fresh non-initial clusters the
pooled effect collapsed to `+0.0125 MP` (CI `[-0.1125,+0.1375]`); including
the initial panel gives `+0.055` (CI `[-0.05,+0.165]`). This is consistent with
an early favorable sample rather than a clear reproducible improvement.

**Route closed for external advancement.** No official confirmation or
default change is justified; `reply_eval="max_equity"` remains opt-in and
champion defaults remain `max_score`. The native Rust support is retained as
reproducible infrastructure because it makes this long-existing option
clock-feasible and deterministic.

## Artifacts

- `mitsake/scrabble_native/src/search.rs`
- `mitsake/scrabble_native/src/lib.rs`
- `mitsake/scrabble_engine/native_bridge.py`
- `mitsake/scrabble_engine/agents.py`
- `mitsake/tests/test_search_reply_eval.py`
- `docs/research/tools/reply_equity_panel_dev.py`
- `docs/research/discovery/REPLY_EQUITY_PANEL_10_2026-12-28.json`
- `docs/research/discovery/REPLY_EQUITY_REPLICATION_20_2026-12-28.json`
- `docs/research/discovery/REPLY_EQUITY_EXPANSION_20_2026-12-28.json`
- `docs/research/discovery/REPLY_EQUITY_POOLED_50_2026-12-28.json`
