# M648 sequential-halving results

**Integrity passed; the preregistered evidence-against condition was met.** The tested width-conditional sequential-halving schedule is rejected for this fixed diagnostic. No competitive-strength or production inference follows.

The fresh cohort had 32 eligible states from 32 games; E4+S8 widths ranged from 8 to 12. All candidate manifests and legal action identities matched. Both arms received exactly `8k` training calls per state, training and held-out rack worlds were disjoint, both selected actions were evaluated on common held-out worlds, and all 32 games completed in 181.36 seconds. Focused schedule tests passed for every width from 8 through 12.

Held-out treatment-minus-control utility averaged **-0.1412 points** per game. The 20,000-resample game-cluster 95% interval was **[-0.3866, 0.0000]**. The >=1-point gain/lower-endpoint-above-zero gate failed, and the registered upper-endpoint `<=0` evidence-against condition passed. The sequential-halving schedule therefore did not improve action selection at equal training budget in this cohort; its observed mean was slightly worse. Do not tune rounds or survivor allocation on these held-out results.

This is an exact one-reply diagnostic over the E4+S8 slate and 32 sampled held-out racks per selected action. It does not establish performance in full matches or against other opponent configurations. No Macondo seeds, production defaults, champion settings, rung status, or EX-182 results changed. The Compute-allocation family streak is now 2; the next substantive hypothesis must use a different family.

## Reproduction

From `mitsake`:

```powershell
.\.venv\Scripts\python.exe scripts\m648_width_conditional_halving.py collect
.\.venv\Scripts\python.exe scripts\m648_width_conditional_halving.py freeze
.\.venv\Scripts\python.exe scripts\m648_width_conditional_halving.py run
.\.venv\Scripts\python.exe scripts\m648_width_conditional_halving.py analyze
```

The public cohort, candidate/source freeze, held-out panel, and analysis are adjacent. SHA-256: cohort `ed55a614f60ad50eae5a1300259c405d474dce35bb618d53efe3d11b7442a8c1`; freeze `555a46f671640b1011562c27a04a0c3e7e5f0bd95059857ab63e9da0a3e94094`; panel `4c315dd5faace3f5777c47c1e03a9363cb054eb2f347eddc4f3f38738357a1f7`; analysis `3a6f63145bffe872daff4abd6e11b2ebb50ba94a15ef3576975a438fe0176a1e`.
