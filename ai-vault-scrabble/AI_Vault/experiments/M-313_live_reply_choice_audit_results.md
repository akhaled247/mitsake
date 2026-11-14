---
title: M-313 live reply-choice feasibility audit results
agent_load: optional
---

# M-313: live reply-choice data feasibility

**Disposition:** The preregistered feasibility gate passed. This authorizes only a separate grouped model-calibration study; it does not authorize an engine intervention or establish strength.

## Results

The audit examined the M-310 trace without replay. There were 238 eligible actual opponent replies following a Mitsake move. Of these, 218 had a following Mitsake rack observation and were play actions; four were non-play actions and 16 ended the game before another Mitsake rack was recorded. The 218 evaluated replies represented all 20 games.

For each evaluated reply, eight public-consistent old-rack hypotheses contained the observed played tiles. The Rust generator found the observed reply legal with matching raw placement score in all 1,744 worlds. The actual move appeared in Mitsake's top-12 `equity_score_union` candidates in 1,357/1,744 worlds (77.81%). The average within-game observed-move rank was 3.16 among the generated top-12 hits. Top-12 coverage by pre-move bag bin:

| Bag bin | Replies | Worlds | Actual move in top 12 |
|---|---:|---:|---:|
| 61+ | 52 | 416 | 79.1% |
| 31-60 | 65 | 520 | 81.3% |
| 15-30 | 40 | 320 | 79.7% |
| 0-14 | 61 | 488 | 71.7% |

The 218 validated replies across 20 games exceed the registered 100-reply/15-game floor. All evaluated replies had eight valid rack hypotheses, above the six-world minimum, and top-12 coverage exceeded the 70% threshold. The response data are sufficient to test a public-only choice-likelihood model with grouped validation.

## Limits

The sampled racks were drawn uniformly from public-consistent unseen tiles conditioned on the letters in the observed play. They are proposals for action-ranking feasibility, not actual opponent racks and not an unbiased estimate of action probability. Mitsake's own equity ranker is not Macondo's private move evaluator. Therefore the rank frequencies cannot be read as Macondo policy calibration. The next study must correct for the rack-conditioning probability when estimating the likelihood of an observed move, keep all train/test splits grouped by game, and evaluate the actual move even when it falls outside the ordinary top-12 cut.

This analysis says nothing about winning more games. A response model that passes a held-out likelihood check would still require a new, fresh-seed, matched-compute strength exploration.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m313_live_reply_choice_audit.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-313_live_reply_choice_audit_20266169.json --worlds 8 --wall-cap-seconds 7200
```

Audit script SHA-256: `903AD1DC472018195826DF718C8A6C7426282180B1426D727C1053B83A66C872`.

## Next research hypothesis

M-314 will test a probabilistic opponent-choice likelihood under latent public-consistent racks. For a proposed observed move, sample racks conditional on containing its played tiles, compute the exact hypergeometric probability of that conditioning event, and multiply the conditional likelihood by that mass. Under each rack, use a fixed softmax over all legal moves' static equity; include the observed action even if it is outside the ordinary candidate cut. Fit only a single temperature on training games and compare held-out per-reply log likelihood with uniform-choice and frozen temperature-6 baselines under leave-one-game-out validation. This is a public-data model-feasibility test only. If it fails, archive the result and pursue a different mechanism; if it passes, register fresh seeds and a separate matched-compute strength experiment before implementation in the search path.

External mechanism: Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html) describes simulating an actually played alternative even when it would not otherwise make the candidate cut. M-314 adapts that diagnostic principle independently and uses the public rack-count model; no Macondo source or hidden state is copied.

