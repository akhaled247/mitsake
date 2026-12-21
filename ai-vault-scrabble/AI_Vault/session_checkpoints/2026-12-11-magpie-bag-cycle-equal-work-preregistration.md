---
title: MAGPIE bag-cycle vs IID rack sampling equal-work diagnostic preregistration
audience: agent
agent_load: default
date: 2026-12-11
---

# 2026-12-11 MAGPIE bag-cycle vs Mitsake IID (equal rack-evaluations; diagnostic only)

Written **before** any harness, wrapper, timed arm, test, or result file. Prior same-date amendment added a prospective **cycle wall-clock watchdog**. **This amendment** (same date; CPU clocks) removes process-CPU **double-counting** ambiguity only: `time.process_time()` is the authoritative CPU cost; `psutil` user+system is a recorded cross-check and is **never** added to `process_time`. Wall-clock ratio construction, sample design (`n`, `N_REP`, timed `i = 0..4`, AB/BA), and numeric gates are unchanged. No engine/default/champion change this authoring cycle. No games, Macondo panel, `benchmark.py`, official seed, `RESEARCH_LOG` result, stage, commit, or revert. LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` / `M958_M959_RETIRED_STOP` stays **ACTIVE**. Official seed **20299175** unused (not reserved). No pilot and no trial in this authoring cycle.

**Not a strength claim. Not a production candidate.** Passing cannot change SearchAgent defaults or skip a later separately preregistered match.

**ID:** date-named checkpoint only. Do **not** assign `M-###` / `EX-###`. `docs/context/catalog-ids.jsonl` does not list live M-960/M-961; next registry ID is **unverified**. Gap is source-inspected at the MAGPIE pin below, not a numbered matrix row.

## Relation to EX-239 (related family; different sampler)

EX-239 (`experiments/EX-239_antithetic_rack_pairs_preregistration.md` / `_results.md`) enabled `search_antithetic_rack_pairs`: four **disjoint complementary** rack pairs per candidate, aiming for **negative** paired-outcome covariance under unchanged eight-trial means. Confirm mean spread **−22.0** (95% CI **[−68.84, +24.84]**), ambiguous; observed pair correlations were **slightly positive** (confirm **+0.0394**), so the variance-reduction hypothesis was not supported. Seeds `20264356`–`20264380` consumed. Mechanism source was NeurIPS 2011 antithetic/MCTS pairing, not MAGPIE.

This diagnostic is **not** a retune of EX-239, does **not** enable `search_antithetic_rack_pairs`, and does **not** reuse those seeds. MAGPIE bag-cycle **rotates one shuffled unseen pool** so each unseen tile **starts on the opponent rack** once per cycle (twice when length does not divide `RACK_SIZE`). It is a **covering / systematic** sampler, not disjoint antithetic pairs. It is **not proven better**.

## Pinned source (behavioral; GPL-3.0; do not copy C)

Local clone `C:\Users\abdul\AppData\Local\Temp\mitsake-source-audit-20261211\magpie` at **`39ac9b1bb0818aa910f2323bdcfbead1b8607223`** (matches `docs/plan/mitsake-integration-efficiency-gap-matrix.md` MAGPIE pin). Gap-matrix path `%TEMP%\mitsake-magpie-39ac9b1` is **absent** this session; this clone’s `HEAD` is the pin.

| Symbol | Behavior |
| --- | --- |
| `random_variable.c::rv_sim_bag_cycle_rotations` | `unseen = bag letters + off-turn rack letters`; return `1` if `unseen <= RACK_SIZE`, else `⌈unseen / RACK_SIZE⌉`. |
| `sim_cycled_rollouts` | One `sim_rollout` per rotation of **the same seed shuffle**; mean utility/equity/win%/leftover; `num_rollouts = rotations`; iteration count **adds rotations**, not 1. |
| `sim_rollout` | Return opp rack to bag, `game_seed`, then `bag_rotate(..., rotation * RACK_SIZE)` before drawing the opponent rack. Residual draw order is the **suffix of that rotated bag**. |
| `simmer.c::sim_args_set_bag_cycle_bai_options` | Converts BAI sample limits from rollout counts to **cycles** (`draws_per_sample = rotations`). |

