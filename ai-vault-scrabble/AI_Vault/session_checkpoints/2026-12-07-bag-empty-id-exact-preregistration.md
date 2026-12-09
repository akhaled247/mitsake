---
title: Bag-empty iterative-deepening exact diagnostic screen preregistration
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 bag-empty ID exact screen (preregistered; diagnostic only)

Written **before** any implementation, timed arm, runner, or test. No engine, test, native, or source edits in this cycle. No games, Macondo process, benchmark, official seed reservation, M951 outcome analysis, or retuning. LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` stays **ACTIVE**. Next unused official seed remains **20299175**. Diagnostic Game/SearchAgent RNG **0** is not an official benchmark seed. **No official seeds or new games are authorized in this screen.** Reconstruct frozen M951 traces only; never rerun those games.

This screen is **diagnostic-only**, **opt-in / default-off**. Passing cannot change champion/defaults, cannot claim game strength, and cannot skip a later **fresh seeded Macondo validation** before any production-promotion proposal. Failing selects **NO_CANDIDATE**. Do not retune after seeing results. Macondo v0.13.9 is **GPL-3.0 behavioral reference only**: reimplement the described behavior; **do not copy GPL code**.

## Question

On the frozen M951 bag-empty public cohort (8 exact-eligible + 21 over-threshold), does an opt-in Macondo-style **bag-empty iterative-deepening exact search** with **greedy playout leaves** and **PreventSlowroll**, at a **5 s** treatment deadline, return legal actions within a **5%** clock tolerance versus the **current SearchAgent path** (exact on the 8; current depth-2 SIM on the 21), with exact score-difference agreement / regret reported **only** on the 8?

## Pinned source (behavioral; no copy)

Local module: `C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9` (zip checksum `h1:zpTq7osjP3oau3C9Y4v3iP/oqaHpZHNqHBDpjJ/KCrU=`). Matrix pin: dependency `8a2a24b89445e52162b37ff850e2c1f944fca797`; audited files include `ai/bot/elite.go`, `endgame/negamax/solver.go`, `endgame/negamax/heuristics.go` (`docs/plan/mitsake-integration-efficiency-gap-matrix.md` Source pins / Gap **6** / bounded low-bag dispatch). GitHub tree: `https://github.com/domino14/macondo/tree/v0.13.9`.

| Behavior | Pin |
| --- | --- |
| Bag-empty exact dispatch | `elite.go::eliteBestPlay`: `unseen = bag.TilesRemaining() + opp rack size`; `useEndgame` iff `unseen <= 7`. Empty bag assigns remaining bag tiles to opp, then solves. With **empty bag**, `unseen == opp rack` (always ≤7), so **all bag-empty states** take the endgame solver, including combined racks >6. |
| Ply estimate | `elite.go::endgamePliesFor(unseen, onRack) = max(2, unseen+onRack-1)`. Bag-empty: `unseen = opp`, so **max(2, combined_rack_tiles − 1)**. Comment: greedy leaf finishes the game; deepest ply is expensive. |
| ID + slowroll | `endGameBest`: `SetPreventSlowroll(true)`; solver `Init` sets `iterativeDeepeningOptim = true`, `useHeuristics = true`, `magpieOrdering = false`. ID loop `iterativelyDeepenLazySMP` / `iterativelyDeepen`: plies **p = 2 … plies**. |
| PreventSlowroll | `solver.go` ~848–874: if PV root matches previous ply, increment; **stop if matches > 4**; else if `finalSpread > 0` and the winning PV root **plays out the full rack**, stop (sure win). Reset match count on PV-root change. |
| Greedy leaves | `heuristics.go::greedyPlayout` at search leaves when `useHeuristics` (replaces static spread). Cap `MaxGreedyPlayoutPlies`. Stuck-fraction conservation modulates the leaf when opponent tiles are unplayable; MAGPIE **ordering** stays off. |
| Mitsake default | `SearchAgent.choose` + `endgame.py`: exact only if `bag_count == 0` and combined racks `<= EXACT_ENDGAME_TILE_THRESHOLD` (**6**). Over-threshold bag-empty uses ordinary depth-2 SIM unless `bagless_horizon_endgame` (default **False**). Native leaf `greedy_finish` / `conservation_greedy_finish` in `scrabble_native/src/endgame.rs` belong to the **closed bagless-horizon** package (M808/M822), **not** this candidate. |

