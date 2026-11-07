# Session 156 — EX-265 disposition and EX-266 Gumbel route

**Date:** 2026-11-04  
**Initiative:** `NWL23-MACONDO-ELITE`  
**Head:** `24f491e` (worktree dirty; no commit)

## EX-265 disposition

EX-265 lead-flip selective extension completed both five-game screens, both 20-game exploration confirms, and same-seed replays for all 50 panel games. Panels ran serially; no pytest overlapped a Macondo panel.

- Treatment screen `20265511–20265515`: +19.0 (95% CI −22.77..+60.77), score rate .60 (3–2).
- Control screen `20265516–20265520`: +32.2 (−29.33..+93.73), score rate .60 (3–2).
- Treatment confirm `20265521–20265540`: −27.50 (−80.18..+25.18), score rate .40 (8–12), 4,611.1s, zero truncations.
- Control confirm `20265541–20265560`: −7.45 (−46.29..+31.39), score rate .45 (9–11), 4,594.3s, zero truncations.
- Treatment minus control: −20.05, approximate independent-arm 95% interval −85.50..+45.40. **Ambiguous; no promotion or default change.** Combined confirm wall was 9,205.4s, within the four-hour pair cap.
- Treatment replay verified 8,418 lead-flip extensions on screen and 20,946 on confirm; control replays recorded zero. Confirm replay MAE was 78.60 points for treatment and 65.45 for control, with live/replay sign mismatches 6/20 and 7/20. Replay remains diagnostic.
- Conditional guardrail `20265561–20265565` remains unused because treatment supplied no substantive positive evidence.

Results: [`EX-265_lead_flip_extension_results.md`](experiments/EX-265_lead_flip_extension_results.md). Preregistration: [`EX-265_lead_flip_extension_preregistration.md`](experiments/EX-265_lead_flip_extension_preregistration.md).

## Next route: EX-266

Surveyed Gumbel-Top-k root policy improvement from Danihelka et al. (ICLR 2022), checked against EX-209 plain sequential halving and other root allocation work. M-283 memo: [`M-283_gumbel_root_policy_survey.md`](experiments/M-283_gumbel_root_policy_survey.md); source indexed as R-49 in [`RESEARCH_INDEX.md`](RESEARCH_INDEX.md).

Registered EX-266 fresh seeds before preregistration and code:

- Treatment screen `20265566–20265570`
- Control screen `20265571–20265575`
- Treatment confirm `20265576–20265595`
- Control confirm `20265596–20265615`
- Conditional guardrail `20265616–20265620`
- Next fresh seed: `20265621`

Frozen preregistration: [`EX-266_gumbel_root_policy_preregistration.md`](experiments/EX-266_gumbel_root_policy_preregistration.md). The active task M-284 now requires pre-change full pytest, opt-in Rust implementation, focused parity/correctness tests, native release build and unit tests, post-change pytest, synthetic diagnostics, then serial panels and replays. No EX-266 code has been changed yet.

## Routing and limits

Rung 13 remains blocked pending a significant-win confirm on the official EX-182 court. EX-265 exploration cannot clear a rung. Preserve quality floors and the post-EX-239 exploration limits: up to 6,000 ms/decision and 8 hours/hypothesis, 2 hours per five-game screen, and 4 hours for paired 20-game exploration confirms. No commit was made.
