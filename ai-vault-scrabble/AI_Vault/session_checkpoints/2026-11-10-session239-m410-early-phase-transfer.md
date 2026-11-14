# Session 239 checkpoint — M-410 early-phase paired-racing transfer

## Current verified state

M-407 remains a no-go because its screen failed the frozen compute-matching gate. M-409’s larger trial ceiling failed its mechanism gate; the fixed 48 request already reached the native cap in four of five states. M-409 also fixed a missing deadline check in the legacy uniform native loop. The rebuilt extension and 25-pair result are archived. Champion/default/EX-182 unchanged; next game seed pointer 20267135.

## M-410 design and result

On five M-407 public early-game positions (bag 70–74), compared independent uniform, paired uniform, and paired sequential selection. All methods used exactly 96 depth-two diagnostic discovery evaluations per root and 128 independent shared holdout rack worlds. Root candidate count was 12; Rust/Python order and legality parity passed; streams were disjoint.

Paired-sequential minus independent-uniform regret differences: `[-6.370, -0.632, +4.521, -8.796, +11.925]`. Mean +0.130, median -0.632, descriptive root-bootstrap 95% [-6.193,+6.785]. Paired-uniform mean difference -1.203; sequential minus paired-uniform mean +1.332. This does not support the preregistered early-phase prediction. Five roots are too few for a general strength claim or a bag-boundary policy.

Interpretation: M-386’s paired-sequential result on late/pre-endgame roots does not transfer automatically to early-game positions. It remains plausible that algorithm performance varies by phase, but no phase interaction was formally established. M-380 online screen and M-407 compute no-go remain intact.

## Artifacts

- Preregistration: `experiments/M-410_early_phase_paired_racing_transfer_preregistration.md`
- Freeze: `experiments/M-410_implementation_freeze.json`
- Raw results/progress: `experiments/M-410_early_phase_paired_racing_results.json` and matching `.progress.jsonl`
- Report/manifest: `experiments/M-410_early_phase_paired_racing_results.md`, `experiments/M-410_analysis_manifest.json`
- Runner: `mitsake/scripts/m410_early_phase_paired_racing_transfer.py`
- M-409 deadline guard: `mitsake/scrabble_native/src/search.rs`

## Continuation

Preregister M-411 as a multi-phase public-position diagnostic with bag-count strata set before evaluation. Reuse public traces only for discovery; maintain held-out positions if a phase-conditioned method is proposed. Do not tune thresholds on M-410 roots. Any online strength screen remains separate and must use the unchanged M-402/M-407 compute, non-crush, M-310 and fresh-seed gates.

Reproduce M-410 from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m410_early_phase_paired_racing_transfer.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267130_M407_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-410_early_phase_paired_racing_results.json
```
