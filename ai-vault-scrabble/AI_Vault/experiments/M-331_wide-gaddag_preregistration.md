# M-331: isolated wide-pointer GADDAG

## Hypothesis

Hypothesis: a GADDAG-only 64-bit node representation preserves the full legal-action set and exact all-legal softmax likelihoods while avoiding Macondo KWG's 22-bit child-pointer ceiling; on M-315's frozen 20 states ×64 rack worlds it will reduce paired median native likelihood time by at least 20%, without p90 regression, and remain below 2 GiB extra resident memory. The already observed full-index construction time is exploratory feasibility evidence only; no parity or timing panel has yet run.

## Treatment and control

- Treatment: standalone `WideKwg` GADDAG; 32-bit child pointer in the low node bits, GADDAG flags and symbol in disjoint upper bits. It has a separate in-memory static and cannot be read or written as Macondo `.kwg` bytes.
- Control: existing exact streaming-softmax move generator with compact deduplication disabled.
- Both use the same filtered NWL23 lexicon, board/cross masks, observed placements, equity evaluator, temperature 3.0, and 64 deterministic rack particles per selected state.

## Frozen procedure and gates

Use M-315's trace, row selection, and `_seed` derivation. Select its same 20 qualifying transitions; alternate control/treatment order by state. Compare every rack's legal-action count and normalized observed-action likelihood (absolute error <=1e-12), plus resulting posterior particles/ESS. Measure paired native call time. Run the separate full-NWL23 constructor process with OS-sampled peak working set. Gates are: exact parity for all 1,280 racks, median paired speed improvement >=20%, treatment p90 <= control p90, additional resident memory <2 GiB, and constructor <30 minutes.

No seed allocation, strength evaluation, default change, or promotion follows from this mechanism screen. Stop and archive any parity failure before interpreting timing. Frozen trace SHA-256 must match M-328/329's recorded value.

## Source and provenance

Representation derives from M-330's in-repository GADDAG prototype and Gordon (1994), [A Faster Scrabble Move Generation Algorithm](https://users.cs.northwestern.edu/~robby/uc-courses/22001-2008-winter/faster-scrabble-gordon.pdf). No external code is copied. This test evaluates the current exact likelihood workload, not playing strength.
