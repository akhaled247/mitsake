# EX-266 results — Gumbel root policy improvement

**Disposition:** treatment screen **crushed**; no exploration confirms, guardrail, adoption, or rung promotion. Rung 13 remains blocked on the frozen EX-182 promotion court.

## Panels

Both screens used Rust, NWL23 `macondo-simming`, depth 2, 12 candidates, `equity_score_union`, 64 configured trials, 6,000ms per decision, spread objective, uniform rack model/allocation, max-score replies, legacy transitions/utilities, endgame threshold 6, and the score-sacrifice guard. Treatment used the registered Gumbel flag; control omitted it. The tree was dirty at `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; that revision does not contain these changes.

| Arm | Seeds | Games | Mean spread | 95% CI | Score rate | Wall time | Cap-hit | Mean search time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Treatment | 20265566–70 | 5 | −62.4 | −165.24 to +40.44 | .40 (2–3) | 1,481.7s | .3279 (20/61 decisions) | 4,576.6ms |
| Control | 20265571–75 | 5 | −7.8 | −149.26 to +133.66 | .60 (3–2) | 872.9s | .5672 (38/67 decisions) | 5,765.4ms |

Treatment full/fallback depth-2 trial totals were 41,105/4,975; control totals were 47,109/19,643. The independent-arm treatment-minus-control estimate was **−54.6**, approximate 95% interval **−229.5 to +120.3**. Configured caps matched; realized search time differed. Treatment averaged 20% less search time per decision and spent 609 seconds more panel wall time overall.

Treatment meets the preregistered crushed-screen rule (mean spread ≤ −40). The control screen was non-crushed, but the treatment stop rule bars both confirms. The registered treatment and control confirm blocks `20265576–20265615` and conditional guardrail `20265616–20265620` were not run and remain reserved. No rung advancement is supported.

## Root-policy execution and replay

The treatment panel JSON records the Gumbel flag as enabled, but the panel aggregator in that run omitted the new root-rank counters. A telemetry fix was made and passed focused and full pytest afterward; the same-seed replay below verifies activation but remains diagnostic, not live-panel evidence.

- Treatment replay: 115 turns across five seeds. Gumbel diagnostics appeared on 57 search decisions; each had a 16-move pool and 12 distinct selected roots. The per-root visit total was 64 per root/decision. Selected-root frequency by static pool rank was `[57,57,57,51,51,44,44,46,40,42,38,39,29,36,27,26]`.
- Control replay: 113 turns across five seeds; Gumbel diagnostics remained disabled.
- Treatment live/replay final spread MAE was 78.2 points/game, with one sign mismatch in five. Control MAE was 108.8, also with one sign mismatch. Replay outcomes do not replace the panel scores.

| Seed | Treatment live | Treatment replay |
|---:|---:|---:|
| 20265566 | +19 | +26 |
| 20265567 | −192 | +37 |
| 20265568 | −113 | −77 |
| 20265569 | −123 | −54 |
| 20265570 | +97 | +47 |

| Seed | Control live | Control replay |
|---:|---:|---:|
| 20265571 | −247 | −137 |
| 20265572 | −30 | −31 |
| 20265573 | +19 | +234 |
| 20265574 | +14 | +14 |
| 20265575 | +205 | −14 |

## Verification

- Pre-change full pytest: **493 passed, 1 skipped** in 399.92s.
- Release extension build succeeded with `VIRTUAL_ENV` set to `ai-vault-scrabble/.venv`.
- Native release tests: **54 passed**. On Windows, `PYTHONHOME` was set to the Python base prefix and Rust tests serialized to avoid an embedded-Python `encodings` initialization failure.
- Focused EX-266 activation, diagnostics, disabled-mode parity, depth-2 parity, and telemetry/replay tests passed.
- Post-implementation full pytest: **496 passed, 1 skipped**. After the telemetry/replay correction: **498 passed, 1 skipped** in 409.49s.
- Screens and replays ran serially; no pytest overlapped a Macondo panel.

## Exact panel commands

From `mitsake`, with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-266-treatment --macondo-opponent macondo-simming --base-seed 20265566 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-gumbel-root-policy-improvement --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-266_treatment-screen_20265566_5games.json --overwrite
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-266-control --macondo-opponent macondo-simming --base-seed 20265571 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-266_control-screen_20265571_5games.json --overwrite
```

Artifacts: [treatment panel JSON](bench-external/EX-266_treatment-screen_20265566_5games.json), [control panel JSON](bench-external/EX-266_control-screen_20265571_5games.json), [treatment replay](traces/EX-266-treatment-screen.jsonl), [control replay](traces/EX-266-control-screen.jsonl), [preregistration](EX-266_gumbel_root_policy_preregistration.md).
