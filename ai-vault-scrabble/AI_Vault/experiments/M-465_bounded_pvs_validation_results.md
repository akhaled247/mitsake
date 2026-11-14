# M465: Independent multi-budget validation of bounded root PVS

Date: 2026-11-12  
Status: **Correctness passed; preregistered validation gate failed**  
Candidate: native bounded exact solver root-order mode 13 (root PVS) vs mode 0

## Frozen procedure and data

Collected 60 fresh mobility-policy games on seeds `20267705-20267764` in 12 five-game batches. Collection completed in 1,195.404 seconds. The public audit passed: 2,867 decision rows, 94 eligible exact positions, and 45 distinct eligible game groups. No retries or seed replacements occurred. The 94 positions were evaluated at 100, 300, and 1,000 ms. For each, both bounded modes were checked against the mode-0 unbounded exact oracle. Analysis completed in 153.647 seconds.

The first analyzer launch stopped before reading eligible rows or outcomes because its gate key did not match the frozen auditor's key. Before opening move outcomes, `M-465_analysis_gate_erratum.md` recorded the discrepancy. A copied runner changed only the gate-key lookup; the original frozen analyzer, auditor, freeze, test, budgets, exact calls, and statistical procedure remain unchanged. The copied runner's SHA-256 is `cd639ff2d9901546c1c287d29512d880298d2a788caab5eff90698b5a625decb`; its preflight passed on 94 rows / 45 groups. The frozen-input integrity hash remained `00e4c63f607d6576360a31ca811e1b2083998c98feae3ead80a0716557633e50`.

## Results

All returned moves were legal and every completed bounded solve matched the exact oracle utility. Correctness passed. The preregistered primary endpoint was each game's PVS-minus-baseline completion fraction, with exact one-sided sign tests over discordant game groups and Holm adjustment across three deadlines.

| Deadline | Baseline / PVS completions | PVS-only / baseline-only positions | Better / worse / tied groups | Mean group delta | Holm p, PVS better | Wall GM | Paired completed-node GM |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 ms | 48 / 50 | 2 / 0 | 2 / 0 / 43 | +0.044 | 0.2500 | 1.021 | 0.975 |
| 300 ms | 63 / 67 | 4 / 0 | 4 / 0 / 41 | +0.044 | 0.1875 | 0.940 | 0.945 |
| 1,000 ms | 80 / 83 | 3 / 0 | 3 / 0 / 42 | +0.033 | 0.2500 | 0.918 | 0.878 |

At 300 ms the unadjusted positive sign-test p-value was 0.0625; Holm adjustment across budgets gives 0.1875. Its game-group bootstrap 95% interval for mean completion delta was [0.0056, 0.1000]. Despite the favorable observed completion counts, none of the preregistered Holm-adjusted tests passed p<.05. The primary validation gate therefore **failed**. Do not reinterpret the bootstrap interval as overriding the preregistered test.

## Interpretation and disposition

The exact/legal implementation is sound on this cohort. PVS shows a small positive completion signal (2–4 more completed positions per deadline, with no baseline-only completions) and lower paired completed-node geometric means. However, most game groups tied, leaving only two to four discordant groups per deadline; the evidence does not establish a reproducible bounded-completion gain. M464's development signal remains **unconfirmed**, rather than confirmed or falsified.

Do not advance this result to the Macondo game screen, alter solver defaults, or claim playing-strength improvement. Preserve root PVS as an opt-in research mode. A single larger, independently seeded replication may be justified to resolve the high-tie / low-discordance uncertainty; it must keep the candidate, budgets, endpoints, and correction fixed and be preregistered before outcomes are accessed.

## Reproduction

- Collection: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m465_generator_supervisor.py`
- Public audit: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m465_public_audit.py`
- Corrected analysis preflight: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m465_bounded_pvs_validation_analysis_corrected.py --preflight`
- Analysis: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m465_bounded_pvs_validation_analysis_corrected.py`
- Machine-readable rows and summaries: `M-465_bounded_pvs_validation_results.json`; audit and collection manifests are adjacent.
