# EX-246 results: staged one-bag pre-endgame search

## Disposition

**Crushed; fidelity gate failed; no confirm, matched-control screen, or guardrail.** The replacement five-game screen had mean spread **−67.8** (95% CI **−153.54 to +17.94**), score rate **0.20** (1 win, 4 losses). The preregistered crushed rule is met by mean spread ≤ −40. EX-246 cannot promote rung 13.

## Frozen treatment and artifacts

- Treatment: Rust depth 2, 6,000 ms, 12 candidates, 64 requested trials, `equity_score_union`, `search_depth2_peg1_preendgame=true`.
- Replacement treatment panel: `20264661`–`20264665`; JSON: [`EX-246_scrun_20264661_5games.json`](bench-external/EX-246_scrun_20264661_5games.json).
- Git HEAD recorded by JSON: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; implementation tree was dirty, so HEAD does not contain the treatment.
- Exact CLI: `python scripts/ex043_macondo_panel.py --experiment-id EX-246 --macondo-opponent macondo-simming --base-seed 20264661 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-peg1-preendgame --json-out ../ai-vault-scrabble/AI_Vault/experiments/bench-external/EX-246_scrun_20264661_5games.json --overwrite`.
- Mean Mitsake decision time: **5,432 ms**; cap-hit fraction **0.4746** (28/59); all 59 decisions used the 6,000 ms cap.

## PEG fidelity

The PEG stage selected four finalists once. Across them it completed **0 worlds**, visited **0 nodes**, and fell back once after **5,856.5 ms**. Thus stage one did not produce a refined action; the treatment effectively paid almost the entire decision budget and fell back to stage zero. This fails the preregistered complete-world fidelity gate independently of the crushed result.

## Observed screen patterns

The replay helper could not provide ply-level loss patterns: on the first replay it stalled while `macondo-cgp-bot.exe` reached **4.36 GB** working memory, beyond the documented ~4 GB hazard. I stopped the replay; its JSONL is empty. The panel JSON remains the strength authority.

- Four losses were recorded: −78, −107, −105, and −150; the sole win was +101.
- Three of the four losses were at least 100 points, showing severe game-level collapses, though the unavailable timelines prevent attributing them to particular plies.
- Cap hits were common in the three large losses: game seeds 20264663 and 20264665 hit the cap on 8/12 and 4/11 decisions, respectively; seed 20264664 hit it on 2/12.
- The only PEG activation timed out before completing even one hidden-tile world. There is no evidence that the deeper continuation improved move choice.

## Failed first panel attempt

The original treatment screen completed on `20264626`–`20264630`, with console spreads +28, +28, −65, −70, +67, but report assembly failed because `merge_external_scores` lacked the new flag parameter. No JSON was written; those seeds are consumed and the console scores are diagnostic only. The merger schema was fixed and covered by a test before the replacement run. See preregistration Amendment 1 and the seed ledger.

## Next action

Keep the 6,000 ms exploration allowance available for a different mechanism. Do not run the reserved EX-246 control, confirms, or guardrail: the treatment is crushed and fails fidelity. Rung 13 remains blocked; formal promotion still requires the frozen EX-182 confirm court and a fresh significant-win panel.
