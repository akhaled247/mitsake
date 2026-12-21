# M1084 official-table MAGPIE panel integrity stop

**Disposition:** `INVOKED_RETIRED`, no final panel summary, no strength inference, no seed reuse. The preregistered all-games/no-forfeit gate failed on the current Mitsake champion's clock. The block 20301639–20301678 is permanently retired; 26 paired clusters completed before the stop, and the next seed for a separately registered future route is 20301679. M1038 remains unchanged and held.

## Failure

The single frozen invocation stopped at cluster seed **20301665**, second seat assignment (`MAGPIE seat 0`). On champion player 1's 29th decision, its choose call took **65,130.157 ms** and its cumulative game decision wall reached **65,667.239 ms**, exceeding the preregistered **60,000 ms** per-side cap. MAGPIE had used 9,719.375 ms. The game was recorded as a clock forfeit (`forfeit_player=1`); no winning result was admitted. This was a single extreme champion decision, not gradual clock depletion.

The durable progress contains **54** started/ended games: **53** ended by normal playout and one by clock forfeit. There are **26** completed seat-swapped clusters plus the seat-1 playout for seed 20301665; the seat-0 game forfeited, so that cluster is incomplete. The remaining registered seeds were not invoked, but the preregistered block is retired as a whole. The runner stopped before starting another game and no retry occurred.

Independent replay audit of all persisted completed turns passed: **1,406** legal public turns, **710** MAGPIE decisions, **103** finished empty-bag exact decisions, **405** through plays, **111** blank plays, zero hidden-state fields. Search-provenance audit passed for all recorded MAGPIE decisions. The failed champion decision produced no selected action, so the trace contains no pre-move view or search telemetry for that overrun; this prevents a precise root-cause replay. No W/D rate or spread estimate was computed.

## Frozen assets and validation

The opponent was MAGPIE v0.2.0 with official MAGPIE-DATA 20260925 `winpct_english.csv`, trained on 10M CSW24 self-play games and pinned by SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`. The NWL23 lexicon transfer remains a declared domain limitation. Exact table and source provenance: `M1084_magpie_table_pin.json`; criteria: `M1084_magpie_official_table_panel_preregistration.md`.

Durable evidence: `M1084_magpie_progress.jsonl` and `M1084_magpie_cluster_progress.jsonl`. The runner SHA-256 was `7eafdfac7ce83c3731ac47cef1ba374d0702080974a342b6954b9b31fd3a361a`. The final summary path was not created because the frozen integrity gate stopped the run. Full pytest gate: 1960 passed, 10 skipped, two unchanged baseline failures (M1011 missing telemetry API; M1013 unchanged mechanism hash); focused M1083/M1084 tests: 8 passed.

## Next

Before any new game block, make the champion's long-tail decision wall bounded under the cumulative clock and durably record the acting public view plus search timing at decision start, including timeout provenance. Prove that behavior on a disjoint seedless development fixture, then prospectively register a new fresh block; do not alter or reuse M1084 criteria/seeds.
