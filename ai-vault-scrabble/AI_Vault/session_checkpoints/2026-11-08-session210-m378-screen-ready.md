# Session 210 checkpoint — M-378 screen ready

## Verified result and state

- M-377 collection on seeds `20266679-20266718`: 40/40 games; M-310 passed 515/515 unseen-multiset checks with zero privacy violations.
- Forty diagnostic roots were eligible; 36 completed, four hit the registered 240s/root limit. Primary paired-sequential minus independent-uniform holdout-regret difference was −2.068 points (root-bootstrap 95% CI [−3.629, −0.635]); registered diagnostic threshold passed. This is not game-strength evidence.
- Result artifacts: `experiments/M-377_paired_sequential_move_identification_results.md`, `experiments/M-377_paired_sequential_move_identification.json`, `experiments/M-377_paired_sequential_move_identification_preregistration.md`.
- M-378 tests/build: Rust library 74/74, focused integration 2/2, release extension build passed, full Python suite 562 passed and 1 skipped. Preregistration JSON contains source fingerprints and the exact frozen settings.
- No M-378 games have been run. Current champion/defaults and EX-182 promotion court are unchanged; no commit/push.

## Frozen M-378 experiment

- Control: 12 candidates × 8 independent uniform worlds = 96 requested evaluations/decision.
- Treatment: shared-world paired sequential schedule with active counts `[12,6,3,2]`, additional rounds `[2,4,8,12]`, 24 evaluations per stage, 96 total.
- Both: depth-2, 6,000ms cap, same candidate/evaluator/opponent settings. Screen seeds `20266719-20266723`, five games per arm, control panel first, then treatment. No retry or replacement.
- If integrity, quality, spread, evaluation parity, and cap-hit gates pass, fresh conditional confirmation seeds are `20266724-20266743`; otherwise retire the conditional block and record no-go/incomplete. Do not promote based on this exploration.

## Next execution

From `mitsake/`, execute the exact control and treatment commands in `experiments/M-378_online_paired_sequential_transfer_preregistration.md`. Set `SCRABBLE_ENGINE=rust`, `PYTHONUNBUFFERED=1`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`. Save panel JSON and turn JSONL to the preregistered paths. Run the separate M-310 audits for both arms, then:

```powershell
python scripts\m378_online_pair_analysis.py --phase screen --control ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-378_screen_control_20266719_5games.json --treatment ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-378_screen_treatment_20266719_5games.json --control-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266719_M378_screen_control.json --treatment-integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266719_M378_screen_treatment.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-378_screen_pair_analysis.json
```

The exact panel invocations are also recorded in the running session handoff: control uses `--search-depth2-allocator uniform`; treatment uses `paired_sequential_halving`, with otherwise identical arguments. Respect the frozen 2h screen cap and no-retry rule. Archive panel hashes, audits, analyzer result, and the gate disposition before selecting the next research action.
