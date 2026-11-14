# M526 preregistration: replayed M524 overrun at equal 3s deadline

**Date:** 2026-11-13. **Class:** single-position runtime feasibility diagnostic; no strength or promotion inference.

## Hypothesis

The 750ms decision reserve may prevent a 3,000ms total-decision overrun on a reproducible difficult state, while preserving a completed legal action. M525's fresh Greedy trajectories produced no 3s control overruns and therefore supplied insufficient stress exposure. The M524 control trace contains a 1,334.975ms decision at its 1,200ms cap (native call 1,312.517ms), providing a previously observed stress position.

## Frozen procedure

- Reconstruct M524 control seed **20269665**, game index **17**, before turn **11** from `M-524_control.jsonl` by replaying the preceding recorded plays from the seed.
- Require every replayed board and post-move score to match the trace, then require the target board, player, scores, bag count, and acting rack to match. Abort without timing if any check fails.
- Warm Rust/NWL23 move generation once and exclude warmup from decision timings.
- Compare reserve **0ms** and **750ms** with total deadline and rollout cap both **3,000ms**, using the frozen EX-182 search settings recorded in the script. Four repetitions per arm, same per-repetition RNG seed across arms, alternating arm order.
- Record elapsed time, overrun, native search time, cap hit, completed trials, and move. Maximum 180 seconds.
- This is a development-only fixture selected from a retired strength panel. No external benchmark seed is consumed and no strength result may be inferred.

## Gate and interpretation

Fixture gate passes only with at least two control overruns, zero treatment overruns, and treatment maximum at or below 3,000ms. A pass supports reserve feasibility on this one state only; it does not authorize a strength panel. A failed gate means the proposed reserve is not demonstrated on the fixture. Replay mismatch invalidates the run. No thresholds or settings may change after timing begins.

## Artifacts

- Implementation: `mitsake/scripts/m526_recorded_overrun_feasibility.py`
- Frozen implementation hashes: `M-526_implementation_freeze.json`
- Raw results: `M-526_recorded_overrun_feasibility.json`
