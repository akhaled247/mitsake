# EX-196 — Post–slice C EX-182 rust court vs `macondo-simming` (SC-RUN 5g)

**Preregistered:** 2026-10-24 (M-134; **S-RUNG13-SERIAL-B**)

## Hypothesis

**M-132** opponent-pool hoist improves depth-2 wall under the frozen **EX-182** court without a new search knob. **EX-196** falsifies whether throughput-only rust changes move simming spread vs the pre-slice lead court baseline (**EX-182** SC-RUN cite **+61.3**).

## Court (frozen EX-182)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| `search_rollout_depth` | **2** |
| `search_rollout_depth_ms_cap` | **1200** |
| `search_candidates` | **12** |
| `search_trials` | **8** |
| `search_candidate_pool` | `equity_score_union` |
| `search_reply_eval` | `max_score` |
| `search_rollout_utility` | `legacy` |
| `search_depth2_equity_gap_max` | **null** |
| Engine | **`SCRABBLE_ENGINE=rust`** (includes M-132 `search.rs`) |

**No JSON search knobs** — code revision only (per `tasks/plan.md` S-RUNG13-SERIAL-B).

## Seeds

| Phase | Seeds |
| --- | --- |
| SC-RUN **5g** | `20263571` … `20263575` |
| Confirm 10g (only if SC-RUN mean **> −40**) | `20263571` … `20263580` |

Registered in `docs/plan/benchmark-seeds.md`.

## STOP rules

- SC-RUN: if mean spread ≤ **−40**, **no** 10g confirm.
- No champion promotion; not ladder clear on SC-RUN alone.

## Environment

```text
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

Rebuild native after M-132 if needed: `maturin develop`.

## Command (SC-RUN)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-196-SCRUN ^
  --base-seed 20263571 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/bench-external/EX-196_scrun_20263571_5games.json ^
  --overwrite
```

## Baselines (read-only)

| EX | Court | SC-RUN mean (95% CI) |
| --- | --- | --- |
| EX-182 | rust, pre–slice C cite | **+61.3** (EX-185 results md) |
| EX-191 | rust + gap 10.0 | **+21.8** (−98.9 to +142.4) |

## Profile evidence (M-133)

Fixture/self-play wall **−15% to −29%** vs M-130; cap-hit still **~96%** on trace.

## Out of scope

- ms-cap, trials, gap gate, `level5_mix`, champion default changes.
