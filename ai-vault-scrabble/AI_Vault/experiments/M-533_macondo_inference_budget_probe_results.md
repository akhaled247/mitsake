# M533 CGO-enabled inference-budget replication

**Status:** BUDGETED_HELPER_GATE_FAILED. Fixed-position feasibility only; no strength inference.

- The preregistered M532 3.000s process-wall threshold and repeatability requirement were applied unchanged to the same CGP, fixed seed, settings, and three repeats per budget. This is a diagnostic replication, not an independent sample.
- The frozen helper was actually built with `CGO_ENABLED=1` using MSYS2 UCRT64 GCC 16.2 (binary SHA-256 `3c9b89e4ce339203cc4f151291fa1b1009d6fd6c288f21ee1c10554d47a2fae9`; `go version -m` confirms CGO_ENABLED=1).
- Budget 50: median/max 3.093/3.113s. Budget 100: 3.101/3.108s. Budget 200: 3.099/3.109s. All nine budgeted calls exceeded 3.000s. All budget groups had at least 2/3 action agreement. Gate failed, no retries or threshold changes.
- Reporter deviation: the copied runner retained M532's hard-coded `cgo_enabled_for_isolated_helper=false` and ?no compiler? note. These fields are incorrect for M533; they do not alter the timing rows. Pre-run freeze, executable hash, and Go build metadata establish the actual CGO-enabled build. The raw JSON is preserved unchanged; see the integrity audit and this correction.
- The CGO-disabled build was not the cause of M532's threshold miss on this diagnostic state. This does not establish general deadline tails, opponent ranking, or playing strength. No competitive seeds were consumed; no product defaults, champion, or EX-182 criteria changed.

Artifacts: preregistration, runner, pre-run freeze, raw JSON, metadata correction in this report, integrity audit, and isolated helper source/build.