**Not in this treatment:** Macondo `SetThreads(runtime.NumCPU())`, `SetParallelAlgorithm(ParallelAlgoAuto)`, LazySMP/ABDADA/tree-split, 2 s EBF probe, pre-endgame (`unseen==8`, `preendgameBest`), bag-tile transfer (bag already empty), MAGPIE ordering, EX-246 PEG1, M808 bagless horizon.

## Closed related candidates (do not retune / reuse)

| Item | Status |
| --- | --- |
| Native pruned-trie bounded screen | **NO_CANDIDATE** `session_checkpoints/2026-12-07-endgame-pruned-trie-native-preregistration.md` |
| Python pruned-word-graph | completeness **PASS** only; not engine adoption |
| Generator-order `internal_order=4` | **NO_CANDIDATE** |
| Streaming | **NO_CANDIDATE** |
| MTD(f) `root_order=14` | **NO_CANDIDATE** |
| TT action-order | **NO_CANDIDATE** |
| PVS `root_order=13` | **NO_CANDIDATE** |
| Compact-key prototype / clone-GIL redesign | closed |
| Sparse cross-mask edge iteration | **NO_CANDIDATE** |
| EX-246 one-bag PEG | crushed; **do not repeat**; matrix Gap **6** still **no new PEG implementation** |
| M807/M808 bagless 7–14 / six-ply | default-off; M807 differed 6/8 with **no oracle** |
| M817/M818 parallel bagless PVS | wall/CPU **no-go**; default-off |
| M822 conservation leaves | 8/8 root match; CPU ratio **1.468**; **not default** |
| M958 `20299095–20299134` / M959 `20299135–20299174` | **RETIRED_STOP** |

This screen is a **distinct** bag-empty ID+greedy-leaf+slowroll diagnostic. It does **not** reopen Gap **6** PEG / hidden-info unseen-8.

## Frozen states (do not substitute)

Traces: 20 M951 `independent_sampling` control files `ai-vault-scrabble/AI_Vault/experiments/M-951/data/*/independent_sampling/turns.jsonl` (same census as `session_checkpoints/2026-12-07-exact-endgame-profile.*`: **236** search-seat decisions). Schema: `opponent_rack_size_before = rack_sizes_before[1-player] == public_view_before.opponent_rack_size`. Public keys as in `2026-12-07-exact-endgame-profile.py`.

Eligibility (public size fields only): `player == search_seat`, `agent_id == search`, `bag_count_before == 0`. **Reference (8):** combined `<= 6`. **Target (21):** combined `> 6`. If reconstructed `(trace, turn_index)` sets differ, or counts are not **8** and **21**, **stop** before timed arms.

### Reference cohort (exact-minimax control; n=8)

| position_id | trace | turn_index | own | opp | combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| R0 | `20298092` | 22 | 2 | 1 | 3 |
| R1 | `20298093` | 22 | 3 | 2 | 5 |
| R2 | `20298094` | 22 | 2 | 1 | 3 |
| R3 | `20298095` | 24 | 1 | 2 | 3 |
| R4 | `20298104` | 24 | 2 | 1 | 3 |
| R5 | `20298107` | 20 | 4 | 2 | 6 |
| R6 | `20298109` | 24 | 4 | 2 | 6 |
| R7 | `20298110` | 20 | 4 | 2 | 6 |

### Target cohort (bag-empty over threshold; n=21; **no oracle**)

| position_id | trace | turn_index | own | opp | combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| T0 | `20298091` | 22 | 7 | 7 | 14 |
| T1 | `20298091` | 24 | 5 | 4 | 9 |
| T2 | `20298092` | 18 | 7 | 6 | 13 |
| T3 | `20298092` | 20 | 5 | 4 | 9 |
| T4 | `20298094` | 18 | 7 | 7 | 14 |
| T5 | `20298094` | 20 | 4 | 5 | 9 |
| T6 | `20298095` | 22 | 7 | 6 | 13 |
| T7 | `20298096` | 18 | 7 | 7 | 14 |
| T8 | `20298097` | 20 | 7 | 1 | 8 |
| T9 | `20298099` | 20 | 7 | 3 | 10 |
| T10 | `20298100` | 20 | 5 | 4 | 9 |
| T11 | `20298101` | 26 | 6 | 1 | 7 |
| T12 | `20298103` | 20 | 7 | 5 | 12 |
| T13 | `20298104` | 22 | 7 | 4 | 11 |
| T14 | `20298105` | 22 | 7 | 6 | 13 |
| T15 | `20298105` | 24 | 5 | 2 | 7 |
| T16 | `20298106` | 22 | 5 | 3 | 8 |
| T17 | `20298107` | 18 | 7 | 4 | 11 |
| T18 | `20298108` | 20 | 7 | 7 | 14 |
| T19 | `20298109` | 22 | 6 | 5 | 11 |
| T20 | `20298110` | 18 | 7 | 4 | 11 |

