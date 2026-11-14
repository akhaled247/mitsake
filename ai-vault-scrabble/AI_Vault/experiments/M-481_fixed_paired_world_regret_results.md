# M481 results: paired worlds after deadline repair

## Outcome

**The preregistered development hypothesis was falsified.** Across 25 paired decisions on five reused M476 public states, the corrected paired-world arm changed six moves. Only one of five state medians improved, by 1.047 posterior-reference regret points; the other four medians were exactly tied. The equal-weighted mean state-median delta was -0.209 points, below the required breadth of improvement (at least 3/5 states).

The compute validity gate passed. Paired-minus-independent median full-decision time was +24.2ms (mean +87.3ms), within the 250ms allowance. All 25 paired candidate-evaluation counts divided evenly across the frozen candidate counts; all posterior updates completed with 64 particles and no posterior fallback; every move was a play in its fixed slate. Paired decisions had two deadline overruns (maximum 271.9ms) versus zero for control; mean full depth-2 trials were 604.7 versus 615.6. These small differences are reported, not tuned away.

The one improved state also had a median uniform-reference regret delta of -6.036 points, but this effect is confined to state 4 and did not generalize across the cohort. No strength claim follows.

## Interpretation

M480 fixed the M479 deadline-amplification defect, and M481 now provides a valid small development comparison under the preregistered median compute tolerance. Common posterior rack worlds did not produce the required multi-state regret improvement. Retire this specific CRN integration hypothesis rather than rerunning the same five states or tuning its thresholds. The isolated state-4 response may inform a different hypothesis, but needs a mechanism beyond common random numbers.

## Reproduction and artifacts

```powershell
$env:SCRABBLE_ENGINE = "rust"
.\mitsake\.venv\Scripts\python.exe -m py_compile .\mitsake\scripts\m481_fixed_paired_world_regret_diagnostic.py
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m481_fixed_paired_world_regret_diagnostic.py --output .\ai-vault-scrabble\AI_Vault\experiments\M-481_fixed_paired_world_regret_results.json
```

All 18 inputs in `M-481_implementation_freeze.json` matched before measured evaluation. The run completed in 510.63s. Raw result SHA-256: `ff22db105c20380f68d202a61e9f00eed2dd05d063b8821d186b1d17f0599ba0`. Raw per-pair progress is in `M-481_fixed_paired_world_regret_results.json.progress.jsonl`.

M476 states are development-only. No defaults, champion, or promotion settings changed.
