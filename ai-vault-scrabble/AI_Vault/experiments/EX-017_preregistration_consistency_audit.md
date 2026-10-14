# EX-017 preregistration consistency audit — 2026-10-13

Read-only audit for **EX017-revise**. No code, tests, profiles, or matches were run. Git HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`, dirty tree preserved.

## Issues and resolutions

| ID | Issue | Source evidence | Resolution in revised prereg | Remaining uncertainty |
| --- | --- | --- | --- | --- |
| R1 | `unseen` multiset and refill semantics underspecified | `game.py` 88–108: `unseen` = opponent rack + bag, keyed `"?"` for blanks; depth-1 `agents.py` 184–305 samples without removing from `unseen` and does not model root refill | New §C.1–C.2 stage table; explicit `unseen′` and simulated bag draws for ply-2 refill only | Depth-1 still omits root refill before `leave` (matches current code); depth-2 bag draws are simulation-only |
| R2 | Sampled tiles vs `unseen` | `_sample_tiles` / `sample_opponent_rack` draw without mutating `view.unseen`; `multiset_legal_sample` in `search_sampling.py` 91–100 | Spec: subtract sample from ephemeral copy before bag draws; never read real opponent rack | If `len(sampled) < opponent_rack_size` (legacy `_sample_tiles` when pool too small), trial is **invalid** → depth-1 fallback + counter |
| R3 | No-legal-reply behavior silent | `generate_plays_max_score` → `max_score=0` (`moves.py` 96, 123); `generate_plays` empty list; no pass in rollout | §C.3: **score-only pass approximation** (`reply_score=0`, board unchanged); no `consecutive_zeros`, no playout/six-zero settlement in rollout | Not tournament-accurate; labeled approximation |
| R4 | Cap mid-trial and partial depth-2 | Original §D allowed “finish current trial at depth-1 if partial” | §D: partial depth-2 **discarded**; same trial recomputed with depth-1 only; never mix partial depth-2 into means | — |
| R5 | Cap not defined as monotonic per-`choose()` soft wall | `SearchAgent.choose` already uses `time.perf_counter()` (`agents.py` 130, 222) | §D: cap measured from `choose()` entry through rollout loop; sync move-gen may overrun; record actual elapsed | Hard real-time not guaranteed |
| R6 | Candidate-order bias under global cap | Loop order `(candidate, trial)` (`agents.py` 184–215) | §D: evaluation order **`(trial_index, candidate)`** when depth-2 enabled; documented residual bias if cap hits mid-trial-index | Fairer than equity-order-first; still not perfectly balanced if cap hits inside one trial’s work |
| R7 | Profile gate “≤72 gens” ambiguous | Session-18 native opening: **24** `opponent_reply_generations` per decision (`profile_search_three_positions_2026-10-13_session18_native.json`); EX-016 table **72** = 3 fixtures × 24 | §G: per-**decision** counts; control **24** `opponent_reply_max_score` calls; separate counters for full `generate_plays` on reply and counter plies | Exact treatment totals depend on cap hit rate (reported, not fixed at 72) |
| R8 | Move-gen call budget unjustified | Depth-1: 1 root `generate_plays` + 6×4 `generate_plays_max_score` (`agents.py` 150, 295) | §G derives **1 + candidates×trials** max_score calls for control; depth-2 full trial adds up to **2×candidates×trials** `generate_plays` (reply + counter), replacing max_score on those trials | Opponent reply step requires full plays for board update, not `max_score` alone |
| R9 | `leave₂` rack state unclear | Depth-1 `leave` from post-root rack letters only (`agents.py` 304) | §C.4: `leave₂` from **simulated our rack after root refill and counter placements**; root leave **not** in `trial₂` | Shallow heuristic; not minimax |
| R10 | Opponent tie-break vs `GreedyAgent` | `GreedyAgent` uses `(score, leave, tie_key)` (`agents.py` 59–65); prereg had `(score, tie_key)` | §C.2 keeps preregistered `(score, tie_key)` for simulated opponent/counter; labeled **approximation** vs heuristic seat | — |
| R11 | Match runtime vs 1200 s ceiling | EX-016 combined **951.68 s** depth-1 only; naive ×2.05 profile ratio → **~1950 s** | §K: require pre-match **runtime estimate** from treatment profile + EX-016 baseline; if estimate >1200 s, revise cap or ceiling **before** match | Point estimate not computed without treatment profile run |
| R12 | Statistical reporting thin | `benchmark.summarize` normal 1.96 CI (`benchmark.py` 57) | §J expanded: all 40 paired diffs, pairing keys, W/D/L, wall times, depth-2 counters | — |
| R13 | EX-016 “72 reply gens” wording in §A | EX-016 results §Profile | §A footnote: 72 = aggregate over three profile decisions | — |

## Source files inspected

- `scrabble_engine/agents.py`, `game.py`, `moves.py`, `search_stats.py`, `search_sampling.py`, `evaluate.py`, `endgame.py`, `tiles.py`, `benchmark.py`
- `scripts/profile_search_three_positions.py`
- `AI_Vault/experiments/profile_search_three_positions_2026-10-13_session18_native.json`
- `AI_Vault/experiments/EX-016_isolated_crn_results.md`
- `AI_Vault/SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`
- Prior `EX-017_depth2_bounded_rollout_preregistration.md`

## Gate outcome

Preregistration revised for **review_ready** (implementation and profile still **not** authorized until human accepts audit + implements).
