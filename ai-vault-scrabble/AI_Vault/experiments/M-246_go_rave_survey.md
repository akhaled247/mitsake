# M-246: Go RAVE and action-feature transfer

## Survey result

The Go ladder still has a distinct untried mechanism after Mitsake's PUCT allocation and progressive widening experiments: Rapid Action Value Estimation (RAVE), based on All-Moves-As-First (AMAF). Gelly and Silver's primary paper estimates a move's value both from direct visits at the current node and from later occurrences in sampled continuations, blending the quick but noisy AMAF estimate with the increasingly reliable direct estimate ([“Monte-Carlo Tree Search and Rapid Action Value Estimation in Computer Go,” *Artificial Intelligence* 175(11), 2011](https://doi.org/10.1016/j.artint.2011.03.007)).

## Transfer to depth-2 Scrabble search

Scrabble placements are state-specific, so the same board action rarely recurs across sibling branches. A useful shared action feature is the exact **rack leave** after a candidate move: separate placements that leave the same physical tile multiset can share an early rollout estimate of that leave's future usability, while retaining the candidate-specific board-response estimate.

For each candidate, accumulate direct trial value/count as today. Also pool value/count from sibling candidates with the same rack-leave signature, excluding the candidate's own samples. Blend direct mean and sibling leave-class mean with an AMAF-style beta:

`beta = n_shared / (n_direct + n_shared + 0.04 * n_direct * n_shared)`.

Use `Q = (1-beta) * direct_mean + beta * shared_leave_mean` only for the final candidate ranking. Keep every candidate's trials, rollout values, sampled worlds, fixed budget, rank pool, and EX-182 court unchanged. If no other candidate has the same leave, preserve its direct mean. This tests evidence sharing only; it is not a PUCT/allocator retune.

The feature abstraction may be too coarse because board location and opponent replies matter. The frozen blend coefficient makes the risk measurable; report how many roots share a leave, shared sample counts, and the mean absolute adjustment. No copied source, code, or Go data is used.