Mitsake control: `search.rs::sample_opponent_from_pool` — shuffle expanded unseen, take `size` tiles (IID uniform over physical `k`-prefixes). Residual bag is shuffled **independently** in `diagnostic_legacy_depth2_trial_values` (`draw_order=None`).

## Feasibility (inspected before registering)

| Requirement | Status |
| --- | --- |
| Exact oracle for a declared functional | **Available** on a late unseen band: combination-weighted mean of **fixed sorted residual** trial values over every legal 7-tile opponent-rack **multiset** (see Oracle). Exact for that functional; **not** MAGPIE’s coupled shuffled residual. |
| Positions | **Seed-generated frozen public positions; fresh-yield unverified until execute.** Local greedy construction with labels unused vs the named collision set and `docs/plan/benchmark-seeds.md` (see Population). This does **not** claim that local source fixtures already exist. Yield is unknown until execute; **n<12 → FAIL closed**, no substitution from consumed traces. |
| Equal-work accounting | **Available if** both arms call the **same serial** trial kernel and count **completed rack evaluations**, not MAGPIE “samples” or Mitsake `trials=` kwargs. |
| Public native API as-is | **`diagnostic_legacy_depth2_trial_values`**: batch racks, but **independent residual RNG** — must **not** stand in for MAGPIE’s coupled suffix. **`diagnostic_parallel_depth_parity`**: accepts `draw_order` but also runs the parallel path — must **not** be the cost court. Internal `depth2_trial_value(..., Some(draw_order), ...)` already exists. |

**Execute-cycle requirement (not this authoring cycle):** add an **opt-in diagnostic-only** serial binding that returns one legacy depth-2 value given `(rack, explicit residual draw_order)` without parallel extra work and without SearchAgent dispatch. If that isolated wrapper cannot be added, **stop**; do not time the parallel-parity API and do not score IID-residual legacy batch as MAGPIE bag-cycle.

**Wrapper correctness (execute cycle; else INVALID):** for the same frozen `(board, root candidate, opponent rack, fixed draw_order)`, the wrapper value **must equal** the existing **serial** kernel path (`depth2_trial_value(..., Some(draw_order), ...)`, not `diagnostic_parallel_depth_parity` and not the IID-residual batch API). Also: trial **completes**; value **finite**; opponent rack length **7** and a submultiset of unseen (tile conservation). Mismatch ≠ pass.

**Isolated rack-covering estimand (not MAGPIE’s implementation):** MAGPIE `sim_rollout` couples the residual draw order to **the suffix of the same shuffled, rotated bag**. This diagnostic does **not** use that coupled residual and does **not** test MAGPIE’s C sampler, BAI cycle conversion, or `sim_cycled_rollouts` as implemented. Exhaustive `U!` permutations are not feasible. This prereg **freezes residual tiles to lexicographic physical order after removing the sampled rack** (fixed sorted residual), so `v` is a function of the opponent rack only and the oracle is exact **for that functional**. MAGPIE’s coupled shuffled residual is **out of scope** (would block an exact oracle). That is an explicit scope cut, not a Monte Carlo gold-standard surrogate and not a MAGPIE-implementation test.

## Hypothesis

On fresh local NWL23 public positions with unseen `U ∈ [8,14]` (so `R = ⌈U/7⌉ = 2`), averaging **whole bag-cycles** of MAGPIE-style rotations of one shuffled unseen pool estimates the oracle candidate vector with **lower MSE** and **lower selected-action regret** than **the same number** of Mitsake IID uniform rack draws, at wall/CPU (sampler + trials) not materially worse. Not assumed true.

## Population (fresh; fixed before timing)

