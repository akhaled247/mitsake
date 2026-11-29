# M794 disposition: adaptive parallel late-depth development screen

**Status:** completed with 8/8 integrity-valid clusters; advancement gates not met. No confirmation, promotion, or default/champion change.

## Protocol and integrity

M794 compared the frozen M752 package at 16 trials per candidate and 16 Mitsake workers, fixed depth two versus depth four when unseen tiles were 9-14. Both arms used pinned Macondo v0.13.9 SIMMING_BOT at 16 simulation threads, NWL23, 12 candidates, 6,000ms rollout cap, spread objective, uniform rack sampling and legacy-fixed parallel roots. The eight fresh seed clusters 20297461-20297468 supplied two seat-swapped games per arm per cluster (32 games total); arm order alternated. Initial search rack, opponent rack and ordered-bag fingerprints matched across arms and seats.

The exact-command zero-game preflight passed before collection. All 8/8 clusters and 16/16 arm panels passed frozen integrity, direct helper process-to-turn CPU coverage, Mitsake CPU coverage, legal completion and pairing checks. Collection stopped normally at `ALL_CLUSTERS_COMPLETED`; the frozen aggregate was run once. There were zero rollout cap hits and zero depth-one fallbacks. Control dispatched 186 depth-two decisions. Adaptive dispatched depth four on 13 decisions and depth two on 167; the mechanism was active but rare (13/180 search decisions, 7.2%).

## Registered outcomes

Adaptive-minus-control mean spread was **+6.0 points/game**, cluster t95 **[-26.32,+38.32]**. This missed the preregistered +8 effect and lower-bound-above-zero gates. Adaptive absolute spread against Macondo was **+16.75**, t95 **[-8.23,+41.73]**, W/D/L **8-0-8**; the absolute-strength gate failed because its lower endpoint crossed zero. Control absolute spread was **+10.75**, t95 **[-21.69,+43.19]**, also W/D/L **8-0-8**. The development screen selected no arm. These intervals are wide: the paired result is inconclusive, not evidence of harm or a verified gain.

The registered thinking-time gate against Macondo passed for both arms. Adaptive's Mitsake/Macondo decision-wall geometric ratio was **0.05099**, one-sided 95% log-ratio interval **[-3.285,-2.668]** (upper bound below zero). Control's ratio was **0.04198**, also below one. Thus both Mitsake packages used far less decision wall than this Macondo configuration, but that does not establish competitive superiority or equal compute. Process CPU ratios were 0.02294 adaptive and 0.01687 control.

As an unregistered secondary description, adaptive/control paired geometric ratios were **1.066** for Mitsake decision wall (cluster t95 **[0.924,1.230]**) and **1.116** for Mitsake process CPU (**[0.945,1.319]**). Adaptive therefore used directionally more Mitsake time/CPU than control, with uncertainty spanning parity. Do not reinterpret the registered efficiency gate as a treatment-vs-control speed improvement.

## Interpretation and next experiment

The four-ply worker is correct and operational in complete games, but only 13 decisions activated it. Its point estimate is positive, yet neither comparative nor absolute strength is supported, and it fails the frozen development selection rule. Do not advance this exact package to confirmation or tune using these seeds.

The source-backed schedule in Macondo v0.13.9 extends the horizon to the remaining unseen tiles in this same phase. M794 used only a four-ply approximation. The next selected candidate is a separately preregistered six-ply parallel continuation in the same 9-14-unseen band, with all other M752 settings fixed. Rationale: test whether the current horizon truncation leaves tactical value unrealized while M794 showed rare activation, zero cap/fallback events and substantial wall-time headroom relative to Macondo. This is a new hypothesis, not an inference that six plies will be stronger; first require generalized serial/parallel parity, tile-conservation, interruption and cap/fallback checks, then a fresh development screen under unchanged strength and efficiency gates. No seeds for M795 are reserved yet.

## Artifacts and reproduction

- Preregistration: `M-794_adaptive_parallel_late_depth_preregistration.md`
- Source freeze: `M-794_source_freeze.json` (23 SHA-256 inputs)
- Reservation: `M-794_seed_reservation.json`
- Exact zero-game preflight: `M-794_startup_logs/preflight_result.json`
- Integrity journal: `M-794_collection_progress.jsonl`
- Raw panels/traces: `M-794_data/`
- One-shot aggregate: `M-794_aggregate.json`

Reproduce the frozen analysis only by reading the existing `M-794_aggregate.json`; do not rerun `m794_aggregate.py`, which refuses overwriting its one-shot result. The frozen collection command was `& .\\.venv\\Scripts\\python.exe .\\scripts\\m794_run_all.py --execute` from `mitsake/`.

Seeds 20297461-20297468 are consumed and retired. Next fresh official seed: **20297469**. No commit, push, promotion or production-default change.
