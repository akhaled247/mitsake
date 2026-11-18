# M667 disposition: online Bayesian opponent action model

**Date:** 2026-11-16  
**Primary family:** Data/opponent characterization (streak 1; selected after Search family streak 2).  
**Status:** Integrity and support passed; predictive advancement gate failed. No engine, default, champion, or EX-182 change.

## Frozen claim and procedure

M667 tested whether a within-game Bayesian mixture over fixed leave coefficients `{0.75, 1.0, 1.25, 1.5, 2.0}`, scored prequentially and reset per game, improves NWL23 Macondo v0.13.9 SIMMING_BOT action log score over fixed gamma 1.25. The primary action set was reconstructed from the legal plays for Macondo's actual pre-action rack; only legal plays with bag count at least 10 were scored. Passes and exchanges were integrity-checked and excluded. Development and held-out turn streams and panels were physically separate.

The 80-game one-shot collection completed in **1,462.91 seconds**, below the 3,600-second cap. Source/runtime freeze: [`M-667_implementation_freeze.json`](M-667_implementation_freeze.json), SHA-256 `54d85b8f44ddf92b9f0ef067615dde80c16f137071077a16c00076d36dc7b422`. Collection manifest: [`M-667_collection_manifest.json`](M-667_collection_manifest.json), SHA-256 `998f7be31d8fef51d2b46121b0a48532c4962c20b8e2e1fc7a6dffeec068c9ae`.

## Held-out result

The held-out replay covered **40/40 game groups**, **640 turns**, **297 eligible legal plays**, 23 exchanges, zero passes, zero playout settlements, and zero Mitsake-rack leaks. NWL23/KLv2 and unique legal-action parity passed. All 40 games reached the planned 16-ply observation boundary. The frozen support floor (30 groups and 250 actions) passed.

| Primary result | Value |
|---|---:|
| Equal-game mean gain, fixed gamma NLL minus mixture NLL | **+0.01846 nats/action** |
| Required point threshold | +0.01 nats/action; **passed** |
| Game-cluster bootstrap 95% CI | **[-0.00932, +0.04131]** |
| Required CI lower endpoint | >0; **failed** |
| Advancement | **Failed** |

The estimate favors the mixture but is uncertain and does not establish a predictive improvement. The preregistered 95% CI gate failed despite adequate minimum support. Treat the fixed grid/prior/treatment as not advanced for this scope. Do not refit, retune, or retest against these held-out choices. The result does not show whether a different opponent model or a larger independently registered sample would work.

Bag strata and first-four-action comparisons are secondary diagnostics only. The 20-29 bag stratum was negative (-0.08724 nats/action on 35 actions); other strata were positive. The first four eligible choices averaged -3.6402 mixture vs -3.6200 fixed-model log probability across 160 action rows. These variations do not alter the primary result and must not be used to tune against this held-out set.

## Interpretation and reusable information

- **Hypothesis disposition:** the registered predictive advancement claim failed its uncertainty criterion; it is not a strength or decision-value test.
- **Implementation:** frozen scorer, Bayesian update, split isolation, legal-action replay, and rack/tile checks all passed. The failure is not an implementation or integrity failure.
- **Power:** minimum support was met, but the 40-game cluster interval remains too wide to confirm the observed positive mean. Do not call this a demonstrated effect or a decisive falsification of all Bayesian policy mixtures.
- **No production transfer:** the model remains an offline research primitive; no search policy consumed it.
- **Seed policy:** retire 20296048-20296127. No replacements, pooling, or held-out reuse.
- **Diversity routing:** M667 advances the substantive family streak to Data/opponent characterization = 1. Choose the next hypothesis from a fresh multi-family slate; do not automatically extend this model family.

## Reproduction

Collection was run once from the frozen runner:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe scripts\m667_collect.py
```

Development and held-out scoring used separate stage files and outputs:

```powershell
.\.venv\Scripts\python.exe scripts\m667_score.py --stage development --out ..\ai-vault-scrabble\AI_Vault\experiments\M-667_development_analysis.json
.\.venv\Scripts\python.exe scripts\m667_score.py --stage heldout --out ..\ai-vault-scrabble\AI_Vault\experiments\M-667_heldout_analysis.json
```

The scorer verifies all frozen code/runtime hashes and the stage-specific manifest hashes before replay. Held-out analysis SHA-256: `09c4ae326c8a1a0e624bf19bc991e46202c0425bea16cb155da1193e274000b1`. Detailed per-game/per-action output is in [`M-667_heldout_analysis.json`](M-667_heldout_analysis.json); raw stage artifacts are preserved under `M-667_data/`.
