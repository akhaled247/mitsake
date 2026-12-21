# M1089 MAGPIE deeper-search exploratory panel

**Prospectively frozen before seed reservation.** M1088 closed with 80/80 integrity-passing games and MAGPIE 20/0/60 against champion. M1089 changes only MAGPIE search depth and bounded time; champion policy, opponent, rules, workers, data, cumulative clocks, runner lifecycle, and analysis stay fixed. No interim outcome analysis.

## Frozen candidate and evidence

- MAGPIE v0.2.0 Windows x64 executable SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`; source `ee66d1627a30082281916c3d7d90c05f67689d8f`. Official MAGPIE-DATA 20260925 table SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`; CSW24 training / NWL23 play domain shift remains. NWL23 stays local.
- Treatment simulations use `-plies 7 -tlim 1.200 -threads 4 -sinfer false`; empty-bag exact uses `-etlim 3.000 -etopk 8`. Existing +5s watchdog, one-process-per-game startup handshake/retry rules, native unseen-rack sampling and public-only exact rack deduction remain.
- The pinned MAGPIE README documents `-plies` as simulation turns (default five), `-tlim` as wall cap, and `-threads`; the pinned binary was directly probed. On identical archived public views and seed, baseline 0.35s/5-ply vs candidate produced early 1,495?3,549 iterations (0.433?1.291s), mid 2,884?6,433 (1.070?1.912s), and late 7,156?26,028 (0.550?1.401s). One late selected move changed. Exact baseline 1s completed depth 5 in 0.990s; candidate 3s cap completed depth 6 in 1.475s. Candidate remained legal in all four phases. Adapter-path seedless probes separately passed early/mid/late/exact: legal action, positive iterations and finished exact status; max observed choose wall 1.931s. These few archived states establish activation/throughput only, not strength.
- M1088 charged MAGPIE wall was 764.121s/80 games = 9.552s/game under a 60s/side/game cumulative clock. The treatment has 3.43x larger simulation cap plus 3x exact cap, but not every turn reaches its cap. This is a practical measured escalation with expected substantial clock headroom; actual cumulative wall and any forfeits are audited per game.

## Panel

- 40 fresh seat-swapped clusters / 80 complete games, one invocation, seeds `20301761?20301800`; order MAGPIE seat 1 then 0. No retries, replacements, interim stopping or seed reuse.
- Champion unchanged: native depth 1, six candidates, four trials, legacy/max-score, four workers. MAGPIE four workers. Same NWL23/English/WESPA rules and Ryzen 7 PRO 8840HS Windows 11 host. Each actor retains the existing 60,000ms cumulative choose-wall budget per game. Actual charged thinking wall is reported by side; helper/startup setup remains excluded.
- Primary: MAGPIE win/draw match-point rate and paired seed-cluster bootstrap 95% CI, 20,000 replicates, fixed analysis RNG seed 1089. Supporting: signed spread and cluster CI, completed games/legal replay, per-side charged wall, cap/forfeit counts, startup events, simulation iterations, exact completion/depth and fallback/timeouts. Analyze outcomes only after full 80-game coverage and all integrity checks. Any integrity/clock failure retires the entire block with no strength inference.
- Exploratory only: no default changes, adoption claim, or promotion. M1038 remains `RESERVED_NOT_INVOKED`; M1088 stays consumed and unchanged.

## Frozen implementation hashes

- Adapter `mitsake/scripts/m1083_magpie_feasibility.py`: `e282216ebdf7b058c78abffeffd8a86f26b39570dc428c8236d0134c822ef871`.
- Panel runner `mitsake/scripts/m1084_magpie_strength_panel.py`: `beb6b2ca607d913041c4cf3b986d180e123714ab8b948f1e9e9e5ad22f75ffae`.
- Official table and executable hashes above. Preflight artifact: `M1089_magpie_profile_preflight.json`; seedless direct comparison: `.tools/M1089_magpie_seedless_profile.json` (host-local).
- Durable outputs: `M1089_magpie_progress.jsonl`, `M1089_magpie_cluster_progress.jsonl`, `M1089_magpie_summary.json`, and closeout.
