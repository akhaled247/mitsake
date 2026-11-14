# M-334 results: wide-GADDAG root move generation

**Disposition:** exact-action parity passed on all 20 fresh midgame states; median speed gate failed. Preserve the GADDAG variant as an exact alternative with a possible tail-latency effect, but do not integrate it into production search.

## Method

Collected 20 NWL23 local games with seeds `333020-333039` under two temperature-3 softmax-static-equity players. One eligible player-0 midgame board/rack per game was selected mechanically. The Rust trie `native_list_plays` and wide-GADDAG `native_list_plays_gaddag` wrappers each received one untimed warmup and three alternating paired calls per state. Timing includes common wrapper packing, cross-mask preparation, Rust enumeration/scoring, and Python result conversion. Each GADDAG result was compared as a complete canonical action multiset.

## Results

- All 20 states and all repeated calls had exact action parity: placements including blank flags, scores, main words, formed words, direction, and coordinates.
- Trie median per-state latency: **20.84 ms**; p90 **71.04 ms**; max **100.67 ms**.
- Wide-GADDAG median: **19.27 ms**; p90 **44.63 ms**; max **107.89 ms**.
- Median paired per-state speedup: **4.88%**, below the preregistered 20% gate. Treatment p90 was lower, but max latency regressed slightly.
- Build time in this process: trie 1.95s; GADDAG 2.92s. Process working set after both indexes was 470,237,184 bytes; peak working set 683,298,816 bytes; peak private/pagefile use 765,661,184 bytes.

Thus the direct root legal-move list is only tens of milliseconds on these states and the wide GADDAG does not meet the material median speed gate. The p90 reduction is interesting but insufficient to change search routing.

## Instrumentation correction

During M-334 source inspection, `native_bridge.py` showed that `root_gen_seconds` is measured around the entire `scrabble_native.search_choose_depth2(...)` FFI call. It is **not** a timer around only `generate_plays_all`. Consequently, EX-281, M-333, and EX-282 reports that described 3.86–4.45 seconds as root-generation cost were mislabeled and their root-generation attribution is withdrawn. Their `mean_search_ms_per_decision` fields remain the appropriate whole-decision timing (including posterior inference, per `_choose_impl` timer backdating). The native-call timer is a broad component containing root generation, candidate ranking, rollouts, and native work; it cannot identify which dominates. M-334 directly measures the legal-move list path and does not support the claim that it accounts for most decision time.

The previously reported native-call values remain useful only as broad call timing: EX-281 treatment 3,855.0 ms/call; EX-282 adaptive 4,448.7 ms/call, fixed64 4,158.9 ms/call, uniform 4,718.4 ms/call. They should not be compared as isolated root-generation values.

## Artifacts and next step

- Preregistration: [M-334](M-334_wide_gaddag_root_movegen_preregistration.md)
- Per-state JSON: `M-334_gaddag_root_movegen.json`
- Fresh source trace: `traces/M-334_local_softmax_states_333020.jsonl`
- Wrapper: `mitsake/scrabble_engine/native_bridge.py`; script: `mitsake/scripts/m334_gaddag_root_movegen.py`; focused parity test: `mitsake/tests/test_m330_gaddag.py`.

Next, profile the full native depth-2 call by stage. Plausible contributors are candidate scoring/ranking across all legal moves, repeated reply enumeration/evaluation across candidate-trial pairs, and Rust binding/input packing. Add bounded diagnostic timers and use fresh legal positions; do not infer the hot stage from `root_gen_seconds` until its granularity is corrected. No strength seeds were used; next fresh strength seed remains `20266259`. Defaults/champion and EX-182 promotion unchanged.
