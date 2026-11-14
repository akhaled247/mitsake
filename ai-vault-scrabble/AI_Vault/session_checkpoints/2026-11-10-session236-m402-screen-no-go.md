# Session 236 — M-402 fresh posterior screen no-go

M-402 tested the M-314 normalized tau=3, 64-particle rack posterior after routing through the exact-output M-316 batched implementation. Fresh paired `macondo-simming` seeds `20267100-20267104`; control and treatment used identical settings except rack model.

Both five-game panels completed without truncation. M-310 passed both: control 5/5, 59/59 unseen checks; treatment 5/5, 66/66; zero exclusions/privacy violations.

| Metric | Control | Treatment |
| --- | ---: | ---: |
| Mean spread | -55.6 | -64.8 |
| Score rate | 0.20 | 0.40 |
| Weighted full-decision time | 5,779.7 ms | 4,901.0 ms |
| Depth-2 cap hits | 29/59 (49.15%) | 31/66 (46.97%) |
| Deadline overruns | 27; 78.26s total | 26; 57.77s total |

Treatment-minus-control paired spreads `[-145, +181, -141, +7, +52]`, mean -9.2, 95% t interval [-180.35,+161.95]. Five games are too few for a strength inference. The treatment mean failed the frozen non-crushing rule (> -40); compute differed by -15.2%, outside the +/-5% gate. Thus the confirm and guardrail are ineligible. Retire `20267105-20267129` unused; next unreserved seed 20267130. No retries, parameter tuning or default changes.

M-402 does not falsify M-314's held-out action-likelihood result or M-316's exact output parity/isolated speedup. It shows the integrated package did not pass its frozen fresh screen. Next, M-403 should diagnose complete-decision timing on identical held states using interleaved repetitions, separating posterior incremental cost from state/runtime variation. Do not repeat the five-game panel unchanged.

Artifacts: M-402 preregistration, paradigm-shift/source notes, implementation freeze, control/treatment panel JSON and traces, both passing M-310 audits, result report and analysis manifest. Champion, defaults, EX-182 unchanged.
