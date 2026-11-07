# EX-240 results: complete-game terminal-spread rollouts

## Disposition

**No exploration signal; no promotion.** The 10-game treatment confirm averaged **−27.6 spread** (95% CI **−67.30 to +12.10**, score rate .30). The matched 10-game EX-182 control averaged **−13.5** (95% CI **−71.27 to +44.27**, score rate .50). The preregistered independent-arm difference was treatment minus control **−14.1** (95% Welch CI **−89.9 to +61.7**; df 15.95). This is ambiguous and does not meet the preregistered positive discovery threshold. EX-240 cannot clear rung 13; the official EX-182 1,200 ms promotion court remains unchanged.

## Registered panel outcomes

| Panel | Games / W-D-L | Mean spread (95% CI) | Score rate | Mean search ms/decision | Cap-hit fraction | Terminal rollouts |
|---|---:|---:|---:|---:|---:|---:|
| Treatment screen, seeds 20264381–85 | 5 / 3-0-2 | +9.4 (−74.47, +93.27) | .60 | 3,955.513 | .3559 | 4,549 complete / 21 incomplete |
| EX-182 control screen, 20264386–90 | 5 / 1-0-4 | −140.8 (−279.02, −2.58) | .20 | 5,234.156 | .4677 | — |
| Treatment confirm, 20264391–400 | 10 / 3-0-7 | −27.6 (−67.30, +12.10) | .30 | 4,372.602 | .4828 | 9,157 complete / 56 incomplete |
| EX-182 control confirm, 20264401–10 | 10 / 5-0-5 | −13.5 (−71.27, +44.27) | .50 | 5,638.488 | .5378 | — |
| Hasty guardrail, 20264411–15 | 5 / 4-0-1 | +70.6 (+15.56, +125.64) | .80 | 3,595.674 | .3968 | 4,870 complete / 25 incomplete |

The treatment screen was not crushed and completed full-game rollouts, so both registered confirm arms ran, as required by the preregistration. The control screen itself was crushed by point estimate; this is reported as a diagnostic and was not used to stop the confirm because the frozen stopping rule keys on treatment harm or failure to complete any rollout. The treatment guardrail showed no diagnostic collapse.

Treatment confirm produced 9,213 rollout decisions in total, with 4,452 positive terminal spreads and mean terminal spread **+6.045** over completed rollouts. Full-game rollout compute totaled 499,497.636 ms; total measured search time was 507,221.867 ms. Effective caps were 6,000 ms on 115 decisions. Control search time totaled 670,980.095 ms, with an effective 6,000 ms cap on 116 decisions. Both arms used the same per-decision ceiling; realized mean compute differed.

## Timeline and replay audit

All 35 games were replayed with the court flags mirrored. Trace sizes were 117 plies (treatment screen), 117 (control screen), 240 (treatment confirm), 238 (control confirm), and 116 (guardrail). Replay terminal spreads diverged from panel spreads: confirm MAE was **85.0** for treatment and **72.2** for control; signed replay-minus-panel means were **+26.8** and **−16.8** respectively. This is consistent with substantial Macondo/search replay nondeterminism; timelines are used to identify patterns, not to overwrite panel JSON outcomes.

Treatment-confirm losses repeatedly faced large opponent plays:

- Seed 20264392 (panel −50): opponent `OxHEART` 90, `GLARIEST` 80, and `TRAVOISE` 80; replay spread had fallen to −100 by turn 8.
- Seed 20264398 (−186): `TETRADIC` 86 and `KAIFS` 61; replay spread was −39 at turn 8, followed by a large decline.
- Seed 20264400 (−32): `OUTDARES` 86, `ANTICULT` 83, and `TERRAPIN` 79; replay spread reached −122 by turn 22.
- Seed 20264396 (−14): `OUTLINEr` 61 put the replay ahead temporarily, then `RETCHING` 86 on turn 24 left it at −17.
- Seed 20264399 (−48): opponent `INVITErS` scored 74 on turn 23; replay ended at −67.

These are high-scoring opponent sequences; the timeline notation does not expose the exact number of tiles played, so they are not labeled as confirmed bingos. Several final replay spreads differ materially from the panel result, reinforcing the need to rely on the registered panel JSON for strength classification.

## Reproduction and provenance

Panel JSONs are in `experiments/bench-external/EX-240_*`. Timeline JSONL files are in `experiments/traces/EX-240-*`. Panel JSON `git_revision` is `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (HEAD); the worktree had uncommitted EX-240 changes, so that revision does not contain the treatment implementation.

The treatment and guardrail commands used Rust, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, 12 `equity_score_union` roots, eight full-game trials per root, and a 6,000 ms cap. The control commands used the same Rust engine, cap, and root count with 64 requested EX-182 trials. Exact panel artifacts record all remaining kwargs.

Quality gates before panels: `maturin develop --release` succeeded; focused rollout/bridge tests passed (24 tests), focused bridge and inner-equity tests passed (45 tests), Rust unit tests passed (21/21); full pytest passed **448 passed, 1 skipped in 388.27s**. No tests ran concurrently with panels.

Source mechanisms were studied from Sheppard, Richards and Amir, Zook et al., and Macondo design notes as cited in the preregistration. Macondo GPL source was not copied.
