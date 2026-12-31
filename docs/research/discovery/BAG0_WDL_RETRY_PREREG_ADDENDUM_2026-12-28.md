# Bag-empty exact WDL certification retry: coverage addendum

**Status:** development addendum before the second cohort outcome; same
prespecified gates as `BAG0_WDL_RETRY_PREREG_2026-12-28.md`, no threshold
changes.

The first 128-root cohort (`seed_base=963000000`, 2,000 ms per candidate,
3,000 ms reference) produced:

- candidate proof coverage `724/768 = 94.27%` (below the prespecified 95% gate);
- reference resolution `122/128 = 95.31%`;
- `8/128` changed actions; reference WDL delta `+0.08197` CI
  `[+0.02459, +0.15574]`; static MP delta `+0.02344` CI
  `[+0.00391, +0.05078]`; static spread delta `+0.367` CI
  `[-0.375, +1.219]`.

Diagnosis: 44 candidate proofs hit the 2,000 ms slice; reference resolution
already passes, activation passes, and WDL/MP point estimates are positive.
To address candidate timeout coverage without changing thresholds, rerun on a
new fresh cohort (`seed_base=965000000`, 128 close-margin bag-empty roots,
same |margin|<=30, tiles 7–10) with **3,000 ms per-candidate budget** and
3,000 ms reference, parallelized across 8 workers. The same gates apply:
candidate coverage >=95%, reference resolution >=90%, changed >=7/128,
bootstrap WDL delta CI lower >0, static spread mean >=0. No Macondo panel is
started until these gates pass.
