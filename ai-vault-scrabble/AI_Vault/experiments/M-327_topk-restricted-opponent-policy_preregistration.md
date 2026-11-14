# M-327: Top-K-restricted opponent choice policy

## Hypothesis

M326's query-conditioned denominator was invalid and its fit result is rejected. M327 tests a mathematically coherent but distinct opponent model: for each hidden rack, the opponent chooses from the K highest static-equity legal plays according to a temperature-3 softmax. All actions outside that rack's top-K set receive probability zero. Rack worlds retain M314's exact public conditioning and common 64-world RNG prefixes.

This tests whether a bounded tactical candidate set describes the recorded Macondo choices and whether top-K generation reduces latency. It is not an approximation claim about the all-legal policy.

## Frozen method

- Use the same 218 M310 replies / 20 games and exact M314 τ=3 reference, strictly as reused discovery data.
- Evaluate K=32,64,128 with the same 64 conditional rack worlds per reply and the same per-reply M314 seed.
- For each rack, normalize over exactly the K highest static-equity legal actions; if fewer than K exist, use every legal action. Return probability zero when the observed move is outside this set. Never insert an observed move into the action set.
- Validate exact equality when K covers every legal move, and verify outside-K actions receive zero. Probabilities over the returned top-K action set must sum to one in a small native fixture.
- Report grouped held-out log-likelihood deltas versus exact all-legal τ=3, game bootstrap intervals, share of rack worlds containing the observed move, and per-reply native timing.

## Gates

The policy screen passes only if the game-cluster bootstrap 95% lower bound versus exact τ=3 is above -0.02 nats/reply, at least 18/20 game folds are no worse than -0.05 nats/reply, and probability normalization/correctness checks pass. A compute claim additionally requires at least 30% median and 20% p90 latency reductions versus exact native all-legal timing on the same frozen states; M326 per-K timings alone are not accepted as a paired comparison. If data fit passes but latency does not, archive it only as an opponent-model result. No strength panel follows without a fresh live-reply cohort and separate preregistration.

## Resource and reproduction bounds

One sequential 218-reply audit, 64 worlds, maximum 4 hours; preserve partial and error artifacts. Reproduction command: `python mitsake/scripts/m326_topk_denominator_audit.py --strict-topk-policy --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --exact-json ai-vault-scrabble/AI_Vault/experiments/M-314_live_reply_likelihood_20266169.json --output-json ai-vault-scrabble/AI_Vault/experiments/M-327_topk_policy.json --wall-cap-seconds 14400`.