- **n = 12** independent positions. Analysis unit = position.
- Local only: `Game.new(lexicon, seed=s)` then **greedy applies** until eligibility or ply cap **40**. NWL23 `get_cached_lexicon` word count **196601** else FAIL closed.
- **Fixture labels (not official):** generation attempts `12110101`–`12110140`. Take the **first 12** that pass. Collision-avoid: not `7520001–7520004`, `91700101–91700112`, `96000101–96000120`, `96100101–96100120`, `2860101–2860110`, `3960001`, or any `docs/plan/benchmark-seeds.md` official/retired block including **20299175**. **Collision check (this amendment; named files/ledger only):** `12110101`–`12110140` are **absent** from `docs/plan/benchmark-seeds.md` and from the explicitly named M752 / M917 / M-960 / M-961 preregs (`session_checkpoints/2026-12-10-m752-16vs4-broader-cohort-preregistration.md`, `…-m961-m752-16vs4-clone-memo-preregistration.md`, `…-m960-interrupted-incomplete.md`). **No label collision found** in that named set. Unchecked: other vault files not named here. Labels are generators, not pre-existing on-disk fixtures.
- **Eligibility (all required):** side-to-move rack nonempty; public opponent rack size **7**; `U = bag_count + 7 ∈ [8,14]`; bag_count **> 0**; legal root count **≥ 12**; not bag-empty exact; distinct 7-tile opponent-rack **multisets** from the unseen pool **≤ 8000**. Fail a seed → skip it; if fewer than 12 pass the attempt list → **FAIL closed**, no M951/M794 reconstruction.
- Freeze the 12 fixtures **before** oracle or timed arms. Persist hashes/metrics only (no board/rack/action text in artifacts).

**Forbidden:** M951/M794 traces; M-960/M-961 fixtures; official seeds; games beyond this greedy construction; Macondo.

## Oracle (exact; one functional)

For each frozen position and each frozen root candidate `c` in the top **8** `equity_score_union` plays (legal; freeze the set before sampling):

- Expand unseen to a physical token list (multiplicity preserved).
- For every distinct 7-tile **multiset** `r` feasible from unseen, weight `w(r) =` number of ways to choose those physical tiles (hypergeometric / multinomial coefficient).
- Residual `d(r)` = remaining tokens **sorted lexicographically** (stable on `?` then `A–Z`).
- `v(c,r)` = serial legacy depth-2 trial value (`terminal_outplay_exact=true`, max-score reply, depth 2, no deadline) with opponent rack `r` and `draw_order=d(r)`.
- `μ_c = Σ_r w(r) v(c,r) / Σ_r w(r)`.

This is the **exact** combination-weighted mean of **fixed sorted residual** depth-2 value under the uniform physical-rack measure Mitsake IID targets. Oracle error **0** for this functional only. It is **not** the mean under MAGPIE’s coupled shuffled residual. Missing `v` → INVALID. Do not replace with a Monte Carlo gold standard. Do not claim this functional certifies MAGPIE’s implementation.

True-best `c* = argmax_c μ_c` (deterministic tie-break: lower frozen candidate index).

## Arms and equal work

Shared: serial; NWL23; diagnostic RNG streams from `fixture_seed XOR 0xBC7E` (not official); `terminal_outplay_exact=true`; same 8 candidates; frozen residual as above; **no** SearchAgent `choose`, **no** per-engine thinking-time cap, **no** parallel workers, **no** antithetic flag. The **4-hour cycle watchdog** below is **not** a per-engine thinking-time budget and does **not** wrap individual trials.

Let `R = 2` on this population. **One treatment cycle** = shuffle unseen once, for `rotation = 0,1` rotate left by `rotation * 7`, take first 7 tokens as rack, evaluate `v`. Cycle mean = average of those **2** values per candidate.

