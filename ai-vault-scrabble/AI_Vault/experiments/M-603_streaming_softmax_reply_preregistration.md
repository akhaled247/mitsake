# M603 preregistration: streaming full-support softmax reply sampling

**Date:** 2026-11-14. **Class:** algorithm and mechanism diagnostic; no strength inference or default change.

## Motivation and hypothesis

M602 rejected the exact full-support T4 reply policy on its preregistered five-pair harm boundary and found doubled rollout time. Source inspection identifies a concrete implementation cost: native depth-2 maps full support to `generate_plays_topk_static_equity(..., usize::MAX)`. The scanner maintains a sorted top-K vector, sorting and truncating it after each legal play. A categorical draw does not need ranked storage.

**Hypothesis:** an online weighted-reservoir sampler can produce the same categorical distribution as `softmax(static_equity/4)` over every unique legal play while using O(1) reply storage and one utility evaluation per legal play. On representative fixed board/rack states, it will preserve the distribution and reduce reply-selection time versus the M602 full-support collector.

This isolates compute overhead from the M602 policy outcome. It does not test whether the T4 response model is calibrated for hidden hypothetical states, and it does not claim the sampled policy is stronger.

## Algorithm

For legal reply utilities `x_i` and temperature `T=4`, maintain the running maximum `m`, normalizer `Z=sum(exp((x_i-m)/T))`, and one selected reply. When a new `x` arrives, rescale `Z` if `x>m`; set its scaled weight `w=exp((x-m)/T)`; replace the current sample with probability `w/(Z+w)`. Update `Z`. This is weighted reservoir sampling with a log-sum-exp scale and yields exact categorical softmax in real arithmetic. Use one seeded uniform per distinct legal play, and preserve the existing canonical duplicate-elimination rule.

## Frozen mechanism experiment

1. Add the sampler to native move generation and route it through a separately named opt-in reply mode. Keep M602's implementation available as the reference collector.
2. On a tiny deterministic lexicon/position with a complete legal-play list, compare empirical frequencies from 100,000 seeded draws against independently computed `exp(equity/4)` probabilities. Pass if total variation distance is at most 0.02; also require repeatability, legal transition validity, no-play behavior, full unique-action count, and exact agreement with the reference weights within floating tolerance.
3. Benchmark both implementations on 12 fixed legal board/rack pairs: six opening/midgame board snapshots selected by a preregistered deterministic index from the frozen M602 control turns and two fixed seven-tile racks per board drawn from each board's reproducible unseen-tile pool. Freeze all positions/racks in a checked-in JSON fixture before timing. Run 30 repetitions per position/method in alternating order after 5 warm-ups; report median and per-position ratio, candidate count, allocation/peak retained replies, and full equity evaluations.
4. Runtime mechanism passes only if streaming median time is at least 25% lower overall, at least 8/12 positions improve, and all positions return every unique legal play count without truncation. Correctness failure or distribution failure rejects implementation immediately. A slower result rejects the performance hypothesis, even if distribution is correct.
5. No game panel, strength claim, seed consumption, or default change in M603. If the sampler passes, a separately preregistered fresh-seed harmfulness screen may assess whether the efficient implementation makes the exact M602 policy practical; it cannot erase M602's negative outcome. Model calibration remains a separate unresolved question.

## Falsification and analysis

The algorithmic claim is falsified if seeded draws do not match the exact softmax law within the registered frequency tolerance, if any legal unique action is omitted, if canonical deduplication differs, or if the measured runtime gate fails. A correct but slower sampler remains a valid correctness result and a rejected performance hypothesis. Any discrepancy between the probability test and benchmark action counts invalidates timing interpretation.

## Provenance

The implementation target is the existing native scanner in `mitsake/scrabble_native/src/movegen.rs` and depth-2 branch in `search.rs`; M602 source freeze and report are preserved. No external code is copied. All tests, fixtures, and results will be archived under M603 before deciding on another policy test.
