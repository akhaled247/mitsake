# M-1033 closeout — depth-2 `equity_softmax_phase_stream` vs `max_score` (late-bag cohort)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13).

## Mechanism (distinctness)

Existing opt-in `reply_eval=equity_softmax_phase_stream` (Macondo bag-phase softmax reply policy, **M-633**) vs `reply_eval=max_score` on a **fresh late-bag** cohort (**9 ≤ unseen ≤ 14**). **No** new engine hunks. Distinct from **M-1029** (`max_equity` reply) and midbag inner/admission family **M-1022–M-1031**.

## Preflight

- Focused pytest **4/4** pass (`tests/test_m1033_depth2_phase_stream_reply_late_game_screen.py`).
- `--validate-only`: **12/12** fixtures in unseen band; seed exclusions **pass**; `integrity_ready` **true**.

## Results (fixtures **103310007–103310117**, serial **12×64 @ 6000 ms**)

| Metric | Value | Gate |
| --- | --- | --- |
| Reply-eval mechanism activation | **12/12** | ≥6 **pass** |
| Root action change | **0/12** | ≥3 **fail** |
| Mean held-out spread regret reduction | **0.0** | ≥0.25 **fail** |
| Fixed completed work (768 sims, no cap/fallback) | **fail** | required **pass** |
| Root wall geomean ratio | **0.994** | ≤1.35 **pass** |
| Root wall worst ratio | **1.111** | ≤2.0 **pass** |
| Root CPU geomean ratio | **0.997** | descriptive |

Execute wall **~930 s**. Stochastic phase-stream replies measurably changed opponent-reply candidate statistics on every position but **never** changed the selected root move vs max-score replies on this cohort. Unequal completed work under the 6 s cap on several positions (cap hits and/or `depth2_trials_full` ≠ 768) limits strict matched-work interpretation alongside the effect null.

## Disposition

**NO ADVANCE** per prereg (**no** engine revert — mode pre-existed). Runner, tests, prereg, `M-1033_profile.json` / `.md` retained. **No** default. **No** official seeds (**20301475** unchanged).

## Next

LOOP **ACTIVE** — select a **distinct** root-relevant mechanism; do **not** retune **103310xxx** or repeat this reply policy without a materially new prereg (e.g. different court, cohort, or coupled change).