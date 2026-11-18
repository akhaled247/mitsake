# M669 resource reporting correction

The frozen evolution run recorded total wall time (254.4003 seconds), and the development and held-out labelers recorded their elapsed times. Peak process memory was not captured by the runner, despite being listed as a requested report item in the preregistration. The process is no longer running, so peak memory cannot be reconstructed reliably; no second evolution or label run will be launched for telemetry.

This is a reporting deviation only. No memory ceiling or memory-based advancement gate was preregistered. Program counts, source/cohort hashes, exact values, held-out metrics, CI, and advancement criteria are unchanged. Record the missing peak-memory measurement as unavailable; do not infer it from current process state.
