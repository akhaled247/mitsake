# EX-236 results: history-ordered exact-endgame actions

## Disposition

**Crushed screen; no confirm; rung 13 remains uncleared.** The registered five-game screen mean was **−53.6 spread** (95% CI **[−123.49, +16.29]**), score rate **0.40** (2–3). Because mean spread was at or below −40, the preregistered screen gate forbids confirm promotion. The separate hasty guardrail was **−40.8** (95% CI **[−83.28, +1.68]**), score rate **0.20** (1–4), a diagnostic non-collapse failure signal. Do not promote this mechanism.

## Intervention and gates

The sole intervention was a per-solve Scrabble action history in Rust exact-endgame alpha-beta. Actions that caused alpha/beta cutoffs received a reward equal to squared remaining rack tiles; subsequent nodes ordered actions by descending reward with stable generator order on ties. The move signature included player, placements, orientation, and main word. EX-235's typed TT bounds, minimax values, legal action set, clock/search policy, and exact threshold 6 were preserved.

The reference minimax test confirms the history ordering leaves exact values unchanged. The unit test verifies cutoff rewards and ordering, plus stable tie order. Before this change, full pytest passed **444 passed, 1 skipped in 386.97s**. Rust tests passed **18/18**, `maturin develop --release` succeeded, focused Python endgame/oracle tests passed **7/7**, and post-change full pytest passed **444 passed, 1 skipped in 387.74s**. No quality floor changed.

## Panel diagnostics

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hit | Full depth-2 trials | Depth-1 fallbacks | Exact solves / nodes / seconds | Mean search ms/decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Screen, seeds 20264281–85 | 5 | −53.6 [−123.49, +16.29] | .40 | .1864 | 7,457 | 719 | 1 / 1,323 / .048 | 850.6 |
| Hasty guardrail, seeds 20264301–05 | 5 | −40.8 [−83.28, +1.68] | .20 | .2295 | 7,619 | 285 | 4 / 2,355 / .167 | 807.7 |

The simming screen had 59 search decisions and only one exact-endgame solve (1,323 nodes / .048 s). The hasty guardrail had four exact solves (2,355 nodes / .167 s). This confirms limited rung-panel exposure: the intervention touched few decisions and did not address the broad opening/midgame policy that dominated this screen.

## Timelines and loss patterns

The completed-game timelines contain **124 turns / 5 games** for the screen and **122 turns / 5 games** for the guardrail. In the screen's largest panel loss, seed 20264281 was −182 in the panel and −159 on replay; the replay includes opponent plays `TANGLER` 72, `OXIDANt` 97, and `AFREETS` 90. Seed 20264284 was −72 in both panel and replay, with `TRIANGLE` 72 and `GlEEMEn` 74. Seed 20264282 was −34 panel / −67 replay and included `WINCERS` 116. These are high-scoring plays; the timeline does not expose placed-tile counts, so they are not labeled as bingos.

The guardrail replay matched panel spread on losses at seeds 20264304 (−107), 20264301 (−67), and 20264305 (−40). Seed 20264304 included `EGAlITE` 66 and `ABSENTED` 74; seed 20264301 included `BEADERS` 94 and `COLONELS` 78. Panel JSON remains authoritative.

## Artifacts and reproduction

- Screen JSON: `bench-external/EX-236_scrun_20264281_5games.json`
- Guardrail JSON: `bench-external/EX-236_guardrail_20264301_5games.json`
- Timelines: `traces/EX-236-screen-timeline.jsonl` and `traces/EX-236-guardrail-timeline.jsonl`
- Runtime: `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`.
- Screen command: `python scripts/ex043_macondo_panel.py --experiment-id EX-236 --macondo-opponent macondo-simming --base-seed 20264281 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-236_scrun_20264281_5games.json --overwrite`.
- Guardrail used the same court with `--macondo-opponent macondo-hasty-cgp`, base seed `20264301`, and its registered JSON output path.
- Timeline replay used `scripts/game_timeline_replay.py --panel-json <panel-json> --timeline-id EX-236-screen|guardrail --jsonl-out <timeline-path> --max-games 5 --overwrite` with matching Rust court settings.

Both panel JSONs report git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so that revision does not contain the EX-236 implementation. No commit was made.

## Next action

Do not pursue more exact-endgame ordering changes as the rung-13 primary strategy: only one exact solve occurred in the simming screen and the result was crushed. Move to Go's RAVE idea as a separate estimate-sharing mechanism: pool rollout evidence across root moves with identical rack leaves, while keeping each board-specific estimate and fixed EX-182 budget intact. Fresh seeds and a preregistration precede any implementation.
