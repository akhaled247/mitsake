# M508 preregistration: accuracy and cost of the eight-world response estimator

**Date:** 2026-11-13. **Class:** mechanism/feasibility diagnostic; no competitive match, no promotion decision, no default change.

## Question and hypothesis

Does the production response estimator's eight shared residual-bag orders choose approximately the same simulated opponent reply as a much larger shared-world reference, at a cost compatible with the current decision budget?

H508: across fresh, varied public states, eight-world selected replies have at most 1.0 mean reference regret point, at least 80% top-reply agreement with the 512-world estimate, and useful compute savings. A failure means the estimator's sampling noise is too large for a direct strength screen; it does not falsify the information-set correction itself.

## State cohort and information boundary

- Generate eight independent NWL23 games with deterministic Greedy-vs-Greedy play, seeds **5071000-5071007**.
- Capture only player-0 public views before plies 6 and 18: 16 positions in eight game clusters. States are fresh development samples and are not competitive-strength observations.
- Analysis receives the public board, acting rack, and combined unseen-tile multiset only. It must not read or serialize the hidden opponent rack or remaining true bag from the `Game` object.
- For each public state, draw one seven-tile hypothetical opponent rack uniformly without replacement from the public unseen multiset using a domain-separated deterministic RNG. The remainder is the simulated residual bag. This conditions the diagnostic on a valid public-belief world while keeping the actual hidden split unused.

## Frozen comparison

For each state, generate 512 distinct residual-bag permutations from a fixed local PRNG stream. Pass identical ordered worlds and candidate support to the native expected-response evaluator. The eight-world estimator uses the first eight worlds; the 512-world result is the reference. Both evaluate the same frozen native top-three score replies and use the same world order per candidate. Each world replenishes the opponent after its reply first, then replenishes the root rack; expected utility is maximum counter score minus reply score, averaged across worlds.

Primary outcome: reference regret of the eight-world selected reply, computed as its 512-world expected utility minus the minimum 512-world expected utility among the candidate replies. Secondary outcomes: top-reply agreement, mean and 95th percentile absolute per-reply value error, selected-action regret by game cluster, and wall time for K=8 and K=512. Record states with fewer than three replies without substitution; preserve candidate counts and tie rates.

Use a fixed-seed 10,000-resample bootstrap over the eight game clusters for descriptive uncertainty. Do not treat tile permutations or positions within one game as independent clusters.

## Gates and falsifiers

- Correctness: every state has identical candidate support in both arms; all candidate values are finite; the eight-world results exactly equal the first eight values reconstructed from the shared 512-world evaluation. Stop on any mismatch.
- Feasibility: finish all 16 states within a 300-second wall cap and report per-state K=8/K=512 elapsed time. A cap or integrity failure is infeasible, not an algorithmic loss.
- Estimator screen: proceed to a separately preregistered compute-matched competitive screen only if mean reference regret is at most 1.0 point, top-reply agreement is at least 80%, and the 512-world diagnostic completes under the cap. Otherwise investigate variance reduction or a larger adaptive world count before strength testing.
- No result from this experiment can establish playing strength or justify changing defaults, champion, EX-182, benchmark thresholds, or promotion criteria.

## Reproduction and freeze

Runner: `mitsake/scripts/m508_eight_world_accuracy.py`. From `mitsake/`:

```powershell
$env:PYTHONPATH='.'
.\.venv\Scripts\python.exe scripts\m508_eight_world_accuracy.py --output ..\ai-vault-scrabble\AI_Vault\experiments\M-508_eight_world_accuracy_results.json
```

Freeze the runner, native fixed-world diagnostic source, engine state/move-generation dependencies, and preregistration hashes before execution. Output must refuse overwrite. This is a local self-play public-state diagnostic; it uses no Macondo seeds or outcomes.
