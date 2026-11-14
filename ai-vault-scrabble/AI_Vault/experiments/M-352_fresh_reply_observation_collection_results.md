# M-352: Fresh live reply-observation collection — results

## Disposition

The replacement observation cohort completed all 20 games within the four-hour cap. Trace integrity and private-rack boundary checks passed. The resulting data are available for a separately preregistered offline model screen; this panel's score outcome is not strength evidence and caused no default or champion change.

## Collection and verification

- Replacement seeds `20266279-20266298`; 20 scheduled, 20 complete, zero truncated, zero excluded.
- The initial seed `20266259` was consumed by a startup search-call failure caused by a stale installed native extension. Retired `20266260-20266278` unused; no retry. Rebuilt and installed the release wheel into the registered Python environment before the replacement block.
- Wall time: 3,941.4 seconds (65.7 minutes).
- Raw trace: 456 turn rows, 225 valid Mitsake search turns, 221 Macondo reply plays with score records.
- The reused M-310 data audit reported `integrity_pass: true`, 20/20 valid games, 225/225 unseen-multiset checks passed, and zero privacy violations. The trace carries the Mitsake acting rack only on Mitsake search turns; it contains no Macondo rack observations.
- Reproduction audit:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-352_live_collection_replacement_20266279_20games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --experiment-id M-352 --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-352_live_collection_audit.json
```

Raw panel JSON is `bench-external/M-352_live_collection_replacement_20266279_20games.json`; raw turns are `traces/M-352_live_collection_replacement_20266279.jsonl`; the audit summary is `M-352_live_collection_audit.json`.

## Descriptive panel outcome

The unchanged Mitsake court scored 5-15, mean spread -58.3 (reported 95% interval [-95.92, -20.68]). This is a diagnostic trace collection against one opponent configuration, not a treatment/control comparison, and must not be interpreted as evidence for or against any reply model.

## Next

M-353 uses a fixed five-game held-out set and fifteen training games. It tests a preregistered mixture of the frozen M-314 static-equity softmax and a score-only softmax, with rack uncertainty marginalized using public observations. No tuning on held-out games; no hidden rack access; no strength claim.
