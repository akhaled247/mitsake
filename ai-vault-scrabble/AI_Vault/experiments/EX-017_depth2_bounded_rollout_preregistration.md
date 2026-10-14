# EX-017 — Bounded depth-2 rollout (HY-016)

Status: **profile gate failed** 2026-10-13. Opt-in code exists. Native three-fixture wall ratio **3.878 > 2.05**. Point runtime estimate **~2448 s > 1200 s**. **No match.** Defaults unchanged. See `EX-017_depth2_bounded_rollout_profile.md` and `EX-017_depth2_bounded_rollout_results.md`. Thresholds in §G–L were not revised after the profile.

**Gates (explicit):** `pair_trial_samples=False`, `isolated_trial_sampling=False` on both arms. Production defaults unchanged. **No 40-game match** until profile gate (§G) and runtime estimate gate (§K) pass.

## A. EX-016 discrepancy audit (evidence for HY-016 design)

Facts only; EX-016 is not a strength win.

| Issue | Prereg / prior claim | Observed (EX-016 results + artifacts) | Impact on inference |
| --- | --- | --- | --- |
| Runtime ceiling | Combined match wall ≤ **700 s** | **951.68 s** combined | Run **invalid** on preregistered runtime gate |
| Control baseline | Isolated control as fair CRN control | Isolated control mean spread **+1.60** vs legacy EX-014/015 **−30.95** | Isolated sampling ≠ legacy control |
| EX-015 confound | Paired racks across candidates | Legacy CRN desynced game RNG; **40/40** games Δ≠0 | EX-015 positive mean not CRN evidence |
| Mechanism vs match | CRN → spread gain | Probe: fewer unique choices; match paired Δ **−2.25**, CI includes 0 | Variance reduction ≠ strength |
| Compute profile | CRN “≤5% wall” | Reply gens **equal** per decision; EX-016 table **72** = **3 profile fixtures × 24** gens/decision | HY-016 must add **second-ply** work, not resampling |
| Search audit caution | §12 B.3: depth/trials not next on EX-013 alone | EX-014 **1/40**, EX-013 **3/40** | Depth-2 is a **new** hypothesis with cap + invalid-run rules |

**Conclusion:** Add **bounded second-ply** generation on **legacy** depth-1 semantics, **per-decision ms cap**, no CRN/isolated/utility change.

## B. Hypothesis (HY-016)

With equity top-`k`, `rollout_utility="legacy"`, `reply_eval=max_score`, `exact_endgame=True`, one **our-side** maximizing play after the opponent’s maximizing reply—within `rollout_depth_ms_cap` per `choose()`—improves paired spread vs `HeuristicAgent` by at least **+8** over **40** games, 95% CI lower **> 0**, and passes profile wall-ratio and runtime gates.

Not EX-016, EX-015, or EX-014 `root_playout_spread`.

## C. Hidden information, tile accounting, and depth definitions

Aligned with `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md` §3–4 and source as of HEAD `5365d37c`.

### C.0 Representation (blanks and duplicates)

- `PublicView.unseen` is a `Counter` over **face keys**: `"A"…"Z"` and `"?"` for blanks (`game.py` 92–96).
- `view.rack` is `tuple[Tile, ...]`; blanks are `Tile` with `is_blank=True`, letter `"?"`.
- Sampling builds a pool of keys, shuffles, takes `opponent_rack_size` keys, maps `"?"` → blank `Tile` (`agents.py` 322–334; `search_sampling.py` 45–62).
- Duplicate letters are independent multiset entries in `unseen` and in pools.
- The **true** opponent rack is never read; only `sampled` drives the simulated opponent.

**Invariants (real position, before simulation):**

```text
sum(view.unseen.values()) == view.bag_count + view.opponent_rack_size
len(view.rack) <= RACK_SIZE (7)
```

Tile conservation for the full game is enforced in `Game.apply` (`game.py` 82–86, 121); rollout simulation uses **copies** and does not call `Game.apply` for plies 1–2.

### C.1 Stage table (one root candidate, one trial)

