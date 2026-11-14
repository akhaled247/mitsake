# M-335 results: native depth-2 stage timing

**Disposition:** Strong diagnostic evidence that root move generation and root ranking are not the multi-second hot stage on this local-state distribution. The preregistered screen is not passed because repeated actions differed on two states and instrumentation overhead could not be compared with the previous binary. No algorithm or production default changes.

## Method and amendments

Registered stage instrumentation before code changes. Added non-overlapping Rust timers around `generate_plays_all*` and root candidate ranking/order selection; retained the existing broad full-call timer and defined residual as total minus the two measured stages. Timers are diagnostic only and do not alter ordering, random draws, scores, or cap semantics.

Generated 20 fresh NWL23 local games with seeds `333040-333059`, temperature-3 softmax-static-equity players. One eligible midgame state per game was selected mechanically. Each state had one warm-up and three measured decisions at identical state and reset RNG, using 12 candidates, 64 trials, and nominal 250ms cap. The cap is coarse; the feasibility call took 3.85s, and first five-repeat run was stopped after six states when it projected beyond the ten-minute budget. The registered repeat count was amended to three before restarting; each completed state was checkpointed. Final run took 512.5s.

The existing pre-instrumentation binary was not available for same-corpus timing, so profiling overhead could not be established. This preregistered gate remains unmet. A focused test initially exposed the expanded diagnostics tuple; the existing test was updated to check its two nonnegative timing fields, after which 27 focused tests passed.

## Results

- 20/20 states completed without harness errors; stage-time sanity checks passed.
- Median full-call time: **4,979.5ms** (per-state p90 9,207.2ms; max 9,817.9ms).
- Median root move generation: **2.31ms**; per-state p90 12.87ms; max 20.82ms.
- Median ranking/order: **9.61ms**; per-state p90 91.13ms; max 139.03ms.
- Median residual search: **4,967.7ms**; per-state p90 9,201.6ms; max 9,810.4ms.
- Residual share exceeded 80% on **20/20** states; movegen+ranking exceeded 35% on **0/20**. Median per-state fractions: movegen 0.054%, ranking 0.196%, residual 99.757%.
- Same state/RNG selected the same action in **18/20** states. The two unstable cases had completed-trial counts `[34,33,34]` and `[10,10,9]`, respectively; both were cut off by the time cap. Across all 60 decisions, mean completed trials was 35.15 and every decision reported a cap hit.

The stage-share condition is strongly supported, but the preregistered screen is classified **incomplete/failed**: exact action stability did not hold for all repeated calls and instrumentation overhead was not measurable against a baseline binary. The result is diagnostic rather than a verified performance improvement.

## Interpretation and follow-up

Direct legal-list generation (M-334: tens of milliseconds) and root ranking (M-335 median 9.6ms) together are too small to explain multi-second decisions on these states. The dominant residual includes the repeated trial search plus native binding preparation; this experiment does not yet separate rack draw, opponent reply enumeration, trial evaluation, or aggregation. Two action mismatches align with time-based stopping at different completed-trial counts, suggesting (not proving) a cap-induced stability issue.

Next, run a small fixed-work control with cap disabled and a fixed low trial count on the same states. If actions become reproducible, profile the residual by trial phase; if not, inspect hidden RNG/state mutation and parallelism. Do not change compute/default settings from this diagnostic.

## Artifacts

- Preregistration and amendments: [M-335 preregistration](M-335_native_depth2_stage_timing_preregistration.md)
- Raw per-state and per-repeat JSON: `M-335_native_depth2_stage_timing.json`
- Fresh local trace: `traces/M-335_local_softmax_states_333040.jsonl`
- Harness: `mitsake/scripts/m335_native_stage_timing.py`
- Rust timing instrumentation: `mitsake/scrabble_native/src/search.rs`, tuple bridge: `mitsake/scrabble_native/src/lib.rs`, `mitsake/scrabble_engine/native_bridge.py`
- No competitive seed was used; next strength seed remains `20266259`. Champion and EX-182 are unchanged.
