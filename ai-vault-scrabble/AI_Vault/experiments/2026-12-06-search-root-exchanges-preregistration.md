---
title: Paired native pre-screen preregistration — search root exchanges
audience: agent
agent_load: optional
date: 2026-12-06
candidate: search-root-exchanges
proposed_paired_base_seed: 20298895
proposed_paired_games: 40
proposed_paired_range: 20298895-20298934
proposed_root_base_seed: 20298975
proposed_root_games: 40
proposed_root_range: 20298975-20299014
failed_descriptive_root_range: 20298935-20298974
failed_descriptive_status: INVOKED_RETIRED
reservation: consumed
implementation: fail_reverted
env_opt_in: MITSAKE_SEARCH_ROOT_EXCHANGES
default: off
---

# Paired native pre-screen: opt-in depth-2 search root exchanges

**Status:** completed **FAIL / REVERTED**. Paired `20298895`–`20298934` `CONSUMED`. Failed descriptive `20298935`–`20298974` `INVOKED_RETIRED` (no reuse; historical harness failure). Replacement descriptive `20298975`–`20299014` `CONSUMED`. Candidate implementation and exchange-only CLI/env control path were removed from source; the general rollout-depth harness option remains. No promotion. Default remains off. Not Macondo. Original preregistration thresholds below are **unchanged**. Prior opening-2LS cycle is **FAIL / REVERTED** (measurement blocks `CONSUMED`; earlier proposed rows `RETIRED`); that narrative is prior-cycle history, not this candidate.

Candidate: **search_root_exchanges**. Opt-in mix of legal exchanges into the native depth-2 root pool. Champion defaults and `consider_exchanges` unchanged.

**EX-218 post-hoc exchange is FAIL and must not be repeated.** Distinct from EX-218 `search_consider_exchanges` (post-hoc leave-vs-play swap after play-only ranking). This candidate mixes legal exchanges into the depth-2 root pool under opt-in, then ranks and trials them with the same root budget as plays.

## Question and hypothesis

Does mixing legal exchanges into the native depth-2 root pool (same ranking, same per-root trials, exact draw-before-return tile accounting) improve frozen-heuristic paired **score_rate** without raising wall time or lowering legal-play throughput, versus a hybrid baseline whose Python members match the candidate and whose native extension is the frozen pre-exchange `.pyd`?

Pinned Macondo v0.13.9 full `GenAll+AllPlaysRecorder` on a fixed local NWL23 diagnostic (empty board, bag 86 / unseen 93, turn 0, identical rules) includes exchanges in the pool:

- DRRIRDF: 22 plays + 47 exchanges; exchange (DDFIRR) rank 1, equity .784.
- COTTTV?: 505 plays + 63 exchanges; 35 exchanges in top 100; exchange (TTV) rank 1, equity 32.384.

Mitsake Rust default `SearchAgent` returned plays only (44 and 1010 respectively). The new opt-in exchange roots use the same root ranking/trials and exact draw-before-return accounting.

I expect a small opening-rank change when a legal exchange outranks some plays, and identical behavior with the env unset. I would abandon the change if any gate below fails. Do not change criteria after seeing numbers.

## Knob (fixed)

- `SearchAgent(search_root_exchanges=False)` and env `MITSAKE_SEARCH_ROOT_EXCHANGES=1|true|yes`
- Separate from `consider_exchanges` (both true raises)
- Python engine + flag raises at `choose` (no silent ignore)
- Native court: `rollout_depth=2`, `allocator=uniform`, `transition=legacy`, pool `equity` or `equity_score_union`
- Draw-before-return exact on residual bag
- CLI: `--candidate-search-root-exchanges` sets `MITSAKE_SEARCH_ROOT_EXCHANGES=1` only on candidate isolated match/movegen, and sets **both** isolated arms to `search-rollout-depth=2`. Baseline env unset.

Implementation checkpoint (do not overwrite): `session_checkpoints/2026-12-06-search-root-exchanges.md`. Harness depth forwarding: `session_checkpoints/2026-12-06-harness-search-rollout-depth.md`. This session amends depth/seeds only.

## Scope

- Opt-in native depth-2 root pool only. Default off.
- No champion/default change.
- Candidate isolated process sets `MITSAKE_SEARCH_ROOT_EXCHANGES=1` via `--candidate-search-root-exchanges`. Baseline process leaves it unset.
- Measurement uses `benchmarks/paired_engine_benchmark.py --candidate-search-root-exchanges`. That flag injects the env only into candidate isolated match and candidate isolated movegen workers, and sets **both** arms to rollout depth 2. Baseline workers, and both arms when the flag is omitted, pop any inherited exchange-root env.

## Frozen comparison (amended 2026-12-06, pre-measurement; v3)

