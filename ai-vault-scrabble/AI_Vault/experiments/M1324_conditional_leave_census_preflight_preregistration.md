# M1324 — conditional leave census preflight

## Question

Can a board-centered, independently generated leave evaluator use correctly weighted conditional full-rack samples at a cost practical enough for a held-out value pilot? This is a sampling and throughput preflight only; it cannot support a strength claim or change the champion.

## Mechanism

For each sampled public board, draw full seven-tile racks without replacement from the physical tile pool remaining after removing tiles on that board. Compute the native maximum legal score for each full rack. For every retained submultiset `L`, aggregate the board-centered score with physical-subset multiplicity `prod_t C(count_R(t), count_L(t))`. This multiplicity makes the full-rack draw conditional on containing the specified physical copies of `L`; a simple contains-leave average is not equivalent. Pool centered conditional values across boards, retaining support separately. Do not read, copy, or fit from KLV2 values.

## Frozen preflight

- Prove the multiplicity estimator exactly against exhaustive physical-index combinations on a small finite bag, for every leave of size 1–3, using a nonconstant deterministic rack score. Any mismatch stops the route.
- Collect the first qualifying public board in each of 12 fresh local development games, seeds `13240001–13240012`, using native max-score self-play for both seats: player 0 to move, bag count 20–45, and at least 10 board tiles. This makes board selection independent of KLV2. Remove all tiles already on each board before sampling evaluation racks. Do not retain the acting rack or unseen-tile multiset.
- On each board, draw 500 fresh physical seven-tile racks using deterministic sampling seed `13240210` and call the existing native maximum-score API. For each rack, enumerate all submultisets of sizes 1–5. Measure board collection and census time, lookup calls/second, candidate subrack visits, number of distinct leave estimates, and support distribution. No leave keys or values are written to the artifact.
- Stop if board collection or 6,000 native rack evaluations exceeds 120 seconds total on this local consumer CPU, or if exact multiplicity validation fails. This budget bounds the cost of a later independent train/holdout pilot; it is not an estimate of strength.

## Decision

A pass authorizes a separately preregistered, disjoint development value pilot that tests whether the centered estimator predicts paired terminal root-action differences under both fixed continuation policies. A pass does not authorize engine integration or an opponent match. A failed preflight rejects this census implementation for the current local budget; do not tune sample counts from the outcome.

## Research basis

MAGPIE documents both self-play leave generation and census leave generation. Woogles describes sampling plausible boards, enumerating drawn racks, evaluating each rack, and back-propagating values to possible leaves. M1324 implements an independent board-centered conditional-maximum-score census and explicitly validates its multiset weighting; these sources motivate the method but do not validate it for Mitsake.

- [MAGPIE leave generation documentation](https://github.com/jvc56/MAGPIE)
- [Woogles, “Wake up babe, new leaves just dropped”](https://blog.woogles.io/posts/2025-06-02-new-leaves/)
- [Richards and Amir, “Opponent Modeling in Scrabble” (IJCAI 2007)](https://www.ijcai.org/Proceedings/07/Papers/239.pdf)
