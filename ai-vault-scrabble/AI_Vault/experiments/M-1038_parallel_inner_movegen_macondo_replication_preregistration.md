# M-1038 — independent Macondo replication of parallel inner movegen

**Status:** registered 2026-12-13 before reservation/invocation. This is a fresh-seed replication of the M-1017 comparison, not a champion promotion or ladder re-clear.

## Question and frozen arms

Does retained opt-in `search_depth2_parallel_inner_movegen` improve paired cluster mean spread against the frozen M-1017 control by **at least +8 points/game**, with the two-sided 95% Student-t CI lower bound **> 0**, on independent NWL23/WESPA seat-swapped clusters?

Only arm difference: `search_depth2_parallel_inner_movegen=false` (control) vs `true` (treatment). Both use Rust, root workers **1**, depth 2, **12×64**, `equity_score_union`, max-score reply, spread objective, uniform racks/allocator, legacy transition, 1200 ms per-decision cap, exact endgame threshold 6, warm native, and no partial rack/paired trial sampling. Do not change the registered bar after outcomes.

## Match pins and resources

- Opponent: pinned Macondo **v0.13.8**, `macondo-level5-prob` / `LEVEL5_PROBABILISTIC`; same pinned shell, CGP helper, and local NWL23 `kwg`/`klv2` as M-1017.
- Windows host; WESPA/double-challenge; `MITSAKE_SEARCH_PARALLEL_WORKERS=1` and `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2` in both arms. Helper watchdog is not thinking time.
- Matched unit: **40** seed clusters / **80** seat-swapped games per arm. Both arms share the same fresh block. Game-total Mitsake `full_decision_wall_ms_by_decision` is reported per arm and paired cluster; depth-2 caps/fallbacks are reported. Process CPU and Macondo thinking time are reported when emitted and never inferred from helper wall.
- Primary: paired cluster mean spread delta and two-sided 95% Student-t interval. Secondary absolute spread/W-D-L and all time/work telemetry are descriptive. A pass supports independent replication only; it does not change champion defaults.

## Seed lifecycle and integrity

Reserve **20301475–20301514** (40 clusters) as `RESERVED_NOT_INVOKED` before smoke/official invocation. Run fresh nonofficial smoke **10380001** first. Mark `INVOKED_RETIRED` immediately before the first official arm. Keep it there on any arm or summary failure; mark `CONSUMED` only after both arms pass integrity and the paired summary artifact is written. Never overwrite/retry an invoked block. Preserve M-1017's **20301435–20301474** unchanged.

Freeze the source/native/helper/lexicon pins and both arm configurations before invocation in `M-1038_source_freeze_manifest.json`. Outcome analysis remains unopened until both arms pass integrity. No NWL23 transfer, NASPA contact, or code import from Macondo.

## Run route

Use `M-1038_run_panel.py` for validate-only, smoke, then serial baseline and treatment arms; analyze only after both integrity records pass. Missing results, truncated games, wrong seeds, changed arm flags, or missing time fields fail closed. Retire the block and make no strength inference on any integrity failure.
