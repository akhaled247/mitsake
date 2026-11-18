# M615 result: online Bayesian reply-policy type prediction

**Date:** 2026-11-14. **Class:** offline action-prediction diagnostic; no strength claim.

## Disposition

The development point estimate did not reach the preregistered +0.02 nats/play advancement gate. Do not collect the conditional confirmation block. The posterior-mixture hypothesis is not supported by this development result; no archetype or threshold tuning is allowed on these games. No rollout integration, production-default, champion, or benchmark change.

## Integrity and frozen run

- Development freeze SHA-256: `9f5e93795594cc9b6e2ecdb1aa3614bfb42c9ac02a6901f5ab6e5289356b0666`; all 24 frozen input hashes matched after scoring.
- The pinned Macondo v0.13.9 `SIMMING_BOT` panel completed all 20 games on seeds 20270493-20270512 with zero truncations. Collection took 613.2 seconds. It produced 509 turn rows.
- The frozen scorer replayed all 245 eligible Macondo plays as unique legal moves; 12 exchanges were excluded as registered. Tile conservation passed and zero search-seat rack leaks were found.
- The scorer uses actual Macondo acting racks only for offline choice-likelihood calculation. It updates the equal-prior posterior over the three frozen archetypes only after each prior play, resetting at each game. Game spreads and win rates were not analyzed as M615 outcomes.

## Registered result

| Measure | Result | Gate |
|---|---:|---:|
| Complete game groups | 20 | >=15 |
| Eligible plays | 245 | >=200 |
| Adaptive mixture minus fixed T4 | +0.00979 nats/play | development point >=+0.02 |
| 95% game-cluster bootstrap interval | [-0.05568, +0.09683] | descriptive at development |
| Mean posterior entropy | 0.5043 nats | descriptive only |

The data pass feasibility and replay integrity, but the predictive point estimate is below the frozen advancement gate and the interval spans zero. The fixed static-equity/T4 model already accounts for much of the observed choice structure; this sample does not establish additional value from within-game archetype adaptation.

## Interpretation and next work

The tested finite stationary-type mixture failed to advance on the selected 20-game development cohort. The result does not show that all opponent adaptation is ineffective: it only tests this equal-prior mixture, these three fixed likelihoods, one Macondo build/configuration, and per-game posterior reset. Do not spend the conditional confirmation seeds or revise the mixture on the opened development games.

M615 is the first substantive experiment in Data/opponent characterization after the two-experiment Search streak. The research-family streak is now 1 in Data/opponent characterization. Select the next substantive hypothesis through a fresh multi-family slate and preserve this result as a negative development finding.

## Artifacts and reproduction

- Preregistration and source transfer: `M-615_bayesian_reply_type_preregistration.md`
- Family comparison: `M-614_post_disposition_research_slate.md`
- Freeze: `M-615_development_freeze.json`
- Panel and turn stream: `bench-external/M-615_reply_type_development_20270493_20270512.json` and `_turns.jsonl`
- Scoring record: `M-615_reply_type_development_20270493_20270512_scoring.json`
- Runner/scorer: `mitsake/scripts/m615_collect_reply_type.py`, `m615_score_reply_type.py`, `m615_freeze_stage.py`

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts/m615_freeze_stage.py development
.\.venv\Scripts\python.exe scripts/m615_collect_reply_type.py development
.\.venv\Scripts\python.exe scripts/m615_score_reply_type.py development
```

Reproduction is archival only. Do not rerun the same seeds or collect confirmation seeds after the failed development gate.
