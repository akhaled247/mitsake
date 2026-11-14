# Session 240 checkpoint — M-411 multi-phase paired-racing diagnostic

## Verified baseline

M-407 remains a no-go because its fresh screen failed the frozen compute-matching gate. M-409's higher trial ceiling failed its mechanism gate; its missing deadline check was fixed in the legacy uniform loop. M-410 did not support paired-sequential transfer on five early roots. No champion/default/EX-182 changes; next game seed 20267135.

## M-411 result

Preregistered ten M-386 observation games and one public search root per game in three fixed bag bands: early >=46, middle 21–45, late 1–10. The new late roots are distinct from M-386's prior bag 11–20 analyzed roots. Compared independent uniform, paired uniform, and paired sequential, exactly 96 depth-two diagnostic evaluations per method/root, with 128 independent shared holdout rack worlds.

All 30 roots completed; 10/phase; all exact-budget, candidate parity/legality, stream-disjointness and root-cap checks passed. Mean paired-sequential minus independent-uniform regret: -1.832 early, -1.302 middle, -0.097 late. Registered within-game late-minus-early interaction: +1.736, paired-game bootstrap 95% [-0.146,+3.720]. Phase-interaction gate failed. This is reused-cohort move-identification evidence, not strength confirmation.

Interpretation: M-386's bag 11–20 result does not generalize monotonically to bag 1–10. Do not tune a bag cutoff or promote a phase-conditioned policy from these results. M-380/M-407 no-go decisions remain.

## Artifacts

- Preregistration/freeze: `experiments/M-411_multiphase_paired_racing_interaction_preregistration.md`, `experiments/M-411_implementation_freeze.json`
- Results/progress: `experiments/M-411_multiphase_paired_racing_results.json` and matching `.progress.jsonl`
- Report/manifest: `experiments/M-411_multiphase_paired_racing_results.md`, `experiments/M-411_analysis_manifest.json`
- Runner: `mitsake/scripts/m411_multiphase_paired_racing_interaction.py`
- Reused M-410 method runner: `mitsake/scripts/m410_early_phase_paired_racing_transfer.py`

## Continuation

Explore a different within-cap allocation mechanism based on uncertainty and value of additional computation. Reuse deterministic exact-budget diagnostics first; no phase threshold tuning. Any competitive strength claim requires independent public-position replication and a separate fresh-seed online screen with unchanged M-402/M-407 compute, non-crush, M-310 and promotion gates.

Reproduce from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m411_multiphase_paired_racing_interaction.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-386_observation_20266819.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266819_M386.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-411_multiphase_paired_racing_results.json
```
