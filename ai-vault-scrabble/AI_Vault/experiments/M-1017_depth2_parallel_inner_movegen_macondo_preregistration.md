# M-1017 — external Macondo panel: M-1016 parallel inner movegen vs frozen baseline

**Status:** PREREGISTERED **before** any smoke game, official-seed lifecycle mutation, or strength analysis.

**Class:** external strength comparison of the **retained opt-in** M-1016 mechanism (`search_depth2_parallel_inner_movegen`) vs an identical control without that flag, on pinned Macondo v0.13.8 rung 12 `LEVEL5_PROBABILISTIC`. Authorized by M-1016 local screen **GATES_PASSED** (wall geo **0.6164**, parity **12/12**; CPU geo **1.6078** descriptive only). Not ladder re-clearance. No champion default change.

## Prior evidence (not reused for this verdict)

| Artifact | Role |
| --- | --- |
| M-1016 local screen | `GATES_PASSED` / retain opt-in on 12×64 serial spread court; fixtures 101710007–101710117; **not** Macondo strength |
| M-1008 panel | integrity-clean **v0.13.8** `macondo-level5-prob` workflow; **20301395–20301434** **CONSUMED** |
| M-1000/M-999 SIMMING blocks | integrity stops; **not** targeted |

## Question (frozen)

On Windows NWL23/WESPA, one worker each (root), matched **1200 ms** per-decision rollout ceiling, vs **macondo-level5-prob**, does the M-1016 treatment improve **paired cluster mean spread** vs the frozen baseline control by at least **+8** with two-sided 95% cluster Student-t **lower > 0**?

Secondary (report only): treatment absolute mean spread vs Macondo with cluster-aware 95% CI lower **> 0**.

Efficiency (report only, not pass/fail): Mitsake game-total decision wall (`full_decision_wall_ms_by_decision` sums) and **process-CPU** if present in JSON without post-hoc instrumentation; depth-2 cap-hit totals per arm.

## Arms (only difference: M-1016 flag)

| Knob | Control | Treatment |
| --- | --- | --- |
| `search_depth2_parallel_inner_movegen` | **false** | **true** |
| `rollout_depth` | **2** | **2** |
| `candidates` × `trials` | **12 × 64** | **12 × 64** |
| `candidate_pool` | `equity_score_union` | `equity_score_union` |
| `reply_eval` | `max_score` | `max_score` |
| `depth2_objective` | `spread` | `spread` |
| `depth2_inner_eval` | `score` (default) | `score` |
| `depth2_transition` | `legacy` | `legacy` |
| `depth2_rack_sampling` | `uniform` | `uniform` |
| `search_depth2_allocator` | `uniform` | `uniform` |
| `pair_trial_samples` / partial rack | **false** | **false** |
| Workers (root) | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) | same |

Champion production defaults **unchanged**. Inner parallel movegen uses **4** workers inside native inner trial movegen only (M-1016); does not change root worker env.