**Forbidden:** inspecting or writing M951 scores, winners, spreads, post-move fields, racks, boards, moves, words, or action notation. `scores_before` is passed into `_view` only because `PublicView` requires it. Solver `score_diff` on the 8 is an in-memory diagnostic, not an M951 game score.

## Reconstruction and API

1. Parse only the profile public keys; rebuild `PublicView` via `scripts.m312_posterior_phase_audit._view`.
2. Build `Game` via `scrabble_engine.endgame.game_from_public_view` (constructor seed **0**). Confirm bag empty. On R*: `public_view_exact_eligible` and `bag_empty_exact_eligible` (threshold **6**) true. On T*: those predicates **false** and combined **> 6**.
3. **Control:** production `SearchAgent.choose(view)` with **current** defaults: `exact_endgame=True`, `exact_endgame_tile_threshold=6`, `bagless_horizon_endgame=False`, `SCRABBLE_ENGINE=rust`. This is exact on R* and **depth-2 SIM** on T*.
4. **Treatment:** opt-in diagnostic ID exact (new binding **after** this prereg; not present now). Must not mutate production defaults. JSONL stores metrics, legal/parity booleans, depths, counters — **not** action text.

If reconstruction, eligibility, or the treatment API is missing / unexpected, **FAIL closed** before timed arms; keep this prereg and any partial artifacts.

## Arms (one package; not a one-knob existing diagnostic)

Shared: diagnostic RNG **0**; NWL23 via `get_cached_lexicon`; same host/CPU/lexicon; fresh `Game` / agent per call.

| Arm | Path |
| --- | --- |
| Control (A) | Current `SearchAgent`: R* exact; T* `candidates=12`, `trials=8`, `rollout_depth=2`, `rollout_depth_ms_cap=6000`, `candidate_pool="equity_score_union"`, `depth2_inner_eval="score"` (same production-like freeze as `2026-12-07-exact-endgame-profile.py` / PVS prereg). R* also use `total_decision_deadline_ms=5000` as in the PVS exact screen. Control SIM on T* is **not** retuned to 5 s. |
| Treatment (B) | Opt-in bag-empty ID exact: ply cap `max(2, combined−1)`; deepen from ply **2**; greedy playout leaves; PreventSlowroll as pinned; **single-thread** (Macondo CPU-count / Auto parallel **not** included); deadline **5000 ms**; on interrupt return **legal best-so-far / fallback** (never fail closed without a legal action). |

## Design

- **Repeats:** 5 paired AB/BA (`N_REPEATS=5`). Even `repeat_index`: A then B; odd: B then A.
- **Warmup (untimed, discarded):** `get_cached_lexicon`; `native_bridge._ensure_trie`; one untimed control+treatment on **R0** and **T0**. Flag `warmup=true`; exclude from medians.
- **Schedule:** R0–R7 then T0–T20; inner loop repeats then arms.
- **Timed sample:** end-to-end `perf_counter` wall; process CPU (`process_time` or equivalent); SearchAgent work counters on control (`exact_seconds`/`exact_nodes` on R*; depth-2 trial/fallback counters on T*); treatment: completed ID ply, nodes, greedy-leaf count, PV-root consecutive matches, `slowroll_stop` ∈ {`none`,`consecutive_pv`,`sure_win_out`,`deadline`}, fallback flag, legal-action boolean.
- **Legal-action check:** in-memory placement/kind vs `generate_plays`; never write plays.
- **Clock:** treatment wall **> 5250 ms** (5000 + **5%**) is an overrun integrity failure. Control T* 6 s SIM cap is current path, not that gate.
- **Total timed calls if complete:** **29 × 5 × 2 = 290**.

## Metrics (frozen)

**Integrity (all required; missing ≠ pass):**

