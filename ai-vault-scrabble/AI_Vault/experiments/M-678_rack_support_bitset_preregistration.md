# M678 preregistration: rack-family compatibility bitsets

**Date:** 2026-11-16. **Class:** runtime/correctness infrastructure stepping-stone; no family streak change. **Data:** deterministic synthetic multiset fixtures only; no game seeds.

## Hypothesis

For a finite support of hidden racks, maintaining rack compatibility as a bitset indexed by tile-use requirements yields the same surviving racks as checking each rack independently, while reducing the cost of each GADDAG path extension from a scan over all racks to a small number of bit operations. This is a necessary component for (but not evidence of) a shared multi-rack GADDAG traversal.

The intended full algorithm carries a compatible-rack mask through each shared lexicon/board path. Natural-letter and blank branches update distinct tile requirements; paths with an empty mask can be pruned. At a complete move, each supporting rack's equity contribution still has to be accumulated separately. This preregistration tests only the exact compatibility component and its microbenchmark, not move-generation parity or end-to-end speed.

## Deterministic fixtures

Construct complete rack supports from small physical pools containing duplicate letters and blanks, including a 7-tile rack domain and a late-bag-sized domain. Generate every feasible tile-use multiset up to 7 tokens, with separate natural and blank tokens. For each requirement, compare the bitset support with an independent per-rack Counter-subtraction oracle. Require exact mask identity, correct empty-support pruning, and no mutation of sibling traversal states.

The performance fixture performs 100,000 deterministic compatibility queries against the same rack support, with query order and requirements frozen in the implementation. Compare bitset transition time against the straightforward per-rack oracle; report timings and never interpret the synthetic speed ratio as end-to-end move-generation speed.

## Gates and interpretation

Correctness requires exact support identity on all requirements and tile counts, including repeated tiles and blank assignments. Any mismatch rejects this component. The microbenchmark is informative only; no minimum speed ratio is a pass gate. A bitset component pass authorizes a separately preregistered GADDAG integration prototype with legal-move and softmax parity tests. It does not validate the shared-traversal algorithm as a whole, establish latency improvement, or authorize Macondo data, strength claims, production integration, or promotion.

## Source transfer

The specific transfer is multi-query automaton traversal: use one GADDAG path frontier with a mask of rack queries still compatible with the consumed token prefix. Gordon's 1994 GADDAG gives the lexicon-path algorithm but does not propose rack-family masks. The bitset state is independently derived and must be tested against per-rack semantics; no external code is copied.

Source: Steven A. Gordon, *A Faster Scrabble Move Generation Algorithm* (1994), https://doi.org/10.1002/spe.4380240205.