**Amendment reason (no outcome data observed):** keep/revert must compare source-matched natives whose **shared default behavior** includes mode-0 root refill order, union pretrial deadline fallback/telemetry, **and** M795 parallel fixed-world refill (pre-reply root refill inside `parallel_legacy_trial_value`). Exchange roots remain the only treatment.

v1 clean hybrid bundles are **invalid premeasurement diagnostics**. **Never use them** for keep/revert. Full pytest vs that clean candidate `.pyd`: **1630 passed, 4 failed, 1 skipped**. Failures: opening placement `(7,5,'T')` vs `(7,7,'T')`; union `depth2_trials_fallback_depth1` 4 vs 0.

- `BENCH-search-root-exchanges-clean-candidate.zip` SHA-256 `9b3820eea90137acbd10763dd92d352f8a4d718361979b4afb5e3863bf80a44d` native `8b5eab10e25041031b736a074e6821916aa185ec00f7419c7c2391c91913019f`
- `BENCH-search-root-exchanges-clean-baseline.zip` SHA-256 `c32519fc6eae5b9c55c041ad8e27f0e7424340681dc99e647d50aae00191aac7` native extracted fused `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`

v2 source-matched bundles are **invalid**. Exact reason: **both v2 natives omitted pre-reply root refill from `parallel_legacy_trial_value`**. Candidate full pytest **1616 passed, 18 failed, 1 skipped**. Rebuilt play-only baseline had the **same 18 M795 failures**. Frozen fused KEEP `.pyd` **passed those 18 M795 tests**. v2 zips retained; never use them for keep/revert.

- `BENCH-search-root-exchanges-matched-baseline.zip` SHA-256 `7ff9fb10c12ac279ce8f1468a15d4b15fa9005d5811f1ae6186017ef17f06330` native `bd2ecc1cbbb25121d44ecf9e6853df3dedc08adb8e00070bf99e824c11bb81d4`
- `BENCH-search-root-exchanges-matched-candidate.zip` SHA-256 `4e23147dc5a4123610aded0d9f997332fadbe3944eb3663d855ba5a2da49b6a0` native `1afeb754de102191b21379507e66f01558c15db62cbf95ba7799220226074e44`

Measurement pair is **v3** (new names; do not overwrite v1/v2):

- Baseline: `BENCH-search-root-exchanges-matched-v3-baseline.zip` SHA-256 `0e20efca8f5a807df95118fb92ef94c7632f589a9006b5aed6ec34eb34688871` native `76b1b37306858b43129bdb8cb36edddee7e976937c56ce6030bed332636779b8` source digest `e2474b6ad38f04bcced814a250c1ed460f5d39c0e18cf0008a5c82c5398e4385`. Play-only. Shared default-path fixes including M795 parallel refill. No exchange ABI.
- Candidate: `BENCH-search-root-exchanges-matched-v3-candidate.zip` SHA-256 `c21443e6072ef73e046f7c809acec027515c5beb8216f784b11af5786af2503e` native `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046` source digest `030bda607cd0c63af6783154ba0b8899ff72b23f48ceb9c7731cd1bee2eb143d`. Same shared fixes plus exchange roots/ABI; default off.

