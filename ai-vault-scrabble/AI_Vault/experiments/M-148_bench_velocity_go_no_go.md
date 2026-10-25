# M-148 — bench velocity go/no-go

**Context:** M-110 / R1-21 attribute Macondo CGP-bot subprocess as the dominant wall on `ex043` panels; in-process rust cap-hit work is real but does not shrink full-game bench time proportionally.

## Wall-time breakdown (EX-196 confirm, illustrative)

| Game seed | `wall_seconds` (panel) | `search_rollout_elapsed_ms` | Search share (approx.) |
| --- | ---: | ---: | ---: |
| 20263571 | 286.7 | 126,790 | **44%** |
| 20263572 | 361.6 | 182,612 | **50%** |

Opponent simming + CGP I/O consumes the remainder (**~50–56%** on these rows). Aggregate panel mean wall **~320 s/game** (10g confirm JSON).

## Options considered

| Option | Upside | Risk |
| --- | --- | --- |
| **Parallel `ex043` workers** (one game per process) | Near-linear speedup on multi-core for owner benches | Macondo/CGP bot file locks, RAM × workers, harder log attribution; needs prereg + seed manifest discipline |
| **Raise `MACONDO_CGP_BOT_TIMEOUT_SIM`** | Fewer bot timeouts | Does not reduce median wall; strength risk |
| **More rust throughput (slice C+)** | Lower search ms/decision | EX-196 showed spread unchanged; does not remove Macondo wall |
| **In-process opponent stub for dev** | Fast iteration | Invalid for ladder SC-RUN |

## Decision

**GO (memo-only)** for a **future** owner-run experiment: **parallel game workers** wrapping existing `ex043_macondo_panel.py` / `run_bench_external.py` with **one seed per worker**, **no** shared JSON write, merge step after join — **not implemented in Tier A**.

**NO-GO** for enabling parallel workers in CI or default scripts without new `EX-###` + ops checklist.

## Tier A scope

This memo satisfies M-148; implementation waits on owner priority after M-153.
