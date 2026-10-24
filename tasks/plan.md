# Implementation plan: NWL23 ladder — simming rungs + elite exit

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Active phase:** *(none — **S-ENGINE-CORE-V2** **DONE** 2026-10-23)*  
**Last phase:** **`S-ENGINE-CORE-V2`** (M-110–M-117) — general strength + throughput; simming = regression only  
**Prior phase:** **`S-RUNG13-EXPLOIT-CLOSEOUT`** **DONE** (M-100–M-105); explore **M-90–M-99** complete  
**Status:** rung 12 **CLEARED**; rung 13 **BLOCKED** (EX-182 lead **+15.3** ambiguous; EX-189 **+19.4** ambiguous); **M-20+** deferred  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`tasks/todo.md`](todo.md)  
**Specs:** [`docs/spec/SPEC-engine-core-v2.md`](../docs/spec/SPEC-engine-core-v2.md), [`CAPABILITY-MAP-engine-core-v2.md`](../CAPABILITY-MAP-engine-core-v2.md), [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md), [`docs/plan/benchmark-seeds.md`](../docs/plan/benchmark-seeds.md)

**Victory so far:** EX-151/152 cleared `macondo-level5-prob` with depth-2 @ 1200 ms and `search_candidates=8` (panel court). See `session_checkpoints/2026-10-18-session72-nwl23-rung12-clear-ex151-152.md`.

---

## Phase S-ENGINE-CORE-V2 (**DONE** 2026-10-23)

**Goal:** Improve **general** strength and search **per millisecond** under existing caps—profile first, then throughput + one general search hypothesis, then **multi-rung** regression. **Not** another simming-only exploit tail.

**Spec / map:** [`docs/spec/SPEC-engine-core-v2.md`](../docs/spec/SPEC-engine-core-v2.md) · [`CAPABILITY-MAP-engine-core-v2.md`](../CAPABILITY-MAP-engine-core-v2.md)

**Profiling baseline court (EX-182-class):** rust, depth-2 @ 1200 ms, `candidates=12`, `equity_score_union`, `trials=8`, `max_score` / `legacy`.

**Seed block:** `20263501+` (**EX-190**); simming diagnostic `20263511+` (**EX-190-D**) — see `benchmark-seeds.md`.

### Session table (one prompt ≈ one task)

| Session | Task | Summary | Module |
| --- | --- | --- | --- |
| **1** | **M-110** | Profile EX-182 court: cap-hit, ms/decision, gen vs rollout; vault memo | measure |
| **2** | **M-111** | GADDAG go/no-go memo vs D-003/D-008 from M-110 | measure |
| **3** | **M-112** | Throughput slice A (highest ROI from M-111) + tests | throughput |
| **4** | **M-113** | Throughput slice B or micro-bench + whole-game wall vs baseline | throughput |
| **5** | **M-114** | Prereg **EX-190** — one **general** search knob (not simming reply clone) | search-core |
| **6** | **M-115** | SC-RUN 4g promotion rung (`macondo-hasty-cgp` default); optional simming diagnostic | ladder-regression |
| **7** | **M-116** | 10g confirm on promotion rung if SC-RUN mean **> −40** | ladder-regression |
| **8** | **M-117** | pytest, synthesis, checkpoint, phase exit | exit |

### Out of scope (this phase)

- M-99 offline calibration implementation
- Root depth-N for N > 2
- Champion default promotion without adoption bar
- M-20 rung 14+ unless owner reopens

### Exit (M-117)

- [x] M-110–M-116 artifacts per task acceptance in `tasks/todo.md`
- [x] `python -m pytest` exit 0 (**363 passed**, 1 skipped)
- [x] `session_checkpoints/2026-10-23-session94-m117-engine-core-v2-exit.md` + `AGENT_CURRENT.md`

---

## Message to future agents (read this first)

You are continuing a **winning streak** on the hardest CGP-feasible static rung, and session 73 already found a **credible simming court amendment**: union pool moved rung 13 from **crushed (−72)** to **ambiguous (−37, CI crosses zero)**. **Your job:** confirm on fresh seeds (EX-163, EX-152 pattern), clear rung 13, then ride the same court up rungs 14–18 with the same discipline you used on level-5.

- **Stay curious:** simming opponents run internal Monte Carlo — treat each rung as a new POMDP modeling puzzle, not a repeat of level-5 knobs.
- **Stay safe:** one knob per `EX-###`, fresh seeds, SC-RUN before big panels, never weaken `CONSTRAINTS.md`.
- **Stay upbeat:** if a panel is ambiguous, you still advanced the vault; document the mechanism and propose the *next* experiment with energy.
- **Orchestration:** `.cursor/skills/scrabble-gated-dev/SKILL.md`; owner text always pairs **mean spread** with **95% CI**.

---

## Next agent — session start (read before coding)

