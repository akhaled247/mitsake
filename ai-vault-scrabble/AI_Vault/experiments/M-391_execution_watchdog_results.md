# M-391 ? watchdog probe invalidated by worker path error

The synthetic subprocess tests passed: a normally exiting child was collected, and a sleeping child was killed and reaped within the registered bound. The actual-root probe is **invalid**, not a timeout feasibility result.

Roots 4?7 each ran 64 native evaluator calls, then the worker failed opening its event file. The parent supplied a repository-relative path while launching the child with `mitsake` as its working directory. No move values, choices, regrets, or other evaluator outputs were persisted. The failure invalidates M-391; roots 8?13 were not started. No retry occurred.

This does not answer whether process isolation makes the protected workload feasible. M-392 should keep the frozen worker but pass absolute row/result/event paths from the parent, use a fresh set of eligible public roots, and verify the worker writes timing artifacts before counting any root.

See the partial progress journal and `M-391_execution_watchdog_results.json` for the exact failure and hashes. No strength inference or promotion action.
