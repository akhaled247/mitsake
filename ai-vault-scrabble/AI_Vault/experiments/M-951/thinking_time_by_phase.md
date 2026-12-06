# Where Mitsake spent its clock against Macondo SIMMING

The completed M‑951 independent sampling arm spent 84.4% of its measured decision wall time after the opening with at least seven tiles in the bag. This points to ordinary rollout turns as the first place to profile move generation before considering Macondo’s word map pruning. Search depth, reply selection, and move generation can all contribute to those timings.

| Phase | Mitsake decisions | Median decision (ms) | Share of wall time |
| --- | ---: | ---: | ---: |
| Opening | 20 | 467.2 | 7.6% |
| Later, bag ≥7 | 174 | 549.3 | 84.4% |
| Bag 1–6 | 13 | 298.5 | 6.0% |
| Bag empty | 29 | 59.0 | 2.0% |

This descriptive analysis sums `decision_elapsed_ms` across the 20 completed games (128,836 ms). To reproduce it, take rows with `player == search_seat` from `data/*/independent_sampling/turns.jsonl`. Assign `turn_index == 0` to the opening and group all other rows by `bag_count_before`. These observations describe the frozen M‑951 search configuration and game trajectories. Later performance comparisons need fresh positions and per-stage CPU measurements before attributing a share of the clock to move generation.

Source for the proposed profiling target: [pinned Macondo word map move generation](https://github.com/domino14/macondo/blob/3619ba702cafc1f6a00b15b9cd88b4807a7227dc/movegen/wordmap_gen.go).

## Native timing breakdown

The same 20 panels attribute 804.2 ms to root move generation, or 0.62% of the 128,834.2 ms measured by the full decision timer. Native work after root generation accounted for 127,321.2 ms (98.83%). These totals come from summing `root_movegen_ms_total`, `native_post_root_ms_total`, and `full_decision_wall_ms_total` under `search_diagnostics` in each independent sampling panel. The full decision timer has slightly different boundaries from the turn log timer above.

This bounds the upside of optimizing root generation alone on these games. The post-root timer combines ranking, hidden world sampling, reply and counterplay generation, and evaluation. A follow-up should measure reply and counterplay generation separately on fresh legal positions before selecting a word map implementation.

## Existing instrumentation

The native stage profiler used in M‑576 already exposes separate timers for opponent replies and our counterplays. M‑576 found that counterplays took at least 60% of timed trial work on four of eight positions. The positions were selected for high counterplay cost, so a representative sample is needed to estimate its share across games. The reply timer also includes exchange and refill work in some branches. Use it as a stage timer and confirm the generator’s own cost within that stage before estimating the upside of a new generator.

Sources: `M-576_capped_native_stage_attribution_results.md`, `mitsake/scripts/m576_deadline_stage_profile.py`, and `mitsake/scrabble_native/src/search.rs`.

## Replay profile

`mitsake/scripts/profile_m951_rollout_stages.py` takes the middle eligible turn per control game, excluding the opening and turns with fewer than seven bag tiles. All 20 selected public positions reconstructed and passed the unseen tile count check. The script performs a warmup and three measurements per position with the same replay RNG seed.

The profile was queued after the active M‑955 runner to avoid contention. If the cloud executor disconnects, check for the match process, the queued command, and `rollout_stage_profile.jsonl` before starting another command. If the queue was lost and the match has exited, run the following from the repository root and save the output to a fresh file.

```bash
SCRABBLE_ENGINE=rust .venv/bin/python mitsake/scripts/profile_m951_rollout_stages.py
```

Require successful process exit and 20 distinct position records before aggregating. This is a replay of the selected positions with fresh rollout draws, so the stage timings describe those replay decisions.

The queued profile produced 20 position records with three samples each. All three samples selected the same action within each position. The median of the per-position median wall shares was 48.5% for replies and 39.8% for counterplays. Their combined share had a median of 92.5% and ranged from 79.4% to 97.5%. The reply stage can include exchange and refill, so these percentages give an upper bound on what speeding up the generators alone could save on these replays.

Macondo computes score bounds per anchor and visits promising anchors first. Mitsake's earlier M‑346 transfer preserved the best action on 40 positions but missed its runtime gate after accounting for bound construction. The profile supports focusing on the repeated best-play calls. For another shadow search experiment, first measure whether reusable board geometry makes bound construction cheap across different sampled racks. Include construction and cache costs in the timing and check both the best-action tie order and any counts consumed by callers. [Macondo shadow search](https://github.com/domino14/macondo/blob/3619ba702cafc1f6a00b15b9cd88b4807a7227dc/movegen/shadow.go)