| Step | Action |
| --- | --- |
| 1 | `AGENT_CURRENT.md` → `tasks/todo.md` **M-50** (closeout) → this plan § *Long-8 results* + § *Contingency tree* |
| 2 | `git status` + short `rev` (do not clean/stash) |
| 3 | Finish **M-48** if any EX-170 artifact / results md missing; then **M-51** prereg **EX-171** before any new JSON |
| 4 | Simming panels: set `$env:MACONDO_CGP_BOT_TIMEOUT_SIM='900'` (or **1200** if 600 s timeout recurs); rust engine |
| 5 | Harness (`D-NWL23-SIM-1PLY-EG`); re-run smoke only if `macondo_opponents.py` touched |

**Do not start M-20 (rung 14)** until **M-60** records rung 13 **CLEARED** on a **confirm** `significant_win`.

### Session 75+ vertical slice (owner away — unattended)

```text
M-50 close long-8 vault → M-51 prereg EX-171–173 + seeds 20263301+ → M-52 EX-171 SC-RUN → M-53 EX-171 confirm 10g
  → follow § Contingency tree (no owner ASK) → M-59 pytest → M-60 disposition + checkpoint
```

**Wall-time budget:** Closeout ~1 h; EX-171 path ~1.5–2.5 h; contingency **EX-172** main 20g ~3–4 h; backup **EX-173** ~1.5–2 h. Total unattended budget **~6–10 h** if multiple branches run.

### EX-163 prereg checklist (M-14)

Mirror **EX-152** (confirm only; frozen court = **EX-162**):

- Opponent: `macondo-simming`
- Seeds: `20263211` … `20263220` (10g); SC-RUN `20263211` … `20263214`
- Kwargs: `--search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-candidate-pool equity_score_union` (no `--search-equity-lead-floor`)
- STOP: SC-RUN mean spread ≤ **−40** → no 10g; log `DECISION_LOG` if needed
- Gates: `classify_prefix_panel` on 10g; report **mean spread (95% CI)**

**Panel command template (after prereg):**

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
python scripts/ex043_macondo_panel.py --experiment-id EX-163-SCRUN --base-seed 20263211 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-163_scrun_20263211_4games.json --overwrite

python scripts/ex043_macondo_panel.py --experiment-id EX-163 --base-seed 20263211 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-163_nwl23_simming_confirm_20263211_10games.json --overwrite
```

### Outcome branches (M-17)

| EX-163 gate | Action |
| --- | --- |
| **significant_win** | `S4_ladder_state.md` rung 13 **CLEARED**; add EX-162 simming court row to `NWL23_BOT_POLICY_ALIGNMENT.md`; **M-18** prereg EX-154; then **M-20** |
| **ambiguous** | Rung 13 stays **BLOCKED**; preregister **one** follow-up (**EX-164** depth-1 + `level5_mix` package per plan) — do not run M-20 |
| **crushed** | **BLOCKED**; preregister **one** different knob (not ms/trials — session 73 exhausted those); document in checkpoint |

**pytest gate (if code touched):** `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q`

---

## Long session — 8 variations (~8 hours unattended)

**When:** Owner away ~8h; run **sequentially** after bootstrap (`scrabble-gated-dev`). Opponent for all: **`macondo-simming`**. Prereg **each** `EX-###` before JSON (batch prereg at start is OK if files exist before any panel).

**Union baseline (EX-162 / slots 3–8 unless noted):** depth **2**, ms **1200**, k **8**, trials **4**, `equity_score_union`, `max_score` / `legacy`, rust, no equity floor.

| # | EX | Variation (one knob or named package) | Seeds | Panel plan | Est. wall |
| --- | --- | --- | --- | --- | --- |
| **V1** | **EX-163** | **Confirm** frozen EX-162 union court | `20263211+` | SC-RUN 4g → **always** 10g if SC-RUN mean **> −40** | ~70–90 min |
| **V2** | **EX-164** | **Court package:** depth-**1**, k=8, `level5_mix` reply (code requires d=1) | `20263221+` | SC-RUN → 10g if mean **> −40** | ~45–60 min |
| **V3** | **EX-165** | Union + ms cap **1800** | `20263231+` | SC-RUN → 10g if mean **> −40** | ~55–70 min |
| **V4** | **EX-166** | Union + **trials=8** | `20263241+` | SC-RUN → 10g if mean **> −40** | ~60–75 min |
| **V5** | **EX-167** | Union + **candidates=12** | `20263251+` | SC-RUN → 10g if mean **> −40** | ~55–70 min |
| **V6** | **EX-168** | Union + ms cap **1500** (faster anytime) | `20263261+` | SC-RUN only (session 73: ms alone failed; use as cheap probe) | ~15–25 min |
| **V7** | **EX-169** | **Depth-1 union** baseline (is depth-2 worth it?) | `20263271+` | SC-RUN → 10g if mean **> −40** | ~40–55 min |
| **V8** | **EX-170** | Union + **trials=6** (between 4 and 8) | `20263281+` | SC-RUN → 10g if mean **> −40** | ~50–65 min |

