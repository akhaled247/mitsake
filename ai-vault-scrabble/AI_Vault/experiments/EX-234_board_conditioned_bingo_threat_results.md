# EX-234 results: candidate-board-conditioned bingo strata

## Disposition

**Ambiguous; rung 13 remains uncleared.** The 20-game confirm mean was **−29.8 spread** (95% CI **[−64.50, +4.90]**), score rate **0.25** (5–15). This does not meet the significant-win bar (mean at least +8, CI lower bound above zero) or the significant-loss rule. Do not advance and do not promote the mechanism.

The preregistered 5-game screen was **−31.6** (95% CI **[−114.63, +51.43]**), score rate **0.40** (2–3), so it was not crushed and the registered confirm proceeded. The separate hasty guardrail was **−50.4** (95% CI **[−89.80, −11.00]**), score rate **0.20** (1–4); treat it as a diagnostic, not a rung result.

## Court and implementation

Rust depth-2, 1200 ms cap, 12 candidates, eight trials, `equity_score_union`, max-score replies, legacy transition, spread objective, uniform root allocator, exact-endgame threshold 6. The sole intervention was `search_depth2_rack_sampling=board_bingo_stratified`. Root rack and opponent model stayed uniform. No EX-233 progressive widening or other optional mechanism was active.

The implementation enumerates board-legal seven-tile rack signatures from seven-blank bingo placements, expands physical blank substitutions, and computes exact hypergeometric stratum mass. The stratified trial values are combined with `p * bingo_mean + (1-p) * non_bingo_mean`; rollout payoffs are unchanged. Tiny-bag Rust tests exhaustively checked mass and expectation, and a trie/board test checked legal support.

The pre-change full pytest gate passed **442 passed, 1 skipped**. After the implementation, the first full run found two direct native callers that still unpacked the old ten-item tuple; both were updated for the nested diagnostics return. The required post-change gate then passed **444 passed, 1 skipped in 382.40s**. `maturin develop --release` succeeded, Rust tests passed **15/15**, and focused depth-2 tests passed **20/20**.

## Panel diagnostics

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hit | Full depth-2 trials | Depth-1 fallbacks | Mean search ms/decision |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screen, seeds 20264231–35 | 5 | −31.6 [−114.63, +51.43] | .40 | .9032 | 935 | 7,385 | 1,859.9 |
| Confirm, seeds 20264231–50 | 20 | −29.8 [−64.50, +4.90] | .25 | .8739 | 4,148 | 28,100 | 1,796.5 |
| Hasty guardrail, seeds 20264251–55 | 5 | −50.4 [−89.80, −11.00] | .20 | .8276 | 1,126 | 6,538 | 1,859.7 |

Exact-endgame diagnostics: screen 3 solves / 228,887 nodes / 5.944 s; confirm 13 / 8,722 / 0.613 s; guardrail 4 / 24,171 / 1.028 s. The confirm accumulated **6,675 support fallbacks** and **2,928 bingo-stratum samples**. Its mean board-feasible bingo probabilities by ranked candidate slot began `[0.145089, 0.059392, 0.018440, 0.003544, 0.001265, 0.000306, 0.000132, 0.000286]`; later candidate slots averaged zero.

The full-lexicon opening smoke used seed 20264231 and a 1200 ms cap. Board classification took the whole cap before useful depth-2 work: **0 complete depth-2 trials, 160 depth-1 fallbacks**, and only the first ranked candidate had a nonzero bingo mass. A 60-second diagnostic completed 20 candidate boards in 48.585 seconds. The panel confirms this cost under the real clock: most depth-2 trials fell back and mean search time exceeded the nominal cap. The mechanism did not deliver a reliable candidate comparison within the available budget.

## Loss patterns and replay caveat

All panel games completed. The same-seed confirm replay diverged substantially on some games, so panel JSON is authoritative. Panel/replay spreads included seed 20264233 **+49/−20**, 20264238 **−42/+182**, 20264239 **−18/+50**, 20264244 **−4/−170**, and 20264249 **−23/−204**. No replay result replaces the panel result.

On the five largest panel losses, the replay showed repeated high-scoring opponent turns: seed 20264236 had `WAdDLES` 93, `ASCOcARP` 84, and `LEAGUES` 76; seed 20264240 had `POSTEEN` 86, `DEMIURgE` 83, and `ENROOTS` 73; seed 20264232 had `MIDBRAINS` 95, `sHOETREE` 90, and `STRONTIA` 77; seed 20264243 had `EMERITUS` 70, `SIX` 69, and `CIDERIES` 65; seed 20264234 had `SHErEEF` 97, `DETAILER` 80, and `SEIZA` 78. Timeline records do not give placed-tile counts, so these are described as high-scoring plays and not labeled as bingos.

## Artifacts and reproduction

- Screen panel: `bench-external/EX-234_scrun_20264231_5games.json`
- Confirm panel: `bench-external/EX-234_confirm_20264231_20games.json`
- Guardrail panel: `bench-external/EX-234_guardrail_20264251_5games.json`
- Timelines: `traces/EX-234-screen-timeline.jsonl` (123 turns), `traces/EX-234-confirm-timeline.jsonl` (474 turns), `traces/EX-234-guardrail-timeline.jsonl` (116 turns)
- All panels used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`.

The common panel command was `python scripts/ex043_macondo_panel.py --experiment-id EX-234 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-rack-sampling board_bingo_stratified --overwrite`, with opponent/seed/games/output set per the three JSON artifact names above. Timeline replay used `scripts/game_timeline_replay.py --depth2-rack-sampling board_bingo_stratified --max-games 5|20 --overwrite` and the corresponding panel JSON/output paths.

Panel JSON git revision is `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so the revision does not contain EX-234. No commit was made.

## Next action

The board-conditioned exact enumeration is too expensive for the EX-182 clock and did not improve the confirm result. Close this mechanism. The next iteration must use a different mechanism from the remaining research ladder, with a fresh survey, new registered seeds, and a preregistration before implementation.
