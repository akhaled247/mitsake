# M1243 — spatially supervised value model development screen

Registered before generating the M1243 data or fitting the candidate. This is a local predictive screen only; passing it does not establish playing strength or authorize production integration.

## Question and hypothesis

Does adding two dense next-action square-occupancy heads to a compact board-token value model improve out-of-sample win/draw/loss prediction over the same model trained only on game outcomes? The proposed mechanism is that board-wide action targets teach spatial access and lane use that a sparse post-refill MLP cannot represent well. M1122's fixed 32×32 MLP did not clear its predictive gates; this is a different representation and target package. A rival explanation is that spatial labels add correlated noise or overfit the small corpus without improving value prediction.

Macondo's published `macondo-tf` results motivate the mechanism: per-square next-action heads produced the largest reported gain, while larger training sets and simulated labels did not. Its reported scale was about 36M positions; this local screen is much smaller and cannot test that scale claim or presume the same effect. Source: César del Solar, “From 52% to 58: A Transformer Static Evaluator That Plays Like a 2-Ply Sim,” 2026-10-18, https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/.

## Frozen procedure

- Generate local NWL23 self-play using the existing M1122 top-2/top-4/top-8 native policy mixture. Keep the lexicon local. Freeze generator and lexicon hashes before generation.
- Fresh disjoint game blocks: smoke `124309999` (excluded); training `124300000–124301199` (1,200 games); validation `124302000–124302199` (200 games); held-out `124303000–124303399` (400 games). Keep every game's turns in one partition.
- Build post-action actor-perspective inputs from the observed board, actor's actual post-refill rack, score, and bag. Derive the physical unseen-tile counts from the public board and actor rack. Reconstruct tile ownership from board transitions. From the next two actions, label the next opponent's and actor's next occupied squares. Exclude terminal afterstates and mask unavailable future-action labels.
- Candidate: a 2-layer, width-64, 4-head square/tile-token Transformer with one WDL head and two square-occupancy heads. Control: identical initialization, architecture, optimizer, epochs, and data, with occupancy losses disabled. CPU only, deterministic seed `124300001`, 12 epochs, AdamW `3e-4`, batch 128. WDL cross-entropy weight 1; each mean square BCE weight 0.15. No architecture or loss tuning on validation/held-out data.
- Freeze both models after the fixed training schedule. Validation is a procedural check only and cannot change hyperparameters or stopping rules. Open held-out metrics only after hashes for both models and the evaluation script are recorded.

## Outcomes and decision rule

Primary outcome is held-out per-game mean WDL log-loss improvement (control minus candidate); uncertainty is a paired percentile bootstrap over the 400 independent game seeds, 20,000 resamples, seed `124303001`. Also report WDL accuracy, class counts, paired per-game differences, CPU batch-12 and single-state inference latency, and model size.

GO_FURTHER_DIAGNOSTIC requires both a relative WDL log-loss improvement of at least 1% and a two-sided 95% game-bootstrap interval whose lower bound is greater than zero. Missing classes, non-finite metrics, incomplete games, seed overlap, or failed legality/data-integrity checks stop inference. Latency is reported, not substituted for predictive improvement. A pass only permits a separately preregistered root-transfer/clocked strength experiment; a miss closes this model package. No match seeds, external games, default changes, champion claims, or production integration are part of M1243.

## Evidence to preserve

Record exact seed list and game completion status; source, lexicon, prepared-data, model, and evaluator hashes; input checks and class counts; per-game held-out predictions; bootstrap implementation and output; hardware, CPU thread count, wall time, and inference latency. Preserve failed or incomplete rows and exclude them under the frozen rules.
