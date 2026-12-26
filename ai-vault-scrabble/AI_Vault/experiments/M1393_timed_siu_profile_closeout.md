# M1393 closeout — phase cohort activation failed

**Disposition: stopped before any timed Macondo search.** The fresh deterministic trajectory reached two middle-game and two bag-empty states, but skipped bag=1 entirely. The preregistered six-position cohort therefore could not be formed. No opponent outcome or move value was read; no timed profile feasibility result is claimed.

The failure is a cohort-generation issue: one legal play can draw the remaining tiles from bag=2 and jump directly to bag=0. A new preregistration will construct one-tile pre-endgame fixture states from fresh bag=2 public positions by taking a legal single-tile branch, while preserving independent seeds for fixture generation. Existing SIU wrapper changes remain an opt-in implementation and have only focused protocol-test evidence so far.
