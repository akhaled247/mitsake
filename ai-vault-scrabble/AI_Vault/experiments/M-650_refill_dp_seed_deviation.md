# M650 refill-DP pilot seed deviation

**Date:** 2026-11-15. During preparation of the preregistered refill-DP reuse runtime test, the harness freeze still contained the previous shared-movegen block, seed 65030101. The runner was launched and produced one 64-particle update in 12.774 seconds using this already retired seed. This is a protocol deviation and is **not** a valid M650 refill-DP result. Do not combine it with either prior 65030101 attempt, inspect it for predictive outcomes, or use seed 65030101 again.

The invalid output is retained as `M-650_invalid_reused_seed_attempt.json`. The earlier valid shared-movegen screen record reports its own first 65030101 update at 11.913 seconds; the repeated-seed output replaced the earlier `M-650_shared_movegen_runtime.json`, so the original raw detailed JSON is not recoverable. Preserve the command result in this note and classify the first shared-movegen run as valid single-state runtime evidence and the repeated run as invalid/unusable. Neither used Macondo games or rack labels.

The source script has been corrected to seeds 65030201-65030205 and a distinct output filename. Before proceeding, freeze all code again and verify the new seed list in both the preregistration and manifest. The corrected block remains unused. No external Macondo seeds were reserved or consumed; next external seed remains 20271228.
