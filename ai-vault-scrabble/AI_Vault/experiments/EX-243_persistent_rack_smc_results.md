# EX-243 results: persistent rack SMC

## Disposition

**Implementation-fidelity failure; no confirm, no guardrail, no promotion.** The treatment screens were run, but a targeted replay showed the core persistent filter almost always fell back to uniform rack sampling after an observed opponent play. That means the treatment did not reliably implement the preregistered history-conditioned SMC hypothesis. Do not interpret its screen as a clean test of that mechanism.

## Panels

| Arm | Games | W-D-L | Mean spread | 95% CI | Score rate | Wall time |
|---|---:|---:|---:|---:|---:|---:|
| EX-243 treatment, persistent rack SMC | 5 | 2-0-3 | +19.2 | −91.67 to +130.07 | 0.40 | 952.8 s |
| EX-182 control, matched 6,000 ms budget | 5 | 0-0-5 | −87.6 | −141.01 to −34.19 | 0.00 | 997.4 s |

The screen means differ by +106.8 points across separate seed blocks. This is descriptive only: the treatment implementation failed its fidelity check, the arms were not paired on seeds, and the five-game screen cannot clear a rung. No Welch comparison or strength claim is made. No treatment or control confirm was run. The hasty-cgp guardrail was withheld because the mechanism-under-test did not persist as preregistered.

## Fidelity and runtime diagnostics

The targeted same-seed treatment replay on seed `20264486` logged 11 search decisions: 9 reported `persistent_posterior_below_16`, 2 had no fallback reason, only one decision advanced history to length 1, and no resampling occurred. Ten decisions reported history length 0. The screen panel aggregates also show 45 posterior fallbacks across 57 search decisions and 12 posterior updates (treatment `games_detail`); screen telemetry predated the fallback-reason field, so the targeted replay supplies the reason breakdown.

Treatment outcomes by seed were −17, +196, −94, +101, and −90. The treatment search averaged 5,694.5 ms per search decision across the panel and hit the 6,000 ms cap on 26 of 57 decisions (0.456). Per-game cap-hit fractions were 0.800, 0.400, 0.583, 0.154, and 0.417. The control averaged 6,512.0 ms and hit the cap on 41 of 70 decisions (0.586). These are compute diagnostics; the treatment's proposed persistent belief was usually absent.

The treatment same-seed timeline contains 124 completed turns for all five treatment games. Its JSONL was generated before fallback-reason telemetry was added. A targeted one-game diagnostic replay is preserved separately as `traces/EX-243-treatment-diagnostic-seed86.jsonl` (21 turns). The five-game control timeline replay did not produce any rows: its Macondo helper became unresponsive during the first replayed move and exited while the replay wrapper remained stuck. The wrapper was stopped; the control panel results remain complete. The control timeline is incomplete and must not be represented as a completed audit. Its seed block remains consumed.

The treatment panel did not exceed the preregistered crushed threshold, but the fidelity failure blocks continuation to confirms. This is an implementation failure, not evidence against a correctly operating persistent particle filter. EX-243 seeds `20264486`–`20264520` are consumed or reserved as preregistered; none may be reused.

## Tests and provenance

- Pre-change full pytest: 452 passed, 1 skipped.
- Focused posterior tests: 9 passed; rollout tests: 28 passed.
- Post-change full pytest: 457 passed, 1 skipped.
- The EX-243 Python implementation did not modify Rust source. No Rust release rebuild was required for this slice.
- Panel JSON `git_revision`: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this revision does not identify the uncommitted EX-243 treatment code.
- No preregistered seeds were reused. No test was run concurrently with a strength panel.

## Commands

Treatment screen:

```powershell
$env:SCRABBLE_ENGINE='rust'; $env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'; $env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-243 --macondo-opponent macondo-simming --base-seed 20264486 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-opponent-rack-model persistent_observed_play_smc --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-243_treatment_screen_20264486_5games.json --overwrite
```

Matched control used the same command with `--base-seed 20264491`, no `--search-opponent-rack-model` override, and output `EX-243_control_screen_20264491_5games.json`. The treatment timeline replay completed with the preregistered model flag and 6,000 ms cap. The control timeline attempt used its matched panel JSON, depth 2, 64 trials, 12 candidates, and 6,000 ms cap, but was incomplete as described above.

## Next step

Survey and preregister a corrected action-conditioned particle proposal/rejuvenation package on fresh seeds. It must produce racks consistent with newly observed multi-tile plays while preserving the full-history target and exact public tile accounting. Do not tune the fallback threshold or reuse EX-243 outcomes as a strength panel. Continue using the owner-approved exploration lane after EX-239; the formal promotion court and significant-win threshold remain frozen.