**Total (if every SC-RUN passes to 10g):** ~**7.5–8.5 h** including prereg + vault notes. If several SC-RUNs **crushed**, wall time drops; **backfill** with: (a) second 10g on best SC-RUN mean so far, or (b) if **V1 = significant_win**, run **EX-154** SC-RUN+10g vs `macondo-simming-no-eg` with adopted court (`20263121+` block).

**Unattended rules:**

1. **Crushed** = mean spread ≤ **−40** on SC-RUN → **no** 10g for that EX; write `*_results.md` with STOP.
2. After **V1**, run **M-17** disposition even if continuing V2–V8 (rung 13 state may update).
3. End with **pytest** (if code touched), **`AGENT_CURRENT.md`**, checkpoint `*-session74-long8-*.md` listing all 8 gates with **mean spread (95% CI)**.
4. Do **not** change champion defaults or weaken `CONSTRAINTS.md`.

**V2 kwargs sketch:** `--search-rollout-depth 1 --search-candidates 8 --search-reply-eval level5_mix` (omit depth-2 flags).

**V7 kwargs sketch:** `--search-rollout-depth 1 --search-candidates 8 --search-candidate-pool equity_score_union`.

Seed rows: `docs/plan/benchmark-seeds.md` (EX-163 … EX-170).

### Long-8 results (session 74 — evidence)

Opponent: `macondo-simming`. **Mean spread (95% CI)** from bench JSON / runner log.

| V | EX | 10g? | Mean spread (95% CI) | Gate / note |
| --- | --- | --- | --- | --- |
| V1 | 163 | no | SC-RUN **−78.3** (−221 to +65) | **crushed** — union confirm **failed** |
| V2 | 164 | no | SC-RUN **−71.8** | **crushed** |
| V3 | 165 | yes | **−35.8** (−101 to +30) | **ambiguous** |
| V4 | 166 | yes | **−11.9** (−63 to +39) | **ambiguous** — **best 10g mean** |
| V5 | 167 | yes | **−23.6** (−93 to +45) | **ambiguous** |
| V6 | 168 | SC-RUN only | **−65.0** | crushed probe |
| V7 | 169 | no | SC-RUN **−70.5** | **crushed** — depth-1 union weak |
| V8 | 170 | no | SC-RUN **−66.3** (−154 to +21) | **crushed** — trials=6 |

**Pattern read (cross-discipline, not word-specific):** opponent does heavy hidden-state sampling; widening our move shortlist (union) + more imaginary games per move (trials 8) moved the **estimate** toward parity without clearing variance. Confirm on **new** seeds is mandatory before ladder clear (EX-126 lesson).

**Ops:** First EX-165 10g hit **600 s** CGP timeout; resume used **900 s** sim timeout — document env in every simming prereg.

---

## Phase S-CLOSEOUT-LONG8 + S-RUNG13-LEAD-CONFIRM (active)

**Goal:** Close the eight-variation sweep in the vault, then run **one** confirm ladder (EX-171) on the best 10g court (**EX-166**), with preregistered backups if gates fail. Treat strength as **noisy pattern matching under hidden information**, not vocabulary.

**Lead court candidate (panel-only, pending EX-171):** EX-166 — EX-162 union + **`search_trials=8`** (single knob vs EX-162).

**Backup court candidate:** EX-165 — union + **`search_rollout_depth_ms_cap=1800`**.

### Contingency tree (unattended — execute in order, no criteria changes mid-panel)

```text
                    [M-50 long-8 closeout complete]
                                │
                                ▼
              M-52 EX-171 SC-RUN (4g, fresh seeds 20263301+)
                                │
           ┌────────────────────┼────────────────────┐
           │ mean ≤ −40       │ mean > −40         │
           ▼                  ▼                    │
      CRUSHED branch      M-53 EX-171 confirm 10g │
           │                  │                    │
           │         ┌────────┼────────┐           │
           │         │ significant_win│ ambiguous │ significant_loss / crushed
           │         ▼        ▼        ▼           │
           │      M-60 CLEAR  M-54 EX-172 main 20g  M-55 EX-173 backup confirm
           │      rung 13     (same court)         (EX-165 court)
           │      M-18 EX-154         │                    │
           │                        ├─ 20g significant_win → M-60 CLEAR
           │                        ├─ 20g still ambiguous → M-56 EX-173 (if not run)
           │                        └─ 20g crushed → M-57 halt memo (D-NWL23-SIM-HALT-?)
           │
           └─► M-55 EX-173 SC-RUN → 10g if pass
                     │
                     ├─ significant_win → M-60 CLEAR (EX-165 court)
                     ├─ ambiguous → M-58 optional EX-174 SC-RUN only: union + trials=6 (cheap; compare EX-170)
                     └─ crushed → M-57 halt memo; do **not** spin ms/trials knobs without new hypothesis in vault
```

**Timeout branch (any panel):** one retry with `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, same seeds only if JSON incomplete; if complete partial JSON, new `EX-###` + new seeds (document in `DECISION_LOG`).

**Champion / defaults:** never move on ambiguous; panel kwargs only until `CHAMPION_REGISTRY` bar.

