# M-341 preregistration: split post-reply trial work

## Question and hypothesis

M-340 found post-reply transition/value work >=60% of non-reply trial time in 20/20 states. This interval includes the acting player's response generation and refill/mask work. Does response move generation account for >=60% of that post-reply interval on most states?

H341a: own response generation at the odd ply is >=60% of post-reply time on >=16/20 states. H341b: refill draws plus cross-mask updates are >=60% on >=16/20. Otherwise classify as mixed and inspect the per-state profile; do not pick a phase from median alone.

## Instrumentation

Under the existing opt-in profiling flag, add accumulators in `depth2_trial_value` for (1) own response selection/generation on odd plies; (2) own-rack refill draws on odd plies; (3) cross-mask update/rebuild after the opponent reply; and retain opponent reply generation and total trial body. Define post-reply remainder as trial body - opponent reply time - setup time; these subphase timings must be non-overlapping within that remainder. Timer instrumentation must not alter control flow or RNG.

## Method and gates

Use the M-335 20-state local corpus; 12 candidates, 8 trials per candidate, 60,000ms cap; one warmup and two measured profiling-on/off pairs per state in one process. Alternate order, reset RNG, compare exact action and work counts, require no cap hits. Paired median on/off overhead <=10%; all stage totals finite, nonnegative, and subphases sum to no more than post-reply remainder +2ms. Five-minute wall cap.

Support H341a or H341b independently if the corresponding share is >=60% on at least16/20 states. If neither reaches that level, classify mixed. Quality failure invalidates phase claims; keep all defaults unchanged.

No competitive game seeds or strength claim. Registered 2026-11-07 before M-341 code changes/results.