| Arm | Sampler | Rack evaluations per replicate |
| --- | --- | --- |
| Control A (IID) | Independent `sample_opponent_from_pool` draws | **8** (`4` cycles × `R` would be the treatment budget; IID gets the same **8**) |
| Treatment B (bag-cycle) | **4 whole cycles** (not 4 MAGPIE “samples”) | **4 × 2 = 8** |

`hat μ_c` = mean of that arm’s 8 `v(c,·)` on that replicate. **Do not** compare 4 MAGPIE samples to 8 IID trials. Iteration/sample kwargs are not work.

**Replicates:** `N_REP = 20` independent shuffles/draws per position per arm, indices `i = 0..19`. All 20 enter MSE / regret / rank. Oracle once, **untimed**, not in the cost court.

**Timed vs untimed (exact split):**
- **Timed:** exactly **5 of 20** replicates per arm, `i = 0..4` only.
- **Untimed:** the remaining **15 of 20**, `i = 5..19`, values only (same serial kernel; clocks **not** recorded; **must not** enter cost).

**Five paired AB/BA timed blocks:** one block per timed index `i`, **matched** A and B 8-evaluation replicates (same `i`, same position). Order:
- `i` even (`0,2,4`): Control A then Treatment B (**AB**);
- `i` odd (`1,3`): Treatment B then Control A (**BA**).

Sequence: **AB, BA, AB, BA, AB**. Each timed observation clocks **that arm’s sampler + its 8 completed rack evaluations × 8 candidates = 64 serial trials** (one matching 8-eval block). Cost ratios use those paired matching 8-eval blocks **plus sampling overhead**; do not clock oracle, untimed replicates, or parallel extra work. Do not use “first replicate only” as the cost court.

## Integrity (else INVALID; no retune)

1. Every timed/un-timed trial completes; values finite; racks length 7; racks are submultisets of unseen (tile conservation).
2. **Tile coverage (`U ∈ [8,14]`, `R = 2`):** one whole cycle has **14 total rack slots** (2 racks × 7). Every physical unseen tile appears **once or twice** (never zero, never more than twice, no invented tiles). Exactly **`14 − U`** physical tiles appear **twice**; the other **`2U − 14`** appear **once**. (Check: appearances = `2(14−U) + 1(2U−14) = 14`.) Count appearances; leftover tiles are exactly the `14−U` doubles.
3. Within each replicate, **actual completed rack evaluations** A and B both **8** per candidate (8 candidates → 64 evals/arm/replicate). Mismatch ≠ pass.
4. Wrapper is diagnostic-only; production defaults unchanged.
5. No official seed; lexicon 196601; `n=12`.
6. Timed-arm CPU: record `time.process_time()` delta **and** psutil user+system; **do not** add the two clocks. Gated CPU uses `process_time` only.

## Metrics and uncertainty (frozen)

Per position, per arm, over 20 replicates:

- **MSE** = mean over 8 candidates of `(hat μ_c − μ_c)²`.
- **Selected-action regret** = `μ_{c*} − μ_{ĉ}` where `ĉ = argmax hat μ` (same tie-break).
- **Rank of true-best** = 1-based rank of `c*` under `hat μ` (average ranks on ties).
- **Coverage** (descriptive): fraction of unseen physical tiles that appeared in at least one sampled rack in the 8-eval block.

**Primary quality:** geometric mean of 12 position ratios `MSE_IID / MSE_cycle` (>1 ⇒ cycle more accurate). Position-bootstrap 95% CI, `B=10000`, `random.Random(0)`.

**Secondary quality:** mean paired regret difference `regret_IID − regret_cycle`; mean rank of `c*`.

**Cost (wall; unchanged):** per position, five paired timed-block ratios `wall_B(i) / wall_A(i)` for `i = 0..4` (matching 8-eval blocks + sampler; AB/BA as above); position statistic = **median of those 5 ratios**. Cohort = geomean of the 12 position medians. Wall clock wraps **sampler + 64 serial trials** only.

