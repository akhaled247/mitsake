# M-414 independent-stream paired knowledge gradient

## Hypothesis and causal contrast

M-412's paired knowledge-gradient (PKG) allocator initialized all challengers on the same two rack worlds, then treated the resulting 11 challenger-minus-baseline estimates as independent. A retrospective replay found mean correlation +0.504 among those difference series on the reused holdout worlds. That does not establish that this dependence caused the regret increase.

**H1:** Giving every challenger its own independent two-world paired warm start will reduce holdout regret versus the M-412 common-world warm start, because the independent-start arm's per-challenger streams have no cross-candidate shared-world noise. Both variants retain candidate-versus-baseline pairing inside every observation, the same pooled variance rule, the same KG allocation score, and the same total budget. This isolates initialization coupling as closely as the fixed budget permits.

Primary contrast: independent-start KG minus common-start KG mean holdout simple regret. Negative favors independent-start KG. This is a move-identification mechanism experiment, not a game-strength test.

## External method transfer

Frazier, Powell & Dayanik (2009) define KG with a correlated multivariate-normal belief over alternative means; each measurement can update beliefs about correlated alternatives. The 2011 knowledge-gradient paper treats sequential information collection under different, explicit normal-population assumptions. Those assumptions do not transfer automatically to rack-conditioned Scrabble values, and M-414 does not use their source code. M-414 instead tests a narrower mechanism: whether the cross-alternative dependence introduced by shared warm-start worlds undermines the independent-mean approximation.

Carpentier & Locatelli (2016) formulate fixed-budget best-arm identification using probability of identifying an optimal arm and expected simple regret. This supports simple regret as an objective-aligned endpoint; M-414 does not implement their algorithm. Sources: https://doi.org/10.1287/ijoc.1080.0314 ; https://epubs.siam.org/doi/10.1137/070693424 ; https://proceedings.mlr.press/v49/carpentier16.pdf.

## New position cohort and seed policy

- Collect ten serial NWL23 observation games on seeds `20267145-20267154`, balanced seats, using the unchanged M-386 Macondo v0.13.8 `macondo-simming` configuration and search settings. This is the next unreserved seed block. No retries, substitutions, or replacements; retire all ten seeds after the attempt. M-413 incomplete six-root cohort is retired and will not be reused or analyzed for outcomes.
- Run M-310 on the complete panel and trace before extracting roots. Require 10/10 valid complete games, correct opponent, expected seed/index coverage, public unseen-tile accounting, and zero exclusions/privacy violations. If any gate fails, stop analysis; do not salvage by dropping games.
- From each game select the earliest search-agent root in each frozen band: early bag >=46, middle bag 21-45, late bag 1-10. Use only public state and Mitsake's rack for candidate generation. Require exactly 12 legal order-matched candidates at all 30 roots; no substitutions.
- These seeds and positions are new relative to M-410/M-411/M-412. No game outcomes, spreads, winner labels, or Macondo hidden racks enter root selection or candidate evaluation.

## Frozen methods and budget

Compare five methods on the same root:

1. Independent uniform.
2. Paired uniform.
3. Paired sequential halving with M-386's frozen schedule.
4. M-412 common-start paired KG, unchanged.
5. Independent-start paired KG, the only treatment change.

Each method receives exactly 96 native depth-two candidate-world evaluations/root. Every selected move is scored on the same 128 newly seeded, public-consistent holdout rack worlds/root; all 12 candidate values on each holdout world are retained as a vector for audit. Discovery and holdout streams are disjoint.

For independent-start KG, each of the 11 challengers receives two initial paired observations on its own independent rack-world stream (44 evaluations total). Within each pair, candidate and rank-0 baseline share the same rack world and inner rollout seed. Pool the 11 two-sample paired-difference variances, floored at 1 point^2, and keep the variance fixed. Use the same flat-normal expected-terminal-maximum score as M-412. Make 26 additional paired comparisons (52 evaluations) to reach 96 exactly. Each challenger has a separate deterministic world RNG; no rack world is shared across challengers. Return the candidate with highest final mean difference, including rank 0 at zero; ties go to lower candidate rank. No early elimination or stopping.

## Endpoints and decision rule

- Primary: independent-start KG minus common-start KG mean holdout regret over 30 roots.
- Game-cluster bootstrap: ten game seeds, retaining all three phase roots in each sampled game; 10,000 replicates, seed `4140001`.
- Mechanism follow-up gate: primary mean <= -1.0 point and bootstrap 95% upper endpoint <0, with 30 complete roots, exact budgets, disjoint streams, reproduced holdout-world accounting, and all root runs <240 seconds. A pass permits only a separate fresh-position diagnostic, not a competitive screen. Failure rejects this initialization-coupling fix; it does not reject all correlated-belief methods.
- Report all phase-stratified method regrets, oracle matches, paired query counts, per-world holdout vectors, runtime, exclusions, and failures. No threshold, method, seed, or root changes after seeing outcomes.
- Total offline analysis cap: 1,800 seconds. Per-root deadline: 240 seconds, chosen before the fresh cohort because M-413 reached its 180-second deadline during holdout scoring. Observation collection cap: four hours. Keep M-380/M-407 no-go and the EX-182 promotion gate unchanged.

## Falsification and risks

H1 is falsified for this treatment if the primary gate fails, especially if independent-start KG is not better than common-start KG on independent holdout worlds. Even a pass would show only a move-identification gain on this new public-position distribution. The independent-start method may lose the variance reduction from common random numbers; candidate-specific return variances may violate the pooled-variance approximation; ten game clusters provide limited precision.

## Reproduction commands

From `mitsake/`, collect the frozen cohort, then audit it:

```powershell
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20267145 --games 10 --experiment-id M-414-observation --macondo-dir ..\.tools\macondo-v0.13.8 --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-414_observation_20267145_10games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-414_observation_20267145.jsonl --include-search-rack-in-turns --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

```powershell
.\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-414_observation_20267145_10games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-414_observation_20267145.jsonl --experiment-id M-414-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267145_M414.json
```

Analyze with the frozen runner after the audit passes:

```powershell
.\.venv\Scripts\python.exe scripts\m414_independent_stream_knowledge_gradient.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-414_observation_20267145.jsonl --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267145_M414.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-414_independent_stream_knowledge_gradient_results.json
```

No collection begins until the runner, panel/audit tooling, native extension, Macondo executable, lexicon, trace configuration, and this preregistration are frozen.
