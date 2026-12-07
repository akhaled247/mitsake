---
title: Paired native pre-screen preregistration — opening 2LS vowel penalty
audience: agent
agent_load: optional
date: 2026-12-06
candidate: opening-2ls-vowel-penalty
proposed_paired_base_seed: 20298815
proposed_paired_games: 40
proposed_paired_range: 20298815-20298854
reservation: consumed
implementation: fail_reverted
env_opt_in: MITSAKE_OPENING_2LS_VOWEL_PENALTY=1
default: off
---

# Paired native pre-screen: opt-in opening 2LS vowel placement adjustment

**Status:** FAIL / REVERTED. Seeds **20298815–20298854** `CONSUMED` (paired keep/revert). Supplemental **20298855–20298894** `CONSUMED` (descriptive root only). No promotion. Default remains off. Not Macondo. Prior paired/supplemental rows **20298715–20298754** and **20298755–20298794** remain `RETIRED` (M-957 JSON avoided-range overlap; never invoked). Historical `M-957_seed_reservation.json` is unchanged. Candidate implementation and this cycle's env CLI were removed after the screen.

Candidate: **opening-2ls-vowel-penalty**. Native-only treatment. Python equity and champion defaults unchanged.

## Question and hypothesis

Does adding Macondo v0.13.9 `equity/opening.go` `placementAdjustment` to Mitsake Rust `evaluate::equity` on empty 15×15 boards improve frozen-heuristic paired **score_rate** without raising wall time or lowering legal-play throughput?

Pinned CombinedStaticCalculator applies this term when `board.IsEmpty()`. Mitsake `scrabble_native/src/evaluate.rs::equity` currently omits it. Treatment is experimental opt-in: `MITSAKE_OPENING_2LS_VOWEL_PENALTY=1` read once per process.

I expect a small opening-rank change on plays that park nonblank AEIOU on axis 2/6/8/12, and identical midgame equity. I would abandon the change if any gate below fails. Do not change criteria after seeing numbers.

## Formula (fixed)

On an empty 15×15 board only, subtract **0.7** per **nonblank** vowel (`A E I O U`) placed at axis coordinate **2, 6, 8, or 12**. Axis is **column** for horizontal plays and **row** for vertical plays. Blanks designated as vowels do not penalize. Non-15 boards are no-ops. Disabled unless the env var is exactly `1`.

Do not copy upstream source. Local reference: Macondo v0.13.9 `equity/opening.go` `placementAdjustment` / `CombinedStaticCalculator.Equity`.

## Scope

- Rust `mitsake/scrabble_native/src/evaluate.rs` only among native compile inputs.
- No Python behavior change. No champion/default change.
- Candidate zip: native-only delta versus the frozen baseline bundle (Python members and ABI equal).
- Candidate isolated process sets `MITSAKE_OPENING_2LS_VOWEL_PENALTY=1`. Baseline process leaves it unset (not `1`).
- Measurement uses `benchmarks/paired_engine_benchmark.py --candidate-opening-2ls-vowel-penalty`. That flag injects the env only into candidate isolated match and candidate isolated movegen workers. Baseline workers, and both arms when the flag is omitted, pop any inherited value.

## Frozen comparison