**Cost (CPU; no double-count):** same wrap, same five paired blocks, same position-median then 12-position geomean, **but one authoritative series only**. For each timed arm observation, record:
- **Authoritative process CPU:** `Δ time.process_time()` over that wrap. CPU ratios, position medians, cohort geomean, bootstrap CI, and gate 4’s CPU bound use **this series only**.
- **Cross-check only:** `Δ (psutil.Process().cpu_times().user + cpu_times().system)` over the **same** wrap. Persist both user, system, and their sum. Do **not** use this series for ratios, geomean, CI, or gates.

**Forbidden CPU aggregation:** never add `process_time` to psutil user, system, or user+system; never treat the two clocks as a summed cost; never average them into the gated CPU ratio. Two clocks, two records; **one** gated CPU cost (`process_time`). Missing `process_time` or missing psutil cross-check ≠ pass. Untimed `i = 5..19` excluded from cost.

## Gates (joint; prospective)

**SUPPORT_DIAGNOSTIC** (still not production) iff integrity holds **and**:

1. Primary geomean MSE ratio **≥ 1.10** and bootstrap 95% CI **lower > 1.00**.
2. Mean paired regret difference **≥ 0.5** points and CI **lower > 0**.
3. Mean rank of `c*` under cycle **≤** mean rank under IID (no rank regression).
4. Cost geomean wall ratio **≤ 1.10**, CPU ratio **≤ 1.10** (**authoritative `time.process_time()` series only**; psutil user+system is not this ratio), and each bootstrap 95% CI **upper < 1.25**. Numeric thresholds and wall construction unchanged.

Else **NOT_SUPPORTED**. Do not retune `U`, `R`, cycle count, candidate width, residual policy, or gates on this cohort. Watchdog expiry is **INCOMPLETE**, not **NOT_SUPPORTED** and not a retune license.

**Cannot claim:** Macondo strength, champion/default, that bag-cycle should replace IID in production, EX-239 reversal, that MAGPIE’s coupled shuffled residual was tested, or that MAGPIE’s implementation was fully tested.

## Execution cost bound (cycle watchdog; prospective)

Hard wall-clock cap for the **entire execute cycle: 4 hours** (`14400` s), measured from execute-cycle start with a monotonic clock. **In scope:** fixture construction (greedy yield), wrapper/oracle work, timed arms, untimed replicates, and summary write. **Out of scope as thinking time:** this cap is a **process/session watchdog**, not per-engine thinking time, not a SearchAgent deadline, and not an arm-level trial budget. It does **not** replace the “no time cap” on serial kernel trials.

If the cap expires before a complete `n=12` / `N_REP=20` / five timed paired blocks / summary:

- Stop. Mark status **INCOMPLETE**.
- **Retain** all raw partial artifacts already written (JSONL rows, hashes, logs). Do not delete or overwrite them to manufacture a complete cohort.
- Make **no** MSE, selected-action regret, rank, coverage, wall/CPU cost, or joint-gate verdict. Do not compute primary/secondary/cost statistics on a partial set. Do not treat missing metrics as **SUPPORT_DIAGNOSTIC** or **NOT_SUPPORTED**.
- Do **not** reduce `n`, `N_REP`, timed-block count, candidate width, or `U`/`R` band to finish under the cap. Do **not** substitute fixtures (no M951/M794, no consumed traces, no leftover ineligible seeds as stand-ins).

A complete cycle that finishes inside 4 hours still uses the frozen gates above unchanged. This bound does not authorize a pilot.

## Explicit bans

No official seed / match / Macondo / `benchmark.py` / paired keep-revert / RESEARCH_LOG outcome this authoring cycle. No MAGPIE C import. No `search_antithetic_rack_pairs`. Do not treat MAGPIE sample_limit as equal to Mitsake `trials`. Do not start a pilot or execute any trial in this authoring cycle. Do not shrink population or work to dodge the 4-hour watchdog.

## Artifacts (execute cycle only)

