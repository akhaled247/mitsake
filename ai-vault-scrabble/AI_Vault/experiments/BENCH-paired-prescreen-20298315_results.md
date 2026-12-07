# Paired native pre-screen 20298315 (40 games) — results

Internal frozen-heuristic pre-screen. Not Macondo. Not promotion. Keep gate **FAIL**.

## Invocation

- Command (repo root, `mitsake/.venv`): `python benchmarks/paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.zip --candidate-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-last-board-context-candidate.zip --base-seed 20298315 --games 40`
- No `--overwrite`.
- Process exit **0**. Wall ~1305.6 s.
- Seed row `20298315` / 40 games: harness set `INVOKED_RETIRED` then `CONSUMED`.
- Prereg: `BENCH-last-board-context-20298315-preregistration.md`

## Artifacts

- Summary JSON: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298315.json`
- Baseline panel: `…/BENCH-paired-prescreen-20298315_40games_baseline.json`
- Candidate panel: `…/BENCH-paired-prescreen-20298315_40games_candidate.json`
- This file is the results pointer. The harness did not write a second MD.

## Panels (search vs frozen heuristic; same 40 seeds)

Both arms: **22-0-18**, `score_rate` **0.55** (SE 0.0797, 95% CI **0.394** to **0.706**), mean spread **+15.725** (95% CI **−17.805** to **+49.255**).

## Paired endpoints

| Endpoint | Point | 95% CI | Prereg rule | Result |
| --- | --- | --- | --- | --- |
| Geometric Moves/Sec candidate/baseline | 1.02015 | 0.98867 to 1.05262 | CI lower **> 1.00** | **FAIL** (includes 1) |
| Score-rate delta (cand−base) | 0.0 | 0.0 to 0.0 | report | exact tie |
| Spread delta (cand−base) | 0.0 | 0.0 to 0.0 | report | exact tie |
| Geometric game-wall ratio | 1.00755 | 1.00091 to 1.01424 | CI upper **< 1.00** | **FAIL** (upper > 1; lower > 1) |
| Exact `outcome_a` / `spread_a` | 40/40 | — | all 40 identical | **PASS** |

Arithmetic Moves/Sec delta: **+3941.7** (95% CI **−2605.7** to **+10489.0**, n=20 batches). Baseline mean legal plays/s **209550.38**; candidate **213492.03**.

Game-wall arithmetic delta: **+0.0803 s** (95% CI **+0.0063** to **+0.1544**). Per-game wall seconds were never equal (0/40).

## Isolation

- Baseline engine: `C:\Users\abdul\AppData\Local\Temp\paired-engine-17gwoc2q\baseline\scrabble_engine\__init__.py`
- Baseline native: `…\baseline\scrabble_native\scrabble_native.cp313-win_amd64.pyd` SHA-256 `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3`
- Candidate engine: `…\candidate\scrabble_engine\__init__.py`
- Candidate native: `…\candidate\scrabble_native\scrabble_native.cp313-win_amd64.pyd` SHA-256 `2f69c6f4c0f3275c72e3285d82c495414993c0ff3b177d06348f8f394fc3e255`
- Zip hashes match prereg: baseline `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc`; candidate `194d21f88f405dde2366c46423ff9d5b6029bb5780cbd871cc53b82519ed6433`. Native bytes differ; 148 non-native members identical.

## Keep

Preregistered keep **does not pass** (**FAIL / REVERTED**). Movegen CI lower bound does not exceed 1 (inconclusive). Game-wall CI upper bound is not below 1 (regressed). Outcome/spread identity held. Tests **before** this match: full Mitsake pytest **1592 passed / 1 skipped**; focused Rust **2+2 passed**; supplemental `cargo test` failed on missing Python encodings (environment, not attributed to candidate). Pytest was **not** re-run in the harness invocation. Restored only `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No champion/default change. No Macondo claim. No match currently running.

## Post-run provenance correction

Both bundles have identical 148 non-native members and differ only in native .pyd; both recorded the same pre-existing dirty search.rs hash 6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d; candidate engine porcelain additionally lists movegen.rs; but candidate inner MANIFEST.json is byte-identical to baseline and still names baseline native SHA 5a90e815..., with no compile-input hash for movegen.rs, so causal attribution to last-board-only is UNPROVEN. Keep FAIL / REVERTED and retain all metrics as descriptive for binary pair 5a90... vs 2f69.... No seed reuse.

