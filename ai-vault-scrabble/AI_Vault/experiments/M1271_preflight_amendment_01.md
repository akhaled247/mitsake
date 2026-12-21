# M1271 preflight amendment 01

Date: 2026-12-21

The first seedless smoke used seed 12710801 and completed the raw arm, but its
outcome-excluding audit stopped because the audit wrapper queried metadata keys
`search_candidates` and `search_trials`; EX-043 records these as `candidates`
and `trials`. No official seed was invoked and no game outcome was inspected.
The failed audit artifact and raw smoke files are preserved unchanged.

Correct the wrapper to validate the recorded `candidates` and `trials` fields.
Run both arms on fresh development seed 12710803 under new `M1271_smoke2_*`
artifact names, then require both legal replay and clock audits to pass before
creating the official source/dependency freeze. The official seed block,
arms, clocks, primary outcome, bootstrap, decision thresholds, and stop rules
are unchanged. Seed 12710801 remains development-only and is not reused.

The first launch attempt also stopped before freezing or changing the seed row:
its PowerShell stdout/stderr capture files were mistakenly classified as
official panel outputs, so their already-created log files triggered the
absence check. The launcher capture paths now use distinct preflight-attempt
names; official panel output paths and absence checks are unchanged. The
failed launcher log is preserved.

The next launch attempt also stopped before freezing or seed invocation. The
inherited M1258 dependency manifest references 435 unavailable files from a
previous Python 3.13 venv; the current local venv is Python 3.15. The M1271
freeze now carries forward and hashes every still-present inherited dependency,
records every unavailable inherited path and the parent-manifest hash, and
hashes the current package set and loaded native binary. This records current
runtime identity without fabricating missing files or changing match gates.

The subsequent launch stopped after successfully writing a pre-invocation
freeze but before changing the seed row. Its uniqueness check used PowerShell
`Split()` with a pattern containing `|`, which is regex syntax. The check now
uses ordinal literal search; the abandoned preflight freeze is preserved under
an attempt-specific name, and a new canonical freeze will be generated before
any official invocation.
