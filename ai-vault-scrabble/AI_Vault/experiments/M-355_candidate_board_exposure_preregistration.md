# M-355: Candidate-board opponent exposure audit — preregistration

**Date:** 2026-11-07. **Mode:** low-cost mechanism diagnostic on M-352; no training, strength claim, seed use, or production changes.

## Six sequential research perspectives

1. **First principles.** The decision objective is terminal spread/win utility under random draws and a hidden opponent rack. A candidate changes both our immediate equity and the opponent's future legal move set. A scalar root value can miss this if it estimates our follow-up but inadequately prices the opponent's newly enabled score opportunities.
2. **Adversarial critic.** Validated M-309 traces show actual replies erased leads in 17/20 EX-264 games; large replies and paired reply erosion recurred across phases. This does not identify the preceding move as causal. M-311 found the actual move in 79/80 root candidate pools, weakening simple candidate-coverage failure. M-352's fresh baseline had 107/225 search decisions hit the 6s rollout cap, leaving a competing explanation of noisy/incomplete values.
3. **Cross-domain researcher.** Defensive move selection in Scrabble explicitly considers whether a move opens high-scoring opponent responses. Richards & Amir (IJCAI 2007, *Opponent Modeling in Scrabble*) describe blocking lucrative replies and considering whether a move enables an opponent bingo. This is a strategic mechanism, not a validated rule for current Mitsake/Macondo. No paper code is copied. Source: https://ijcai.org/proceedings/2007/239.
4. **Algorithm inventor.** Treat each current root candidate as a counterfactual board and estimate a compact threat descriptor: the distribution of the opponent's best legal raw score over public-consistent hidden racks. Preserve the existing candidate set and separately record the current search action's equity/exposure position. Do not combine this feature into the engine yet.
5. **Experimental scientist.** A paired within-position audit can distinguish a board-exposure signal from broad reply-model fit: use the same public rack scenarios across candidate boards, compare the selected move with all current candidates, verify the actual subsequent Macondo score, cluster uncertainty by game, and test whether response exposure tracks observed scores. This is descriptive on M-352, which was already used in M-353; it cannot independently validate a strategy or support strength claims.
6. **Performance engineer.** Use the existing Rust `max_play_score` path, not full candidate rollout or a new GADDAG lane. Profile total and per-position cost, cap at two hours, and preserve per-world outputs so sampling/noise can be audited.

## Competing hypotheses retained

- **H1 — candidate-board exposure (selected for M-355):** root candidates can differ materially in public-rack best-response score; selected choices sometimes leave a Pareto-dominated immediate-equity/exposure tradeoff, and estimated exposure is positively associated with the actual next Macondo score.
- **H2 — incomplete/noisy root evaluation:** 107/225 M-352 decisions hit the fixed 6,000ms cap; root ranking noise, candidate trial imbalance, or early fallback may dominate board exposure. Generic CRN and Top-Two Thompson were already tested; any future version must isolate a different cause.
- **H3 — value model / opponent mismatch:** max-score, max-static-equity, and a global score/equity mixture do not reproduce all Macondo choices. M-353's mixture lost on all held-out games. Do not fit another opponent response policy unchanged.
- **H4 — candidate coverage:** current evidence weakens this: M-311's actual move was in 79/80 candidate pools. Do not prioritize expanding the pool without contrary evidence.
- **H5 — rack belief:** M-312 found the existing posterior broad and expensive; EX-222/278/282 were ambiguous, superseded, or crushed. Do not repeat a broad posterior unchanged.

## Frozen data and population

- Use only `traces/M-352_live_collection_replacement_20266279.jsonl`, the 20-game M-352 observation cohort. It was already used in M-353's held-out reply-likelihood experiment; M-355 is a post-hoc secondary diagnostic on that same corpus and is explicitly not independent confirmation.
- Eligible unit: a Mitsake search-seat play with a following Macondo `play` row in the same game. Expected eligible count after applying this rule is 219. Do not use Macondo's rack or condition sampled racks on the later played tiles.
- Build the current top-12 `equity_score_union` root candidate set using both native Rust ranking and Python ranking; require exact ordered identity parity. If the actual selected move is outside the root pool, append it as a labeled comparison action as specified in the amendment below.
- For each eligible root state, derive the unseen pool from the public board and Mitsake's logged acting rack. Draw exactly 8 deterministic public-consistent opponent racks without replacement, seeded by SHA-256 of `M355:<seed>:<turn_index>`. Use these same racks for every candidate board at that position. This pairing is only for counterfactual measurement, not an engine CRN treatment.
- For each candidate, apply its placements to a copy of the board and use native `max_play_score` to record the opponent's best raw legal score under each sampled rack. If a hypothetical candidate empties the rack with an empty bag and ends the game, mark it terminal and exclude it from immediate-response Pareto comparisons.

