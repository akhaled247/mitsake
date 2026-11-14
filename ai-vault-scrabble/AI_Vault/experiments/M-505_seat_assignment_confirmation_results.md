# M505 seat-assignment confirmation results

**SUPPORTED in this cohort; no general strength or promotion inference.**

- Games/pairs: 400/200
- W/D/L: 179/1/220
- Primary start-minus-second delta: 26.66, SE 11.09, paired t95 df=199 [4.79, 48.53]
- Pair-average spread: -3.44, t95 [-11.93, 5.04]
- Starting-seat mean: 9.88; second-seat mean: -16.77
- Turn rows: 9736; summed decision wall time: 8732.3s

This is the independent M505 seed block only. M500 and M504 are not pooled.

## Execution and provenance deviations

Segment 1's runner emitted an interim score summary on stdout despite the preregistered no-interim-reporting rule. The summary was exposed, but all four segments, the sample size, settings, and thresholds remained fixed; segments 2-4 exposed only sanitized progress counts. See `M-505_interim_reporting_deviation.md`.

The four raw result JSONs carry the EX043 fallback `opponent_version` string for v0.13.8 because `EX043_OPPONENT_VERSION` was omitted. The actual Macondo executable, cgo-1p2 helper, v0.13.9 transformer model, and ORT 1.29.1 DLL hashes all match the M505 freeze, and each command explicitly selected the v0.13.9 paths. This is a metadata-label defect, not a runtime version mismatch; preserve the raw files. See `M-505_version_label_deviation.md`.
