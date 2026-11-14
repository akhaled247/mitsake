---
title: M-312 phase-specific rack-posterior feasibility audit results
agent_load: optional
---

# M-312: phase-specific rack-posterior feasibility

**Disposition:** The preregistered feasibility gate for a low-bag posterior strength package was not met. Do not run a strength panel or implement a phase gate from this result. M-312 is an exploratory reanalysis of the M-310 cohort, not independent confirmation and not a strength estimate.

## Method and integrity

The audit used the 80 fixed positions in `M-310_candidate_audit_20266169.json` and reconstructed previous/current public views and previous Mitsake actions from the validated live trace. It used the existing `update_rack_posterior` unchanged: 256 particles, temperature 6.0, deterministic position seeds. No opponent rack identity, hidden tile order, replay, or bag contents were used. All 80 positions evaluated; there were zero reconstruction errors.

Terminal plays were validated using the raw score in move notation and the score delta in telemetry separately: telemetry `move_score` includes rack settlement on terminal plays, while notation records the placement score. This explained one initial analysis-script check failure; the corrected reconstruction matches both public fields.

## Preregistered summaries

| Pre-move bag bin | Positions | Successful updates | Fallbacks | Median ESS / 256 | Median unique racks | Median top-rack mass | Median inference time | p90 inference time |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| 61+ | 20 | 0 | `no_previous_action`: 20 | — | — | — | — | — |
| 31-60 | 20 | 20 | none | 167.23 / 256 (65.3%) | 256 | 0.0096 | 3.70s | 4.84s |
| 15-30 | 20 | 19 | `no_observed_opponent_play`: 1 | 178.05 / 256 (69.6%) | 255 | 0.0087 | 3.71s | 6.24s |
| 0-14 | 20 | 20 | none | 166.81 / 256 (65.2%) | 237 | 0.0129 | 3.38s | 8.98s |

The 61+ positions are openings, so no previous opponent action exists for the posterior. In the low-bag stratum, support was broad: median ESS was 65% of the particle budget and median unique racks 237. Median inference time was 3.38s and p90 8.98s. The preregistered route required median ESS below 50%, at least 70% successful updates, and median cost below 1s to justify a fresh strength screen. It met the update-rate gate but failed both the concentration and cost gates. Per preregistration, classify the result as inconclusive for the underlying strategic hypothesis and reject this phase-gated posterior package before strength testing.

The 15-30 bin also had broad support. These are descriptive summaries over positions nested in 20 games; they are not independent-game estimates.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m312_posterior_phase_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --selected-positions-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_candidate_audit_20266169.json --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-312_posterior_phase_audit_20266169.json
```

The audit code fingerprint is `E12797B1845ED3C29BD8093E94C2C26FA8C5AD239E38E79C96139982653FD37D`.

## Interpretation and next route

The low-bag candidate regret in M-311 did not coincide with a concentrated observed-play posterior. This weakens the specific explanation that uniform hidden-rack sampling can be fixed cheaply by switching to the existing posterior late in the game. EX-222 already found the whole-game posterior ambiguous and costly; this phase analysis did not rescue that mechanism. Keep the posterior implementation default-off and do not repeat EX-222 or EX-278 unchanged.

Next investigate a different failure surface using the new live data: M-215's max-score and static-equity opponent-reply surrogates matched zero observed Macondo replies in a small replay-derived sample (22 train labels, four held out), while M-310 now provides 238 actual live replies. Determine whether a public-information, live-trace-based response model can be calibrated without reconstructing hidden racks or using nondeterministic replay as outcome truth. First do an independent data-feasibility audit; only proceed to a strength hypothesis if the live trace contains sufficient valid response-action evidence. No intervention has been selected by M-312.

