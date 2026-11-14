# M512 preregistration: adaptive hidden-refill world allocation

**Date:** 2026-11-13. **Class:** public-state mechanism and compute diagnostic; no competitive match, promotion, or default change.

## Motivation and hypothesis

M507 corrected the information-set chronology: sample the root's post-play refill before selecting a simulated opponent reply, and use the same hidden-refill realization across reply candidates. M508 found that eight worlds agreed with the 512-world reference on 87.5% of 16 decisions, with mean regret 0.038 points. M511 then found that applying eight-world reply selection throughout the full search sharply reduced completed depth-2 trials under a fixed clock (1,433 versus 6,123 control), while its five-pair screen was directionally negative and inconclusive.

H512: a fixed leader-gap rule can use two worlds when the best candidate reply is clearly separated, expand to four in closer decisions, and reserve eight for unresolved decisions. The resulting reply choice will retain acceptable reference accuracy while using fewer worlds on many public states. This tests a compute-allocation mechanism; it does not assume the small M508 cohort generalizes.

## Frozen cohort and information boundary

- Generate eight deterministic NWL23 Greedy-vs-Greedy games on fresh local diagnostic seeds **5071300-5071307**; capture player-0 public views before plies 6 and 18 (16 states, eight game clusters).
- Persist only public view fields. Draw one hypothetical opponent rack uniformly from that public unseen multiset; sample residual-bag permutations with replacement across worlds, without replacement within each world. Do not read or serialize the actual opponent rack or true remaining bag for evaluation.
- Apply the deterministic Greedy root play to board and acting rack before evaluating replies, matching M507's corrected root-refill chronology.
- For every state, use one fixed 512-world sequence and evaluate its prefixes at K=2, 4, 8, and 512 with identical candidate support.

## Frozen adaptive rule

The objective is to minimize expected maximum counter-score minus reply-score. After K=2, select the minimum-mean reply if its margin over the second-best reply is at least **12 points**; otherwise evaluate K=4 and apply the same margin rule. If no reply has a 12-point lead at K=4, use K=8. No thresholds may change after outcomes are opened.

The adaptive arm's effective sample count is the K selected by that rule. Its diagnostic estimated runtime is the measured elapsed time of the direct K-world call; this estimates a future incremental implementation that reuses candidate support and accumulated sums. Report actual independent call times at K=2/4/8/512 separately and label the adaptive cost as a projection. Do not claim an implemented speedup from this diagnostic.

## Primary metrics and gates

- Primary accuracy: adaptive selected-reply regret under the 512-world reference, averaged over 16 states; report the mean and a fixed-seed 10,000-resample bootstrap interval clustered by the eight games.
- Accuracy screen: mean reference regret at most 1.0 point and top-reply agreement at least 80% with the 512-world selection.
- Compute-allocation screen: median projected adaptive K-world evaluation time at most 50% of the median fixed-eight evaluation time, and median selected K below 8.
- Correctness/feasibility: identical candidate support for all K; all values finite; all 16 states complete under a 300-second wall cap. Any violation fails the diagnostic and invalidates pooled accuracy metrics.
- If both screens pass, the next step is a separately frozen incremental native implementation and direct runtime/parity diagnostic. This result alone does not authorize a match screen.

Report fixed K=2/4/8 accuracy and regret as secondary diagnostics. No state substitution, seed replacement, strength inference, or Macondo seed use.

## Falsification and interpretation

The adaptive hypothesis fails its screen if the accuracy criteria fail, if the rule seldom stops below eight, or if projected median cost misses the compute gate. A failure would indicate either that two/four-world leaders are too noisy or that reply response costs need a different optimization; it would not invalidate the information-set correction itself. A passing result is only evidence to implement and measure incremental accumulation; it is not evidence of playing-strength improvement.

## Reproduction

Runner: `mitsake/scripts/m512_adaptive_reply_world_accuracy.py`. Use the current frozen release extension, NWL23 lexicon, a 300-second cap, and refuse overwrite. Freeze runner, native API/source, state-generation dependencies, lexicon, analysis, and this preregistration before evaluation. Store raw per-state prefixes, all-K timings, reference values, cluster bootstrap, and a JSON/MD result in the AI Vault.