### EX-171–173 sketch (preregister before JSON)

| EX | Hypothesis | Court vs EX-162 | Seeds (indicative) |
| --- | --- | --- | --- |
| **EX-171** | Confirm **EX-166** (trials=8) | `search_trials=8` | `20263301`–`20263310`; SC-RUN `20263301`–`20263304` |
| **EX-172** | Main 20g if EX-171 **ambiguous** | frozen EX-171 | `20263311`–`20263330` |
| **EX-173** | Backup confirm **EX-165** (ms 1800) | `search_rollout_depth_ms_cap=1800` | `20263331`–`20263340`; SC-RUN `20263331`–`20263334` |

Register rows in `benchmark-seeds.md` in **M-51**. Optional **EX-174** SC-RUN-only: trials=6 union (`20263341+`) if tree reaches M-58.

### Outcome branches (M-60 disposition)

| Gate | Action |
| --- | --- |
| **significant_win** (EX-171 or EX-172 or EX-173) | Rung 13 **CLEARED**; `NWL23_BOT_POLICY_ALIGNMENT.md` simming row = winning court; **M-18** prereg **EX-154**; unblocks **M-20** |
| **ambiguous** after EX-171 + EX-172 | Rung 13 **BLOCKED**; **M-57** halt memo with best mean + CI; next initiative = engineering (rust depth-2 cost parity) **or** owner review — **no** fourth trials/ms knob without new prereg |
| **crushed** on lead + backup | **M-57**; update `STRENGTH_CROSS_DISCIPLINE_NOTES.md` (nested-sampling asymmetry); stay on rung 13 |

---

## Overview (active phase)

**S-POMDP-THROUGHPUT:** Rust union depth-2 is **shipped** (session 76); close **observability + OQ-T1** (M-71, M-75, vault reconcile **EX-178** vs planned **EX-175**), then **M-79** checkpoint. **Ladder climb (rungs 14–18)** remains **paused** until rung 13 **`significant_win`** on a preregistered confirm (**M-83** optional) or owner disposition.

*(Deferred)* Climb **rungs 13–17** then **rung 18** elite with artifact-backed panels once rung 13 clears.

**Baseline court (rung 12, static bots):** EX-151 package — still the default when no simming-specific court is adopted.

**Lead simming court (session 74 long-8, pending EX-171 confirm):** **EX-166** — EX-162 union + **`search_trials=8`**. Fallback confirm: **EX-165** (ms 1800). Baseline union still **EX-162**:

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 8 |
| `search_trials` | 4 |
| `search_equity_lead_floor` | omitted |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| `search_candidate_pool` | **`equity_score_union`** |
| Backend | `SCRABBLE_ENGINE=rust` |

**Not** champion defaults — panel-only until `CHAMPION_REGISTRY` adoption bar.

**Runtime reality:** N-50 measured ~**104 s/game** for one `macondo-simming` game. Plan for **SC-RUN gates**, long `MACONDO_CGP_BOT_TIMEOUT_SIM`, and **one opponent per session** when wall time bites.

**Next indicative seed base:** **`20263301`** (EX-171 confirm; register in `benchmark-seeds.md` before JSON).

---

## Architecture decisions (simming phase)

| Decision | Rationale |
| --- | --- |
| **EX-162 union court for simming (if EX-163 confirms)** | Session 73: only amendment that escaped **crushed** vs `macondo-simming`; formalize in `NWL23_BOT_POLICY_ALIGNMENT.md` on **CLEARED** |
| **EX-151 court for static rungs / fallback** | Proven level-5 clear; do not drop without vault decision |
| **One opponent per formal EX** | Isolates which simming tier fails; matches S4 climb |
| **SC-RUN before every 10g prefix** | Simming can blow 1200 s wall; stop early with `DECISION_LOG` if crushed or over budget |
| **Re-audit policy alignment before first simming formal** | `NWL23_BOT_POLICY_ALIGNMENT.md` — simming ≠ level bots |
| **Improvement loop after ambiguous** | New `EX-###` only: e.g. ms cap, trials, reply model, depth — not seed reuse |

---

## Dependency graph

```text
EX-162 ambiguous ──► long-8 / EX-171–174 ──► D-NWL23-SIM-HALT-CONFIRM (rung 13 BLOCKED)
                              │
                              ▼
              S-POMDP-THROUGHPUT (M-70–M-79): M-70–M-74 DONE → M-71 diagnostics → M-75 micro-bench
                    → M-76 vault (EX-178≡EX-175 engineering) → M-77 OQ-T1 closure → M-79 checkpoint
                              │
              ┌───────────────┴────────────────┐
              ▼                                ▼
    M-83 optional EX-180 confirm (owner)     M-85 EX-176 trials=12 **HOLD** (EX-179 failed)
    on new seeds → M-60 retry if significant_win    until M-80 / new hypothesis
                              │
                              ▼
                         M-20 rung 14+ (still gated on rung 13 CLEARED)
```

---

## Phase S-POMDP-THROUGHPUT (active)

