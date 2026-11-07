# M-271 survey — separate heuristic minimax backups for EX-256

## EX-255 disposition informing the next mechanism

EX-255 did not clear rung 13. The 10-game DESPOT-bound treatment lost 1–9 for mean spread −90.8 (95% CI −140.4 to −41.2), while the matched spread control was 5–5 for +10.1 (−71.3 to +91.5). Treatment-minus-control was −100.9 (approximate Welch 95% CI −204.5 to +2.7). The bound envelope remained too wide to prune any of 87,307 expanded policy samples; its confirmation mean gap was 147,539 points. Reject confidence-bound pruning at this payoff range and sample budget. Do not retune the EX-255 bound on its seeds.

## Mechanism source

Lanctot, Winands, Pepels, and Sturtevant's *Monte Carlo Tree Search with Heuristic Evaluations using Implicit Minimax Backups* (2014) keeps sampled-return averages and a separate heuristic minimax value at each node. The heuristic values are backed up with the game-tree max/min rule, then mixed with the sampled mean when selecting an action. The authors report improvements in Kalah, Breakthrough, and Lines of Action. This is different from replacing playout outcomes with static evaluation, and different from simply giving a move a decaying prior. [Primary paper, arXiv:1406.0486](https://arxiv.org/abs/1406.0486), especially its separate statistics and selection mixture in Sections 3–4.

The transfer must account for Scrabble's hidden rack as a chance variable. Do not adversarially minimize across unseen racks. Instead, for each sampled opponent rack, evaluate a small deterministic response set at the opponent decision node, take the opponent's minimizing response value there, and average those heuristic backups across sampled racks. Keep this separate from the legacy sampled depth-2 return. The fixed mixture weight for EX-256 is 0.25, chosen before implementation and screens; it is not tuned from panel outcomes.

## EX-256 adaptation

For every sampled rack world and root candidate, the heuristic channel compares the existing max-score reply with the opponent's best static-equity reply. For each distinct reply, it applies the reply, computes the root player's best static-equity continuation, and forms a point-spread estimate. The opponent's heuristic backup takes the lower root-player value between those two deterministic replies. The chance node averages that backup over sampled rack worlds. Final candidate selection mixes `0.75 * legacy sampled mean + 0.25 * heuristic backup mean`.

This is an implicit minimax backup in a small, explicit opponent-response tree. It does not change the reply or rollout values used in the Monte Carlo mean; it adds a separately measured heuristic channel. EX-206/207 tested static-equity reply selection and failed. EX-256 is not that replacement: it preserves the sampled mean as the primary source and uses the two-reply minimax estimate only as the preregistered 25% backup contribution. No other search, reply, belief, endgame, or clock mechanism is enabled.

## Scope and limits

The paper's experiments use mostly perfect-information games, while Scrabble has hidden racks and random draws. The adaptation therefore uses expectation across rack worlds and minimax only at the visible opponent decision node. Its main risk is heuristic over-conservatism: an equity-ranked reply may not be selected by a simming opponent, and the 25% backup could over-weight that line. A screen is discovery evidence only. Promotion remains a separate fresh EX-182 confirm with mean spread at least +8 and a 95% CI lower bound above zero.

No paper code, Quackle/Macondo source, or data tables are copied. Provenance is the cited academic mechanism; the Rust implementation will be original.
