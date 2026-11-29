# M836 disposition: synthetic result quarantined after freeze-command failure

**Status: protocol-invalid exploratory result; preregistered gates are not adjudicated.**

## Execution sequence

Attempt 01 stopped before evaluation because the script lacked the package root on `sys.path`. Amendment 01 allowed only an import-path repair and required a corrected source freeze before rerun. Attempt 02 then launched a combined PowerShell command from `mitsake/`: the Python source-freeze step incorrectly resolved repository-relative paths under `mitsake/` and failed with `FileNotFoundError`. Because the command separator continued execution, the synthetic runner still ran and wrote `M-836_synthetic_results.json` without the required corrected pre-run freeze. This is an execution-protocol failure. No synthetic gate, including a numerical gate, may be claimed as a preregistered result.

## Preserved exploratory values

The emitted JSON is retained as exploratory evidence for hypothesis generation only. Its equal-pool posterior-minus-uniform results were:

- Matched uniform exchange generator: 0.9826% Brier reduction; improvement on 4/5 pools; the preregistered 5% threshold was not met.
- Target-two-vowels deterministic generator: 1.6716% reduction; improvement on 4/5 pools.
- Duplicate-removal deterministic generator: Brier was 1.4064% worse; improvement on 1/5 pools.

These values are not a valid gate outcome because the corrected runner was not frozen before evaluation. Do not rerun or tune on these same five configurations. The mismatch is informative: exchange likelihoods may depend strongly on opponent policy, and the matched policy yielded only a small predictive gain over uniform. A one-tile rack fixture is a structural null because returning its only tile and redrawing one tile recreates the same unseen distribution.

## Scope and disposition

The source used was the M836 script after the one-line import path repair, and the M835 exact module passed its previously frozen independent oracle suite. No NWL23 data, game, Macondo process, competitive seed, or hidden opponent label was used. Preserve the attempt logs, preregistration, amendment, source, and result JSON. Do not describe M836 as a completed registered experiment or use its numerical gates to claim support/falsification.

Next: change research family and pursue a fresh counterexample-driven root-support/search experiment. Preserve the exchange posterior as a tested stepping stone, but require a new multi-family slate and a new preregistered design before any further evaluation.
