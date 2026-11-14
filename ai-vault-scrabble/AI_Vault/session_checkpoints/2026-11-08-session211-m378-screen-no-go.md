# Session 211 checkpoint — M-378 screen no-go

## Current verified state

- M-377 remains a diagnostic selection signal only: −2.068 paired-sequential minus independent-uniform holdout regret, 95% root-bootstrap interval [−3.629, −0.635], 36 complete roots, M-310 passed 515/515 checks.
- M-378 completed both five-game arms on the frozen screen seeds `20266719-20266723`; each panel had 5/5 games and no truncation. M-310 passed: 58/58 control and 57/57 treatment unseen-multiset checks, zero privacy violations.
- Descriptive M-378 paired mean spread delta was +5.0 points, but the comparison is confounded and not strength evidence. Registered diagnostic counters: control 7,784, treatment 5,376; relative difference 30.94%, beyond the 5% gate. Cap-hit fraction was 0 in both arms.
- Frozen analyzer failed before evaluation because it expects `search_candidates`/`search_trials`, while actual panel JSON exposes `candidates`/`trials`. Analyzer was not edited after data collection.
- Source-level cause: `equity_score_union` can return more than 12 roots (up to 24). Treatment's `depth2_allocator != "uniform"` path truncates to configured candidates; uniform control does not. The arms did not have the same candidate set or workload. See M-378 results and `M-378_screen_pair_diagnostic.json`.
- Seeds `20266719-20266723` are consumed. Retire conditional `20266724-20266743` unused. Next fresh seed is `20266744`.
- No champion/default/EX-182 change, no commit/push. Preserve the registered M-378 source/analyzer unchanged as historical frozen code.

## Next experiment: M-379

Register M-379 before code modification or fresh games. Add a dedicated control allocator that uses exactly the same frozen 12 candidate root list as paired sequential, while sampling independent worlds. Instrument actual per-decision candidate visits and completed world calls. Deterministic tests must verify both allocators use the same root list and exactly 96 candidate-world evaluations per eligible decision. Correct analyzer configuration mapping and smoke it against real panel schema using synthetic data before freezing. Reserve fresh seeds beginning at `20266744`; do not reuse M-378's conditional block. Keep exploration isolated from production defaults and champion.

## M-378 artifacts

- `experiments/M-378_online_paired_sequential_transfer_preregistration.md` and `.json` — frozen protocol.
- `experiments/M-378_online_paired_sequential_transfer_results.md` — disposition and diagnosis.
- `experiments/M-378_screen_pair_diagnostic.json` — paired results, gate values, and panel/audit hashes.
- Panel JSONs in `experiments/bench-external/`, traces in `experiments/traces/`, M-310 audits at experiment root.

Reproduction of the analyzer schema failure from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m378_online_pair_analysis.py --phase screen --control ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-378_screen_control_20266719_5games.json --treatment ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-378_screen_treatment_20266719_5games.json --control-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266719_M378_screen_control.json --treatment-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266719_M378_screen_treatment.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-378_screen_pair_analysis.json
```

Expected current frozen-analyzer result: `ValueError: candidate/trial configuration differs from preregistration`. Do not edit this historical M-378 analyzer to make its result appear preregistered.
