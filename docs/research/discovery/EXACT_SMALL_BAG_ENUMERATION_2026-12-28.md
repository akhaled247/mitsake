# Exact small-bag hidden-world enumeration: opt-in depth-1 evaluation and fresh-local Macondo panels

**Stage:** mechanism development / exploration. No official seeds, default
change, promotion, or strength claim. Champion defaults remain unchanged.

## Mechanism

Champion depth-1 search samples only 4 opponent racks from the public unseen
multiset per candidate. For small remaining bag sizes, the number of distinct
hidden bag/opponent-rack splits is small enough to enumerate exactly:

- When `1 <= bag_count <= exact_small_bag_enumeration_max` (opt-in, maximum 6;
  default `0`/off), enumerate every distinct bag multiset of size `bag_count`
  from `view.unseen`, with weight `prod C(unseen_count, bag_count)` equal to the
  number of physical subsets represented.
- For each of the top-6 equity candidates, build its board and evaluate
  opponent max-score replies for all opponent racks using the existing native
  `max_play_score_batch`; compute exact weighted expected depth-1 utility
  `move.score - E[opponent max reply] + leave_value`.
- Choose the highest exact expected value and apply the configured
  score-sacrifice guard. It is deterministic (no RNG sampling).
- Chunk batches into 48-rack calls and check remaining decision deadline between
  chunks and candidates; if the full enumeration cannot fit safely, fall back to
  normal sampled native search instead of risking a clock overrun.
- Validation restricts this opt-in path to the default champion depth-1
  `equity` / `max_score` / `legacy` / uniform-opponent-rack court. Default
  remains `0`.

Parity check: on bag-0 states (one exact hidden rack) the Python exact utility
matched native candidate estimates to numerical precision, including a case
where the score-sacrifice guard overrides the value winner. New focused tests
(`tests/test_rust_exact_small_bag.py`) cover validation/default-off, bag-0
parity/guard behavior, and small-bag activation/determinism/clock. Related
suite run (`test_rust_exact_small_bag.py`, `test_agents.py`,
`test_bench_external.py`, `test_rust_deep_rollout.py`): **53 passed**.

## Clock-safety incident and correction

A preliminary allow-sacrifice panel on fresh seeds `984000001–984000010`
(5 s matched clock) had one dense bag decision take `7,529 ms` and overrun the
5 s deadline by `2,529 ms`. That panel is **invalid for fair-clock evidence and
excluded**. The exact evaluator was then changed to chunked 48-rack batches
with adaptive remaining-time checks and fallback. The valid replication below
had `0.0 ms` max overrun.

## Fresh-local matched-clock Macondo panels

Pinned `macondo-zig-v1.0.8+NWL23` (`macondo-tf` SIU), seat-swap pairs, both
arms matched at disclosed **5,000 ms decision deadline** and **5,000 ms SIU
movetime**. Control is the unchanged champion depth-1 6x4 sampled court.
Every batch completed under 600 s per arm task.

### Panel A: default score-sacrifice guard kept

- Fresh seeds `983000001–983000010`, 10 clusters.
- Batches: 3 clusters `151.5/160.9 s`, 3 clusters `173.9/183.2 s`, 4 clusters
  `198.2/205.1 s` (control/candidate arm tasks).
- MP: control `0.3000`, candidate `0.2500`; **ΔMP `-0.0500`**, 95% cluster
  bootstrap CI **`[-0.1500, 0.0000]`**.
- Spread: control `-25.20`, candidate `-25.70`; **Δspread `-0.50`**, CI
  **`[-5.55, +4.05]`**.
- Search cost/pair: control `2,076 ms`, candidate `4,113 ms`; max overrun
  `0.0 ms`. Exact path active on 19 decisions, 2,889 hidden worlds, 114
  candidates; 5 score-guard overrides; 2 selected non-equity-top actions.

### Panel B: allow score sacrifice, adaptive guarded evaluator

- Fresh valid seeds `985000001–985000010`, 10 clusters.
- Batches: 5 clusters `236.8/262.5 s`, 5 clusters `253.8/285.4 s`.
- MP: control `0.4000`, candidate `0.3000`; **ΔMP `-0.1000`**, CI
  **`[-0.3000, +0.1500]`**.
- Spread: control `-37.55`, candidate `-37.35`; **Δspread `+0.20`**, CI
  **`[-36.80, +46.50]`**.
- Search cost/pair: control `1,783 ms`, candidate `4,107 ms`; max overrun
  `0.0 ms`. Exact path active on 18 decisions, 2,680 worlds, 108 candidates;
  9 selected non-equity-top actions.

## Disposition

Exact small-bag enumeration removes depth-1 sampling noise and changes real
full-game actions (including guard overrides and non-top selections), but both
valid fresh-local panels were non-positive or neutral on primary MP with
intervals crossing zero. The pre-guard positive pilot was clock-invalid and is
excluded. This route is **CLOSED for external-strength advancement**; code and
diagnostics remain opt-in/default off as reproducible infrastructure. No
official confirmation, promotion, or default change is justified.

## Artifacts

- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/scrabble_engine/search_stats.py`
- `mitsake/scrabble_engine/search_diagnostics.py`
- `mitsake/scripts/ex043_macondo_panel.py`
- `mitsake/scripts/run_bench_external.py`
- `mitsake/tests/test_rust_exact_small_bag.py`
- `docs/research/tools/exact_small_bag_panel_dev.py`
- `docs/research/discovery/EXACT_SMALL_BAG_5S_PANEL_10_2026-12-28.json`
- `docs/research/discovery/EXACT_SMALL_BAG_ALLOW_SAC_GUARDED_5S_PANEL_10_2026-12-28.json`
