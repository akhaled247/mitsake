# M-998 — opt-in depth-2 inner `score_exch` local screen (prospective external panel)

**Status:** PREREGISTERED 2026-12-12 **before** any M-998 local decision, implementation wiring for this court, Macondo game, or official-seed reservation. Documentation registration only at route open; no engine edits at registration time.

## Relationship to prior routes (not a post-result rewrite)

| Prior route | Disposition | Reuse policy |
| --- | --- | --- |
| **M-969** | **INTEGRITY STOP** before any strength result; `M-969_results.json` absent | Official block **20299875–20299974** is permanently **INVOKED_RETIRED**; **never** reuse those seeds or treat M-969 as a measured FAIL/PASS. Candidate source existed in worktree `C:\GitHub\scrabble-wt-m969-score-exch`; that attempt is closed on integrity, not competitive evidence. |
| **M-968** | Strength court **FAIL** (spread gates; wall pass) | Seeds **20299775–20299874** **INVOKED_RETIRED**; `inner_eval=score` baseline for external arm, not retuned here. |
| **M-997** | Local depth-1 `imm_backup` screen **NO ADVANCE / SCOPED REVERT** | Do **not** retune M-997 fixture cohort **9971xxxx**; depth-2 `imm_backup` machinery may remain in tree but is **out of scope** for M-998. |
| **M-996** | Macondo more-trials screen **NO ADVANCE** | Block **20301075–20301094** **CONSUMED**; do not reuse for M-998. |

**M-998** is a **new prospective route** after M-997 failure: same *mechanism family* as the aborted M-969 integrity stop, but a **distinct experiment ID**, **fresh local fixture cohort**, **prospective local gates**, and a **separately specified** official block **planned but unreserved** until local gates pass.

## Mechanism (selected)

**Treatment:** opt-in Rust depth-2 `depth2_inner_eval='score_exch'`: at inner-ply reply selection, allow **simulation exchanges** when keep-leave **strictly** beats the selected **max-score play** static equity and **bag ≥ 7**.

**Control:** same depth-2 court with `depth2_inner_eval='score'` (existing production inner path for this comparison).

**Source references (implementation already exists from M-969 worktree; not re-derived from M-969 outcomes):**

- `mitsake/scrabble_native/src/search.rs` — `prefer_inner_exchange` and inner reply call sites
- `mitsake/scrabble_engine/agents.py` — SearchAgent allow-list for `score_exch`
- `mitsake/scripts/ex043_macondo_panel.py` — panel CLI `--search-depth2-inner-eval` choice `score_exch`

**Default:** champion remains unchanged (`depth2_inner_eval="score"` off unless explicitly set). **No** champion promotion or default change from this route.

## Pre-registration collision scan

Exact-ID grep across `docs/plan/benchmark-seeds.md`, `RESEARCH_LOG.md`, `TASK.md`, and `AI_Vault/` **before** this registration:

- **No hits** for local fixture seeds **99810007, 99810017, 99810027, 99810037, 99810047, 99810057, 99810067, 99810077, 99810087, 99810097, 99810107, 99810117**.
- **No hits** for planned external block **20301095–20301194**.

Fixture seeds **9981xxxx** are **local diagnostics only**; they are **not** entered into `docs/plan/benchmark-seeds.md` at registration. Official block **20301095–20301194** remains **unreserved** until all local gates pass and a **recursive collision audit** is repeated immediately before any future match reservation.

## Local diagnostic court (phase 1 — no Macondo, no official seeds)

**Cohort:** **12** freshly generated greedy midbag decision positions from fixture seeds above; **bags ≥ 7** at the decision under test.

**Frozen search package (both arms except inner eval):**

| Knob | Value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | **2** |
| `total_decision_deadline_ms` | **5000** (matched ceiling) |
| `rollout_depth_ms_cap` | **5000** |
| Candidates × trials | **12 × 8** |
| `candidate_pool` | `equity_score_union` |
| `reply_eval` | `max_score` |
| Objective | spread (existing court default for this comparison) |
| Workers | **1** |
| Inner eval | **control:** `score` · **treatment:** `score_exch` |

**Pairing:** per position, control and treatment share the **same** board, rack, fixed search seed, source/build/worktree identity, and all non-inner knobs. **Only** `depth2_inner_eval` differs.

**Record per position:** actual inner-exchange activation (treatment), root move identity, legality, full root-decision wall time both arms.

**No** Macondo game, helper call, or official seed at this stage.

### Prospective local gates (phase 1)

Any **correctness**, **cost**, or **effect** gate fail → **NO ADVANCE**; scoped revert of cycle-owned M-998 hunks if applicable; **no** official seed reservation.

**Correctness**

1. Focused Rust inner-exchange tests and relevant pytest surfaces **pass** after wiring for this court.
2. On **bag &lt; 7** fixtures (dedicated parity positions, not necessarily the 12-midbag cohort): treatment and control show **exact** paired parity (move identity and trial structure).

**Effect (local; not Macondo strength)**

3. Inner-exchange mechanism **activates** on **≥ 6 / 12** midbag positions (treatment).
4. Root chosen action **differs** on **≥ 3 / 12** positions (treatment vs control).

**Cost (root-decision wall)**

5. Geometric-mean paired treatment/control root-decision wall ratio **≤ 1.15** across the 12 positions.
6. Worst single-position ratio **≤ 1.5**.

**Disposition:** all local gates pass → retain opt-in candidate for **phase 2** external panel **only** under the criteria below, after route-required checks in `CONSTRAINTS.md` and fresh official seed reservation with repeated collision audit. Any gate fail → **NO ADVANCE**; do not reserve **20301095–20301194**.

## Prospective external panel (phase 2 — criteria fixed now; seeds not reserved yet)

**Invoke only if** phase 1 local gates pass. Reserve block **20301095–20301194** in `docs/plan/benchmark-seeds.md` **immediately before** the first match arm (not at M-998 registration).

| Item | Frozen value |
| --- | --- |
| Official seeds | **20301095–20301194** (100 clusters; **planned, unreserved**) |
| Games | **Two** seat-swapped games per arm per cluster; shared seeds across control/treatment |
| Control | Frozen baseline **`depth2_inner_eval=score`** (same 12×8 `equity_score_union` depth-2 package as M-968 family) |
| Treatment | **`depth2_inner_eval=score_exch`** (same non-inner knobs as control) |
| Opponent | Pinned Macondo **v0.13.9** `SIMMING_BOT` / NWL23 / WESPA on same hardware |
| Workers | **1** each side |
| Ceilings | Matched **5000 ms** per-decision |

**Report:** paired cluster spread delta with two-sided **95% Student-t** CI; explicit final-score W-D-L / match points; actual whole-game decision wall accounting.

**Advance strength finding only if:** mean paired spread delta **≥ +8**, CI **lower bound &gt; 0**, and mean paired match points **&gt; 0**. **No** champion promotion or production default from this route alone.

## Limitations

- Twelve local midbag positions are a **development screen**, not independent Macondo confirmation.
- M-969 integrity stop provides **no** strength or efficiency posterior for `score_exch`.
- M-968 **FAIL** on `score` does not justify changing M-998 gates after seeing local outcomes.
- Planned official block is **not** reserved until local success and a repeated collision audit.

## Artifacts (planned)

- Local profile JSON/MD: `AI_Vault/experiments/M-998_*` after phase 1 execution.
- External panel artifacts only after phase 2 reservation and invocation under a separate launch record.