# M-401 fresh two-finalist paired gate — development gate failed

## Disposition

The fresh observation cohort used seeds `20267060-20267099`. M-310 passed all 40 games with zero exclusions or privacy violations and 478/478 unseen-multiset checks. The frozen analysis attempted all 40 selected roots: 31 completed, nine timed out at 120 seconds and were reaped, zero were ineligible, and zero had integrity errors. The minimum of 30 complete roots was met.

The preregistered primary contrast, gated protected regret minus unconditional protected regret on the same 64-world holdout, was **-1.239 points** (root-bootstrap 95% CI **[-2.360, -0.326]**). Its confidence interval is below zero, but the frozen signal also required a mean at or below -2 points; that magnitude criterion was not met. The primary signal was therefore not observed.

Mean holdout regret was 2.799 for narrow12, 6.034 for unconditional protected selection, and 4.795 for gated protected selection. The gated policy was **1.995 points worse than narrow12** on average. The static protected selector chose its challenger on 29.0% of complete roots; the paired gate chose no challenger on any root. These are descriptive finite-oracle move-regret diagnostics, not playing-strength estimates.

## Interpretation

M-401 fixes M-400's candidate-cardinality assumption: it used each root's actual candidate count (20–48), and all 31 completed roots passed method integrity. No retries or outcome data were used. The result supports a limited distinction: the gate reduced regret relative to the unconditional protected selector, but did not meet its preregistered effect-size threshold, and both protected policies were worse than narrow12 on these roots. Repeated failure to displace the incumbent (also seen in M-398) makes the current protected scout/displacement policy a poor continuation candidate. Do not retune its threshold on these roots or infer general strength.

Retire this paired-gate candidate family for now. Future work should address why broad protected candidate selection loses to narrow12, using a materially different mechanism and new positions. No champion, default, or EX-182 change.

## Reproduction and artifacts

The one-pass analysis was run with the frozen Mitsake virtual environment:

```powershell
mitsake\.venv\Scripts\python.exe mitsake\scripts\m401_fresh_trace_analysis.py --trace ai-vault-scrabble\AI_Vault\experiments\traces\M-401_observation_20267060.jsonl --audit ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267060_M401.json --input-freeze ai-vault-scrabble\AI_Vault\experiments\M-401_analysis_input_freeze.json --output ai-vault-scrabble\AI_Vault\experiments\M-401_fresh_two_finalist_results.json
```

The JSON result and progress journal preserve every root outcome; `M-401_analysis_manifest.json` records their hashes and those of the frozen inputs. Root event files contain numeric method telemetry and no move identities.
