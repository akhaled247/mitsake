# M537 retry3 amendment

Retry2 started the history-aware helper but exceeded the registered runner's 15s outer timeout. The Python runner raised `TimeoutExpired` without writing its JSON output, so parity and telemetry were not captured. The process was terminated; no conclusion is drawn.

Retry3 adds an explicit `MACONDO_BOT_VALIDATE_ONLY` preflight call that stops after history/CGP parity, captures timeout stdout/stderr, and then makes one inference call at leaf budget 1 (same state, seed, thread, 3s move context, CGO build, and no known opponent rack). The smaller fixed leaf budget limits the diagnostic runtime; no strength inference. Distinct artifacts and a new freeze are required. The original and retry1/retry2 outcomes remain preserved.