**Goal:** In the same wall-clock budget, run **more independent games** and/or **higher-fidelity rollouts** against `macondo-simming` so ladder panels discriminate signal from noise (narrower CIs or a policy class closer to nested MC).

**Problem statement (updated session 76):**

- Confirm tree **EX-171/172/173** all **ambiguous**; variance dominates (`STRENGTH_CROSS_DISCIPLINE_NOTES.md` 2026-10-20).
- ~~Union court forced Python depth-2~~ **Fixed:** rust `equity_score_union` + `search_choose_depth2` (M-73/74); see `EX-POMDP-profile_baseline.md`.
- Bench JSON still lacks **cap-hit / rollout** aggregates → **M-71** (blocks interpreting seed-block variance).
- **EX-178** panels show **seed-block sensitivity**: SC-RUN **+57.75** (4g), confirm **+21.9** (10g), main **−18.2** (20g, fresh seeds) — **no `significant_win`**; rung 13 stays **BLOCKED**.

**Out of scope (this phase):** Champion default changes; blind ms/trials ladder spin **without** iso-wall engineering proof; **M-20** until **M-85** + **EX-176** (or successor) outcome.

### Architecture decisions

| Decision | Rationale |
| --- | --- |
| **Measure before optimize** | M-70 done; M-71 closes observability loop |
| **Rust parity for union + depth-2** | **Done** (M-72–M-74); default simming court path in rust |
| **EX-178 ≡ EX-175 engineering intent** | SC-RUN/confirm on `20263351+` **already run**; do not re-run as EX-175; vault must alias in **M-76** |
| **No ladder clear on ambiguous** | EX-178 confirm **+21.9** (CI crosses 0); do not **M-60 CLEARED** without **`significant_win`** |
| **Diagnostics in bench JSON** | Per-game `depth2_cap_hit_rate` (or equivalent) — observability only |
| **Parallel games = separate processes** | Macondo subprocess is the bottleneck; optional worker script after single-process path is sound |

### Vertical slice (session order)

```text
M-71 diagnostics → M-75 micro-bench → M-76 vault (EX-178/179 registry)
  → M-77 OQ-T1 closure (EX-178 wall + spread) → M-78 pytest → M-79 checkpoint
  → [optional M-83 EX-180 confirm] → [M-85 HOLD until owner / M-80]
```

**Seeds in use:** `20263351+` **EX-178**; `20263361+` **EX-179** (trials=12 SC-RUN, **negative**); `20263371+` **EX-178 main 20g**; next strength block **`20263391+`** reserved for **EX-180** (M-83, owner gate).

### Session 76 — EX-178 evidence (rust union court)

| Panel | Seeds | Mean spread (95% CI) | W-D-L | Gate |
| --- | --- | --- | --- | --- |
| EX-178 SC-RUN | `20263351+` 4g | **+57.75** (−21.9 to +137.4) | 3–1 | ambiguous |
| EX-178 confirm | `20263351+` 10g | **+21.9** (−54.7 to +98.5) | 5–5 | ambiguous |
| EX-178 main | `20263371+` 20g | **−18.2** (−70.7 to +34.3) | 5–15 | ambiguous |
| EX-179 SC-RUN trials=12 | `20263361+` 4g | **−16.5** | 1–3 | do not promote |

Artifacts: `AI_Vault/experiments/bench-external/EX-178_*.json`, `EX-179_scrun_*.json`, results md `EX-178_*_results.md`.

### EX-175 / EX-178 reconciliation

| Field | Value |
| --- | --- |
| Planned **EX-175** | Engineering SC-RUN on `20263351+`, same court as EX-166 |
| **Actual** | **EX-178** executed that panel + confirm + main; treat as **EX-175 engineering successor** in **M-76** (`EXPERIMENT_REGISTRY`, `DECISION_LOG` note) |
| Success (engineering) | SC-RUN not crushed; median wall/game **well below** ~209 s on several games — formalize in **M-77** vs OQ-T1 |
| Success (strength) | **None** for ladder; optional **M-83** only |

### EX-176 sketch (default at **M-85** — owner deferred OQ-T3 to agent)

| Field | Value |
| --- | --- |
| **Hypothesis** | **Iso-wall trial budget:** rust union depth-2 frees CPU so **`search_trials=12`** (single knob vs EX-175/166 **8**) fits in **≤ median wall/game of EX-175** — more opponent-rack samples per move at **same game length** → better POMDP estimate, not another ms-cap spin. |
| Court | EX-175 frozen + `search_trials=12` |
| Panel | SC-RUN 4g `20263361`–`20263364` (register in **M-85** prereg) |
| Pass (info) | Not crushed; document **mean spread (95% CI)** + wall/game vs EX-175; M-71 diagnostics (cap-hit, trials effective) |
| Fail / ambiguous | Backlog **EX-177** `pair_trial_samples` **after** rust supports paired racks (M-80); reply-model probes stay depth-1 only (`level5_mix`) — separate initiative |