Shared default-path behavior now in **both v3 natives**: (a) legacy mode-0 refill at ply 1 after opponent draw; (b) uniform `equity_score_union` pretrial deadline runs scheduled depth-1 fallback and invalidates incomplete union ranking; (c) M795 parallel fixed-world refill, including pre-reply root refill in `parallel_legacy_trial_value`. Profiler wrappers and dirty movegen/opening-2LS are excluded. Python package 146 files byte-identical. Shared debug PDB SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` (identical bytes both arms; not per-build PDBs). Exactly one native `.pyd` differs. Compile-input delta `lib.rs` + `search.rs` only.

Focused v3 `.pyd` checks (pre-full-gate): baseline **18 M795 + 5 parity/telemetry pass**; candidate **18 M795 + 5 parity/telemetry + 8 exchange tests pass**.

**Exact v3 bundle gates (passed; pre-measurement; no official seed invocation):** full cargo on the candidate native source **143 passed, 4 ignored**; full pytest against the exact v3 candidate `.pyd` SHA-256 `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046` **1634 passed, 1 skipped**. That pytest is the same 1634/1-skip count as the earlier dirty-main installed-extension gate; it is **not** the v1 1630/4-fail or v2 1616/18-fail diagnostics. The tests gate for official measurement is **satisfied**. Do not treat those passing counts as keep/revert score, wall, or throughput evidence.

Because the current wrapper adds an opt-in parameter, this screen uses a **hybrid Python / native-only delta**:

- Baseline and candidate **Python package members must be byte-identical**.
- **Native extension differs** (`lib.rs` + `search.rs` compile inputs only).
- Opening-2LS is FAIL/REVERT; **do not use opening-2LS as baseline.**
- Identity caveat: **current tested correctness-gate snapshot; baseline match identity unproven** versus the four-game `20298311`–`20298314` arm. Do not treat that 4-game root result as keep/revert court. The original fused KEEP native remains a pre-exchange artifact whose source identity vs HEAD is unproven; it is **not** this cycle's baseline.
- Lexicon: local NWL23 (`mitsake/lexicons/nwl23.txt`). No NWL23 cloud transfer.
- Opponent: frozen heuristic, not Macondo.
- Search (both arms, from `benchmarks/paired_engine_benchmark.py` with `--candidate-search-root-exchanges`): Rust/`SCRABBLE_ENGINE=rust`, `native` movegen, 6 candidates, 4 trials, `max_score` reply eval, `legacy` rollout, **depth 2**, WESPA double, `uniform`, search vs frozen heuristic. Candidate opt-in env only.
- Identical paired seeds and starter schedule in isolated subprocesses.

## Seeds

| Field | Paired keep/revert | Failed descriptive (do not reuse) | Replacement descriptive root |
| --- | --- | --- | --- |
| base_seed | `20298895` | `20298935` | `20298975` |
| games | 40 | 40 | 40 |
| range | `20298895`–`20298934` | `20298935`–`20298974` | `20298975`–`20299014` |
| lifecycle | `CONSUMED` | `INVOKED_RETIRED` | `CONSUMED` |
| invocation | paired keep/revert completed; FAIL / REVERTED | immediate `ValueError: search_root_exchanges requires rollout_depth=2`; no panel/root JSON; no Moves/Sec/`score_rate` | descriptive root completed; not keep/revert |

Next unused official seed after both successful invocations: **20299015** (not a lifecycle-table pointer).

Ledger closeout: paired `20298895`–`20298934` and replacement descriptive `20298975`–`20299014` are `CONSUMED`. Failed descriptive `20298935`–`20298974` remains `INVOKED_RETIRED`. Consumed/retired `20298311`–`20298894` remain forbidden. Historical `M-957_seed_reservation.json` is unchanged. `TASK.md` names **20299015** as the unique next unused official seed.

Do not reuse consumed/retired `20298311`–`20298894` or invoked-retired `20298935`–`20298974`.

## Planned runner (invoked; completed FAIL / REVERTED)

`python3 benchmarks/paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-search-root-exchanges-matched-v3-baseline.zip --candidate-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-search-root-exchanges-matched-v3-candidate.zip --base-seed 20298895 --games 40 --candidate-search-root-exchanges`

`--candidate-search-root-exchanges` is required on the candidate arm for this experiment. It sets `MITSAKE_SEARCH_ROOT_EXCHANGES=1` only in candidate isolated match and candidate isolated movegen subprocesses, and sets **both** arms to `search-rollout-depth=2`. Baseline isolated match/movegen always leave the exchange-root variable unset, including when the parent process inherited it. Omitting the CLI flag leaves both arms unset. Do not set the env on the parent process as a substitute. `--validate-only` is read-only. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.

Required supplemental descriptive runner (invoked; `CONSUMED`): `python3 benchmarks/benchmark.py --base-seed 20298975 --games 40 --search-rollout-depth 2`. Set `MITSAKE_SEARCH_ROOT_EXCHANGES=1` and candidate PYTHONPATH for the candidate process. Do **not** reuse `20298935`. Its score rate and legal-plays/sec are descriptive only because it has no paired frozen-engine control; do not use it to satisfy the primary paired gate.

Internal frozen-heuristic pre-screen only. Do not emit or use Win Rate vs Macondo. Standalone root Win Rate / `score_rate` is versus the frozen heuristic.

**Harness failure (historical; exact; no metric; not a keep/revert result):** `benchmarks/benchmark.py --base-seed 20298935 --games 40` with candidate PYTHONPATH and `MITSAKE_SEARCH_ROOT_EXCHANGES=1` failed immediately with `ValueError: search_root_exchanges requires rollout_depth=2`. Root lifecycle row remains `INVOKED_RETIRED`. No panel or root JSON artifact from that attempt. No Moves/Sec or `score_rate` result from that attempt. At that moment no paired arm had been invoked. Depth mismatch was later fixed in the harness; focused 109 tests passed; full pytest after harness update later passed 1641/1 skipped. Paired and replacement descriptive runs completed afterward (see Status / results).

## Preregistered gates (fixed)

Keep **only** if **all** hold. Otherwise FAIL / REVERT only this cycle’s search-root-exchanges code and log exact metrics. Missing metric = fail. No Macondo win-rate or promotion claim.

| Check | Pass |
| --- | --- |
| Primary | Paired `score_rate_delta` mean **> 0** and 95% CI **lower bound > 0** |
| Wall | Geometric mean candidate/baseline game-wall ratio **≤ 1** |
| Throughput | Legal-plays-per-sec candidate/baseline ratio **≥ 1** by **point estimate** |
| Tests | Full cargo/pytest gates pass |
| Native-only / hybrid | Python members byte-identical; native differs; hybrid baseline as above |
| Default | Opt-in; unset env keeps current play-only roots; champion defaults unchanged |

These gates are **not** the fused-word-score CI-on-throughput court. They are the court for this cycle only. Do not change them after seeing results.

Full cargo against the exact candidate snapshot **passed** (143 passed, 4 ignored). Full pytest after harness update against the exact v3 candidate extension **passed** (1641 passed, 1 skipped). Historical pre-harness-update pytest on that `.pyd` was 1634 passed / 1 skipped. Harness depth mismatch **fixed**; focused harness tests **109 passed**. Tests **do not override** the failed paired metric gates below.

## Unresolved assumptions (not hidden)

1. Diagnostic Macondo pools used full `GenAll+AllPlaysRecorder`; the paired court is frozen-heuristic 6×4 `uniform` `legacy` **depth-2** `max_score` reply, WESPA, not that diagnostic. Original prereg depth-1 was incompatible with the candidate and is superseded before measurement.
2. Hybrid baseline is required because the Python wrapper added an opt-in parameter; Python members still must be byte-identical across arms.
3. `--candidate-search-root-exchanges` is the first-class per-arm env flag. Measurement must pass it so candidate workers get `MITSAKE_SEARCH_ROOT_EXCHANGES=1` and baseline workers do not inherit it.
4. Baseline match identity versus `20298311` remains unproven.
5. Exchange roots can change search **ranking**; this screen is still a frozen-heuristic pre-screen, not a Macondo panel.
6. EX-218 post-hoc `search_consider_exchanges` is a different mechanism and remains FAIL; do not treat a keep here as a revival of EX-218.

## Status / results

**FAIL / REVERTED.** Paired artifact `BENCH-paired-prescreen-20298895.json`, n=40, v3 native-only bundles, NWL23/WESPA depth 2, 6 candidates × 4 trials, `max_score` reply, `legacy` rollout, frozen heuristic. Arms `BENCH-paired-prescreen-20298895_40games_baseline.json` and `BENCH-paired-prescreen-20298895_40games_candidate.json`. Source rollback: candidate `search_root_exchanges` implementation and exchange-only CLI/env control path removed; general rollout-depth harness option remains. Bundles/JSON retained. No promotion. No default change. Not Macondo. No commit.

| Gate | Result |
| --- | --- |
| Primary `score_rate_delta` | baseline **0.475**, candidate **0.500**; mean **+0.025**, SE **0.1213571757**, 95% CI **[-0.2204679731, +0.2704679731]** FAIL (need mean >0 and CI lower >0) |
| Wall geomean ratio | **0.9888564135**, 95% CI **[0.8223904201, 1.1890179930]** PASS (point estimate ≤1); aggregate panel wall baseline **714.8188024** sec, candidate **687.5015346** sec |
| Throughput | baseline **187448.06884874892**, candidate **183560.0069432194**, ratio **0.9836761350**, 95% CI **[0.9177430937, 1.0543459768]** FAIL (point estimate <1); arithmetic delta mean **-3888.0619055**, 95% CI **[-16680.3754666, +8904.2516556]**, n=20 batches |

Descriptive root `BENCH-root-harness-20298975.json` / `BENCH-champion_vs_heuristic_20298975_40games.json`: **19** wins, **21** losses, **0** draws vs frozen heuristic; `score_rate` **0.475**, 95% CI **[0.3182706890, 0.6317293110]**; Moves/Sec **207983.2796**; **439.8026** sec panel. Descriptive only, not a paired improvement claim.

Hypothesis failure: adding exchange roots at depth 2 did not establish a reliable score-rate gain (CI crosses zero) and reduced measured legal-plays/sec point estimate by 1.63%; only the game-wall point estimate passed. Do not repeat.

## Prior cycle (not this one)

Opening-2LS **FAIL / REVERTED**. Paired **20298815–20298854** `CONSUMED`: `score_rate_delta` mean **-0.0125**, 95% CI **[-0.10473394064050535, 0.07973394064050536]**; wall geomean **1.0894729537793095**; Moves/Sec ratio **1.03823066267776** (point gain, CI includes regression). Descriptive root **20298855–20298894** is not paired court. Implementation and env CLI were removed. Bundles/JSON retained. Prior **20298715–20298794** remain `RETIRED`.
