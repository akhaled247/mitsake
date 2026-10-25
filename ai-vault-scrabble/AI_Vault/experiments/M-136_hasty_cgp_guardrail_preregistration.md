# M-136 — EX-182 guardrail vs `macondo-hasty-cgp` (5g, post–slice C)

**Preregistered:** 2026-10-24 (M-136; not a strength adoption EX)

## Purpose

Repeat **M-128** guardrail after **M-132** rust throughput slice; frozen **EX-182** kwargs vs promotion opponent.

## Court

Same as M-128 / EX-182 (no gap gate).

## Seeds

`20263576` … `20263580` (5g; block after EX-196).

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id M-136-GUARD ^
  --base-seed 20263576 ^
  --games 5 ^
  --macondo-opponent macondo-hasty-cgp ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/bench-external/M-136_guardrail_hasty_cgp_20263576_5games.json ^
  --overwrite
```

## Pass criterion

Mean spread + 95% CI documented; note if mean ≤ **−40** (crushed).