**Rationale (OQ-T3):** Session 75 variance dominated; `pair_trial_samples` would help statistically but **disables rust today**. Converting proven speedup into **more trials without longer games** is the first testable POMDP lever on the **same** depth-2 union policy class.

### EX-180 sketch (optional **M-83** — strength, owner gate)

| Field | Value |
| --- | --- |
| Hypothesis | Rust union court is competitive; **fresh seeds** may yield **`significant_win`** where EX-178 confirm was ambiguous |
| Court | Frozen **EX-178** (same as EX-166 + rust path) |
| Seeds | SC-RUN `20263391`–`20263394`; confirm `20263391`–`20263400` if SC-RUN mean **> −40** |
| Ladder | **M-84** only on **`significant_win`**; else remain **BLOCKED** |

### Phase 2 backlog (after M-79)

| Item | Notes |
| --- | --- |
| **M-83 / EX-180** | Optional confirm retry (see sketch); after M-79 |
| **M-80** | Rust `pair_trial_samples` + optional `ex043` parallel workers |
| **EX-177** | Paired trial racks on union d=2 — preferred over **EX-176** while trials=12 failed |
| **M-85 / EX-176** | **HOLD** until owner reopens (EX-179 negative) |

### Risks (throughput phase)

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Rust union parity bug | High | M-72 fixture tests; compare move ties on frozen positions |
| Faster code ≠ better POMDP | Med | EX-175 measures spread + time; separate EX for reply model |
| Macondo still dominates wall | High | Log CGP timeout counts; keep `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` |
| Scope creep into M-20 | Med | Explicit gate **M-85**; todo blocks M-20 until then |

### Open questions (throughput)

| # | Question | **Resolved** |
| --- | --- | --- |
| OQ-T1 | Target speedup for rust union? | **Dual gate:** (1) micro-bench **≥1.3×** median ms/decision on fixed fixture **and** (2) **whole-game** median wall/game on SC-RUN **≥20%** below **EX-171** SC-RUN (~**209 s/game** → target **≤167 s/game**) before calling EX-175 engineering pass. Owner: improvement must matter for **full games**, not micro alone. |
| OQ-T2 | Parallel panel workers? | **Defer** to M-80 unless EX-175 still &lt;6 games/hr after (1)+(2) |
| OQ-T3 | First POMDP hypothesis after throughput? | **EX-176 trials=12 ON HOLD** — **EX-179** SC-RUN **−16.5** (inferior to trials=8). Revisit only after **M-80** (paired trials in rust) or owner prereg. **EX-177** backlog unchanged. |

---

## Phase S-RUNG13-EXPLOIT-EXPLORE (active)

**Goal:** Close rung 13 with **`significant_win`** on a preregistered court, or produce a **single** next policy-class hypothesis with evidence — without ms/trials fishing (`D-NWL23-SIM-HALT-CONFIRM`).

**Lead court (exploit):** **EX-182** — rust union depth-2, k=**12**, trials=8, ms=1200, `equity_score_union` (10g confirm **+15.3**, 95% CI **−58.7** to **+89.3**). **EX-178** remains backup confirm (**+21.9**).

**Discipline map (ideas → theory):**

| # | Idea | Lens | Task |
| --- | --- | --- | --- |
| 1 | EX-182 **main 20g** | Statistics / optional stopping | **M-90** |
| 2 | Rust **depth-2 telemetry** (cap-hit truth) | Anytime algorithms (CS) | **M-91** |
| 3 | **`pair_trial_samples` in rust** (M-80) | CRN / variance reduction (probability) | **M-92** |
| 4 | **Reply model + depth-2** court package | Level-k / POMDP bias | **M-93** |
| 5 | **Simming loss audit** (EX-147 pattern) | Inverse optimal control | **M-94** |
| 6 | **Selective depth-2 gating** | Cognitive effort allocation | **M-95** |
| 7 | **k=12 + ms 1500** iso-wall | Resource-constrained MDP | **M-96** |
| 8 | **`macondo-simming-infer` SC-RUN** | Belief-state POMDP | **M-97** (after rung 13 or owner) |
| 9 | **Endgame / negamax parity** note | Hierarchical control | **M-98** |
| 10 | **Offline reply calibration** | Fictitious play / opponent modeling | **M-99** (multi-session) |

### Composer 2.5 agent sessions (one prompt ≈ one chunk)

Load **only** this section + the listed tasks in `tasks/todo.md` + `scrabble-gated-dev` bootstrap. Do **not** load full vault history or completed M-1–M-79 bodies.