- This prereg (authoring).
- Later: diagnostic-only serial `draw_order` binding + runner under `mitsake/scripts/` + focused tests; results `session_checkpoints/2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl` / `.md`.
- Record HEAD `cf6cd80f` (dirty; never reset), lexicon hash, `.pyd` hash, MAGPIE pin.
- If the 4-hour watchdog fires: keep partial JSONL/logs; summary may record **INCOMPLETE** only (elapsed wall, stop stage); **no** quality/cost numbers.
- Timed-arm CPU fields (execute cycle): persist `process_time` delta (gated) and psutil `user`/`system`/sum (cross-check). Do not emit a summed `process_time + psutil` field as the CPU cost.

**Status:** preregistered (watchdog bound, then CPU-clock non-additivity, both **before** execute); **not executed**. First execute attempt **interrupted** during fixture construction (no fixture/result row, no trial); see amendment below. Distinct-count method repair and fixture-stage watchdog threading are recorded **prospectively before any rerun**.

## Amendment (2026-12-11; prospective; before any rerun)

Written **before** any rerun of `--execute`. Not a post-result change: **no** fixture row, trial, JSONL/MD study result, seed consumption, oracle, timed arm, or verdict exists from the interrupted attempt.

**Interrupted attempt (discovered blowup; no data):** An initial implementation attempt invoked execute-path fixture construction and was **stopped before any fixture/result row or trial was written**. Fault-handler evidence: `eligibility_ok` → `distinct_rack_multiset_count` → `itertools.combinations(pool, 7)` on the first attempt seed’s early-game unseen pool (physical `C(U,7)` can be billions before the `U ∈ [8,14]` check). The 4-hour monotonic watchdog did **not** interrupt that stage. No study artifact was created; attempt labels `12110101`–`12110140` remain unused; official seed **20299175** unused; no registry mutation.

**Fixed counting method (eligibility only; threshold unchanged):** Replace exhaustive physical combination enumeration for the distinct 7-tile opponent-rack **multiset** count with an exact generating-function / multiplicity DP. The only consumer is the frozen eligibility predicate `0 < distinct ≤ 8000`. The DP saturates at **`MAX_DISTINCT_RACKS + 1` (8001)**. Sentinel **8001** means the exact cardinality is **strictly greater than 8000** (not a reported true count). Values in `0..8000` remain exact. Small-pool counts must match brute-force combination enumeration. This does **not** change the ≤8000 threshold, the attempt seed list or order (`12110101`–`12110140`, first 12 that pass), the estimand, residual policy, equal-work accounting, integrity rules, or joint gates.

**Eligibility evaluation order (criteria unchanged):** Cheap fails still fail the same frozen conjunction. Out-of-band `U`, empty bag (`bag_count == 0`), wrong opponent-rack size, empty side-to-move rack, `game.over`, and bag-empty-exact (true only when bag is empty) **short-circuit before** legal root `generate_plays` and before distinct-rack DP **when those later computations cannot change the predicate**. Legal-root count `< 12` skips distinct-rack DP. Do not change which positions would pass if all terms were computed.

**Watchdog through fixture construction:** The existing monotonic 4-hour execute-cycle watchdog is checked **before and after** each potentially expensive generation call in fixture construction/eligibility (`generate_plays`, greedy ply apply) and **before** fixture freeze. Expiry at this stage is **INCOMPLETE**: no MSE/regret/rank/coverage/wall/CPU/joint-gate verdict; no shrinking of `n`/`U`/`R`/work. Same INCOMPLETE rule as the original watchdog amendment. The same monotonic check also runs after candidate ranking and again after `freeze_candidates` returns, **before** a `fixture_frozen` row is recorded; this is still before any rerun and does not change criteria.

**Unchanged:** hypothesis, population, eligibility **criteria**, oracle functional, arms, equal-work 8-vs-8, integrity, metrics, gates, 4-hour cap duration, bans, no production/default/champion change. Do not treat this amendment as authorization to retune after seeing results. **Rerun is not this repair cycle.**
