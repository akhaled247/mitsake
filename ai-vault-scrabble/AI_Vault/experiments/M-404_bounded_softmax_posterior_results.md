# M-404 bounded softmax posterior diagnostic

## Outcome

All 25 paired searches completed on the five M-403 development states, with two excluded warm-ups. Focused correctness checks passed before the timing freeze: 64-particle output exactly matched fixed mode under a sufficient budget; zero budget returned an explicit empty fallback; returned racks were public-consistent. No new game seeds were used.

The one-particle batching treatment hit its 500ms cutoff and fell back on **all 25 decisions**. Across states, treatment median posterior time ranged 504–649.8ms; maximum was 663.4ms. Control median posterior time was 106–10,136ms, with the state-3 treatment cutting the update from about 10.1s to 649.8ms. The state-3 update processed only 3–4 particles before discarding the partial result; that restored all 768 full depth-2 calls on each treatment decision, while the fixed posterior consumed the full deadline before native search.

| State | Median paired full-decision delta (ms) | Control / treatment posterior median (ms) | Treatment proposals before fallback | Treatment full updates / fallbacks |
| --- | ---: | ---: | --- | ---: |
| 0 | -286.5 | 232.0 / 509.0 | 32–34 | 0 / 5 |
| 1 | -171.2 | 166.5 / 506.4 | 35–40 | 0 / 5 |
| 2 | +1,408.8 | 167.1 / 504.0 | 34–39 | 0 / 5 |
| 3 | -6,283.5 | 10,136.1 / 649.8 | 3–4 | 0 / 5 |
| 4 | +896.4 | 106.2 / 509.0 | 38–40 | 0 / 5 |

Mean of state medians was -887.2ms (median -171.2ms), descriptive bootstrap 95% [-3,648.1,+887.9]. Treatment median full-decision time was 5,143ms versus 6,695ms control; deadline overruns occurred in 8/25 versus 14/25. Those pooled differences are timing diagnostics on reused development states only.

## Interpretation

The hard cutoff and discard-partial rule successfully prevented the state-3 catastrophic update and returned compute to search. It did not preserve useful posterior information: every decision fell back, including states where fixed-64 inference took 106–232ms. The repeated one-rack native calls add substantial overhead and turn the registered cutoff into a de facto fallback mode. M-404's practical-value gate therefore fails. Do not use this model in a fresh strength screen or promote it.

The evidence points to batch-call overhead as the immediate cause. Next test a four-rack batch under the same 500ms cutoff. It should reduce Python/native-call overhead on ordinary states while keeping the maximum uninterruptible work quantum bounded; the M-403 state-3 results make this falsifiable. If ordinary states cannot finish 64 particles within budget, test a separately preregistered adaptive batching mechanism or abandon this update path.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m404_bounded_posterior_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-402_control_screen_20267100.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267100_M402_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-404_bounded_softmax_posterior_results.json
```

See `M-404_implementation_freeze.json`, result/progress JSON, and `M-404_analysis_manifest.json`. This diagnostic does not establish strength or general prevalence; champion/default/EX-182 remain unchanged.
