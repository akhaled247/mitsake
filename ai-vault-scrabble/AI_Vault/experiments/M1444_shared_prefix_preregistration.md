# M1444 preregistration: shared-prefix harness correctness

## Question

Does a paired-game harness preserve a single common public trajectory until the two Mitsake policies first choose different legal actions, while charging the shared opponent decision time to both logical games?

## Frozen smoke

- Use one fresh development deal, seed 14449101, default NWL23, and pinned local `macondo-hasty` from the complete `.tools/macondo-v1.0.8/unpacked` bundle.
- Instantiate two independent production-default `SearchAgent`s with the same seed and settings. Keep the referee's full state private from each agent; call only `choose(public_view)`.
- While complete game states are identical, call both Mitsake agents on a Mitsake turn. On a Macondo turn, call Macondo once and replay the returned legal move into both games. At the first differing Mitsake action, continue each arm independently.
- Run two cases. The identical-policy case must have identical actions throughout and identical terminal scores/end reason. The branch fixture deliberately replaces the right arm's first Mitsake action with a different generated legal play; it must record that first divergence and independently finish both arms. Record equal per-arm charges for each shared Macondo decision and measured host wall separately from logical per-arm decision times.
- No outcomes from M1443 or historical benchmark games are used. No official seeds, source/default change, or strength inference.

## Advancement

This one-seed smoke is implementation validation only. If correct, register a separate fresh development comparison before using shared prefixes for a candidate intervention. That comparison must disclose the prefix-coupling rule and charge every shared Macondo request to both arms. Any strength claim still requires the normal fresh-seed external panel and adoption gate.

### Amendment 01

Before any M1444 smoke execution, add a forced legal-action divergence fixture so the independently continued branch path is exercised. Retain the original pre-amendment source freeze as `M1444_source_freeze.json`; freeze the amended runner and preregistration in `M1444_source_freeze_v2.json`. The one-seed scope and no-strength-inference rule are unchanged.

### Amendment 02

Attempt 01 stopped before producing a result because Macondo v0.13.8's HASTY Lua profile panicked on the missing `data/strategy/default/winpct.csv`. Attempt 02 reached Macondo v1.0.8 but stopped before a move because that shell does not support the v0.13.8 `script` command. Preserve both failed attempts. Use the existing local `macondo-cgp-bot.exe` helper and the `macondo-hasty-cgp` spec, with the complete v1.0.8 data bundle. Freeze the helper binary, helper source manifest, shell binary, strategy CSV, runner and dependencies in `M1444_source_freeze_v4.json`. The seed, policy and acceptance checks are unchanged; this remains a correctness smoke only.

### Amendment 02

M1444 attempt 01 stopped before producing a result: Macondo v0.13.8's HASTY Lua profile panicked because its default strategy directory lacked `winpct.csv`. No move or outcome was produced. Preserve the failed command trace. Use the already-local, complete Macondo v1.0.8 bundle, which contains the required `data/strategy/default/winpct.csv`, and freeze the changed opponent binary/data with the runner in `M1444_source_freeze_v3.json`. The development seed, policy, branch fixture and acceptance checks remain unchanged.
