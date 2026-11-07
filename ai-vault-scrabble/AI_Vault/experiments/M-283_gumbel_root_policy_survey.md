# M-283 survey — Gumbel policy improvement for root action search

**Date:** 2026-11-04. **Route:** EX-265 lead-flip extension disposition → EX-266 root policy search.

## EX-265 evidence and prior-art boundary

EX-265's selective lead-flip extension fired 20,946 times in its confirm replay, yet the live treatment confirm was −27.50 (95% CI −80.18 to +25.18), versus −7.45 (−46.29 to +31.39) for its matched control. The approximate treatment-minus-control interval was −85.50 to +45.40. It remains ambiguous, with no promotion. Replay is divergent and does not replace panel results.

Root allocation has substantial prior art here: EX-209 plain sequential halving was ambiguous; EX-229 root PUCT was ambiguous; EX-233 progressive widening was ambiguous; EX-260 UCB-V over draw-conditioned racks was harmful; and EX-265 selectively extended unstable leaf lines but was ambiguous. EX-266 therefore tests a different root decision rule, not another lead-flip or generic allocator retune.

## External mechanism

Danihelka, Guez, Schrittwieser, and Silver's ICLR 2022 paper, [“Policy Improvement by Planning with Gumbel”](https://openreview.net/pdf?id=bERaNdoegnO), treats the root as a simple-regret problem. It samples actions without replacement with Gumbel-Top-k, reuses the same Gumbel perturbations when selecting the final action, and uses sequential halving to allocate root simulations. It also describes policy improvement from search Q-values by completing unvisited actions with the value of the prior policy. The authors report improvements over AlphaZero/MuZero on Go, chess, and Atari, especially when planning with few simulations.

**Transfer inference:** Mitsake has no learned policy network, and Scrabble rollouts use sampled hidden racks. Use the existing static-equity candidate order as a rank prior and the current rollout means as Q estimates. Generate 16 legal root candidates, assign reciprocal-rank prior mass, draw one Gumbel value per move, and search the top 12 candidates without replacement. Allocate 64 trials uniformly among those 12; for the final action, reuse the same Gumbel values and add the rank-normalized rollout value. Do not add a learned evaluator or fit a policy to EX-265 traces. The source's theoretical guarantee does not automatically transfer to noisy, hidden-rack rollouts or the rank-derived prior.

## Proposed EX-266 package

Treatment and control will use the same Rust depth-2 court with 12 searched candidates, 64 requested trials, and a 6,000 ms per-decision ceiling. Treatment first builds a 16-move `equity_score_union` pool, then applies reciprocal-rank prior mass and Gumbel-Top-12 sampling without replacement. Control searches the top 12 static-ranked candidates. Both allocate trials uniformly; treatment reuses its Gumbel draws and prior logits for final selection. Other search, opponent, transition, utility, and endgame kwargs remain matched.

Freeze the adaptation before code: order the 16-move pool by existing static-equity score and assign prior mass `p_i ∝ 1/i`; use `log(p_i)` as prior logit; sample one Gumbel variate per pool candidate and reuse it for Gumbel-Top-12 and final selection; uniformly allocate 64 requested rollout trials among the selected 12; rank-normalize their observed rollout means to `[0,1]` for final selection and add that value to `g_i + log(p_i)`. Unselected candidates are excluded from final choice because they are outside the sampled top 12. Preserve deterministic move-key tie-breaking. Record per-root visits, selected prior ranks, final Gumbel/Q ranks, cap hits, full/fallback trials, and actual compute. Treatment and control share a configured ceiling; if realized compute differs, report the cost-strength tradeoff.

This is a direct adaptation of the paper's Gumbel root policy-improvement operator. EX-209 used sequential halving but did not sample actions with Gumbel-Top-k or reuse a shared Gumbel draw when selecting the final action. EX-266 will not add sequential halving, PUCT, progressive widening, rack posteriors, bingo triggers, or learned parameters. Formal promotion remains frozen on EX-182.

## Decision and source handling

Proceed to preregister EX-266 on new seeds after registering the blocks. Use the two treatment/control five-game screens serially (2h cap each); run the paired 20-game confirms only if both screens pass the frozen continuation checks (4h combined cap). Replays are diagnostic; live panel JSON is authoritative. No Macondo or other source code is copied.