| Session | Tasks | Scope | Typical load | Wall / compute |
| --- | --- | --- | --- | --- |
| **A — Exploit** | **M-90** | Prereg **EX-184** main 20g; panel; results; **M-84** if `significant_win` | XS vault + unattended panel | **~60–120 min** panel |
| **B — Measure** | **M-91** | Native→Python `depth2_cap_hit` + trial counters; pytest | S–M code | **~30–60 min** dev |
| **C — Variance** | **M-92** | Rust depth-2 + `pair_trial_samples`; parity tests; no strength panel | M code | **1–2 prompts** if rust-heavy |
| **D — Reply explore** | **M-93** | Spike: d=2 + `level5_mix` eligibility; prereg **EX-185**; SC-RUN only | M code + S panel | **1 prompt** + **~20–40 min** SC-RUN |
| **E — Diagnose** | **M-94** | Harvest simming losses; parity/equity table; results md | S research | **1 prompt**, no panel |
| **F — Gating** | **M-95** | Prereg + minimal selective d=2 gate (one heuristic); micro-bench | M code | **1 prompt** |
| **G — Iso-wall** | **M-96** | Prereg **EX-186** ms=1500, frozen EX-182 else; SC-RUN → 10g if PASS | S prereg + panel | **1–2 prompts** |
| **H — Infer probe** | **M-97** | Prereg **EX-187** + SC-RUN vs `macondo-simming-infer` (diagnostic) | S panel | **1 prompt** |
| **I — Endgame** | **M-98** | Document NWL23 simming EG path vs `solve_exact`; smoke counts | XS | **1 prompt** |
| **J — Calibration** | **M-99** | Spec + trace harvest plan; **no** champion change | L research | **≥2 prompts**; after E |
| **K — Synthesis** | **M-100** | Vault memo: EX-184/185/186 + M-94/95 read for owner | XS vault | **1 prompt** |
| **L — Audit scale** | **M-101** | M-94 on 4 loss games; update results md | S research | **~15–30 min** |
| **M — Gate court** | **M-102** | Optional **EX-188** `depth2_equity_gap_max` SC-RUN | S panel | **1 prompt**; if M-100 recommends |
| **N — EX-185 fork** | **M-103** | Prereg **EX-189** 10g confirm; **owner gate** before JSON | XS prereg | **owner ASK** |
| **O — Notes** | **M-104** | `STRENGTH_CROSS_DISCIPLINE_NOTES.md` simming refresh | XS | **1 prompt** |
| **P — Exit** | **M-105** | pytest + CONSTRAINTS + archive + halt/continue disposition | S | **1 prompt** |

**Recommended order:** **H → I → J**, then **K → L**; **M / N** only per M-100 + owner; **O → P** last.

### Phase S-RUNG13-EXPLOIT-CLOSEOUT

**Goal:** Close the explore initiative with evidence-backed synthesis — not another ms/trials ladder without a new preregistered hypothesis (`D-NWL23-SIM-HALT-CONFIRM`).

| Task | Depends on | Outcome |
| --- | --- | --- |
| **M-100** | M-90–M-96 | Single owner-facing memo: which courts are dead, live, or owner-gated |
| **M-101** | M-94 | Stronger L1 audit sample on simming losses |
| **M-102** | M-95, M-100 | At most one strength SC-RUN for equity-gap gate |
| **M-103** | M-93, M-100 | EX-185 10g prereg only; JSON only after owner OK |
| **M-104** | M-100 | Cross-discipline vault aligned with panels |
| **M-105** | M-97–M-104 (or explicit skip) | Phase exit artifact + archive |

### EX sketches (strength)

| EX | Hypothesis | Seeds (indicative) | Knob |
| --- | --- | --- | --- |
| **EX-184** | EX-182 court main 20g | `20263421`–`20263440` | none (frozen EX-182) |
| **EX-185** | Stochastic / level-5-mix reply **with** depth-2 | `20263451+` SC-RUN | `search_reply_eval` package |
| **EX-186** | Rust speed → ms **1500** at k=12 | `20263461+` SC-RUN | `search_rollout_depth_ms_cap` only |
| **EX-187** | EX-182 court vs `macondo-simming-infer` (diagnostic) | `20263471+` SC-RUN | opponent id only |
| **EX-188** | EX-182 + `depth2_equity_gap_max` (M-95) | `20263481+` SC-RUN | one gate threshold in prereg |
| **EX-189** | EX-185 court 10g confirm (owner-gated) | `20263491+` | frozen EX-185 kwargs; prereg before owner OK |

**Forbidden without new decision:** EX-176 trials=12; bare ms/trials on EX-166 court alone; `level5_mix` at depth-1 only (EX-164 crushed); **EX-189** JSON without owner approval.

**Completed explore (evidence):** EX-184 main **−20.6** (ambiguous); EX-185 SC-RUN **+56.8** (4g, 100% cap hits); EX-186 SC-RUN **−29.8** (ambiguous).

### Dependency graph (this phase)

```text
M-90 EX-184 main ──► M-84 if significant_win ──► M-20 path
        │
        ├─ ambiguous ──► M-91 telemetry ──► M-92 pair trials ──► M-93|96 (one EX each)
        │
        └─ M-94 audit informs M-93 / M-95 / M-99
```

### Checkpoint: after Session A (M-90)

- [x] **EX-184** results md with **mean spread (95% CI)** and gate label
- [x] Rung 13 stays **BLOCKED**; next session in `AGENT_CURRENT.md`

### Checkpoint: after Sessions B–C (M-91–M-92)

