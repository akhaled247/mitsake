# M-1026 closeout — `move_stability` vs `flat` clock

**Verdict:** **CLOSED / GATES_FAILED / NO ADVANCE** (2026-12-13). No engine hunks. **No** Macondo.

## Mechanism

Existing opt-in **`search_clock_policy=move_stability`** (EX-277 stability rounds) vs **`flat`** on serial **12×64 @ 6000 ms** spread court. Root-level scheduler only; `depth2_inner_eval=score` unchanged.

## Metrics (fixtures **102610007–102610117**, 768 sims/arm when control completes)

| Gate | Result |
| --- | --- |
| Stability activation **≥ 6/12** | **12/12** (leader changes / scheduling) |
| Root action **≥ 3/12** | **1/12** **fail** |
| Mean held-out regret reduction **≥ 0.25** | **−0.030** **fail** |
| Control full work (768, no cap/fallback) all positions | **fail** (3/12 control `depth2_cap_hit` with 768 sims) |
| Wall geomean ratio | **0.654** (pass ≤ 1.35); worst **0.885** |
| CPU geomean ratio | **0.652** |

## Interpretation

Scheduler activated on every position and reduced wall time (~35% geomean) without changing trial counts on this cohort (treatment also **768** sims; no early stops recorded). Root move choice still diverged on only **one** position — same bottleneck as M-1022–M-1025 inner-eval family. **Not** a credible local advance lever on midbag frozen fixtures.

## Artifacts

- Prereg: `M-1026_move_stability_local_screen_preregistration.md`
- Selection: `M-1026_source_selection_analysis.md`
- Profile: `M-1026_profile.json`, `M-1026_profile.md`
- Runner: `mitsake/scripts/m1026_move_stability_local_screen.py`
- Focused pytest: **4** pass pre-execute

## Next

Do **not** retune **102610xxx**. Prefer mechanisms that change **root candidate set**, **objective**, or **trial world model** (e.g. opponent rack belief) under a fresh court — not EX-277 stability-only on this proxy. Official seed **20301475** unchanged.