Let `move` be a root **play**, `after` = board with root placements (`agents.py` 185–187). Let `sampled` be drawn from `view.unseen` (legacy `SearchAgent.rng`, no CRN/isolated).

| Stage | Board | Our real rack (view) | Simulated our rack | Opponent (simulated) | Bag / `unseen` bookkeeping |
| --- | --- | --- | --- | --- | --- |
| **1. Before root move** | `view.board` | `view.rack` | — | Hidden; size `opponent_rack_size` | `view.unseen` = opponent + bag |
| **2. After root on board (no refill in depth-1 leave)** | `after` | unchanged in `view` | `rack₁ = tiles left from view.rack after placements` | Still hidden; sample not yet drawn for depth-1 semantics | `view.unseen` unchanged in code today |
| **3. After drawing `sampled`** | `after` | unchanged | `rack₁` | Rack = `sampled` (simulation only) | Ephemeral `U ← view.unseen`; subtract multiset(`sampled`) → **only bag tiles remain in `U`** |
| **4. After simulated opponent reply** | `after_opp` | unchanged | `rack₁` (unchanged by opponent turn) | Tiles used by reply removed from sim rack; optional **opponent sim refill** from `U` (see below) | Remove draws from `U`; tiles on board are not in `U` |
| **5. After our ply-2 refill (depth-2 only)** | `after_opp` | unchanged | `rack₂ = rack₁` plus draws from `U` to `min(RACK_SIZE, len(rack₁)+bag_remaining)` | As after step 4 | Further removes from `U` |

**Depth-1 control (current code path):** Stages 1–2 for board; stage 3 sample used only as rack argument to `generate_plays_max_score(after, sampled, …)` (`agents.py` 294–305). **No** removal from `view.unseen`, **no** root refill, **no** opponent tile consumption, **no** ply-2.

**Depth-2 treatment:** Stages 3–5 plus opponent reply application (§C.2). Sampling **must** use an ephemeral copy: subtract `sampled` from `U` before any bag draw. Do not mutate `view.unseen`.

**Root refill modeling (approximation):** Real `Game._play` refills the mover immediately (`game.py` 159). Depth-1 `leave` uses **post-root tiles without refill** (`agents.py` 304)—existing shallow model. Depth-2 **does** model refill when building `rack₂` for the counter: after computing `rack₁`, if `view.bag_count > 0`, draw `need = min(RACK_SIZE - len(rack₁), tiles_remaining_in_U)` uniformly without replacement from `U` using the same `SearchAgent.rng` stream as the sample (after sample draws for that trial).

**Opponent sim refill (approximation):** After applying the simulated opponent **play**, if the sim opponent rack has fewer than `RACK_SIZE` tiles and `U` is non-empty, draw `min(RACK_SIZE - len(sim_opp_rack), sum(U))` from `U` with the same RNG stream. Exchanges and passes are **not** simulated (§C.3).

**Empty bag:** If `U` is empty, refill steps draw nothing. `rack₂` may be shorter than 7.

**Illegal sample:** If `multiset_legal_sample(view.unseen, sampled)` is false, or `len(sampled) != opponent_rack_size`, treat the trial as **depth-1 fallback only** (§D), increment `depth2_trials_fallback_depth1`, do not apply depth-2 board logic.

### C.2 Opponent and counter move selection (depth-2)

Among `generate_plays(board, rack, lexicon)` (plays only—no pass/exchange):

- **Opponent on `after` with sim rack `sampled`:** maximize `(move.score, tie_key(move))` lexicographically descending (same `tie_key` as root, `evaluate.py` 102–110).
- Apply chosen placements to copy `after` → `after_opp`. `reply_score` = chosen `move.score` (or **0** if no play—§C.3).
- **Our counter on `after_opp` with `rack₂`:** same key; `counter_score` = chosen score or **0**.

**Approximation:** Tie-break is **not** `GreedyAgent`’s `(score, leave_value, tie_key)` (`agents.py` 59–65).

### C.3 No-legal-reply and terminal behavior (rollout scope)

Rollout simulation is **not** a full `Game` turn sequence.

