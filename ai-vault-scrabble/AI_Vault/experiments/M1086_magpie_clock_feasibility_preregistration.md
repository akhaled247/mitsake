# M1086 MAGPIE clock bounded champion feasibility

**Status: frozen before invocation.** This is a two-game implementation and clock feasibility check, not a strength comparison. It uses one fresh seed cluster, both seat assignments, and stops on any incomplete/illegal game, clock forfeit, missing trace, or failed audit. No replacement seed, restart, promotion, or outcome-based stopping is allowed.

## Purpose and frozen route

Verify the depth-1 champion's absolute decision deadline through empty-bag exact search and native root generation under the same 60,000 ms cumulative choose-wall clock used by M1084. The runner records the public view before each decision, sets the champion's budget to `max(1 ms, 60,000 ms - prior charged wall - 50 ms)`, and persists search stats on each completed decision or timeout. The MAGPIE opponent, official table, rules, clock, and turn accounting remain those frozen by M1084.

One seat-swapped cluster is the full registered sample: MAGPIE seat 1, then MAGPIE seat 0, both using seed **20301680**. W/D and spread are recorded descriptively only; no strength inference is permitted. A valid feasibility result requires both games to end normally, all returned moves to replay legally, complete public decision-start views, bilateral charged-wall reconciliation, no hidden-state fields, and the existing MAGPIE search-provenance audit to pass. Any failure retires the seed and blocks a larger panel.

## Seedless gates passed before reservation

- Reconstructed the M1084 failed decision from turn 28's public view and `N10 UT`; with an empty bag, the opponent rack is exactly the reconstructed five-tile remainder and the champion rack is the one publicly unseen `Z` tile. Total rack tiles: six. No hidden rack or bag order was read.
- With the Rust trie warmed and a 250 ms total deadline, bounded exact search stopped after 249.152 ms / 2,369 nodes, returned legal `pass`, recorded exact fallback, and overran by 0.683 ms. The unbounded historical call took 65,130.157 ms.
- Focused deadline/native/MAGPIE tests: 13 passed. Full pytest: 1,962 passed, 10 skipped, 2 failures matching the already documented baseline failures (M1011 missing native telemetry API; M1013 unchanged action digest). No candidate-caused failures observed.
- Official MAGPIE runtime/table pins remain those in `M1084_magpie_table_pin.json`; no NWL23 asset was uploaded.

## Frozen identities

- Agent source `mitsake/scrabble_engine/agents.py`: `ff5540bafbae9a5073661c71a3a73518d0300e79eb72de848a9208991012d7eb`
- Runner adapter `mitsake/scripts/m1083_magpie_feasibility.py`: `6da119c5aba209c9f6a3ac8e2900a946939aad3e4175974275ade6d228c156d6`
- Panel runner `mitsake/scripts/m1084_magpie_strength_panel.py`: `7eafdfac7ce83c3731ac47cef1ba374d0702080974a342b6954b9b31fd3a361a`
- Official MAGPIE v0.2.0 executable SHA-256: `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`
- Official MAGPIE-DATA table SHA-256: `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`
- Lexicon: local NWL23. Table training domain: CSW24; domain shift remains disclosed.

## Invocation and outputs

Invoke exactly once with base seed `20301680`, one cluster, the existing M1084 official-table runner, and new durable M1086 progress, cluster-progress, and summary paths. Verify both seat assignments and all integrity gates before marking the seed CONSUMED. Otherwise preserve INVOKED_RETIRED and report the concrete failure. M1038 remains `RESERVED_NOT_INVOKED` and untouched.
