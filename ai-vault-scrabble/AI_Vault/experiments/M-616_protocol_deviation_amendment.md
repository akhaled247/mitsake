# M616 protocol deviation: early control output

**Date:** 2026-11-14. **Status:** recorded after the frozen collection; preregistration unchanged.

## Deviation

The preregistered rule said not to inspect results until both arms finished and integrity passed. The frozen collector launched arm A through a subprocess whose stdout was inherited by the wrapper. At A completion, its per-game spreads and aggregate summary were streamed to the console before arm B began/completed. The A output therefore became visible early. This violated the blinding/inspection rule. No data file was opened, and no treatment code, setting, seed, threshold, or subsequent execution decision was changed in response; arm B continued with its frozen command and seeds. The exposure is still an unambiguous preregistration deviation and cannot be repaired after the fact.

## Disposition

Preserve both arms and all raw data. Run the preregistered integrity and paired arithmetic unchanged so the collected result remains auditable. Classify the comparison as **exploratory, not confirmatory**, regardless of the numerical gate. Do not collect a confirmation block from these seeds, tune on them, adopt the objective, or change defaults/champion. Any future confirmatory test must preregister a collector that captures/suppresses per-arm output until both arms are complete, then use a fresh seed block and a frozen analysis.

The preregistration and implementation freeze remain immutable; this amendment documents the deviation rather than editing either frozen artifact.
