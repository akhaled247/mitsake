# EX-019 — Depth-2 strength vs heuristic (HY-016)

Preregistered 2026-10-13 session 23, **before** any EX-019 match JSON. Mechanism is EX-018 / D-020 (`generate_plays_best` on simulated reply and counter). This id measures spread only. It does not rerun EX-017 and does not claim strength under EX-018.

## Identity at preregistration

- HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`, dirty tree. Do not reset.
- `scrabble_engine/agents.py` SHA-256 `bef261e9c766868bfaddbfa3d325544ecffae4a4946ab89bda4eba03ad64f46b` — **same** as all four `profile_EX-018_depth*_2026-10-13_{python,native}.json` files.
- Baseline snapshot `research_snapshot_EX-017_pre_impl_2026-10-13/` stays untouched.
- Defaults stay `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`.

## Hypothesis (HY-016)

With equity top-6, 4 trials, `rollout_utility=legacy`, `reply_eval=max_score`, `exact_endgame=True`, one our-side maximizing play after the opponent’s maximizing reply, inside `rollout_depth_ms_cap=2500` ms per `choose()`, improves paired spread vs `HeuristicAgent` by at least **+8** over **40** games, 95% CI lower bound **> 0**, and the match stays inside the runtime ceiling.

Utility on a full depth-2 trial: `move.score − reply_score + counter_score + leave₂`. Cap fallback is the depth-1 legacy value for that trial. Hidden racks stay hidden. No CRN. No isolated sampling.

## Arms

Both: search (A) vs heuristic (B), ENABLE, `wespa_double`, seed base **20261010**, 40 games, candidates **6**, trials **4**, exact endgame **on**, `SCRABBLE_NATIVE=1`. A starts on even indexes. Do not pass `--search-pair-trial-samples`, `--search-isolated-trial-sampling`, `--no-exact-endgame`, or a non-`legacy` rollout utility.

| Arm | Flag |
| --- | --- |
| Control | `--search-rollout-depth 1` |
| Treatment | `--search-rollout-depth 2 --search-rollout-depth-ms-cap 2500` |

Artifacts (refuse overwrite):

- `EX-019_search_vs_heuristic_depth1_control_2026-10-13.json`
- `EX-019_search_vs_heuristic_depth2_treatment_2026-10-13.json`

Do not overwrite EX-014–EX-018 JSON.

## Profile gate (cited, not re-run)

`agents.py` hash matches the EX-018 profile run. Cite [EX-018_best_play_profile.md](EX-018_best_play_profile.md):

- Native Σ treatment / Σ control = 4.386 / 4.279 = **1.025** ≤ **2.05**.
- Runtime point estimate **~1016 s** ≤ **1200 s** (anchor 501.83 s × 1.025 + 501.83 s).
- Opening treatment may cap (EX-018: 8 full / 16 fallback). That fraction is **not** an invalid-run condition.

Re-profile on this tree only if `agents.py` SHA-256 changes before the match. If a re-profile ratio exceeds 2.05 or the estimate exceeds 1200 s, **do not match**.

## Primary metric

Paired Δ = `spread_a(treatment) − spread_a(control)` on matching `pairing_key`. Positive means the depth-2 search seat gained spread versus the same heuristic pairing.

## Adoption (all required)

1. Paired mean Δ ≥ **8**
2. 95% CI lower bound **> 0** (normal approximation: mean ± 1.96 × SE, sample SD with n−1)
3. Cited or fresh native profile wall ratio ≤ **2.05**
4. `python -m pytest -q --tb=line` exit 0, and the same with `SCRABBLE_NATIVE=1`
5. Combined match wall (sum of both arms’ `total_wall_seconds`) ≤ **1200 s**
6. 40 complete pairs, pairing keys agree, both arms `movegen_backend=native`, `search_rollout_utility=legacy`, `search_reply_eval=max_score`, pair/isolated flags false, no truncation

On success: opt-in candidate only. Production default stays depth 1 unless a later decision says otherwise.

Otherwise: no adoption. Do not change the +8 bar, the CI rule, 2.05, or 1200 s after seeing results.

## Invalid

Any of: pytest failure; hash drift without a passing re-profile; profile ratio > 2.05; estimate > 1200 s and a match anyway; combined wall > 1200 s; wrong utility, reply model, or sampling flags; overwrite of prior experiment JSON; config/hash mismatch versus this file. Invalid runs are not strength evidence.

## Non-goals

Default-on depth-2. HY-020. Leave retune. Challenge mode. CSW24. Commit or push.
