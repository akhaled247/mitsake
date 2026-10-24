# EX-190 — EX-182 court + `trials=10` vs `macondo-hasty-cgp` (engine core v2)

**Preregistered:** 2026-10-23 (session M-114; `S-ENGINE-CORE-V2`)

## Hypothesis

M-112/M-113 cut rust depth-2 cap-path overhead on the frozen **EX-182** court. Raising rollout **trials** from **8 → 10** (single knob) improves depth-2 value estimates under the same **1200 ms** cap and lifts mean spread vs the formal **NWL23 rung-1** opponent **`macondo-hasty-cgp`** without a simming-only reply package.

**Not in scope:** `level5_mix`, equity-gap gating (EX-188), ms-cap widen, or candidate-pool changes.

## Court

Frozen **EX-182** kwargs except one delta:

| Parameter | Control (EX-182) | Treatment (EX-190) |
| --- | --- | --- |
| Opponent | — | **`macondo-hasty-cgp`** |
| `SCRABBLE_ENGINE` | `rust` | `rust` |
| `search_rollout_depth` | 2 | 2 |
| `search_rollout_depth_ms_cap` | 1200 | 1200 |
| `search_candidates` | 12 | 12 |
| `search_trials` | 8 | **10** |
| `search_candidate_pool` | `equity_score_union` | `equity_score_union` |
| `search_reply_eval` | `max_score` (default) | `max_score` |
| `search_rollout_utility` | `legacy` (default) | `legacy` |

Reference lead court on simming: EX-182 confirm **+15.3** ambiguous (`20263411` block); EX-190 tests **promotion** opponent per `SPEC-engine-core-v2.md`.

## Seeds

| Panel | `base_seed` | Game seeds |
| --- | --- | --- |
| SC-RUN (4g) | `20263501` | `20263501` … `20263504` |
| Confirm (10g) | `20263501` | `20263501` … `20263510` — **only if** SC-RUN mean spread **> −40** |

Diagnostic simming block **EX-190-D** (`20263511` …): separate prereg / M-115; not part of this file.

## Environment

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

Lexicon: NWL23 default. Record `git` `HEAD` in JSON.

## Commands (run only after this prereg exists; M-115 executes SC-RUN)

**SC-RUN:**

```text
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-190-SCRUN --base-seed 20263501 --games 4 --macondo-opponent macondo-hasty-cgp --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 10 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-190_scrun_20263501_4games.json --overwrite
```

**Confirm (10g)** — only if SC-RUN mean **> −40**:

```text
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-190 --base-seed 20263501 --games 10 --macondo-opponent macondo-hasty-cgp --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 10 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-190_nwl23_hasty_cgp_trials10_confirm_20263501_10games.json --overwrite
```

## Gates

| Stage | Rule |
| --- | --- |
| SC-RUN STOP | Mean spread ≤ **−40** → **no** 10g confirm; log in `EX-190_scrun_results.md` |
| Confirm | Report **mean spread (95% CI)**; `classify_prefix_panel` on 10g |
| Adoption | No champion default / registry change without `CONSTRAINTS.md` bar |

## Mechanism probes (optional in results md)

- `search_diagnostics.depth2_cap_hit_fraction`, `mean_search_ms_per_decision`
- Compare to EX-182-class profile expectations (M-110/M-113); panel wall still Macondo-heavy

## Forbidden

- Run SC-RUN or confirm **before** this file is committed to vault path above
- Overwrite `EX-190_*` bench JSON without `--overwrite` and experiment id match
- Add a second search knob in the same id (no `level5_mix`, no `depth2_equity_gap_max` combo)
