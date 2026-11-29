# EX-251 disposition: eligible synthetic context-cache diagnostic

## Result

**VALID LOCAL SPEED SIGNAL; NO STRENGTH INFERENCE.** The deterministic eligibility filter found 32 legal opening positions within the frozen seed stream. Across 96 paired calls, actions and full/fallback trial counts matched exactly, there were no cap hits, and all 32 treatment positions recorded reuse beyond context builds.

The geometric mean treatment/control full-decision wall ratio was **0.7835**, with position-cluster bootstrap 95% interval **[0.7671, 0.7991]**. Median call wall was 90.425 ms control and 76.456 ms treatment. Both registered diagnostic gates passed (ratio <=0.90; CI upper <1.00; validity intact).

This supports the narrow mechanism that board-only anchor/lane context reuse reduces search wall in eligible synthetic opening positions, holding action and completed work constant. The fixture uses a 12-word lexicon and selected initial racks conditioned on legal root existence. It does not establish performance under NWL23, later board phases, complete games, Macondo competition, equal CPU, or general strength. Do not enable the option by default or claim competitive superiority.

## Relationship to EX-245 and EX-250

EX-245's intervention was not wired to the max-score reply path in its frozen court, so its match data do not estimate this corrected effect. EX-250's preregistered synthetic fixture failed its eligibility gate (10/32), so its descriptive aggregate is not evidence for or against the mechanism. EX-251 uses a fresh seed stream and a preregistered legal-root eligibility filter. It does not reuse EX-245 or EX-250 positions, labels, or outcomes.

## Next step

Preserve the cache as opt-in. A broader performance claim would require a fresh realistic local benchmark permitted by current asset constraints, followed by a separately preregistered strength/efficiency screen on an approved reliable host and within the applicable NWL23 rights scope. Full competitive evaluation remains closed pending M796/M815 resolution. Until then, continue only source/correctness work and do not alter defaults.

## Reproduction

```powershell
cd C:\GitHub\scrabble\mitsake
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts\ex251_movegen_context_eligible_microbench.py --output ..\ai-vault-scrabble\AI_Vault\experiments\EX-251_movegen_context_cache_results.json
```

Source freeze v01 and raw paired observations are archived alongside the preregistration.
