# Session 212 checkpoint — M-379 fixed-root screen ready

## Verified research state

- M-377 remains a move-identification diagnostic signal only: paired-sequential minus independent-uniform holdout regret −2.068 points, root-bootstrap 95% interval [−3.629, −0.635], 36 complete roots; M-310 passed 515/515 checks.
- M-378 screen completed on seeds `20266719-20266723`, both arms M-310 clean. Its +5.0 paired mean is descriptive only. The registered compute gate failed: 7,784 vs 5,376 completed depth-2 trials (30.94%). Source inspection found uniform searched an up-to-24-root equity-score union while paired sequential truncated to 12. Its frozen analyzer also expected wrong panel key names. M-378 is an evaluation failure; no confirm/strength claim. Conditional seeds `20266724-20266743` are retired unused.
- M-379 was registered before implementation. It fixes the same-state candidate pool, uses a new restricted `uniform_fixed12` control, and records decision-level root IDs, visits, requested/completed calls, fallback, cap, and time.
- Verification: release build passed; Rust library 74/74; focused search tests 82 passed; full Python suite 566 passed, 1 skipped in 420.07s; `cargo fmt --check` and Python compilation passed. Same-state allocator tests confirmed identical ordered 12-root IDs. Control had 8 visits/root (96 calls); treatment had the expected shared-world schedule (96 calls). Synthetic screen and confirm analyzer smoke passed with runner schema, including ineligible low-root decisions with cap/fallbacks reported separately. All 13 frozen source/binary hashes in M-379 JSON were rechecked and match.
- No M-379 games have been collected. Champion/default/EX-182 unchanged; no commit or push.

## Frozen M-379 seeds and gate

- Screen pairs: `20266744-20266748`, five games per arm. Control first, treatment second; identical seed and starting seat within pair.
- Conditional confirm: `20266749-20266768`, only if every screen gate in the preregistration passes. Reverse panel order. Never reuse M-378's retired conditional seeds.
- Next unreserved seed: `20266769`.
- Frozen protocol and hashes: `experiments/M-379_fixed_root_equal_budget_preregistration.md` and `.json`.

## Screen commands

From `mitsake/`, set `$env:SCRABBLE_ENGINE='rust'`, `$env:PYTHONUNBUFFERED='1'`, `$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'`. Use the following common arguments for both arms:

```powershell
--base-seed 20266744 --games 5 --macondo-opponent macondo-simming --include-search-rack-in-turns --overwrite --search-trials 8 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-opponent-rack-model uniform --search-candidate-pool equity_score_union --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform
```

Control: `--experiment-id M-379-screen-control --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-379_screen_control_20266744_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-379_screen_control_20266744.jsonl --search-depth2-allocator uniform_fixed12`

Treatment: same common arguments and base seed, with `--experiment-id M-379-screen-treatment --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-379_screen_treatment_20266744_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-379_screen_treatment_20266744.jsonl --search-depth2-allocator paired_sequential_halving`.

Run separate M-310 audits before analysis. Use the actual panel fields `candidates`/`trials`; the frozen M-379 analyzer is `scripts\m379_fixed_root_pair_analysis.py`. Screen no-go if any eligible decision lacks 12 unique root IDs, exactly 96 completed calls, no fallback/cap, or its required visit schedule; no confirm on any gate failure.

## Immediate next action

Start the frozen control screen, then treatment; audit and analyze. Preserve raw panels, traces, M-310 audits, hashes, and the exact screen disposition. Do not promote or change defaults based on this exploration.
