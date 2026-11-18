# M644 exact reply argmax audit

**Disposition: exact parity passed; runtime gate failed.** This is infrastructure evidence only. It does not evaluate M643's candidate-support hypothesis.

The 12 frozen fixtures passed complete Python/Rust legal move identity parity. Native rank-one equity selection matched the Python full-list maximum action and equity on all 12 fixtures. The median fixture-level speedup over native full-list generation plus Python equity was **1.213x** (range 1.077x–1.394x), below the preregistered 5x requirement. The audit completed in 6.66 seconds. The treatment still constructs and sorts the full native legal-play vector, explaining why it saves only Python conversion/evaluation overhead; it is not sufficient to make M643's 516,016 reply evaluations fit the cap.

The existing Rust move generator also exposes a separate single-best-static-equity traversal that tracks only the current best action while scanning. M645 preregisters an independent parity/runtime audit of that streaming path on fresh fixtures. M643's partial outcomes remain unopened and unadjudicated. No Macondo seeds, strength results, production defaults, or champion settings changed.

## Reproduction

From `mitsake`:

```powershell
.\.venv\Scripts\python.exe scripts\m644_exact_reply_argmax_audit.py collect
.\.venv\Scripts\python.exe scripts\m644_exact_reply_argmax_audit.py freeze
.\.venv\Scripts\python.exe scripts\m644_exact_reply_argmax_audit.py run
```

The frozen fixture, implementation freeze, and complete results are adjacent. SHA-256 values: fixture `7c07c66de362b70cd3fed8ff1f00189e716e0ac8713158822ae77eb221d463f7`; freeze `79d76a055449fad9d75ec2a02ae809ad8444ae08198c2b6b468c984d4664373d`; results `51d7139c0544de43f3dbb9a2a6aa444eecd9d5a5af80bf531803d691fbca46a0`.
