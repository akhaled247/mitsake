---
title: M-249 complete-game rollout search survey
agent_load: optional
---

# M-249: complete-game rollout search for rung 13

## Problem from the current evidence

EX-239's 20-game confirm was ambiguous at −22.0 (95% CI −68.84..+24.84). Its paired terminal utilities were not negatively correlated (mean pair correlation +0.0394), so rack antithetics did not provide the hypothesized variance reduction. The confirm still had 3,681 depth-1 fallbacks and 58 cap hits. EX-222/223/230 show that changing the prior or re-ranking the existing shallow trial values is insufficient. The recurring timeline failures are high-scoring opponent turns, including several extreme early plays.

## Survey findings

- Sheppard's Maven description says the system combines selective move generation, simulations of likely game scenarios, and B* probability-weighted search. This supports treating complete scenario outcomes as a distinct mechanism from tuning a short-horizon value: [Sheppard, “World-championship-caliber Scrabble,” Artificial Intelligence (2002)](https://doi.org/10.1016/S0004-3702(01)00166-7).
- Richards and Amir report that competitive Scrabble programs rely on multi-ply simulations and that outcomes vary widely because of tile luck. They separate opponent-rack hypotheses from a modeled move-selection policy: [IJCAI 2007, “Opponent Modeling in Scrabble”](https://ijcai.org/proceedings/2007/239). The rack-posterior family (EX-222/230) is not repeated here.
- Quackle's technical note explains a two-ply simulation that samples the opponent rack, chooses a static response, then evaluates final outcomes with win-probability data indexed by spread and remaining tiles: [“How Quackle Plays Scrabble”](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html). EX-223 ranked the existing legacy depth-2 values by a fitted win-probability transform and did not clear; this proposal instead runs each determinized position through a complete simulated game and uses its actual terminal spread.
- Macondo documents its production lookahead as “Truncated Monte Carlo tree search,” with future playouts and an endgame solver: [Macondo design notes](https://domino14.github.io/macondo/howitworks.html). The local source is GPL: inspected for mechanism only; no code or tables are copied.
- Zook et al. apply MCTS to Scrabble as a simulation-based strategy tool and describe its use for selecting actions from rollout outcomes: [FDG 2015 paper](https://www.fdg2015.org/papers/fdg2015_paper_08.pdf). This supports testing terminal rollout outcomes under a hard per-decision budget, not assuming strength in advance.

## Decision and proposed experiment

Implement an opt-in full-game determinization rollout package in Rust. Generate the usual 12 EX-182 root candidates. For each candidate, sample a legal opponent rack uniformly from unseen tiles, construct an independent residual draw bag, apply that candidate, and simulate both known racks to a terminal game using the native static-equity move policy. Score each completed simulation by actual terminal spread from the root player's perspective. Allocate completed games round-robin across candidates until the 6000 ms deadline, then rank by mean terminal spread; if any candidate has no completed rollout at the deadline, fall back to the highest-ranked static-equity root candidate. Record completed/incomplete playouts, terminal outcomes, and per-decision time.

The comparison control uses EX-182 depth-2 search at the same 6000 ms cap, with 64 requested trials so it can use the exploration allowance. The treatment requests up to eight full-game simulations per root, subject to the same 6000 ms cap. This compares search policies under the same compute ceiling; actual compute spent must also be reported because the policies may stop at different times. Official promotion remains unchanged at EX-182 / 1200 ms. Full-game rollouts use only public state and uniformly sampled hidden racks; no opponent posterior or hidden actual rack is exposed to the search.

Seeds for treatment and matched-compute control screens, eligible 20-game confirms, and treatment guardrail were registered first in `docs/plan/benchmark-seeds.md` (`20264381`–`20264435`). This survey closes with one implementable, falsifiable package; it does not claim expected strength.