| Situation | Modeled behavior | Label |
| --- | --- | --- |
| Opponent has no legal **play** | `reply_score = 0`; board stays `after`; sim opponent rack unchanged | **Pass-equivalent score approximation** (not a `pass` move, no turn flip) |
| We have no legal play on ply 2 | `counter_score = 0`; `leave₂ = leave_value(rack₂)` | Same class of approximation |
| Opponent reply empties sim rack | No playout bonus, no rack settlement (`game.py` 203–215 **not** invoked) | **Terminal settlement omitted** |
| Bag empty during refill | Draw 0 tiles | Matches `_draw` partial fill (`game.py` 226–231) |
| Six consecutive scoreless turns | **Not tracked** | Real rule exists (`game.py` 186–187); **out of scope** |
| `generate_plays` empty at root | Unchanged: `_fallback_exchange` / pass (`agents.py` 153–157) | Outside rollout |

Game-ending conditions inside a trial do **not** truncate the match or adjust `trial₂` beyond the scores and leaves defined below.

### C.4 Depth-1 control

Per candidate, per trial (`agents.py` 184–305):

1. Sample `sampled` from `view.unseen` via `SearchAgent.rng`.
2. `reply_score = generate_plays_max_score(after, sampled, lexicon).max_score`.
3. `trial₁ = move.score − reply_score + leave_value(remaining_letters(view.rack, move.placements))`.
4. Candidate score = mean of `trials` (4). Argmax mean with strict `>`.

### C.5 Depth-2 treatment trial value

Steps 1–2 as control, then when cap allows **full** depth-2 for that trial (§D):

3. Select and apply opponent play (§C.2); update `U` and sim racks per §C.1.
4. Build `rack₂` (§C.1 stage 5).
5. Select counter; compute `leave₂ = leave_value(remaining_letters(rack₂, counter_placements))` if a play exists, else `leave_value(rack₂)`.
6.

```text
trial₂ = move.score − reply_score + counter_score + leave₂
```

**No double-count:** `trial₂` uses **only** `leave₂` on the simulated post-counter rack. It does **not** add depth-1 `leave` on `rack₁`. `move.score` is the root immediate score only.

**Interpretation:** Shallow heuristic one-ply reply plus one-ply counter; **not** consistent terminal minimax or proof of general search improvement.

**Exact endgame:** Unchanged. `public_view_exact_eligible(view)` → `solve_exact` before rollout (`agents.py` 133–146). Depth-2 does not run inside the solver window.

## D. Bounding policy (`rollout_depth_ms_cap = 2500`)

### D.1 Clock and scope

- **Parameter:** `rollout_depth_ms_cap = 2500` milliseconds.
- **Measurement:** Monotonic clock (`time.perf_counter()`), from the start of `SearchAgent.choose()` through the end of the rollout loop (before returning the move). Same entry point as `stats.wall_seconds` today (`agents.py` 130, 222).
- **Soft cap:** A single synchronous `generate_plays` / `generate_plays_max_score` call **cannot** be interrupted. The cap is checked **between** trials (and between major steps if implementation splits them). **Recorded** elapsed may exceed 2500 ms; do not claim hard real-time guarantees.
- **Control arm:** Ignores cap (depth-1 only).

### D.2 Depth-2 completeness and fallback

A depth-2 trial is **complete** only if steps §C.5 (opponent apply, refill, counter, `leave₂`) all finish **before** the cap is observed at the next check point.

If the cap is observed **during** depth-2 work on trial `(c, t)`:

1. **Discard** any partial depth-2 utility for that trial.
2. Re-evaluate **the same** trial with the **depth-1** formula (§C.4) only.
3. Increment `depth2_trials_fallback_depth1`.
4. Set `depth2_cap_hit = true` for this decision (sticky for remaining trials).
5. All **subsequent** trials use **depth-1 only** (no partial depth-2).

**Never** average a partially computed depth-2 value. **Never** compare candidates using different depth formulas without documenting fallback counts.

**Exceptions:** If depth-2 code raises, treat as cap violation for that trial: depth-1 fallback, log once, continue (deterministic: no retry at depth-2 in the same `choose()`).

### D.3 Evaluation order (cap fairness)

