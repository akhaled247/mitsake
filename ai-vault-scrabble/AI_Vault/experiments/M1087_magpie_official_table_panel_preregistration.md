# M1087 official-table MAGPIE panel with clock-bounded champion

**Status: preregistered before seed reservation and invocation.** This is an exploratory strength comparison, not a champion-promotion route. The completed M1086 one-cluster feasibility result only validated execution and is excluded from panel aggregation, selection, and inference. The M1084 40-cluster block remains permanently retired.

## Pinned opponent and table

- MAGPIE v0.2.0 Windows x64; source commit `ee66d1627a30082281916c3d7d90c05f67689d8f`; executable SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`.
- Official `jvc56/MAGPIE-DATA` commit `130416c41b961a4b31550d5796867517630aae16`, data version 20260925, `data/strategy/winpct_english.csv`, 397,459 bytes, SHA-256 `34c072d285e64973cfa0bd044f4d70f128677578c30993a35d85a5c607bc0417`. It is documented as trained on 10M CSW24 self-play games; evaluation uses NWL23, so lexicon transfer is a limitation. No NWL23 data leaves the local machine.
- Rules/lexicon: local NWL23, English tile distribution, WESPA rules. Hardware/runtime: Windows 11 Pro build 26200, AMD Ryzen 7 PRO 8840HS (8 cores/16 logical processors), 27.7 GiB visible RAM, Python 3.13.14. MAGPIE and Mitsake each use four workers.

## Frozen comparison and analysis

- Arms: production champion defaults (native depth 1, six candidates, four trials, legacy/max-score) with an absolute cooperative decision deadline derived from the remaining cumulative game clock, versus pinned MAGPIE. Champion decision budget is `max(1 ms, 60,000 ms - prior charged choose-wall - 50 ms)`; deadline covers exact endgame, root generation and depth-1 continuation. Incomplete exact search preserves a legal fallback. No champion defaults or adoption criteria change.
- Design: **40 fresh clusters, 80 games**, seeds **20301681–20301720**, each played twice with MAGPIE seats 1 then 0. One 60,000 ms cumulative choose-wall allowance per side per game. Per-game setup wall is separately logged and excluded. MAGPIE keeps its frozen 0.35 s nonempty-bag simulation cap and 1.0 s empty-bag exact cap. Report actual charged wall by engine; equal allowances do not imply equal realized usage.
- Primary: MAGPIE match-point rate (win 1, draw 0.5, loss 0) and paired seed-cluster bootstrap 95% CI for rate and delta from 0.5, using 20,000 resamples and analysis RNG seed 1084. Supporting measures: mean signed spread/game with cluster-bootstrap CI, forfeits, actual charged wall and workers. No interim stopping, replacements, post-hoc thresholds or promotion.
- Integrity: write decision-start public view before every choice, including cumulative charged wall. Persist selected action, search provenance/stats, and decision wall on completion; preserve public view and timeout provenance on forfeit. Audit each game before starting the next for legal replay, continuity, privacy, clock reconciliation and search provenance. Require 80 legal terminal games, both seats per seed, no hidden state, no clock forfeits, native unseen-rack sampling with positive completed iterations on nonempty-bag MAGPIE turns, and finished exact search from only the public deduction for empty-bag MAGPIE turns. Any failure stops immediately; preserve all outputs and mark the full block `INVOKED_RETIRED`. Mark `CONSUMED` only after all games, final audit and summary succeed.

## Frozen implementation identity and preflight

- Baseline checkout: `b5f148c62e322123b202982dde2fb230f759c6cd` plus the recorded dirty-tree source freeze; no code changes are allowed after this registration.
- `mitsake/scrabble_engine/agents.py`: `ff5540bafbae9a5073661c71a3a73518d0300e79eb72de848a9208991012d7eb`.
- `mitsake/scripts/m1083_magpie_feasibility.py`: `6da119c5aba209c9f6a3ac8e2900a946939aad3e4175974275ade6d228c156d6`.
- `mitsake/scripts/m1084_magpie_strength_panel.py`: `47e134af8ac08fe09d0e9a9057b39711b9438224d3ee1a84a2d0e6073c4e04de`; panel identity reports M1087.
- No-game CLI help passed. Synthetic cluster/summary JSON round-trip passed. M1086 on the identical engine/adapter/official assets passed 52/52 pre-decision view and completion reconciliation, replay/privacy/search audit, and the 60 s clocks; maximum champion decision was 142.429 ms. Its outcomes are excluded.
- Outputs (durable, new paths): `M1087_magpie_progress.jsonl`, `M1087_magpie_cluster_progress.jsonl`, `M1087_magpie_summary.json`.

Reserve only after this preregistration: seeds **20301681–20301720**, one invocation with base seed 20301681 and 40 clusters. M1038 remains `RESERVED_NOT_INVOKED` and untouched.
