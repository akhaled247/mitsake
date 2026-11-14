# M482 analysis attempt 1 failure

The analysis runner stopped on the first selected state at its candidate-count guard. It computed that state's 64-particle posterior, then detected that native candidate generation returned 16 expanded-union candidates while the M310 audit's frozen slate contains 12. No pilot/reference racks were generated and no action values or leverage scores were evaluated. The only persisted attempt artifact is the run manifest in `M-482_decision_leverage_results.json.progress.jsonl`; no result JSON was written.

Diagnosis: the M310 audit explicitly slices the native `equity_score_union` to its first 12 candidates, while the M482 runner initially omitted that slice. The code now applies `[:12]`. A read-only preflight verified all 20 reconstructed states match the M310 candidate count. The retry uses a new output path, with all statistical definitions, seeds, and thresholds unchanged. This is an implementation correction, not experimental evidence.
