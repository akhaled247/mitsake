# M-1025 closeout — depth-2 `static_equity` vs `score`

**Verdict:** **CLOSED / NO ADVANCE / GATES_FAILED** (2026-12-13)

## Mechanism (distinct from M-1022–M-1024 top-4 reply family)

Existing opt-in **`depth2_inner_eval=static_equity`**: KLV2 static-equity inner ply selection and opponent rack charge on **both** simulation plies (Macondo `GenBestStaticTurn` reference). **No** new engine hunks this cycle; **no** scoped revert.

## Court

Serial **12×64**, fixtures **102510007–102510117**, **768** simulations/arm, `decision_trace=True` (mean-vector activation telemetry only). Held-out spread regret: 32 racks/position, score-inner oracle.

## Exact results

| Metric | Value | Gate |
| --- | --- | --- |
| Mechanism active (candidate means differ) | **12/12** | ≥6 **pass** |
| Root action change | **1/12** | ≥3 **fail** |
| Mean held-out spread regret reduction | **−1.506** | ≥0.25 **fail** |
| Root wall geomean ratio | **1.197** | ≤1.35 **pass** |
| Root wall worst ratio | **1.312** | ≤2.0 **pass** |
| Root CPU geomean ratio | **1.192** | descriptive |

Correctness: repeatability **pass**; fixed work **pass**; all root moves legal **pass**.

## Artifacts

- Prereg: `M-1025_depth2_static_equity_local_screen_preregistration.md`
- Profile: `M-1025_profile.json`, `M-1025_profile.md`
- Runner: `mitsake/scripts/m1025_depth2_static_equity_local_screen.py`
- Tests: `mitsake/tests/test_m1025_depth2_static_equity_screen.py` (**4 passed**)

## Disposition

**NO ADVANCE.** Opt-in flag unchanged (pre-existing). **No** Macondo/official seeds on this route. **No** retune **102510xxx**. External **v0.13.8 level5-prob** panel only under separate prereg if a future distinct local screen merits it (**20301475+**).

**LOOP ACTIVE** — select next distinct source-backed mechanism (not top-4 reply extremum retune).