# M690 preregistration amendment 01

**Date:** 2026-11-16, before M690 outcome data, cohort collection, or seed invocation.

Clarify the preregistered independent-reference stability gate: for each development position, build two disjoint 128-scenario reference matrices from the same four frozen root actions. A position is stable when both batches select the same highest-mean action (native-order tie break). The development stability gate passes only if at least **10 of 12** positions are stable. This check is performed without changing the 128-scenario batch size; failure stops M690 as an inadequate reference and leaves heldout outcomes unopened. It does not change the paired simple-regret primary metric or its interval-based outcome criteria.

Clarify scenario domain: use the explicit `exploration` versus `reference` namespace in the M690 scenario hash, with separate batch identifiers for reference batch 1 and batch 2. No treatment may access reference or second-reference values before its 24 exploration calls and action recommendation are fixed. This amendment formalizes the disjoint seed domain already required by the preregistration; it changes no hypothesis, sample counts, promotion criteria, or seed ranges. No seeds or outcome values have been used.
