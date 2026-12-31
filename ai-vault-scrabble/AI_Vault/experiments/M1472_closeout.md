# M1472 closeout - candidate blind clock audit failed; no outcome analysis

**CLOSED / INTEGRITY STOP / NO STRENGTH INFERENCE.** M1472 tested the
`pareto_score_leave_exposure` candidate pool vs champion `equity` at 6x4
depth-1 on 20 clusters / 40 games per arm. Source freeze verified and the
control 40-game audit passed. The candidate 40-game audit failed with five
integrity errors at game indexes 28 and 29: decision/turn clock
limit/validity failure under the prospective 2,100 ms per-decision ceiling.
No paired summary or outcome analysis was produced; `analyze` was not run.

Main block `20304291-20304310` remains **INVOKED_RETIRED**; smoke `20304312`
and the pre-main argparse-invalid smoke `20304311` remain **INVOKED_RETIRED**.
All artifacts are preserved. Amendment 01 documented exposing the existing
Pareto pool in `ex043` argparse and retiring the invalid smoke seed; no engine
behavior changed.

Evidence: `M1472_source_freeze.json`, `M1472_main_control_audit.json`,
`M1472_main_candidate_audit.json`, `M1472_protocol_amendment_01.md`, and the
preserved invalid smoke artifacts `M1472_invalid_smoke_20304311_*`.
