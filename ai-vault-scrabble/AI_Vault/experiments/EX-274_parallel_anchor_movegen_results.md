# EX-274 — parallel GADDAG lane generation results

**Disposition:** crushed treatment screen; root-generation speed gate failed. No confirm, guardrail, adoption, or promotion.  
**Rung:** 13 remains blocked.  
**Code revision:** `24f491e`; worktree dirty during both panels, so the revision does not contain the experiment implementation by itself.  
**Mechanism source:** Appel and Jacobson (1988) anchor-based Scrabble generation; Gordon (1994) GADDAG. See R-43 and the M-304 survey.

## Screen results

| Arm | Seeds | W-D-L | Mean spread | 95% CI | Score rate | Cap-hit fraction | Mean search ms/decision | Median root-gen ms/decision |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Treatment: four-worker parallel root lane generation | 20265994–20265998 | 1-0-4 | −93.4 | [−174.45, −12.35] | 0.20 | 0.0526 | 2,031.579 | 1,726.305 |
| Control: serial root lane generation | 20265994–20265998 | 0-0-5 | −133.4 | [−236.00, −30.80] | 0.00 | 0.0328 | 1,928.417 | 1,640.584 |

Paired treatment-minus-control spread by seed was **+122, 0, +109, −31, 0**, for a mean of **+40.0 (95% t CI [−47.20, +127.20])**. Both arms were crushed (treatment mean ≤−40; control mean ≤−40). The paired screen estimate is descriptive only.

The primary speed gate failed. Median root generation was **5.2% slower** under treatment (1,726.305 ms vs 1,640.584 ms); mean root generation was 1,983.757 ms vs 1,864.966 ms. Mean total search time was also 5.3% slower (2,031.579 ms vs 1,928.417 ms), and cap hits increased (5.3% vs 3.3%). Root generation accounted for most of the measured search time, and four short-lived threads per call did not improve it. No follow-up or conditional confirm is justified.

| Arm | Depth-2 decisions | Full jobs | Depth-1 fallbacks | Panel wall time |
|---|---:|---:|---:|---:|
| Treatment | 57 | 43,610 | 166 | 1,155.6 s |
| Control | 61 | 44,370 | 174 | 1,255.1 s |

## Validation and replay

Before the panel, the focused Rust equality test confirmed that serial and four-worker generation return the same ordered play list on opening and occupied-board fixtures. Rust/Python candidate-order parity for the 24-root union pool passed. The targeted Python bridge/replay/diagnostic tests passed (3 passed), and `maturin develop --release` succeeded. No full pytest was run; the approved post-EX-239 policy requires focused checks and release build, while preserving all quality floors.

Same-flag replay completed for all games:

| Arm | Panel turns | Replay turns | Comparable turns | Move-choice divergences | First divergence |
|---|---:|---:|---:|---:|---|
| Treatment | 116 | 127 | 114 | 65 | Seed 20265994, turn 5: `J4 NI 51` vs `J4 NIX 51` |
| Control | 124 | 126 | 122 | 47 | Seed 20265994, turn 5: `J4 NI 51` vs `J4 NIX 51` |

The panel turn telemetry contains actual decisions; replay divergences are wall-clock/harness nondeterminism. The exact move-list parity fixture remained green.

## Reproduction and artifacts

Common environment from `mitsake/`: `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`. Each arm used depth 2, 6,000ms cap, 12 candidates, 64 trials, `equity_score_union`, fixed parallel rollouts, spread objective, uniform racks, legacy transitions/utility, max-score reply, endgame threshold 6, and the EX-182 score-sacrifice guard. Treatment added `--search-parallel-root-movegen`; control did not.

Treatment command:

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-274 --macondo-opponent macondo-simming --base-seed 20265994 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-parallel-rollouts --search-parallel-root-policy fixed --search-parallel-root-movegen --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-274_treatment_scrun_20265994_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-274_treatment_scrun_20265994_5games.jsonl --overwrite
```

Control used the same command without `--search-parallel-root-movegen` and wrote `EX-274_control_scrun_20265994_5games.json` plus its actual turn JSONL.

Artifacts: treatment/control panels and actual turn JSONLs, plus `EX-274_treatment_replay_20265994_5games.jsonl` and `EX-274_control_replay_20265994_5games.jsonl`, are under `experiments/bench-external/`. Panel wall times were below each arm's two-hour cap. The initial wiring-only launch exited before starting a game and consumed no seed.

Conditional confirm seeds `20265999–20266018` and guardrail seeds `20266019–20266023` were not run and are retired. Next fresh seed: `20266024`. No champion setting changed.