1. **100%** selected actions legal (both arms, all 290).
2. Treatment returns a **legal** best-so-far/fallback on **every** R* and T* timed call (incomplete exact is allowed on T* / deadline; silence or illegal is not).
3. No treatment wall overrun beyond **5%** of 5000 ms.
4. **290/290** timed records if the screen completes.
5. **R\* only:** report exact **score-difference** agreement vs control exact (boolean per pair) and **regret** = control `score_diff` − treatment `score_diff` (side-to-move; 0 iff agreement). Control on R* must complete exact (`exact_solves==1`, not fallback); else screen **INVALID**.
6. **T\* only:** **no oracle, no strength inference.** Report wall, CPU/work, completed depth, slowroll stop, greedy leaves, nodes, fallback, legal action **descriptively**. Do not treat action disagreement with SIM as quality.

**Primary descriptive timing (not a promotion court):** within-cohort geometric mean of position-median treatment/control **wall** ratios (8 R* and 21 T* separately), with paired bootstrap **95% CI** (`B=10000`, `random.Random(0)`). Secondary: CPU, nodes, completed depth (T*). Zero/non-positive primary wall is API failure (stop). Secondary non-positive → `ratio_undefined=true`, per-arm medians only.

## Go / no-go (cannot promote a default or claim game strength)

**GO_FURTHER_DIAGNOSTIC** (local mechanism support **only**; still not keep/revert, not Macondo, not champion):

1. Integrity 1–6 hold on all timed calls.
2. On all **8** reference positions, every paired repeat has **regret = 0** (exact score-diff agreement) and both arms legal.
3. Treatment never exceeds the 5% clock tolerance.

**NO_CANDIDATE / INVALID** otherwise (any illegal action, missing fallback, overrun, incomplete control exact on R*, or any R* regret ≠ 0). Do not retune. Do not change research criteria after results.

A **GO_FURTHER_DIAGNOSTIC** result **does not**: enable a production default; raise `EXACT_ENDGAME_TILE_THRESHOLD`; enable bagless horizon; claim Moves/Sec, Win Rate, or spread; or substitute for paired engine court. **Any future production-promotion proposal requires a separate preregistration, fresh unused official seeds, and seeded Macondo validation** on a later authorized panel. This screen authorizes **none** of those.

## Artifacts (after a later implementation session; not this file)

- This preregistration (frozen first).
- Planned metrics-only UTF-8 JSONL: `session_checkpoints/2026-12-07-bag-empty-id-exact-profile.jsonl`
- Planned results MD: `session_checkpoints/2026-12-07-bag-empty-id-exact-profile.md`

JSONL may contain: record type, cohort, position_id, trace, turn_index, rack **sizes**, combined tiles, bag_count, arm, repeat_index, order, wall_ms, cpu_ms, nodes, completed_depth, greedy_leaves, slowroll_stop, pv_root_matches, complete/fallback, legal boolean, R* score-diff agreement/regret, aggregates. **Must not** contain racks, boards, moves, words, notation, winners, spreads, or M951 game scores.

## Source / input gaps (do not invent)

- Macondo elite **thread count** and **ParallelAlgoAuto** (root-move probe, LazySMP vs ABDADA) are **not** pinned as Mitsake behavior here; serial ID is an explicit under-approximation of production Macondo endgame wall.
- Exact greedy “best move” tie-breaks, stuck-fraction formula, and stack-budget interaction with Mitsake `StateStack` are **not** re-verified against a Macondo binary in this screen (no Macondo process). Conservation-inside-greedy is source-described; it is **not** a revival of M822’s bagless-horizon package.
- `endgamePliesFor` is an **estimate**, not a proof that `combined−1` is always sufficient or necessary under greedy leaves.
- Control T* SIM uses **6000 ms** rollout cap; treatment uses **5000 ms**. Walls are not compute-matched; do not infer strength from a faster or slower arm.
- Combined-14 positions may hit deadline + best-so-far; that is expected and **not** an exact-minimax claim.
- Opponent racks in reconstructed `Game` objects are **known** (public-view reconstruction), matching Macondo bag-empty exact, not hidden-info PEG.

## Stop rules

- Eligibility/schema/API failure: stop; preserve this prereg and partial JSONL/MD.
- Integrity failure: **INVALID** / no candidate; no retry, no extra repeats, no threshold change.
- No official seed use. No engine default change. No Macondo, pytest-as-court, `benchmark.py`, or paired keep/revert from this screen.

## Not in scope

Macondo executable, pytest/maturin as this court’s pass, `benchmark.py`, paired engine court, seed ledger, NWL23 transfer, default/champion change, retuning closed exact-search knobs, compact-key, clone/GIL, M-958/M-959 reuse, EX-246, enabling `bagless_horizon_endgame`.
