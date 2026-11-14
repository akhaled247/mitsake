# M-415 Top-Two Probability sampling at fixed rollout budget

## Independent explanations and selected mechanism

The first-principles target is simple regret: choose the move with highest expected value under the fixed public-position rollout distribution after a limited number of noisy rack-world evaluations. M-412/M-414 show that flat-normal KG allocation is sensitive to how alternatives share initial worlds; independent starts were strongly adverse on M-414.

The adversarial explanation is that KG's approximate expected-terminal-maximum score concentrates samples according to a misspecified value-of-information proxy, while two-sample pooled variance can make that score unstable. A separate cross-domain mechanism is fixed-budget best-arm identification: Top-Two Probability (TTP) allocates between the two moves with largest posterior probability of being optimal. Russo (2016) studies that allocation for finite-arm Bayesian best-arm identification and posterior identification. Scrabble's paired rack-conditioned returns and 96-call budget are outside the paper's guarantee; this is an empirical transfer, not a theorem claim.

**H1:** With shared paired warm starts, TTP will reduce holdout simple regret versus paired sequential at equal budgets because it maintains evidence about both the most likely best move and its most dangerous challenger, rather than greedily maximizing KG's approximate terminal-value score.

Primary contrast: TTP minus paired-sequential mean holdout regret across 30 roots. Negative favors TTP.

## New position cohort and root selection

- Collect ten serial NWL23 games on fresh seeds `20267155-20267164`, balanced seats, using the unchanged M-386 Macondo v0.13.8 `macondo-simming` configuration. No retries, substitutions, or replacements; retire the block after the attempt.
- Require the frozen M-310 audit to pass 10/10 complete valid games, exact seed/index coverage, public unseen-tile accounting, and zero exclusions/privacy violations. Any failure invalidates the analysis; do not salvage by dropping games.
- Select the earliest search-agent root per game in each frozen bag band: early >=46, middle 21-45, late 1-10. Root selection uses only public state and Mitsake's rack for candidate generation. Require exactly 12 legal order-matched candidates at all 30 roots.
- Exclude game outcomes, spreads, winner labels, and Macondo hidden racks from selection and evaluation. These roots and seeds are disjoint from M-410 through M-414.

## Frozen treatments and budget

Compare five methods on each root:

1. Independent uniform.
2. Paired uniform.
3. Paired sequential halving using M-386's frozen schedule.
4. M-412 common-start paired KG, unchanged.
5. Top-Two Probability (TTP), the only new allocation rule.

Each method receives exactly 96 native depth-two candidate-world evaluations/root. All five selections are scored against the same 128 newly seeded public-consistent holdout rack worlds/root; retain all 12 candidate values for every world. Discovery and holdout streams are disjoint.

TTP initialization evaluates all 12 moves on two shared rack worlds (24 native evaluations). For each of the 11 non-baseline moves, store its paired value difference from rank-0 baseline on each world. Estimate the common observation variance by pooling the 11 two-sample paired-difference sample variances, floored at 1 point^2. Model each move-minus-baseline mean with a flat-normal posterior using that fixed pooled variance divided by its observation count; rank 0 has known difference 0.

For each of the remaining 36 paired queries (72 native evaluations), draw 2,048 independent posterior vectors from this frozen normal model, estimate each move's probability of being best (including rank 0), and identify the two moves with highest estimated best probability (ties by lower rank). Choose uniformly between those two and evaluate the selected non-baseline move paired against baseline on a new rack world; if baseline is one of the two, query the other. Posterior Monte Carlo RNG and rack-world RNG use separate deterministic streams. No early stopping or elimination. Return the move with highest final mean paired difference, including baseline at zero; ties go to lower rank. Exactly 24 + 72 = 96 evaluations.

## Endpoints, criteria, and caps

- Primary: TTP minus paired-sequential mean holdout regret over 30 roots.
- Game-cluster bootstrap: sample ten games with replacement, retaining each sampled game's three phase roots; 10,000 replicates with seed `4150001`.
- Signal gate: primary mean <= -1.0 point and bootstrap 95% upper endpoint <0, with 30 complete roots, exact budgets, disjoint streams, reproduced holdout-world accounting, and every root <240 seconds. A pass permits only a separate fresh-position diagnostic, not a competitive screen.
- Report five methods overall and by phase, oracle matches, complete TTP allocations/probabilities per query, root runtimes, candidate and stream identities, all holdout vectors, exclusions, and failures.
- Total offline analysis cap 1,800 seconds; collection cap four hours. No changes after seeing outcomes. Keep M-380/M-407 no-go and EX-182 promotion gates unchanged.

## Falsification and limits

H1 fails if the registered mean/interval gate is not met. A pass would demonstrate only reduced move-identification regret on this public-position distribution. Posterior probabilities can be miscalibrated by non-normal, nonstationary, or rack-dependent returns; the 2,048-draw Monte Carlo approximation can also add ranking noise. TTP may ignore useful covariance between alternatives. Do not infer competitive strength, alter production defaults, or promote a champion from this mechanism experiment.

## External source transfer

Russo, ?Simple Bayesian Algorithms for Best Arm Identification? (COLT 2016), describes TTP as selecting the two designs with largest posterior probability of being optimal and randomizing between them; the source studies fixed unknown design qualities under its Bayesian model. https://proceedings.mlr.press/v49/russo16.html

Shang et al., ?Fixed-confidence guarantees for Bayesian best-arm identification? (AISTATS 2020), analyze Top-Two Thompson Sampling and T3C under Gaussian-bandit/posterior-stopping assumptions. Those guarantees do not transfer to this fixed-budget Scrabble test; this is context only. https://proceedings.mlr.press/v108/shang20a.html

No external code is copied. Implementation is a standalone adaptation in Mitsake's experimental runner.

## Reproduction

From `mitsake/`, collect the panel, run M-310, then invoke the frozen runner:

```powershell
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20267155 --games 10 --experiment-id M-415-observation --macondo-dir ..\.tools\macondo-v0.13.8 --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-415_observation_20267155_10games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-415_observation_20267155.jsonl --include-search-rack-in-turns --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

```powershell
.\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-415_observation_20267155_10games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-415_observation_20267155.jsonl --experiment-id M-415-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267155_M415.json
```

```powershell
.\.venv\Scripts\python.exe scripts\m415_top_two_probability_sampling.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-415_observation_20267155.jsonl --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267155_M415.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-415_top_two_probability_sampling_results.json
```

No collection begins until this preregistration, runner, panel/audit tooling, native extension, Macondo executable, lexicon, trace configuration, and source/input freeze are verified.
