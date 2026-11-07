# EX-265 results: lead-flip selective extension

## Disposition

**Ambiguous; rung 13 remains uncleared.** The treatment confirm mean was **−27.50** (95% CI **−80.18 to +25.18**), score rate **.40** (8–12). The matched control mean was **−7.45** (95% CI **−46.29 to +31.39**), score rate **.45** (9–11). Neither arm cleared the frozen EX-182 promotion bar. The treatment-minus-control difference was **−20.05 points** with an approximate independent-arm 95% interval **−85.50 to +45.40**. This is exploratory evidence only; no promotion or default change.

Both confirms completed without truncation. Panel time was 4,611.1 seconds for treatment and 4,594.3 seconds for control, 9,205.4 seconds combined (2h 33m 25s), within the preregistered four-hour pair cap. No hasty guardrail was run: the preregistered guardrail was conditional on substantive treatment evidence, which this ambiguous, negative-mean treatment did not provide. Reserved guardrail seeds `20265561–20265565` remain unused.

## Court and disposition gates

The only treatment was `search_lead_flip_extension`: after a sampled opponent reply changed the search-side spread sign, extend that line through our next move and the opponent's following reply. The control disabled it. Both used Rust `macondo-simming`, depth 2, 12 candidates, 48 requested trials, a 6,000 ms decision cap, `equity_score_union`, spread objective, uniform rack model, max-score reply, legacy transition/utility, uniform allocation, exact endgame threshold 6, and the score-sacrifice guard.

The treatment screen was **+19.0** (95% CI **−22.77 to +60.77**), score rate **.60** (3–2). The control screen was **+32.2** (95% CI **−29.33 to +93.73**), score rate **.60** (3–2). Neither was crushed, so the registered confirms proceeded. Screens do not clear a rung.

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hits | Full depth-2 trials | Depth-1 fallbacks | Mean search ms/decision | Panel wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Treatment screen | 5 | +19.0 [−22.77, +60.77] | .60 | 37/65 (.5692) | 35,937 | 13,743 | 5,621.0 | 2,135.4s |
| Control screen | 5 | +32.2 [−29.33, +93.73] | .60 | 19/66 (.2879) | 46,045 | 6,611 | 4,202.3 | 722.4s |
| Treatment confirm | 20 | −27.5 [−80.18, +25.18] | .40 | 113/235 (.4809) | 151,456 | 37,376 | 5,242.8 | 4,611.1s |
| Control confirm | 20 | −7.45 [−46.29, +31.39] | .45 | 85/226 (.3761) | 164,565 | 22,827 | 4,816.8 | 4,594.3s |

Both arms had the same configured decision ceiling. Realized compute was higher for treatment: +1,418.7 ms/decision on the screen and +426.0 ms/decision on the confirm. This is part of the treatment's compute-for-strength cost; there was no post-result retuning. Panel aggregate JSON does not include the new extension activation field, so activation counts below come from the required same-seed per-turn replays.

## Replay and mechanism diagnostics

Same-seed replay completed all screens and confirms: treatment screen 124 turns, control screen 132, treatment confirm 468, control confirm 466. The treatment extension fired **8,418** times in the treatment screen replay and **20,946** times in the treatment confirm replay; disabled control replays recorded zero activations. The live panel flag was true only for treatment. The trigger was therefore exercised on both treatment blocks.

Replay divergence was material and is diagnostic only. For the confirms, treatment replay final spreads had MAE **78.60** versus panel results and disagreed in sign in **6/20** games. Control replay MAE was **65.45**, with sign disagreement in **7/20** games. Live panel JSON remains authoritative.

The largest live treatment losses had high-scoring opponent turns in replay: seed `20265539` (panel −233; replay −111) included `EPOXIDES` for 107 in the opening and `GAlABIAS` for 82; seed `20265525` (−203; replay −94) included `IrONWEED` for 84 and `PATIENT` for 72; seed `20265538` (−132; replay −165) included `FOgGIEST` for 158; seed `20265523` (−129; replay −126) included `REsPITED` for 89; seed `20265528` (−126; replay −126) included `aERADIOS` for 131. These are high-scoring plays; the timeline does not establish tile counts or claim each was a bingo. In control losses, seeds `20265547` (−157; replay +72) and `20265548` (−101; replay −44) show why replay is not a substitute for live panel outcomes.

## Reproduction and provenance

All commands ran serially from `mitsake` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. Each panel used the court above. Bases and game counts: treatment screen `20265511`/5, control screen `20265516`/5, treatment confirm `20265521`/20, and control confirm `20265541`/20. The treatment commands included `--search-lead-flip-extension`; control commands omitted it. Same-seed timelines mirrored depth 2, 48 trials, 12 candidates, candidate pool, 6,000 ms cap, threshold 6, and the treatment flag where applicable.

Artifacts:

- Preregistration: [`EX-265_lead_flip_extension_preregistration.md`](EX-265_lead_flip_extension_preregistration.md)
- Survey: [`M-282_lead_flip_extension_survey.md`](M-282_lead_flip_extension_survey.md)
- Screens: `bench-external/EX-265_treatment-screen_20265511_5games.json`, `bench-external/EX-265_control-screen_20265516_5games.json`
- Confirms: `bench-external/EX-265_treatment-confirm_20265521_20games.json`, `bench-external/EX-265_control-confirm_20265541_20games.json`
- Timelines: `traces/EX-265_treatment-screen_20265511.jsonl`, `traces/EX-265_control-screen_20265516.jsonl`, `traces/EX-265_treatment-confirm_20265521.jsonl`, `traces/EX-265_control-confirm_20265541.jsonl`

All four panel JSON files report revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (`24f491e`). The worktree was dirty, so this hash does not contain the EX-265 implementation. No commit was made. Pre-change pytest passed 491 tests with one existing skip; post-change pytest passed 493 with one existing skip. Rust release build and 50 native unit tests passed before the panels. No pytest ran alongside any panel or replay.

## Next

Do not promote the lead-flip extension. Continue with a distinct mechanism and fresh seeds under the approved exploration policy. Keep the frozen EX-182 promotion gate unchanged.
