# M-406 native deadline-aware posterior diagnostic

## Outcome

M-406 completed 25 paired searches across the five M-403 development states, with two excluded warm-ups. Before the timing freeze, the Rust release extension rebuilt and ten focused tests passed. Tests verified exact fixed-64 posterior parity with ample budget, public rack consistency, zero-budget native incomplete status, and fallback behavior. No new game seeds were used.

The single native call completed all 64 particles on all 20 repetitions across ordinary states 0, 1, 2 and 4. On state 3, the native loop stopped after 3–4 rack evaluations on all five repetitions; Python discarded the partial likelihoods and used the explicit uniform fallback. Treatment posterior time on state 3 was 627.6ms median and 643.0ms maximum, versus control median 9,997.5ms. Treatment restored all 768 full depth-2 calls each time.

| State | Median paired full-decision delta (ms) | Control / treatment posterior median (ms) | Treatment complete / fallback | Treatment proposals |
| --- | ---: | ---: | ---: | --- |
| 0 | -171.8 | 234.4 / 230.9 | 5 / 0 | 64 each |
| 1 | -118.7 | 173.1 / 182.1 | 5 / 0 | 64 each |
| 2 | +1.8 | 166.4 / 173.4 | 5 / 0 | 64 each |
| 3 | -6,184.3 | 9,997.5 / 627.6 | 0 / 5 | 3–4 each |
| 4 | +1.6 | 106.3 / 103.7 | 5 / 0 | 64 each |

The mean of state-median paired decision-time deltas was -1,294.3ms; median -118.7ms; descriptive bootstrap 95% [-3,744.6,-22.4]. Treatment median full-decision time was 4,837ms versus 6,771ms control; deadline overruns were 9/25 versus 14/25. These differences are development-state timing results, not strength evidence.

## Decision

Both preregistered feasibility gates pass. Each ordinary state completed 64 particles in 5/5 repetitions; ordinary posterior medians differed from fixed control by -3.5, +9.0, +7.0, and -2.6ms, all within the +100ms criterion. The high-cost state stayed below 1,000ms on every repetition and discarded incomplete results. A single native call removed the repeated Python/native dispatch overhead observed in M-404/M-405.

This justifies an independent fresh M-310 audited paired screen with the new model; it does not justify strength claims or promotion. Keep the model opt-in and use the unchanged M-402 NWL23 Macondo screen settings and advancement gates. No score, move identity or hidden information was recorded in this diagnostic. Champion/default/EX-182 unchanged.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m406_native_budgeted_posterior_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-402_control_screen_20267100.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267100_M402_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-406_native_budgeted_posterior_results.json
```

See `M-406_native_deadline_posterior_preregistration.md`, `M-406_implementation_freeze.json`, result/progress JSON, and `M-406_analysis_manifest.json`. These five development states are not independent confirmation data.
