# EX-233 preregistration: progressive widening of depth-2 roots

## Hypothesis

With a hard 96-trial root budget, giving every candidate an initial trial before the leading candidates have been compared spends too much budget on weak roots. Progressive widening should concentrate early samples on high-ranked candidates while still introducing every retained candidate before the end of the budget.

## Single primary intervention

Add opt-in `search_depth2_allocator=progressive_widening` for the EX-182 Rust depth-2 court. Keep the current deterministic `equity_score_union` ranking and truncate the root list to 12 as in corrected EX-229. Start with the top 4 candidates active. Once 8 root trials have been completed, expose the next ranked candidate and give it one initial trial; repeat at each additional 8 total root trials. Continue selecting among the active prefix with the existing PUCT formula and fixed exploration constant 25.0. The 96-trial hard budget and final mean-spread choice remain unchanged. By 64 completed root trials all 12 candidates are active; the remaining budget allocates trials among them.

Do not change ranking, priors, rollout worlds, reply policy, evaluator, time cap, objective, rack model, endgame threshold, score guard, or PUCT exploration constant. Record active-root count, per-root visits, total trials, cap hits, fallbacks, and elapsed time. Unit tests must verify the widening schedule, monotone active set, 12-root maximum, and 96-visit maximum.

## Seeds and gates

- Registered before preregistration and implementation: screen `20264206`–`20264210`; eligible confirm `20264206`–`20264225`; hasty-cgp guardrail `20264226`–`20264230`.
- Baseline code is EX-232's tested tree: full pytest **440 passed, 1 skipped in 383.98s**. Run focused schedule/native tests and release build before panels; run a full post-change pytest before any panel. Do not run pytest alongside Macondo.
- Crushed screen: mean spread `<= -40` or score rate `<= .15`; no confirm if crushed. Otherwise run the full 20-game confirm on the registered start seed.
- Clear requires mean spread `>= +8` and 95% CI lower `>0`; significant loss requires mean `<= -8` and CI upper `<0`; otherwise ambiguous and no promotion.
- Run same-seed timelines for every completed panel. Record exact commands, JSON revision and dirty-tree status, CI, score rate, active-root/visit diagnostics, cap-hit, and loss patterns. A panel timeout consumes its block.

## Provenance

Transfer from Rémi Coulom, [*Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search*](https://www.remi-coulom.fr/Amsterdam2007/icgaj.pdf), and Chaslot et al., [*Progressive Strategies for Monte-Carlo Tree Search*](https://project.dke.maastrichtuniversity.nl/games/files/articles/pMCTS.pdf). The 4-root start and one-per-eight-trials schedule are original EX-233 parameters, fixed before implementation.
