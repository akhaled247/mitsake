---
title: EX-224 counter-search results (closed)
agent_load: optional
---

# EX-224: counter-search reply

Preregistration: [EX-224_counter_search_preregistration.md](EX-224_counter_search_preregistration.md).

Code: HEAD `24f491e` plus uncommitted EX-224 implementation. A panel JSON HEAD hash does not include the dirty implementation. No commit requested or made. Default remains score-only inner evaluation.

Quality gates: baseline **427 passed, 1 skipped** (512.37s) after repairing stale task routing; post-change **434 passed, 1 skipped** (396.02s). Native release rebuild succeeded. Seven focused oracle/integration tests passed (7.60s). Existing skip retained; no test deleted or weakened. Mechanism-only probe found 13 lower-scoring reply choices on tiny lexicons; this is not a strength result.

## Screen

Completed 2026-10-29 after full pytest completed. Seeds `20263981`–`20263985`. Mean spread **-2.8** (95% CI **-112.7 to +107.1**), score rate **0.40**, 2 wins / 3 losses. **Not crushed; confirm eligible. No rung clear.** Per-game spreads: +16, -57, +199, -36, -136. Wall 625.45s.

Artifact: [screen JSON](bench-external/EX-224_scrun_20263981_5games.json). Cap-hit 22/61 decisions (**0.3607**); full trials 6424, depth-1 fallbacks 1248. Mean search 3152.3ms/decision includes expensive exact endgames: 5 solves, 5,272,055 nodes, 134.00s. Posterior updates/particles/fallbacks all zero (uniform court). Threshold stays 6. Code fingerprint: `EX-224_code_manifest.json`.

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-224 --macondo-opponent macondo-simming --base-seed 20263981 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-inner-eval counter_search --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-224_scrun_20263981_5games.json --overwrite
```

## Confirm and diagnostics

Completed 20 games on `20263981`–`20264000`: mean spread **-41.0** (95% CI **-85.6 to +3.6**), score rate **0.35**, **7 wins / 13 losses**. **Ambiguous; no promotion.** The mean is below -8, but the CI upper bound is positive, so this is not significant_loss. The crushed rule applies to the preregistered screen; it does not relabel the confirm. Rung 13 remains blocked.

Artifact: [confirm JSON](bench-external/EX-224_confirm_20263981_20games.json). Exact CLI is the screen command above with `--games 20` and output filename `EX-224_confirm_20263981_20games.json`. No other knob changes. Runtime **5768.91s**; no truncated games or timeout. Head `24f491e` plus the dirty implementation, with all six recorded source hashes unchanged.

Diagnostics: **122/244 cap hits (0.5000)**, **23,351** full trials and **8,209** depth-1 fallbacks. Mean search **1316.1ms/decision**. Exact threshold remained 6: **20 solves**, **2,060,238 nodes**, **49.91s**. Posterior updates/particles/fallbacks all zero. Several long calls belonged to Macondo endgame/pre-endgame, with no concurrent pytest; active CGPs were saved.

The screen and confirm prefix diverged sharply: screen spreads +16, -57, +199, -36, -136 versus confirm -110, -78, -51, +31, -110 on the same seeds/court. This is another wall-clock-nondeterministic court, not evidence for selecting a favorable rerun. Keep counter_search default-off and do not tune its reply width after these results.

## Remaining diagnostics and next mechanism

Hasty guardrail completed: seeds `20264001`–`20264005`, mean **-0.4** (95% CI **-62.9 to +62.1**), score rate **.60**, 3–2. No collapse on this 5g diagnostic. Artifact `bench-external/EX-224_guardrail_20264001_5games.json`; wall 95.06s; cap-hit .6471, 5681 full / 3823 fallback trials, 5 exact solves / 14,281 nodes / .542s; posterior diagnostics zero. No promotion follows from guardrail evidence.

Exact guardrail CLI (same environment as screen):

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-224-guardrail --macondo-opponent macondo-hasty-cgp --base-seed 20264001 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-inner-eval counter_search --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-224_guardrail_20264001_5games.json --overwrite
```

Matching timelines completed: all 20 main and 5 guardrail parts, with validated aggregate JSONL files. The replay court used the same knobs, Rust engine, unbuffered output, and Macondo timeout 1200. No full pytest ran concurrently.

