# M957 preregistration: root-value uncertainty / 8-trial selection stability

Date: 2026-12-06. Experiment id: **M-957**. Local-only diagnostic. No engine-source change, no default change, no champion change, no NWL23 cloud transfer, no commit.

## Question and scope

Does the current production **8-trial** legacy depth-two root selection have **high sampling instability** on fresh reachable public states?

This follows the M948 shared-public-state protocol (fresh Greedy-vs-Greedy NWL23/WESPA games, one public view after 12 completed plies, no actual hidden opponent rack, native `diagnostic_legacy_depth2_trial_values` on shared sampled worlds) and the M948 closeout recommendation to study root-value uncertainty and selection stability on a **fresh** cohort with fixed compute and independent holdout. M948 artifacts and seeds `9481001–9481020` are not reused.

This is position-level diagnosis, not a competitive match, strength estimate, keep/revert performance cycle, or promotion trial.

## Fresh positions

Reserved official seeds **20298795–20298814** (20 contiguous game seeds). Repository/ledger/JSON-artifact scan found no prior invocation of this block. Avoided consumed/retired `20298311–20298714`, unreserved prior-proposal ranges `20298715–20298794`, and M948 `9481001–9481020`.

Collect 20 NWL23/WESPA Greedy-vs-Greedy games. Capture exactly one public state after 12 completed plies per seed; a game that ends before capture is an integrity failure with **no replacement**. Keep only the public board, acting rack, unseen multiset, scores, player, and bag/rack sizes. Do not store or use the actual hidden opponent rack.

## Candidate and world construction

On each captured public state:

1. Exhaustively enumerate legal root moves.
2. Run current production `SearchAgent`: 12-candidate `equity_score_union` support, **8 trials**, rollout depth 2, 6,000 ms cap, `depth2_inner_eval=score`, `depth2_objective=spread`, `depth2_transition=legacy`, uniform allocator, one native worker. Record the production support identities and the production-selected move. A cap hit or incomplete diagnostic invalidates the whole panel.
3. Evaluate **only that production support** (same candidates) on **48** hidden-rack worlds drawn without replacement from the public unseen multiset, split into **six independent 8-world blocks**. Worlds use the verified M948 sampler: for world index `i` in `0..47`, `random.Random(seed * 1000 + i * 2 + 1).sample(pool, opponent_rack_size)` and a paired RNG state `random.Random(seed * 1000 + i * 2 + 2)` for the native evaluator. Every candidate shares each block’s worlds.
4. Native values: `scrabble_native.diagnostic_legacy_depth2_trial_values(..., terminal_outplay_exact=True)` — same call shape as M948 (`pack_board_cells`, `_rack_counts`, unseen pairs, worlds, root placement tuples, rng states). M948’s hardcoded `SEEDS` / 24–24 union ranking CLI is **not** invoked; call semantics of the helpers above were verified against `mitsake/scripts/m948_shared_public_reply_ranking.py` before this preregistration.
5. Block-selected move: within a block, choose the support candidate with highest mean of that block’s 8 world values; ties break to the lowest support index.
6. Also record opponent `generate_plays_max_score` reply scores on the same shared worlds (secondary cost only).

## Freeze and integrity

Write this protocol and freeze protocol/source/lexicon/extension hashes, including the **working-tree** `mitsake/scrabble_native/src/search.rs` bytes (dirty; not HEAD), **before** generating panel positions or inspecting candidate-value outcomes. After collection, record the public-position JSONL hash without opening evaluator outputs.

Integrity (any failure invalidates the whole panel; no seed replacement or post-hoc tuning):

- Exactly the 20 reserved seeds; 12 completed plies; game not over.
- Lexicon hash matches freeze (local `mitsake/lexicons/nwl23.txt`).
- Source hashes match freeze, including dirty `search.rs`.
- Every production support identity maps onto generated legal plays; selected move is legal and in support.
- 48 finite native values per candidate; 6 blocks × 8 worlds; every world has the acting opponent-rack size.
- Reply-score rows complete and finite.
- No actual hidden racks used.

## Primary endpoint (preregistered)

For each position, the **pairwise same-move agreement** among the six block-selected moves: number of agreeing unordered pairs divided by `C(6,2)=15`. Summarize the 20 per-seed rates with the mean and a two-sided 95% Student-t interval (df=19). This is the primary diagnostic of 8-trial sampling instability.

## Secondary endpoints (preregistered)

- All-six-agree count and Wilson 95% interval; mean modal-block frequency (`max_count/6`); mean number of distinct block winners.
- Independent half-sample cross-fit regret: select by mean of blocks 1–3, evaluate that candidate on blocks 4–6 versus the oracle best on blocks 4–6; reverse (select 4–6, evaluate 1–3). Per position, average the two regrets (oracle minus selected, points of native two-ply utility). Cluster mean and 95% t interval.
- Production-selected move: mean utility on all 48 worlds; rank among support by 48-world mean (1 = best); fraction of the six blocks that selected it; 48-world mean minus the 48-world mean of the modal block-winner.
- Spearman rank stability: mean of the 15 pairwise Spearman correlations of the six length-`K` block-mean vectors (`K` = support size). If `K==1`, record 1.0. Cluster mean and 95% t interval.
- Candidate coverage: by construction every block winner is in production support; report that tautology plus legal-root and production-support counts (median and range).
- Reply-score cost: mean max-score reply of the production-selected move minus that of the modal block-winner, 48-world means; cluster 95% t interval.
- Per-position completion flag and wall time.

## Interpretation thresholds

M948 did not define a numeric instability or promotion threshold for 8-trial agreement. **No new promotion, default-change, or implementation-go criterion is invented here.** All endpoints are **descriptive**. A mean pairwise agreement whose 95% interval lies near 1 is qualitative evidence against *high* sampling instability on this cohort; an interval well below 1 is qualitative evidence of sampling disagreement. Neither authorizes an engine change. Any later intervention needs a separate preregistered comparison.

## Limitations

Two-ply native evaluator values are not match outcomes. Positions are ply-12 Greedy trajectories, not a Macondo or elite distribution. Support is production `equity_score_union`, not the full legal list. `search.rs` is the dirty working-tree file. n=20 is a small cluster sample. No actual hidden racks.
