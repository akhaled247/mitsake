# M625 decision

- **Disposition:** usefulness gate failed; zero early stops in all three preregistered gap regimes.
- **Algorithm:** simultaneous finite-horizon Hoeffding intervals over 12 arms and 13 looks, alpha=.025. The union-bound guarantee is valid under the stated independent bounded model; preflight passed.
- **Baseline comparison:** the current rule stopped on 4.91%, 53.70%, and 100% of fresh replicates at gaps .25, .50, and 1.0, with mean samples/arm 62.93, 52.30, and 16.61. Its small-gap conditional wrong-stop rate was 7.034% on this block.
- **Inference:** the certified rule is a safe but overly conservative stepping stone at 64 trials. No real Scrabble error/strength inference.
- **Production:** no integration, threshold/default/champion/official benchmark changes.
- **Next:** switch primary family after two consecutive Compute experiments; use M625's slate to route a fresh high-information task.
