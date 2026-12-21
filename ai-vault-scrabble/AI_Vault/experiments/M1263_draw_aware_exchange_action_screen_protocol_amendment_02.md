# M1263 protocol amendment 02

Date: 2026-12-21

The 126303 seed block was retired after a rack-token type error. The 126304
block is also retired after 17 contexts completed and context 18 exposed an
incorrect runner assertion. No aggregate result was produced.

The runner required exactly 24 completed trials for every requested 6x4
baseline. In the opening context at frozen cohort index 17, native generation
reported four searchable roots and completed all 16 planned trials (4 roots x
4 trials). The registered six roots are a maximum, not a promise that six
roots exist. This was a runner validation error, not incomplete engine work.

The corrected completion check requires a returned play, one to six native
searchable roots, and exactly four completed trials per reported root. The
frozen 59-context cohort, 8 decision-seed replicates, held-out 32-world
evaluation, clustered bootstrap, threshold, and interpretation are unchanged.
The complete screen restarts from context 0 with fresh seeds 126305021,
126305121, and 126305221. The used 126304 seeds are not reused.

This remains a development value screen; it supports no strength or champion
claim.