Per-game replay command (index and filename vary; guardrail uses its panel/name/part directory):

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-224_confirm_20263981_20games.json --game-index 0 --timeline-id EX-224-confirm --jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-224-confirm-parts\game-00.jsonl --inner-eval counter_search --rollout-depth 2 --trials 8 --candidates 12 --ms-cap 1200 --exact-endgame-tile-threshold 6 --depth2-objective spread --opponent-rack-model uniform --overwrite
```

The guardrail and all 25 matching replays are complete. The final audit passed with 20 main and 5 guardrail reconstructed games, zero parse errors and zero nonterminal counterfactual control failures. B-006 is independently documented in `M-232_terminal_transition_witness.py/.json`: a legal last-tile-refill/go-out branch gives Game.apply -88 versus Python legacy trial -39.176. Rust structural correspondence is established by inspection; native rollout numerical regression remains pending. The existing Rust game-transition core independently returns -88 and rejects the post-terminal counter, supporting reuse of GameSnapshot/apply_play rather than another hand-written transition model. This is a correctness-model candidate for a new preregistration, not a strength claim or a mid-panel change. No engine code has changed since the EX-224 gate.

## JSONL patterns (20 main and 5 guardrail replays)

Supplementary transition audit (11 completed main replays as of 23:31 UTC): `--validate-games --counterfactuals` compares legacy Python trials with Game.apply under the same raw-score reply/counter policy in fixed worlds with zero/one residual bag tile. Four empty-bag terminal cases differ by -6, +9, +38.951 and +22 points (legacy minus rules); four nonterminal empty-bag controls agree. Seed91's actual JADE68/last-refill/ORPINES84+14 branch has legacy +2 versus rules -30. Seed81's one-tile nonterminal branch differs -10.676 due refill priority. These are world-conditioned diagnostic values, not strength results, native-rollout values, or causal estimates of match loss. The raw policy also differs from actual Macondo choices (e.g. ZORIL17 versus OVOLI15, TOPO21 versus TALION7), motivating explicit reply/terminal semantics before freezing the next mechanism.

Audit: `EX-224_timeline_audit.py/.json`; `--require-complete --validate-games --counterfactuals` exited 0 with `complete=true`, 20 main and 5 guardrail games, no parse errors and no nonterminal control failures. All fixed-move scores, bag counts, game-over states and tile inventories matched Game.apply. The 30 conditional counterfactual cases are diagnostics, not strength results. Bingo labels below are verified seven-tile placements. Replay trajectories are not claimed identical to the nondeterministic panels.

1. Opening deficit: seed 20263982 begins with opponent `8D MOURnER` 72 before mitsake has a move. This is an initial deficit, not an avoidable preceding search error (`game-01.jsonl`, turn0).
2. Midgame bingos survive non-cap-hit searches: seed81 `A4 STRINGED` 83 changes +49 to -34 (turn15); seed82 `13A DEVISAL` 89 changes +15 to -74 (turn4), and `4D RACIEST` 75 changes +6 to -69 (turn14). Preceding search cap flags are false for all three. A time cap alone does not explain these swings (`game-00/01.jsonl`).
3. Late bingo risk also matters: seed85 `O2 SPURNER` 95 (turn19) changes +37 to -58 as the bag empties; preceding search cap flag is false. The game is not over on that row. It finishes -84 (`game-04.jsonl`). Do not conflate a late bingo/refill with an immediate terminal go-out.
4. Two replay losses are already deficits when the bag empties: seed81 -53 to final -57; seed82 -21 to final -48. Seed83 enters empty-bag play +175 and finishes +163. This sample does not support attributing all losses to endgame; B-006 is independently proven but its overall strength cost remains unmeasured.
5. Same-seed divergence is substantial: confirm/replay finals are seed81 -110/-57, seed82 -78/-48, seed83 -51/+163, seed84 +31/-87. Use the traces to locate mechanisms, not as exact paired counterfactuals or favorable rerun replacements. All completed trace rows pass the explicit court-knob checks.

Final full-court audit adds three large verified opponent bingos: seed92 REbODIES 122 at turn4 (preceding search capped), seed93 DACOITS 103 at turn9 (capped), and seed96 GLAsSED 99 at turn18 with five tiles in the bag (capped). Terminal go-outs also produce settlement swings: seed90 ROmAINE 77 plus 30, and seed91 ORPINES 84 plus 14. The earlier non-capped bingo examples remain; both threat modeling and legal terminal transitions matter. The audit has 30 world-conditioned trial comparisons and zero nonterminal controls failing. EX-224 is disposed as ambiguous, default-off, with no rung promotion.
