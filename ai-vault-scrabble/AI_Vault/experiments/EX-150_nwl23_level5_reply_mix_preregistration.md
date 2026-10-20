# EX-150 — level-5 **reply mixer** (single knob)

**Preregistered:** 2026-10-18 (session 71)

## Knob

`search_reply_eval=level5_mix` — opponent reply in rollouts samples among top-3 **equity** plays with weights **0.5 / 0.3 / 0.2** (deterministic from sampled rack). Approximates stochastic `LEVEL5_PROBABILISTIC` without fitting Macondo policy (cf. level-k / quantal response).

## Court

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 1 |
| `search_equity_lead_floor` | omitted |
| trials / candidates | 4 / 6 |
| Backend | rust |

## Seeds

`20263081` … `20263090` (10 games).

## Command

```text
python scripts/ex043_macondo_panel.py --experiment-id EX-150 --base-seed 20263081 --games 10 --macondo-opponent macondo-level5-prob --search-reply-eval level5_mix --json-out AI_Vault/experiments/bench-external/EX-150_nwl23_level5_mix_20263081_10games.json --overwrite
```
