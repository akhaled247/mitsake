# M476: native deadline-aware opponent-rack posterior screen

## Rationale and question

M402's public-only opponent-choice posterior screen failed its frozen gates: treatment spread was -64.8 and treatment compute was 15.2% below control. M406 later replaced repeated bridge calls with a single native deadline-aware evaluation; it passed correctness, ordinary-state cost, and hard-state fallback feasibility on development states, and explicitly routed to a fresh audited screen. M476 tests that changed implementation on new games. It does not retune the likelihood, temperature, particle count, or prior M402 gates.

Question: can the native deadline-aware posterior integrate within matched whole-decision compute and avoid a crushed five-game result against the frozen NWL23 Macondo configuration?

## Arms

- Control: uniform public-consistent opponent-rack sampling.
- Treatment: `observed_play_softmax_native_budgeted_posterior`; 64 public rack particles, normalized all-legal-play softmax at tau 3, one native call, 500 ms posterior budget; on incomplete posterior, discard partial likelihoods and use the registered uniform fallback.
- Both: NWL23 `macondo-simming` (`SIMMING_BOT`), Rust depth 2, 12 `equity_score_union` candidates, 48 trials, 6,000 ms rollout cap and total decision deadline, 250 ms reserve, max-score reply, legacy utility/transition, spread objective, exact threshold 6, uniform depth-2 allocation, native warmup, and every other setting held equal.
- Macondo v0.13.8, pinned seeded helper, 16 threads. Same helper master seed and canonical-CGP-derived RNG seed in both arms. This adds reproducibility to the M402 comparison without exposing hidden racks to Mitsake.

## Seeds and execution

Five paired screen seeds: `20268148-20268152`. Control then treatment, same seed/seat schedule. Conditional 20-game exploratory confirmation seeds are reserved `20268153-20268172`; five-game Macondo hasty guardrail `20268173-20268177`. Run conditional panels only if every screen gate below passes. Otherwise retire both conditional blocks without replacement. No other agent or code changes during the run. Combined panel cap is 7,200 seconds; no retries or replacements.

## Frozen gates

Before interpreting spread, both arms must complete all five games, have zero truncations/harness errors/illegal moves, and pass independent M310 trace audits with zero exclusions, privacy violations, or unseen-tile inconsistencies. Native release and focused posterior correctness gates must pass. Treatment mean spread must be greater than -40 and score rate greater than 0.15. Mean total Mitsake decision compute per game must differ by no more than ±5%. If every condition passes, register/run the separate conditional exploratory confirmation; otherwise stop this candidate. These thresholds are inherited unchanged from M402. Five games cannot establish strength or promotion.

## Preregistered measures

Paired per-seed spread and mean/interval; W-D-L/score rate; total Mitsake decision time including inference; maximum and over-limit decisions; Macondo time; rollout cap hits/trials; posterior updates, particles, ESS, fallbacks, and time; M310 audit summaries; exact helper/runtime provenance. Do not alter gates or configuration after observing outcomes.

## External mechanism transfer and limits

M406's mechanism is computational containment: one native call evaluates rack likelihoods and stops between hypotheses, discarding partial results on timeout. It changes cost/fallback behavior, not the posterior model. The transfer is justified only as a fresh screen because the earlier integrated model crushed and failed compute matching; it receives no benefit-of-doubt on strength. Macondo v0.13.8 release notes independently document rack-inference replay and ordering diagnostics, but the M476 treatment does not copy Macondo code or private information. The local ISMCTS and MCCFR alternatives were already rejected in EX-241/242 and are not being repeated.

## Reproduction

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m476_seeded_posterior_screen_supervisor.py --seed 20268148 --games 5 --macondo-dir .tools\macondo-v0.13.8 --helper .tools\macondo-cgp-bot-seeded.exe --output-dir ai-vault-scrabble\AI_Vault\experiments\M-476-panel --cap-seconds 7200
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m310_candidate_audit.py --input-jsonl .\ai-vault-scrabble\AI_Vault\experiments\M-476-panel\M-476_control.jsonl --output-json .\ai-vault-scrabble\AI_Vault\experiments\M-476_control_M310_audit.json --position-cap-ms 6000
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m310_candidate_audit.py --input-jsonl .\ai-vault-scrabble\AI_Vault\experiments\M-476-panel\M-476_treatment.jsonl --output-json .\ai-vault-scrabble\AI_Vault\experiments\M-476_treatment_M310_audit.json --position-cap-ms 6000
```
