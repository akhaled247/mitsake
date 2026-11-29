# M768 recovery record

M768 is invalidated due an interim spread being exposed while checking the first completed cluster's integrity. One cluster, seed 20297208, ran successfully. The spread was viewed but not used for inference or tuning. All seeds 20297208-20297239 are retired; the original preregistration and source freeze remain intact. The initial output directory was `M-755_data/20297208`; a byte-identical copy is preserved at `M-768_data/20297208`.

Next available official seed: 20297240. M769 must be preregistered and frozen before invoking that seed. It may retain the exact M768 package and criteria, but must use a new independent seed block and a collector/monitor that does not expose game outcomes until collection is complete.
