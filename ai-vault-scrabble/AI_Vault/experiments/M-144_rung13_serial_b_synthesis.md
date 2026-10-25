# M-144 — S-RUNG13-SERIAL-B phase exit synthesis

**Date:** 2026-10-24  
**Git:** `4818b79` (dirty)  
**Phase:** **M-139–M-144** complete; rung 13 **BLOCKED**.

## M-99 track (M-139–M-143)

| Task | Outcome |
| --- | --- |
| M-139 | **24** JSONL rows — 4 loss games × 6 positions (`M-139-batch.jsonl`) |
| M-140 | Proposed knob **`search_depth2_equity_gap_max=8.0`** (`M-140_offline_reply_fit_memo.md`) |
| M-141 | **EX-197** prereg + seeds `20263581`–`20263585` |
| M-142 | `tests/test_ex197_m99_gap_knob.py`; harvest path fix in `m99_trace_harvest.py` |
| M-143 | **EX-197** SC-RUN 5g — see below |

## Strength panels (simming)

| Panel | Court | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| **EX-196** SC-RUN 5g | post–slice C rust | **+115.6** (−21.7 to +252.9) | ambiguous |
| **EX-196** confirm **10g** | same | **−3.1** (−72.6 to +66.4) | ambiguous |
| **EX-197** SC-RUN 5g | gap **8.0** (M-99 fit) | **+10.4** (−62.8 to +83.6) | ambiguous |
| M-136 guard 5g | hasty-cgp | **+47.6** (−12.8 to +108.0) | ambiguous |

**EX-197 mechanism:** cap-hit **79.4%** vs **96.6%** (**EX-196**) and **70%** (**EX-191** gap 10) — partial wall relief, **no** spread win on held-out 5g.

## Throughput track (phase 1 recap)

Slice C shipped; **EX-196** 10g **does not** confirm optimistic 5g mean. M-99 gap knob **does not** clear rung 13.

## pytest

`.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` → **370 passed**, 1 skipped (2026-10-24).

## Disposition

- **Rung 13:** **BLOCKED** — no `significant_win` on preregistered simming panels.
- **Champion:** unchanged (no adoption bar met).
- **Next initiative slice:** per `tasks/plan.md` / owner — no new court knob without new `EX-###`.

## Artifact index

| ID | Path |
| --- | --- |
| M-139 | `M-139_trace_harvest_results.md`, `traces/M-139-batch.jsonl` |
| M-140 | `M-140_offline_reply_fit_memo.md`, `scripts/m140_offline_reply_fit.py` |
| EX-197 | prereg + `EX-197_scrun_results.md` + bench JSON |
| EX-196 10g | `EX-196_confirm10_results.md` + confirm JSON |
