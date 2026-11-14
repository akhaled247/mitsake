# M570 results: top-K equity reply support diagnostic

**Classification:** development-only descriptive diagnostic on M569 traces. No inferential or playing-strength claim.

## Integrity and sample

- Reconstructed 476 unique Macondo legal plays from 40 M569 games; excluded 36 exchanges and separated 30 terminal playout settlement rows.
- True Macondo racks were available only as post-choice telemetry. Legal move reconstruction, scores, transition conservation, and rack isolation checks passed.
- All 33 frozen input hashes matched. Analysis reused M569 development data and cannot serve as confirmation.

## Descriptive results

Reference distribution: all-legal static-equity softmax at temperature 4. For each move, the diagnostic measured how much reference probability mass lies in the top K equity moves and whether Macondo's chosen move was included.

| K | Mean game-equal softmax mass | Macondo action coverage | Covered / total |
|---:|---:|---:|---:|
| 4 | 0.610 | 0.449 | 211 / 476 |
| 8 | 0.709 | 0.552 | 260 / 476 |
| 16 | 0.796 | 0.657 | 311 / 476 |
| 32 | 0.869 | 0.771 | 365 / 476 |

Even though the top four contain 61% of the reference policy's probability mass, they exclude 55% of the actual Macondo choices. Top-K truncation therefore removes a large part of the observed policy support. This provides a concrete explanation for why EX-215's K=4 stochastic reply approximation did not faithfully represent Macondo; its prior tau=10 model also hit the search cap frequently.

## Decision and next question

Do not retune EX-215's K or temperature as a one-knob change. An opponent model must preserve the long tail of legal responses. Next test whether the top-K coverage result generalizes on a fresh cohort and quantify the tail's action-value impact before implementing a head-tail reply sampler. Any search candidate still requires equal-compute strength evaluation on the authoritative court.

## Reproduction

    .\mitsake\.venv\Scripts\python.exe mitsake/scripts/m570_topk_equity_reply_mass.py

Frozen development inputs: `M-570_analysis_freeze.json`; output: `M-570_topk_equity_reply_mass_results.json`.
