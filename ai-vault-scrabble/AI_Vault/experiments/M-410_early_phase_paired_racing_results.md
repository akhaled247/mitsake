# M-410 results — paired-racing transfer to early-game states

## Disposition

The preregistered early-phase transfer prediction was **not supported**. At exactly 96 native depth-two diagnostic evaluations per selector and 128 independent holdout rack worlds per state, paired sequential did not reduce average holdout regret relative to independent uniform. This is a five-state move-identification diagnostic only; it has no strength or promotion implication.

| Seed / turn | Bag | Independent uniform regret | Paired uniform regret | Paired sequential regret | Sequential − independent |
|---|---:|---:|---:|---:|---:|
| 20267130 / 2 | 74 | 6.370 | 0.000 | 0.000 | -6.370 |
| 20267131 / 3 | 70 | 0.632 | 0.000 | 0.000 | -0.632 |
| 20267132 / 2 | 74 | 5.055 | 5.055 | 9.576 | +4.521 |
| 20267133 / 3 | 71 | 8.796 | 6.447 | 0.000 | -8.796 |
| 20267134 / 2 | 74 | 0.000 | 3.337 | 11.925 | +11.925 |

Primary paired sequential minus independent-uniform regret differences were `[-6.370, -0.632, +4.521, -8.796, +11.925]`; mean +0.1296, median -0.6320, descriptive root-bootstrap 95% interval [-6.193,+6.785]. Paired-uniform minus independent-uniform mean was -1.203. Sequential minus paired-uniform mean was +1.332. Each method used exactly 96 discovery evaluations on every root; candidate ordering/legality parity passed and holdout streams were disjoint from discovery streams.

## Interpretation

M-386's late/pre-endgame paired-sequential signal does not transfer to these five early positions. The small sample leaves substantial uncertainty, but it rules out treating the earlier result as phase-independent. In four of five roots, sequential was no better than one other method, and it was worse than paired uniform on the two roots where its regret was largest. Paired-world coupling alone was descriptively favorable on this sample, but no inferential claim is made.

This aligns with neither a general promotion of paired sequential nor a broad rejection of the mechanism. M-380's online screen remains a no-go; M-407 remains a compute-gate no-go. No default, champion, or EX-182 change follows.

## Next question

The combined evidence suggests a potentially phase-dependent effect: paired sequential was favorable in M-386's late positions, while the early M-410 sample did not support it. Test this interaction on a preregistered multi-phase public-position set before considering a bag-dependent policy. Do not tune a phase cutoff on the five M-410 roots.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m410_early_phase_paired_racing_transfer.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267130_M407_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-410_early_phase_paired_racing_results.json
```

Raw numeric results, per-root progress, preregistration, source freeze and analysis hash manifest are stored alongside this report. Candidate placements are not persisted.
