# Session 225 ? M-391 worker path error

Synthetic watchdog tests passed before freeze, but the actual M-391 probe was invalidated by a path bug. Roots 4?7 each completed 64 native evaluator calls, then failed opening the heartbeat file because the parent passed a relative repo path while the worker cwd was `mitsake`. The process was reaped; roots 8?13 were not started. Move values/choices/regrets were not persisted. No retries.

M-391 cannot establish watchdog feasibility or algorithm merit. A new preregistered M-392 should reuse the frozen worker but pass absolute paths, verify heartbeat/result files before counting completion, and use fresh eligible public root indices 8?17. Keep the subprocess hard timeout, no retries, public trace/audit only, and discard all move/value outcomes.

Artifacts: M-391 preregistration/freeze/runner/worker/tests and partial result/progress/report. Champion/default/EX-182 unchanged; no commit.