## Opponent pin (same court as M-1008)

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-level5-prob` |
| Bot code | `LEVEL5_PROBABILISTIC` |
| Macondo shell | `C:\GitHub\scrabble\.tools\macondo-v0.13.8\macondo.exe` SHA-256 `19ebb9088898d76bb34fa419949620e3c6ae23c718fca008905f46b8e3435330` |
| CGP helper | `C:\GitHub\scrabble\.tools\macondo-cgp-bot.exe` (built from `mitsake/cmd/macondo-cgp-bot`, module `github.com/domino14/macondo v0.13.8`, commit line `14c080b57608`) SHA-256 recorded at validate-only |
| NWL23.kwg | `…/data/lexica/gaddag/NWL23.kwg` SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | `…/data/lexica/gaddag/NWL23.klv2` SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| Native `.pyd` | loaded extension SHA-256 recorded at validate-only |
| `opponent_version` string | `v0.13.8+14c080b57608+NWL23.kwg+NWL23.klv2+cgp-bot+LEVEL5_PROBABILISTIC` |

Macondo per-turn ceiling: `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2`. Helper subprocess watchdog `MACONDO_CGP_BOT_TIMEOUT=180` (**not** thinking time).

## Matching and time accounting

- Host: Windows 10.0.26200 (session host).
- Lexicon: local NWL23 (`mitsake/lexicons/nwl23.txt` + Macondo kwg/klv2 above).
- Rules: WESPA / double-challenge (engine default).
- Mitsake: `--search-rollout-depth-ms-cap 1200`, `--search-rollout-depth 2`, `--search-warmup-native`.
- Thinking time: Mitsake `full_decision_wall_ms_by_decision` per game from SearchAgent diagnostics; Macondo helper BestPlay elapsed when collected. Whole-game panel wall also logged. **No** clipping of Macondo elapsed.
- Seat swaps: `--seat-swap-pairs` — games `2k` and `2k+1` share seed `base_seed + k`.

## Seeds

- **40** clusters → **80** games per arm; block **20301435–20301474** inclusive.
- `--base-seed 20301435 --games 80 --seat-swap-pairs`
- Both arms share the same 40 cluster seeds.
- Registry row `RESERVED_NOT_INVOKED` before any smoke; `INVOKED_RETIRED` immediately before first official arm; `CONSUMED` only after both arms complete and summary artifact succeeds.
- Smoke (nonofficial): seed **10170001** only; documented in closeout; never pooled with official clusters.

## Harness and exact commands (cwd `mitsake/`, interpreter `.venv\Scripts\python.exe`)

Plumbing: `scripts/ex043_macondo_panel.py` with `--search-depth2-parallel-inner-movegen` (treatment only). Runner: `M-1017_run_panel.py` (M-1008 pattern).

Validate-only (no games):

```text
.\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\M-1017_run_panel.py --validate-only
```

Smoke (one cluster / two games each arm):

```text
.\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\M-1017_run_panel.py --smoke
```

Official arms (sequential; after `INVOKED_RETIRED`; **one invocation per arm, no overwrite/retries**):

```text
.\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\M-1017_run_panel.py --arm control --invoke
.\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\M-1017_run_panel.py --arm treatment --invoke
.\.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\M-1017_paired_strength_analysis.py --control … --treatment … --out-prefix M-1017 --mark-consumed
```

Shared EX043 knobs (both arms): `--macondo-opponent macondo-level5-prob --macondo-dir ..\.tools\macondo-v0.13.8 --search-candidates 12 --search-trials 64 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidate-pool equity_score_union --search-reply-eval max_score --search-depth2-objective spread --search-warmup-native --overwrite`

Treatment adds: `--search-depth2-parallel-inner-movegen`.

## Integrity gates (stop before outcome analysis)

Fail closed and retire block (`INVOKED_RETIRED` if already invoked) if any:

1. Pin hash mismatch at validate-only re-check.
2. Wrong opponent, workers, lexicon, or search package vs table above.
3. Nonzero panel exit or missing `M-1017_{arm}_results.json` after arm.
4. Fewer than 80 legal complete games per arm or seed map ≠ `20301435 + index//2`.
5. Any game `truncated=true`, illegal move, or missing finite `spread_search` / score fields.
6. Nonempty Macondo `context_error` on any decision (level-5 court: zero tolerance).
7. Missing required wall/diagnostic numeric fields in `games_detail` used by analysis (`full_decision_wall_ms_by_decision`).

## Analysis freeze (one-shot after both arms pass integrity)

- Cluster index `k`: mean spread of the two seat-swapped games per arm.
- **Primary pass bar (treatment − control):** cluster-mean Δ ≥ **+8.0** and two-sided 95% Student-t CI on cluster means **lower > 0**.
- **Secondary report:** treatment absolute mean spread vs Macondo with cluster-aware 95% CI; note whether lower **> 0**.
- Also report: W/D/L per arm; paired cluster means of game-total Mitsake decision wall; sum of `depth2_cap_hits` per arm; process-CPU totals **if** present in JSON (else explicit **unavailable**).
- Missing required spread/wall metric → analysis exits nonzero.

## Decision rule

| Outcome | Action |
| --- | --- |
| Integrity fail | Stop; no strength inference; block stays `INVOKED_RETIRED`; closeout integrity stop |
| Primary pass | Support statement: M-1016 option **competitively stronger** vs control under this court only; still **no** default change |
| Primary fail | No competitive-support statement for Macondo; local M-1016 retain unchanged |
| Secondary absolute CI | Descriptive vs rung 12; not a new ladder clearance |

## Artifacts

| Path | Role |
| --- | --- |
| This file | preregistration |
| `M-1017_run_panel.py` | validate-only / smoke / invoke |
| `M-1017_paired_strength_analysis.py` | one-shot analysis |
| `M-1017_control_results.json` / `M-1017_treatment_results.json` | raw arms |
| `M-1017_analysis.json` / `.md` | metrics + CI |
| `M-1017_closeout.md` | verdict |
| `docs/plan/benchmark-seeds.md` row 20301435–20301474 | lifecycle |

No commit required for measurement-only route unless registered serious external hurdle met.