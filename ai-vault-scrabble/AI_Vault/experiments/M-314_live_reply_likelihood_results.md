---
title: M-314 live reply-choice likelihood calibration results
agent_load: optional
---

# M-314: public-only latent-rack reply-choice likelihood

**Disposition:** The preregistered model-feasibility gate passed. A fresh-seed, matched-compute exploration screen is justified. This is not a strength result; no engine behavior or champion default has changed.

## Frozen evaluation

The offline job completed all 218 preregistered play replies across 20 M-310 games with 64 deterministic public-consistent rack hypotheses per reply. It finished in 1,408.4 seconds, below the 7,200-second cap. The 16 terminal replies without a subsequent Mitsake rack observation and four non-play actions were excluded as specified. No additional exclusions occurred.

Each rack proposal was conditioned on containing the observed played tiles, and its contribution to the observed-action likelihood was multiplied by the exact multivariate hypergeometric probability of that conditioning event. The likelihood denominator included all legal moves, including the observed reply when it fell outside the usual top-12 cut. Train/test separation was leave-one-game-out: 19 games fit one temperature from the fixed grid; the remaining game was evaluated once.

## Results

Every one of the 20 held-out folds selected `tau=3`. The fitted model improved held-out log likelihood in all 20 games against both frozen comparators:

| Comparator | Mean paired held-out improvement (nats/reply) | Game-cluster bootstrap 95% CI | Folds improved |
|---|---:|---:|---:|
| Fixed `tau=6` | +0.4866 | [0.4160, 0.5554] | 20/20 |
| Uniform over all legal moves | +3.4961 | [3.1804, 3.8259] | 20/20 |

This supports the response-likelihood mechanism on held-out games within the same 20-game cohort. Because all folds share overlapping training data and one opponent/court, the intervals are exploratory model-validation evidence, not independent strength confirmation.

## Interpretation and risks

The original EX-222 likelihood uses `exp((observed equity - best equity) / 6)`, an unnormalized best-move-relative approximation. M-314 tested a normalized softmax over every legal action and found a lower fitted temperature. This is a substantive likelihood change, not merely retuning EX-222's temperature: legal-action-set size and the equity of all alternatives enter the denominator.

The principal unresolved risk is runtime. Computing a normalized likelihood over all legal actions costs more per latent rack than the old best-action comparison. M-314's offline Python audit took about 0.10 seconds per rack-world across 13,952 worlds; the native implementation must show that a 64-particle update fits within the 6,000ms decision budget and keeps treatment/control compute matched. Do not run a strength panel until focused correctness, Rust/Python parity, and release-build gates pass.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m314_live_reply_likelihood.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-310_live_collection_20266169.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-314_live_reply_likelihood_20266169.json --worlds 64 --wall-cap-seconds 7200
```

Analysis script SHA-256: `227E8EC656D467B1CA58C4ECCA4E51F7C95026A18BE733632362D664C1A990E3`.

## Next experiment

EX-279 will test the integrated posterior package in the exploration lane: an opt-in, Rust-native normalized softmax likelihood over all legal moves with fixed `tau=3` and 64 particles, compared against the uniform-rack control at the same 6,000ms per-decision budget. The likelihood and temperature are locked from this analysis. First measure per-decision inference cost and require the preregistered quality/parity/release gates; stop before strength panels if it cannot meet the deadline or matched-compute gate. Fresh screen, conditional confirm, and guardrail blocks are recorded in `docs/plan/benchmark-seeds.md` before implementation. Promotion remains exclusively on the frozen EX-182 court.

External mechanism: Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html) compares the observed move against alternatives even outside its normal candidate cut. M-314 independently applies that diagnostic to live replies under latent public rack uncertainty; no Macondo source or private information is used.

