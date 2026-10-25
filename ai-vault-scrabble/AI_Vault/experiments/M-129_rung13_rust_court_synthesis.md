# M-129 — S-RUNG13-RUST-COURT phase synthesis

**Date:** 2026-10-23  
**Git:** `4818b79` (dirty)  
**Initiative:** `NWL23-MACONDO-ELITE`

## Rung 13 status

**BLOCKED** — no **`significant_win`** on simming confirm. Lead panel court remains **EX-182** (rust union depth-2 @ 1200 ms, k=12, trials=8).

## Live vs dead courts

| Court / knob | Status | Evidence |
| --- | --- | --- |
| **EX-182** baseline (rust, `max_score`) | **Live** lead court | Prior confirm **+15.3** ambiguous; M-128 guardrail not crushed |
| **EX-191** rust + `depth2_equity_gap_max=10.0` | **Dead** for adoption (4g) | Mean **+21.8** (95% CI **−98.9** to **+142.4**), **ambiguous**; M-127 skipped |
| **EX-192** rust `level5_mix` | **Not pursued** | M-122 **NO-GO**; M-123/M-124/M-126 skipped |
| **EX-188** Python gap 10.0 | **Historical** | Stronger 4g mean than EX-191 but Python-only; superseded by M-120 rust gap |

## Engineering shipped

| Slice | Deliverable |
| --- | --- |
| M-118 | Midgame cap-hit memo + `profile_midgame_cap_hit_m118.py` |
| M-119 | EX-191/192 seeds in `benchmark-seeds.md` |
| M-120–M-121 | Rust equity-gap gate; `_rust_rollout_eligible` + profile @ gap 10.0 |
| M-122 | `level5_mix` rust **NO-GO** memo |
| M-125 | EX-191 SC-RUN JSON + results |
| M-128 | Hasty-cgp guardrail 4g |

## Strength panels (this phase)

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| EX-191 SC-RUN vs simming | **+21.8** (**−98.9** to **+142.4**) | ambiguous |
| M-128 guard vs hasty-cgp | **−19.8** (**−110.8** to **+71.3**) | ambiguous; not crushed |

## Tests

`python -m pytest --tb=line --override-ini addopts= -q` → **366 passed**, 1 skipped (2026-10-23).

## No champion changes

Defaults unchanged; no `CHAMPION_REGISTRY` promotion from this phase.
