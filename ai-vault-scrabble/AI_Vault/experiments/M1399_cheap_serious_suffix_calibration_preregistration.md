# M1399 preregistration — cheap vs serious continuation calibration

## Question

On fresh public states where current Mitsake depth-one and static score rank one select different legal actions, does a cheap static max-score suffix preserve the paired action-value ordering under the M1328 serious Macondo-facing continuation? Reference-specific calibration only; no whole-game strength claim.

## Fixed cohort

Collect 12 first-eligible player-0 public roots from deterministic max-score self-play, seeds `13990101`–`13990112`, with bag count 20–45 and at least 10 board tiles. Freeze current 6×4 depth-one and complete-list static score-rank-one actions. Include unchanged roots as zero. If fewer than four roots disagree, stop before worlds. Eligibility and action selection are outcome-blind.

For each changed root, sample two distinct hidden-rack/bag assignments from its public unseen multiset with SHA-256 namespace `M1399:<root-seed>:<world-index>`. On every world, force each action, then run (a) cheap native max-score continuations for both players and (b) serious current 6×4 vs Macondo v1.0.8 Zig `go auto movetime 2000`. Both cheap and serious game arms, and the independent replay, use exactly the same world-derived `M1328:game:<world-id>` game RNG seed. Serious actor clocks: Mitsake one worker, Macondo four fixed threads, 2,000 ms per decision. At most 96 terminal continuations.

## Integrity and measure

Replay every public action and require legal transition, score equality, tile conservation, and terminal completion in all arms before aggregate outcome analysis. Persist aggregate W/D/L, spread, runtime and public root IDs only; no hidden assignments or action traces. Stop immediately on an integrity mismatch and do not inspect outcome aggregates.

Per changed root, average two-world current-minus-static MP/spread deltas for each suffix. Informative roots have both cheap and serious mean MP deltas with absolute value >=0.25. Primary screen is root-level sign agreement. Also report all-root deltas including unchanged zeros, correlation, transitions and runtime. Use 20,000 root-cluster bootstrap resamples with seed `13990123`. Advance to independent larger calibration only if at least 6 informative roots, sign agreement >=0.70, and its 95% bootstrap lower bound >0.50. With fewer than 6 informative roots, do not estimate the sign gate; otherwise close without a reliable cheap proxy. Criteria fixed before invocation.

## Limits

No official match seeds, strength/ladder inference, or champion/default change. Macondo v1.0.8 assets remain local. M1398’s RNG-domain replay failure is closed and its cohort is not reused.
