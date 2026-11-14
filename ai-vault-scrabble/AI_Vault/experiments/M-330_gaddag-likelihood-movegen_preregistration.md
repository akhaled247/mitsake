# M-330: GADDAG move generation for posterior likelihood

## Source and transferable mechanism

Steven Gordon's 1994 paper, [“A Faster Scrabble Move Generation Algorithm”](https://users.cs.northwestern.edu/~robby/uc-courses/22001-2008-winter/faster-scrabble-gordon.pdf), describes a GADDAG encoding a reversed prefix, separator, and forward suffix for every split in a word. The representation lets move generation begin from board hooks without exploring ambiguous DAWG prefixes. Gordon reported more than 2× average generation speed at roughly 5× the minimized DAWG size on the paper's lexicon and hardware. That historical result is a hypothesis source, not evidence for mitsake's current lexicon, Rust code, or posterior workload.

M325 found legal-action count strongly predicts exact posterior cost. M328 and M329 preserved exact probabilities but improved paired median native time only 3.4% and 9.8%; top-K did not reduce traversal. The next structural candidate is a GADDAG-backed exact legal-move enumerator for the repeated rack-likelihood workload.

## Hypothesis and scope

Hypothesis: a compact, lexicon-derived GADDAG can enumerate the exact same legal plays and static equities as the current trie scanner while reducing median native likelihood time by at least 20% on the frozen M315 rack batches.

This is a bounded move-generation feasibility study. Build a parallel experimental representation from the currently authorized lexicon data; do not copy implementation code from the paper or external repositories. Keep current trie generation and every production default unchanged.

## Frozen comparison

- Prototype GADDAG construction from the same lexicon and query only the M315's frozen 20 states ×64 rack worlds.
- Compare the complete deduplicated legal-play placement set, score, and equity with the current generator on every rack. Include explicit blank, repeated-letter, single-tile dual-axis, and seven-tile fixtures.
- Pair old/new timing per rack batch, alternate order by state, and record build time, resident memory, generation time, likelihood time, actions visited, and actions returned.
- Set an implementation memory ceiling of 2 GiB for the extra GADDAG index. If construction exceeds the ceiling or cannot complete within 30 minutes, stop and preserve the failure.
- Do not run the M310 reply-fit audit or any strength panel until exact parity and the speed gate pass.

## Local feasibility finding

The filtered NWL23 `Lexicon` set contains 196,601 words and produces 18,644,029 transformed symbols before sharing/minimization (corrected from the initial estimate). Existing `Kwg` arc pointers are limited to 22 bits (4,194,304 nodes). The prototype measured 4,663,380 minimized nodes, which cannot be represented in that format. M-330's result records the feasibility failure; a separate wide-pointer prototype is M-331.

## Gates

Correctness requires exact legal-action set and score parity on all fixtures and all 1,280 sampled racks. The mechanism screen passes only if median paired likelihood-time improvement is at least 20%, p90 does not regress, and extra resident memory stays below 2 GiB. Otherwise reject the representation for this workload and continue from the measured bottleneck.

No seed allocation, strength claim, production integration, champion change, or promotion follows from M330.

## Reproduction

The prototype builder and timing command will be appended to the result record. Input source is the M310 trace and M325/M315 selected-state reconstruction; all artifacts remain under `AI_Vault/experiments/`.
