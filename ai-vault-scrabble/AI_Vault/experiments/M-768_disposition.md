# M768 disposition: confirmation invalidated before cohort completion

**Status:** invalidated by interim strength-outcome exposure; no confirmation claim.

The frozen first seat-swap cluster (seed 20297208) completed with valid process and turn integrity. The cluster runner used its inherited M755 artifact-directory default, so the M768-labeled files first landed under `M-755_data/20297208`; they were copied byte-for-byte into `M-768_data/20297208` for the preregistered aggregator, with the original files preserved. This path mistake did not alter engine inputs or game outcomes.

During the subsequent integrity check, the aggregation probe printed the cluster's spread along with integrity fields. That exposed an interim strength result before the remaining clusters, violating M768's frozen no-interim-analysis rule. The value is preserved in the raw panel but is not used as strength evidence or for tuning. M768 is invalidated, not a negative result. Retire the entire reserved block 20297208-20297239, including the 31 uninvoked seeds; do not reuse them.

No code, package, metric, threshold, or analysis rule was changed in response to the exposed value. A fresh preregistered confirmation will use a new seed block beginning at 20297240, the same frozen M752 package and criteria, and a serial driver that reports only process-integrity status while collecting. Outcomes will be opened only after all scheduled clusters finish or a preregistered integrity stop occurs.

No champion/default or promotion decision follows. The next fresh official Macondo seed is 20297240.
