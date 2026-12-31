# Neural Reset Phase 1 — Reproducibility Package

Companion to `../NEURAL_RESET_PHASE1_NEGATIVE_RESULTS_2026-12-31.md`.
Track A local only (NWL23/KLV2 on this host; no restricted bytes are
redistributed by this package). **m1_labels.npz contains KLV2-derived
leave/equity feature values (Track A local-only; not cleared for
public release)** — derived feature values, not lexicon bytes, but
must not be publicly released without clearance.
Provenance note (unhashed): temp-dir chunk-file counts at original
generation were 80 per gated panel, E01 10, E02 16, E03 10, O02 30,
E04/S02/G01 80, aborted RECOVERY-112 47; the committed post-mortem
JSON regenerates with null chunk counts when M1_PANEL_TEMP_ROOT is
unset (clean-repo byte-identical).

## Environment

- Branch `neural-reset`; interpreter `mitsake/.venv/Scripts/python.exe`
  (Python 3.15.2); engine scripts run with `$env:SCRABBLE_ENGINE='rust'`
  from the repo root unless noted. CPU-only, 8 workers for generation.
- No new dependencies were added at any stage (numpy + in-repo code
  only; sklearn/psutil absent from the venv — logistic is in-script
  Newton, RSS via PowerShell PeakWorkingSet64).

## Artifact hashes (SHA-256, at manuscript commit)

```
11c3d80204aa337c63fbffa501b781b94f22dfaf85962d6ec76d0ea81e5420c1  M1_PANEL_POSTMORTEM.json
fe6823c54f360707dc58de45d773b9cdbd9c814adeff56da156c0121172539b9  M1_RECALL_AUDIT.json
dc302a9cf02d35822a9006354555ddff9b5823f54ec5f91225393bb41eb6fe67  M1_RECALL_ADDENDUM.json
12712bb0f2b55b57df4d78ee36ad9c1e16360db65b76738e2a8d6b41433ba4eb  M1_THROUGHPUT.json
62347d09f616100c50203e9c9116f8e535df4bf0e7d490c9ade9b49c10177c54  M1_THROUGHPUT2.json
18681a07ebf60a55a7a04505ba179e8a602b9ebedd9ea4fd454d4ef83300058f  M1_MOVEGEN.json
2f04f1c82922d5fb24e40d75ee412b95da14b07c3e6a8b05296bb65d8e940d6f  M1_ROLLOUT_PROBE.json
5d682a4b86bd74c8ecf1f9949d235bf3b785d6ff586e74c733ccebb7f846289b  m1_labels.npz
ec1ddda46bd2b2ae14045b522a1a6a423b808ac1491386f18588bb639ea44d13  M1_MANIFEST.json
e5955f855a26a3a2e076a90be7a570a1c0ad845ed528bde37ec71e0e65ae836e  M2_RESULTS.json
13ffdbc186abf6fedf3b31d075e1778d448cc0b18ff9879fbfdd583c5b33d1f1  M2_ADDENDUM.json
695fd9f342895dbcf2128a34deaf0bc1ee2095b96075d5301ffdbfaf337407c2  M2B_D12.json
99eb74d834f65ed596b950666610ff4f789038a2c1031cf1c2597741cf80e6fd  M2B_D3.json
f4dfe3916fcc0d44244bc6d985c874326e80027d1484ebeee87afcad48a42c35  M0_PILOT.json
af1ad71c2d2ff945427bed1464ea0707a357c9878ff1e16baac62815fa611b92  M0_PROBES.json
```

Raw panel JSONs for the 18-failure post-mortem are committed in
`docs/research/discovery/` for all 18 panels (11 gated:
`*_FULL_PANEL_RESULTS_*` / `*_TIER2_RESULTS_*`; 7 dev: E01
`EARLY_RACK_BOARD_TRAJECTORY_40_2026-12-28.json`, E02
`EARLY_SAME_RACK_CORRECTION_64_2026-12-28.json`, E03
`E03_LEARNED_GUARD_PANEL_40_2026-12-28.json`, O02
`O02_COUNTER_EXPOSURE_PARTIAL_60_2026-12-28.json`, E04
`E04_BINGO_ACCESS_PANEL_160_2026-12-28.json`, S02
`S02_MLMC_TURN_PAIR_PANEL_160_2026-12-28.json`, G01
`G01_PANEL_SUMMARY_2026-12-28.json`); `m1_panels.py` reads these repo
copies first (temp dirs only for chunk counts via env). The aborted
RECOVERY-112 panel (47 chunk files, no summary) is documented in the
post-mortem JSON `aborted` record.

## Regeneration commands (from repo root unless noted)

```powershell
$env:SCRABBLE_ENGINE='rust'
# M-1 post-mortem (repo-first: reads committed discovery copies; temp dirs
# only for chunk counts when M1_PANEL_TEMP_ROOT is set; ~1 min)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_panels.py
# M-1 recall audit (600 positions vs depth-2 oracle; ~15 min, 8 workers)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_recall.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_recall_amend.py
# M-1 throughput + movegen probes (~3 min)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_throughput.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_throughput2.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_movegen.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_rollout_probe.py
# M0 probes + H2H pilot (100 clusters; ~4 min wall at 8 workers)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m0_probes.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m0_pilot.py
# M1 generation smoke (20 games; deterministic data_sha256) and full (~5.3 h wall)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_generate.py --smoke
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m1_generate.py
# M2 training (single test look; ~3 min)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m2_train.py
# M2b Step 0 diagnostics D2 (fast) and D3 probe (~3 min)
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m2b_d12.py
mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\m2b_d3.py
# Targeted parity/edge tests (from mitsake/)
.\.venv\Scripts\python.exe -m pytest tests/test_m0_endgame_edges.py tests/test_game.py -q
.\.venv\Scripts\python.exe -m pytest tests/test_endgame.py tests/test_fast_endgame_anytime.py tests/test_search_boundaries.py -q
```

Determinism notes: generation/labeling are seed-fixed (smoke
`data_sha256` verified identical across reruns: snapshots sorted by
(game_seed, ply, actor) before subsampling; common world seeds per
position). Deadline-bound SearchAgent choices can in principle vary
under extreme load; all measured court chooses finished far under
their deadlines in these runs. Cargo unit tests could not execute on
the audit host (documented DLL/embedded-Python failures in the M0
report §1); Python parity suites above are the executed evidence.