## Primary measurements and gates

For the actual selected candidate, compare its current static equity and eight per-world opponent maximum scores against every other nonterminal candidate. A candidate **robustly dominates** it in this sampled diagnostic only if the alternative has at least as much current static equity (tolerance `1e-9`) and no higher opponent maximum score in any of the same eight worlds, with at least one strict improvement.

Report:

1. Robustly dominated selected-move fraction, summarized per game and game-cluster bootstrap 95% interval.
2. Spearman association between selected-move mean opponent maximum score and the actual next Macondo reply score, with game-cluster bootstrap interval; report raw and by frozen bag phase.
3. Chosen move score/equity, exposure rank among candidates, candidate domination counts, legal-action counts, root-pool coverage, exact parity/integrity, and runtime/caps.

The board-exposure explanation receives a **diagnostic follow-up signal** only if (a) at least 10% of eligible selected moves are robustly dominated and (b) the game-cluster 95% lower bound for exposure/reply-score Spearman is above zero. Otherwise reject this specific sampled-board-exposure explanation as the leading explanation in this cohort. Either result is not causal evidence and cannot authorize a strength intervention without a separate preregistered matched-compute panel.

## Integrity and resource rules

Require all 219 eligible rows, exact selected-move score/identity validation, 12/12 root candidates per position, all 8 rack scenarios per nonterminal comparison action, no hidden rack fields, and no row errors. A failure makes the audit incomplete; do not summarize partial positions. Serial offline execution, two-hour wall cap. Preserve the full candidate-by-world artifact. No seeds are allocated or spent. No tests/panels run concurrently.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m355_candidate_board_exposure.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --wall-cap-seconds 7200
```

## Preregistration amendment before full execution

The first bounded feasibility pass found two mechanical errors in the written execution details; it produced no strength observation and no complete diagnostic statistic. (1) The trace contains 221 search-seat plays with a following Macondo row, of which two following actions are non-play actions and therefore fail the preregistered eligibility rule. Four additional search turns have no following Macondo row because play ended. The frozen eligible count is therefore 219, not the mistakenly transcribed 221. (2) As in M310, both native and Python union rankings may return more than 12 actions; take their first 12 ranked actions before ordered identity comparison and analysis. These corrections implement the already-stated inclusion rule and M310 candidate procedure; they do not change the cohort, metric, thresholds, or data. The initial feasibility pass's observed failure was candidate list length (14), before parity comparison; first-12 ordered parity was not tested in that pass.

A second feasibility pass then exposed a score convention at terminal turns: the trace's `move_score` equals the settled player score delta, which can include endgame rack adjustment. For the first affected response, the raw placement score recomputed from the public board was 11 while the game-ending score delta was 35. The primary response metric is therefore explicitly the independently recomputed **raw placement score**; separately retain the settled score delta. Validate that the delta matches the trace's score fields, is at least the raw score, and equals raw score for nonterminal replies. This preserves the intended opponent move-score/exposure comparison without conflating it with terminal settlement. No following response is conditioned on its hidden rack.

The first full pass also confirmed the known candidate-coverage exception: a logged legal selected move can be outside the current top 12. Preserve all 12 native/Python-parity root candidates and, only when needed, append the independently reconstructed selected move as a separately labeled 13th comparison action. Report root-pool coverage and keep its root rank null when absent. This allows the selected move to be evaluated against the frozen candidate pool while making coverage misses visible. Robust dominance may be supplied by any of the other 12 actions. The complete artifact records whether each action is from the root pool.

## Limitations

The sampled unseen racks use a public uniform prior. The best-response score is a ceiling for a rack, not a model of Macondo's score conditional on its hidden rack. M-352 was reused in M-353; M-355 is exploratory only. Pareto dominance uses static equity as one immediate proxy and does not account for future board control, leave effects beyond that equity measure, terminal spread conversion, or full search values. These diagnostics can falsify or motivate, but cannot establish that a defensive exposure term improves play.
