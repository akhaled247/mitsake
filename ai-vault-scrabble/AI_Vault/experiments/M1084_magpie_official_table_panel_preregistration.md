# M1084 official MAGPIE win-table panel preregistration

**Status:** prospective, before official seed reservation/invocation. **Purpose:** exploratory strength comparison; no champion promotion or default change.

## Opponent table and provenance

Use the officially published `winpct_english.csv` from jvc56/MAGPIE-DATA commit `130416c41b961a4b31550d5796867517630aae16`, data version 20260925. SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`, 397,459 bytes. MAGPIE's documentation describes state-keyed English-distribution tables and records this table's training as 10 million CSW24 self-play games. Its v2 table header is supported by the pinned MAGPIE v0.2.0 source. The comparison itself uses NWL23 and the English tile distribution; the table's CSW24 training lexicon is a domain limitation. The prior local 20-game table is preserved as `winpct_english_local20.csv` and excluded. No NWL23 data leaves the local machine.

Pinned engine: MAGPIE v0.2.0 Windows x64 SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`, source commit `ee66d1627a30082281916c3d7d90c05f67689d8f`; local NWL23 assets only. Seedless official-table smoke passed a legal ordinary action with 616 completed iterations and native unseen-rack sampling. A separate one-cluster runner integration smoke on local development seed 744208 passed 51-turn public replay/privacy audit and four exact completions. Its outcome (0-2) is explicitly excluded from all panel selection, aggregation and strength inference.

## Frozen comparison

- Arms: current Mitsake champion (depth 1, six candidates, four trials, legacy/max-score rollout, four native workers) vs MAGPIE v0.2.0 (four workers), both on this host with NWL23 rules and the same English distribution.
- Design: 40 fresh seed clusters, 80 total games, both seat orders per seed (MAGPIE seats 1 then 0). No interim stopping, replacements or seed reuse. One 60,000 ms cumulative decision-wall allowance per side per game. Decision wall is from choose entry through parsed action; per-game setup wall is separately logged and excluded from each side's decision clock. MAGPIE uses the frozen 0.35-second nonempty-bag simulation cap and 1.0-second empty-bag exact cap. Report actual charged wall totals per engine, plus setup overhead; equal clock allowances do not imply equal realized use.
- Primary: MAGPIE match-point rate (`win=1`, `draw=0.5`, `loss=0`) across 80 games and the paired seed-cluster bootstrap 95% CI for the rate and its delta from 0.5, using 20,000 resamples with deterministic analysis RNG seed 1084. Supporting: mean signed spread per game and its same cluster bootstrap interval, forfeits, actual charged decision wall and workers. No post-hoc thresholds and no champion decision from this exploratory sample.
- Integrity: durable per-turn public-view/action JSONL plus per-game and per-cluster progress. Before advancing to the next game, audit the just-finished game's replay legality, continuity, privacy and search provenance. Nonempty bags require MAGPIE native random unseen-rack sampling with positive completed iterations; empty bags require a finished exact search using only the publicly deduced rack. Require both seats, complete legal terminal games, no hidden state and no clock forfeits. On any failure, stop immediately, preserve evidence, leave the full invoked block `INVOKED_RETIRED`, and make no outcome inference. Consume only after all 80 games, final audit and summary succeed.
- Runner: `mitsake/scripts/m1084_magpie_strength_panel.py`, SHA-256 `7eafdfac7ce83c3731ac47cef1ba374d0702080974a342b6954b9b31fd3a361a`; adapter `mitsake/scripts/m1083_magpie_feasibility.py`, SHA-256 `af9ec725b464ca85af93a1bce6673c135f6ebfb325aca704d0fa6fa82f6bb551`.

## Seed and outputs

After seedless gates and source hashes are frozen, reserve fresh seeds **20301639–20301678** (`RESERVED_NOT_INVOKED`). Invoke once with base seed 20301639 and 40 clusters. Durable outputs: `M1084_magpie_progress.jsonl`, `M1084_magpie_cluster_progress.jsonl`, and `M1084_magpie_summary.json`. M1038 remains held and unchanged.
