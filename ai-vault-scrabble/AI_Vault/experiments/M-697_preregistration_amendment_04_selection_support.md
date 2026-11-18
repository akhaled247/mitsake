# M697 preregistration amendment 04: rack-independent public-state support

**Date:** 2026-11-17. **Timing:** before implementation freeze, state generation, or seed use.

## Correction

The initial collector required the realized hidden rack to have 4-40 legal plays. That selection rule would condition the sampled rack on a hidden-rack property while the predictor used the unconditioned physical-subset prior, biasing calibration. It also recorded the realized legal-play count in the public state/action stream, which is not public Scrabble information. No M697 source seeds or state rows have been used; no label-blind prediction or scoring occurred.

The corrected collector accepts a source state exactly when the realized rack has at least one legal play; there is no upper legal-play-count filter. The synthetic observation is necessarily a legal play. Candidate racks with no legal play have zero likelihood for that observed play, so the ordinary action likelihood already accounts for this support restriction. The exact native likelihood is evaluated over complete legal support for every candidate rack. Neither source-state nor observation records expose the realized rack's legal-play count.

Source seed and turn index are private label fields only. Public state identifiers are opaque random tokens, not encodings of source seeds or turns, so a predictor cannot reconstruct a seeded RandomAgent trajectory from the public identifier.

This changes no split, seed frame, quota, policy, action-sampling procedure, posterior, score, statistical threshold, or runtime gate. The frozen implementation and Tier 1 test set must include this correction. If a candidate-rack likelihood is undefined or non-finite, the cohort fails closed; do not impute support or change the prior after collection.
