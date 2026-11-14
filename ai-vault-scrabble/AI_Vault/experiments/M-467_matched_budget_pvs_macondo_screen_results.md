# M467 result: screen stopped at the compute gate

## Disposition

**Hard-gate failure; no treatment comparison and no playing-strength conclusion.** The control panel was stopped after early telemetry showed repeated Mitsake decision overruns against the frozen 1,200 ms ceiling. Continuing could not restore the preregistered gate, so the reserved seeds are retired without replacements and no treatment panel was run.

## Observed partial data

The preserved control trace contains 32 turn records from seeds 20268125 and 20268126. Of the first 16 search-seat decisions, 9 exceeded 1,200 ms; maximum observed decision time was 1,459.917 ms. Two games were incomplete when execution stopped. No complete panel JSON, treatment observations, paired spread estimate, or exact-completion comparison exists. Raw trace SHA-256: `fdb8d9d6966097ec259686a801f057ef2c409bf44c056030760ea729f92a2bec` (34354 bytes). The trace is partial and must not be treated as a panel result.

The panel requested a 1,200 ms total decision deadline and a 1,200 ms rollout cap. The observed overruns violate the preregistered per-decision gate. This is a budget-enforcement/feasibility failure, not evidence for or against mode 13's competitive strength. M466's independently verified bounded endgame completion result remains valid; M467 does not confirm that it transfers to whole-game play.

## Artifacts and reproduction context

- Preregistration: [M467](M-467_matched_budget_pvs_macondo_screen_preregistration.md)
- Seed reservation: [sidecar](M-467_seed_reservation.md); seeds 20268125-20268129 consumed/retired, no retries
- Implementation freeze: [JSON](M-467_implementation_freeze.json)
- Partial raw control telemetry: [JSONL](traces/M-467_control.jsonl)
- Invoked command used root order 0, Rust, five games, macondo-simming, 12 candidates, 8 trials, depth 2, equity_score_union, max-score replies, legacy utility, uniform rack sampling, exact threshold 6, and keep-completed-action.

## Follow-up question

Before any new Macondo strength panel, isolate the source of the 1.2-1.46 s total-decision overrun under the frozen SearchAgent configuration. Determine whether the deadline is a soft budget with unavoidable candidate-generation/dispatch overhead, or whether the panel was not actually applying the intended native time bound. Use captured telemetry and a small fixed-state timing diagnostic; do not reuse these seeds or revise M467's gate after observing outcomes. Only preregister a new screen after an implementation/configuration can satisfy the chosen per-decision ceiling in a controlled feasibility check.