Default production loop is `(candidate, trial_index)` (`agents.py` 184–215), which biases depth-2 toward high-equity candidates when the cap binds.

**Required for treatment:** Loop **`(trial_index, candidate)`** over ranked candidates when `rollout_depth >= 2`, so each trial index is depth-2 across all candidates before advancing trial index—subject to cap. Control may keep existing order (depth-1 only).

**Residual limitation:** If the cap hits mid-trial-index, candidates later in equity order within that index may still differ in completion; report per-candidate `depth2_trials_full` in stats export if feasible, else aggregate counters only.

### D.4 Recorded fields (per `choose()`, `SearchStats` or successor)

| Field | Meaning |
| --- | --- |
| `rollout_elapsed_ms` | Wall ms for this decision (actual, may exceed cap) |
| `depth2_cap_hit` | bool |
| `depth2_trials_full` | Trials completed at depth-2 |
| `depth2_trials_fallback_depth1` | Trials forced to depth-1 (cap, illegal sample, or post-cap) |
| `root_generations` | `generate_plays` at root (expect 1 when plays exist) |
| `opponent_reply_max_score_calls` | `generate_plays_max_score` (depth-1 path) |
| `opponent_reply_play_generations` | Full `generate_plays` for simulated opponent reply |
| `our_counter_generations` | Full `generate_plays` for ply 2 |

### D.5 Profile inputs (on disk, depth-1 only)

| Artifact | Σ wall (3 fixtures, native, 6×4) | Notes |
| --- | --- | --- |
| `profile_search_three_positions_2026-10-13_session18_native.json` | **2.65 s** | Opening **24** reply max_score calls/decision |
| `profile_EX-016_isolated_control_2026-10-13_native.json` | **2.03 s** | Not used in EX-017 arms |

| Parameter | Value | Rationale |
| --- | --- | --- |
| `rollout_depth_ms_cap` | **2500** ms | Opening depth-1 wall **2234 ms** × ~1.12 |
| `rollout_depth` | **2** (treatment) | One extra our ply |
| `candidates` / `trials` | **6** / **4** | EX-014–016 protocol |

## E. Arms

| Arm | `rollout_depth` | `rollout_utility` | `pair_trial_samples` | `isolated_trial_sampling` |
| --- | --- | --- | --- | --- |
| Control | 1 | `legacy` | `False` | `False` |
| Treatment | 2 (bounded) | `legacy` | `False` | `False` |

Other fields: `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval=max_score`.

## F. Evaluation opponent and match protocol

- Opponent: `HeuristicAgent` (EX-013–016).
- **40** paired games, seed base `20261010`, alternate start.
- `SCRABBLE_NATIVE=1` primary backend.
- JSON (unique names):
  - `EX-017_search_vs_heuristic_depth1_control_2026-10-13.json`
  - `EX-017_search_vs_heuristic_depth2_treatment_2026-10-13.json`
- Record `git_head`, `agents.py` SHA-256, snapshot `research_snapshot_EX-017_*`.

## G. Profile gate (pre-match, after implementation)

Run `scripts/profile_search_three_positions.py` (or successor) on **both** arms, **Python and native**, **identical** fixtures, seeds, `candidates=6`, `trials=4`, `SCRABBLE_NATIVE` pairing, and native backend for the primary gate.

**Per decision** (each `choose()`), not summed over three fixtures:

1. **Control:** `opponent_reply_max_score_calls == candidates × trials` (**24**). `root_generations == 1` when root plays exist. `opponent_reply_play_generations == 0`, `our_counter_generations == 0`, `depth2_trials_full == 0`.
2. **Treatment:** `depth2_trials_full + depth2_trials_fallback_depth1 == candidates × trials` (**24**). When cap does not bind on a fixture, expect `opponent_reply_play_generations == depth2_trials_full` and `our_counter_generations == depth2_trials_full` (each full depth-2 trial uses one full reply gen and one counter gen). When cap binds, report **observed** counts and fallback fraction per fixture—**no fixed upper bound of 72** (that number was 3×24 aggregate in EX-016 tables).
3. **Wall ratio:** Native Σ wall (three fixtures) treatment / control ≤ **2.05**.
4. **Cap telemetry:** `depth2_cap_hit` rate and `depth2_trials_fallback_depth1` / fixture on opening.
5. **Runtime estimate for full match (required):** Using treatment profile Σ wall vs control on the three fixtures, EX-016 per-arm wall (**~502 s / ~450 s** control/treatment depth-1), and documented assumptions about search-decision share of match time, produce a **point estimate** of combined control+treatment wall for 40 games. **If estimate > 1200 s**, revise `rollout_depth_ms_cap` and/or §K ceiling in this document **before** any match (do not quietly relax §K).

