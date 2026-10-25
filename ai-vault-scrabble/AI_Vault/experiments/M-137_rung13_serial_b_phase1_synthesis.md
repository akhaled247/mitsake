# M-137 — S-RUNG13-SERIAL-B phase 1 synthesis (throughput + EX-196)

**Date:** 2026-10-24  
**Git:** `4818b79` (dirty)  
**Phase:** M-130–M-136 complete; **M-99 track** proceeds per plan default.

## Throughput track (M-130–M-133)

| Slice | Outcome |
| --- | --- |
| M-130 | Baseline cap-hit **~100%** trace @ 1200 ms |
| M-131 | **GO** — opponent pool hoist |
| M-132 | Shipped `search.rs` pool hoist; pytest **368+** pass |
| M-133 | Fixture wall **−15% to −29%** vs M-130; cap-hit still **~96%** |

## Strength panels (5g SC-RUN — owner request)

| EX / task | Opponent | Mean spread (95% CI) | Gate | Cap-hit frac |
| --- | --- | --- | --- | ---: |
| **EX-196** | simming | **+115.6** (−21.7 to +252.9) | **ambiguous** (4–0–1) | **0.966** |
| **M-136** guard | hasty-cgp | **+47.6** (−12.8 to +108.0) | **ambiguous** (3–0–2) | **0.814** |

Compare read-only:

| EX | Mean (CI) |
| --- | --- |
| EX-182 cite | **+61.3** |
| EX-191 (gap 10, 4g) | **+21.8** (−98.9 to +142.4) |

**Interpretation:** Post–slice C **EX-196** mean **above** EX-191 on 5g but **CI includes zero** — does **not** clear rung 13; throughput-only rust change is **not** a ladder win. Guardrail **not crushed** vs hasty-cgp.

## pytest

`python -m pytest --tb=line --override-ini addopts= -q` → **367 passed**, 1 skipped (2026-10-24; ops dashboard test updated for M-138).

## Phase 2 default

Proceed **M-138** → M-99 harvest/fit → **EX-197** (5g SC-RUN seeds `20263581`–`20263585` when preregistered).

## Artifacts index

| ID | Memo / JSON |
| --- | --- |
| M-130–M-133 | `M-130_*`, `M-133_throughput_slice_c_profile.md` |
| M-131–M-132 | go/no-go + slice C md |
| EX-196 | prereg + `EX-196_scrun_20263571_5games.json` + results md |
| M-136 | prereg + `M-136_guardrail_*_5games.json` + results md |
