# M-328: Streaming exact all-legal softmax accumulation

## Hypothesis

M325 shows exact native likelihood cost rises strongly with the number of legal actions. M327 established that a top-K generator still scans and scores the full move set, so truncating retained actions does not reduce the dominant work. The current exact native path materializes every scored legal play and then makes another pass to calculate a softmax denominator.

Hypothesis: accumulating the exact softmax denominator online during legal-play generation, while retaining only the observed action's exact value and the running log-sum-exp, will preserve probabilities exactly and reduce allocation/second-pass overhead. The legal move generator and evaluator remain unchanged.

## Frozen method

- Implement a separate opt-in native function; do not change the existing all-legal path or agent defaults.
- For each play, deduplicate and score as today, then update a numerically stable streaming log-sum-exp and observed-action value. The result must account for every legal move exactly once.
- Compare old and streaming APIs on the same 20 M315 states and 64 common rack worlds per state. Alternate execution order by state.
- Verify every probability and legal count matches within absolute 1e-12, including blank, duplicate-letter, observed-action-missing, and empty-play fixtures.
- Record paired per-state median/p90/max latency and peak retained-play count if measurable.

## Gates

Correctness is mandatory: any mismatch or missing legal action rejects the implementation. A mechanism screen passes only with all 20×64 parity pairs, at least 15% paired median speed improvement, and p90 no worse than the old path. If parity passes but speed does not, conclude materializing plays was not the principal cost and do not integrate the path into posterior updates.

This is a native feasibility diagnostic only. No live-reply refit, strength panel, champion/default change, or benchmark-seed use is permitted from M328.

## Bound and reproduction

One opt-in implementation, native build, focused correctness fixtures, and 20-state paired timing screen; 30-minute wall cap. Preserve all raw outputs. The result command will be recorded when the runner is complete.