Record in `EX-017_depth2_bounded_rollout_profile.md` (written at profile time).

**Match unauthorized** until profile + runtime estimate gates are recorded.

## H. Primary metric

Paired spread delta **treatment − control** on `spread_a` (search seat pairing as EX-014). Positive ⇒ treatment wins more spread.

## I. Secondary metrics

W/D/L, score rate, per-arm wall seconds, profile wall ratio, games with Δ≠0, aggregated `depth2_*` and generation counters from match logs if exported.

## J. Statistical analysis and reporting

Unchanged adoption thresholds (§L). **No post-hoc** changes to metrics, thresholds, seeds, or exclusions. Runs failing §K or §M stay **invalid**, not strength evidence.

**Paired analysis:** Normal approximation as `benchmark.summarize` (`mean ± 1.96 × SE`, sample SD with `n−1`).

**Required in results artifact or companion markdown:**

- All **40** paired differences (`spread_a_treatment − spread_a_control`) and **pairing keys** (`pairing_key` / game seed convention from `match_eval`).
- Mean, sample SD, SE, 95% CI of paired differences.
- W/D/L per arm, per-arm wall seconds, wall ratio.
- `depth2_trials_full`, `depth2_trials_fallback_depth1`, `depth2_cap_hit` aggregates when exported.

## K. Runtime ceiling (match)

Combined wall both arms ≤ **1200 s** on the machine that runs the match. If exceeded → **invalid** (do not reinterpret strength).

Rationale: EX-016 depth-1 already exceeded an older 700 s gate at **951.68 s** combined; 1200 s is headroom only if the §G estimate supports it. **Naive** scaling `951.68 × 2.05 ≈ 1950 s** assumes every move pays full profile wall ratio—**conservative upper bound**, likely above realized match time because heuristic turns are cheap and cap forces depth-1. **Authorization requires** the §G estimate; if point estimate exceeds 1200 s, preregister a revised cap or ceiling before playing.

## L. Adoption threshold

Adopt bounded depth-2 as **opt-in** only if **all** hold:

1. Paired mean Δ ≥ **8**
2. 95% CI lower **> 0**
3. Native profile wall ratio (§G) ≤ **2.05**
4. Full pytest Python + native exit **0**
5. Combined match wall ≤ **1200 s**
6. §G runtime estimate documented and not blocking (if estimate > 1200 s, ceiling revised in prereg before match counts)

Otherwise keep depth-1 and `rollout_utility="legacy"` (D-016).

## M. Invalid-run conditions

Overwrite EX-014–016 JSON; either arm with `pair_trial_samples` or `isolated_trial_sampling` true; `rollout_utility` ≠ `legacy`; `reply_eval` ≠ `max_score`; pytest failure; profile wall ratio > 2.05; combined match wall > 1200 s without prior ceiling revision; config/hash mismatch vs this prereg; match run without §G profile + runtime estimate.

## N. Implementation sketch (not authorized by this revision)

- Opt-in flags, e.g. `--search-rollout-depth 2`, `--search-rollout-depth-ms-cap 2500`.
- Helper: best play by `(score, tie_key)` for simulation board updates.
- Tests: depth-2 trial on tiny lexicon; cap → depth-1; depth=1 bit-identical to current; illegal sample → fallback; tile conservation on `U` across draw steps.

## O. Relation to search-objective audit

Extends opponent immediate score and adds our immediate score one ply later; still no opponent leave, exposure, or terminal settlement in rollout (audit matrix §6). New hypothesis with compute bounds—not “more trials” on EX-013 utility swap (§12 B.3).
