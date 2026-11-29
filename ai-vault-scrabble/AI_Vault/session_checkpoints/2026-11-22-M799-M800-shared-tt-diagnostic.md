# Checkpoint: M799-M800 one-bag PEG shared-TT diagnostic

## Current champion / competitive baseline

Production champion and defaults are unchanged. Latest valid screen remains M794 adaptive depth four vs fixed depth two: +6.0 paired mean (95% CI [-26.32,+38.32]) and adaptive absolute +16.75 ([-8.23,+41.73]); neither gate passed. M795/M796 competitive panels were invalidated by Modern Standby and provide no strength inference. The Windows host remains unsuitable for long competitive panels until an appropriate execution host is established. Next fresh official seed remains 20297485; no reservation or competitive panel was started here.

## Experiments closed this cycle

- **M797:** Greedy generator captured 0/8 one-bag positions; zero searches. Generator feasibility failure only.
- **M798:** bag-two single-tile targeting captured 4/8, below the registered six-position gate; zero searches. No seed replacement.
- **M799:** sustained legal one-tile policy at bag counts 2-20 captured 8/8 states, after 14-19 interventions each. First control invocation used global Python instead of the project venv; the native evaluation returned, then diagnostic collection failed because an accessor was missing. Its result is unknown and the state is excluded from recovery.
- **M800:** preregistered recovery used the seven untouched M799 states under the venv and completed 14/14 paired calls. All actions matched, but every arm hit the 6-second cap; zero complete 32-world sets. Treatment had cross-world hits in 3/7 states (15 total). Full matched node/wall ratios are unavailable; the frozen practical mechanism gate failed without strength inference.

## Artifacts and reproduction

M797-M800 registrations, freezes, positions, progress, results, dispositions, and runners are under `ai-vault-scrabble/AI_Vault/experiments/` and `mitsake/scripts/`. M799 and M800 artifacts refuse overwrite. M800 preflight and run:

```powershell
& 'mitsake/.venv/Scripts/python.exe' 'mitsake/scripts/m800_shared_tt_environment_recovery.py' --preflight
& 'mitsake/.venv/Scripts/python.exe' 'mitsake/scripts/m800_shared_tt_environment_recovery.py'
```

## Research interpretation / next action

One-bag state generation is now feasible, but the registered shared-cache mechanism is not practically demonstrated at the six-second budget. Do not repeat M797-M800 unchanged, reuse their seeds as new evidence, tune their cap, or infer a strength gain. Next inspect the PEG continuation's world expansion, TT key/equality conditions, and per-world work accounting. Form a distinct candidate that reduces the number of required exact evaluations or improves reuse at the same budget; preregister a new local cohort and correctness oracle before implementation. Keep late-depth development independent from the shared-TT result. Continue non-match research while the competitive host is unresolved; preserve champion/defaults and official seed sequence.