- Baseline bundle: `BENCH-fused-word-score-candidate.zip` (KEEP fused-word-score native), SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce` when still the current freeze.
- Identity caveat: **current tested correctness-gate snapshot; baseline match identity unproven** versus the four-game `20298311`–`20298314` arm. Do not treat that 4-game root result as keep/revert court.
- Lexicon: local NWL23 (`mitsake/lexicons/nwl23.txt`). No NWL23 cloud transfer.
- Opponent: frozen heuristic, not Macondo.
- Search (both arms, from `benchmarks/paired_engine_benchmark.py`): Rust/`SCRABBLE_ENGINE=rust`, `native` movegen, 6 candidates, 4 trials, `max_score` reply eval, `legacy` rollout, depth 1, WESPA double, search vs heuristic.
- Identical paired seeds and starter schedule in isolated subprocesses.

## Seeds

| Field | Value |
| --- | --- |
| base_seed | `20298815` |
| games | 40 |
| range | `20298815`–`20298854` |
| lifecycle | `CONSUMED` |
| invocation | completed paired 40 + descriptive root 40; do not reuse |

Ledger preflight: no lifecycle-table or seed-bearing JSON overlap for `20298815`–`20298894` before these rows. Consumed/retired `20298311`–`20298814` remain forbidden (including opening-2LS rows retired for M-957 JSON avoided-range overlap). Separate block `20298855`–`20298894` is reserved for the required descriptive-only root `benchmark.py` run; it is not part of the paired keep/revert outcome.

Markdown-only collision: `M-958_symmetric_root_support_preregistration.md` named **20298715–20298754** but never wrote a lifecycle row and did not invoke. Those numbers are now `RETIRED` in the lifecycle table. Any later M-958 run must reserve a different unused official range.

Do not reuse `20298311`–`20298814`.

## Planned runner (not this session)

`python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed 20298815 --games 40 --candidate-opening-2ls-vowel-penalty`

`--candidate-opening-2ls-vowel-penalty` is required on the candidate arm for this experiment. It sets `MITSAKE_OPENING_2LS_VOWEL_PENALTY=1` only in candidate isolated match and candidate isolated movegen subprocesses (both measurement workers for the candidate bundle). Baseline isolated match/movegen always leave the variable unset, including when the parent process inherited `1`. Omitting the CLI flag leaves both arms unset. Do not set the env on the parent process as a substitute. `--validate-only` is read-only. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.

Required supplemental descriptive runner: `python3 benchmarks/benchmark.py --base-seed 20298855 --games 40`. Set `MITSAKE_OPENING_2LS_VOWEL_PENALTY=1` for the candidate process. Its score rate and legal-plays/sec are descriptive only because it has no paired frozen-engine control; do not use it to satisfy the primary paired gate.

Internal frozen-heuristic pre-screen only. Do not emit or use Win Rate vs Macondo.

## Preregistered gates (fixed)

Keep **only** if all hold. Otherwise FAIL / REVERT only this cycle’s `evaluate.rs` opening-2LS addition (no `git reset --hard`). Missing metric = fail.

| Check | Pass |
| --- | --- |
| Primary | Paired `score_rate_delta` mean **> 0** and 95% CI **lower bound > 0** |
| Wall | Geometric mean candidate/baseline game-wall ratio **≤ 1** |
| Throughput | Legal-plays-per-sec candidate/baseline ratio **≥ 1** by **point estimate** |
| Default | Unset env keeps current equity; champion defaults unchanged |
| Native-only | Zip delta is the native extension; Python members unchanged |

These gates are **not** the fused-word-score CI-on-throughput court. They are the court for this cycle only.

Full cargo/pytest gates remain required **before official measurement**, not in this implementation session.

## Unresolved assumptions (not hidden)

1. Macondo `IsVowel` uses the letter distribution and may treat unblanked faces as vowels. This implementation penalizes nonblank `AEIOU` only (`Y` is not a vowel here).
2. Macondo Super-Scrabble 21×21 coordinates (5, 9, 11, 15) are not implemented; helper returns 0 unless `board_size == 15`.
3. `--candidate-opening-2ls-vowel-penalty` is the first-class per-arm env flag. Measurement must pass it so candidate workers get `MITSAKE_OPENING_2LS_VOWEL_PENALTY=1` and baseline workers do not inherit it.
4. Baseline match identity versus `20298311` remains unproven.
5. Opening adjustment can change search **ranking** as well as static equity; this screen is still a frozen-heuristic pre-screen, not a Macondo panel.

## Status / results

**FAIL / REVERTED.** Artifact `BENCH-paired-prescreen-20298815.json`, n=40, baseline `BENCH-fused-word-score-candidate.zip`, candidate `BENCH-opening-2ls-native-only-candidate.zip`, candidate env flag only on candidate workers.

| Gate | Result |
| --- | --- |
| Primary `score_rate_delta` | mean **-0.0125**; 95% CI **[-0.10473394064050535, 0.07973394064050536]** FAIL (need mean >0 and CI lower >0) |
| Wall geomean ratio | **1.0894729537793095**; 95% CI **[0.9821804407449493, 1.208486004991458]** FAIL (need ≤1) |
| Throughput | baseline **210714.25133894134**, candidate **219571.8325727131**, ratio **1.03823066267776**; 95% CI **[0.9569619430865184, 1.126401020136332]**; arithmetic delta CI **[-9846.933517475225, 27562.09598501878]**. Point gain; uncertainty includes regression. |
| Spread delta | **-4.1**; 95% CI **[-18.574606415916502, 10.374606415916503]** (not a keep gate) |

Descriptive root `BENCH-root-harness-20298855.json`: **281680.3690797408** legal plays/s; 25-0-15 vs frozen heuristic; `score_rate` **0.625**, 95% CI **[0.47305745012821965, 0.7769425498717804]**; mean spread **13.475**, 95% CI **[-18.590853392986638, 45.54085339298664]**. No paired baseline. No Macondo claim.

Tests before measurement: full Rust **146 passed / 4 ignored**; release maturin passed; full pytest **1625 passed / 1 skipped** (first pytest had one stale seed-pointer assertion; rerun passed). Opening-2LS symbols removed from `evaluate.rs`; `--candidate-opening-2ls-vowel-penalty` removed from the paired runner. Bundles retained for provenance. No commit. No `git reset --hard`.