- [x] `pytest` exit 0; bench JSON shows non-zero cap-hit when applicable
- [x] Strength EX after telemetry (sessions D–G)

### Checkpoint: after Sessions D–G (M-93–M-96)

- [x] EX-185/186 SC-RUN results; M-94/M-95 vault artifacts
- [x] Tail **H–J** documented in **M-100** + session 84 checkpoint

### Checkpoint: after CLOSEOUT (M-105)

- [x] Full pytest (`.venv`) **363 passed**, 1 skipped (session 85)
- [x] Closeout **DONE**; initiative **blocked** on rung 13; optional strength path **EX-189** (owner OK) in `AGENT_CURRENT.md`

---

## Phase S-Infra — before first simming formal

**Goal:** Confidence that harness + policy docs match simming rungs.

- Refresh `NWL23_BOT_POLICY_ALIGNMENT.md` with EX-151 court row and simming opponent notes.
- Run `validate_macondo_cgp_all_bots.py` (full smoke if timeout env set; else document `--fast-only` + simming deferral).
- Reserve `20263111+` seed rows for EX-153–158 in `benchmark-seeds.md`.

---

## Phase S-Rung13 — `macondo-simming` (EX-153) — **session 73 complete**

| Result | Evidence |
| --- | --- |
| EX-151 court | **crushed** **−72.2** (95% CI **−123.5** to **−20.9**) |
| EX-159 / EX-160 | SC-RUN **crushed** — budget knobs insufficient |
| **EX-162 union pool** | **ambiguous** **−37.1** (95% CI **−96.3** to **+22.1**) — **lead court** |
| Harness | `D-NWL23-SIM-1PLY-EG` — simming panels complete on NWL23 |

---

## Phase S-Rung13-retry — EX-163 + long-8 — **complete (blocked)**

| Step | Result |
| --- | --- |
| EX-163 confirm | SC-RUN **crushed** — no 10g; union court **not** confirmed on fresh seeds |
| Long-8 sweep | Best 10g **EX-166** **−11.9** ambiguous; **EX-165** **−35.8** ambiguous |
| Next formal head | **EX-171** confirm EX-166; see § *Contingency tree* |

---

## Phase S-Rungs14–17 — simming variants + fast-ml

Same vertical slice per opponent (prereg → SC-RUN → 10g → vault). Suggested mapping:

| Rung | Opponent id | Indicative EX | Seed base (10g) |
| --- | --- | --- | --- |
| 14 | `macondo-simming-no-eg` | EX-154 | `20263121` |
| 15 | `macondo-simming-infer` | EX-155 | `20263131` |
| 16 | `macondo-simming-infer-no-eg` | EX-156 | `20263141` |
| 17 | `macondo-fast-ml` | EX-157 | `20263151` |

Confirm 20g main only when prereg allows and prefix is ambiguous with promising mean.

---

## Phase S-Elite — rung 18 `macondo-elite`

After rung 17 **CLEARED** (or explicit owner SKIP of a rung — not default):

- **EX-158** (or next id): elite prereg, SC-RUN, 10g prefix, optional confirm on new seeds.
- Long timeout: `MACONDO_CGP_BOT_TIMEOUT_SIM` / opponent default 600 s — document in prereg.
- Milestone checkpoint: `*-nwl23-elite-exit.md` + loop exit report if initiative completes.

---

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Simming wall time ≫ 1200 s / panel | High | SC-RUN; per-game cap in prereg; split opponents across sessions |
| EX-151 court insufficient vs simming MC | Med — **observed** | Union pool (EX-162) is lead; confirm before climbing rung 14 |
| CGP bot timeout / panic | High | Smoke `validate_macondo_cgp_all_bots.py`; cite NWL23 endgame path |
| False strength from short panels | Med | Confirm on fresh seeds (EX-152 pattern) |
| Champion default drift | High | Panel kwargs only; registry bar |

---

## Open questions (owner)

| # | Question | Default if no answer |
| --- | --- | --- |
| OQ-S1 | Simming formal court after EX-171? | **EX-166** if confirm **significant_win**; else **EX-165** backup; else halt memo |
| OQ-S2 | Skip any simming rung (e.g. infer-no-eg)? | **No** — climb in `LADDER_ORDER` unless smoke fails |
| OQ-S3 | Parallel heuristic guardrail EX-090? | **No** — ladder head is simming |

---

## Verification (initiative)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-ENGINE-CORE-V2|status=DONE|blocked=rung13|next=owner|last_slice=M-117|last_gate=PASS
```

---

## Archive — phase R-L12 (complete)

Rung 12 cleared **EX-151** (+58.7, 95% CI +23.0 to +94.4) and **EX-152** confirm (+82.8, 95% CI +6.4 to +159.2). Prior R-Parity / R-SearchInfra / R-L12 tasks: see `tasks/todo.md` completed section and sessions 69–72 checkpoints.

Legacy overview (equity-static court, EX-147–150): retained for history in vault experiment files; not the active simming strategy.
