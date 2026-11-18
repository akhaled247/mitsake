# M711 preregistration: batched public-information one-reply root ranking

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 2 after M709; M710 infrastructure does not advance/reset it). **Secondary:** hidden-information modeling and runtime. **Class:** fresh local decision diagnostic; no strength or promotion claim.

## Hypothesis

On fresh legal NWL23 public roots with bag size 1-3, a single common root action selected by exact expected opponent best-immediate-reply score will exceed the frozen static-equity action by at least +1.0 expected one-response spread point on at least 3/5 heldout roots, after using exact max-score reply batching to remain within the registered compute cap.

M709 used the same bounded decision objective but materialized every legal reply list. It completed all five development roots and only three heldout roots before a 100,000 expansion-cap overrun. M710 established exact max-score/count parity and a median 5.7x latency reduction on a 16-rack batch workload. M711 tests the same decision mechanism on fresh roots with that frozen exact primitive. M709/M710 states, outputs, and heldout values are forbidden as M711 inputs, tuning data, or controls.

## Frozen decision rule

For public state `s`, root play `a`, and opponent rack `r` drawn from the exact multivariate-hypergeometric marginal over `s.unseen`:

`V(a) = current_spread(s) + score(a) - E_r[max_{b in legal_replies(board_after_a, r)} score(b)]`.

If no legal reply exists, reply score is zero. The treatment selects one common legal root action maximizing `V(a)`. The baseline is the legal action maximizing frozen static equity `(equity, score, tie_key)`. The response value uses only exact maximum score and count, computed by `native_max_play_score_batch`; it does not model opponent choice probabilities or future own decisions.

## Cohort, selection, and label boundary

Collect one first-eligible public state per completed deterministic RandomAgent-vs-RandomAgent local game on fresh seeds **7110201-7110240**. Eligibility: bag 1-3, seven-tile acting rack, opponent rack nonempty, at least two legal root plays, and valid public tile inventory. Store only public board/history, acting rack, unseen multiset, scores, player, and bag/rack sizes. Never store opponent rack or bag order.

Split before values: development seeds 7110201-7110220; heldout 7110221-7110240. Select five lowest public-only `hidden_world_count × legal_root_action_count` roots per split; require five in each. Freeze cohort, split, ranking, source, lexicon, native binary, and analysis before development. M709 roots/values (including its first three heldout values) and all M710 fixtures/results are excluded.

## Correctness and resource gates

Tier1 before seed use: compare batched max-score/count results with exhaustive `native_list_plays` on fixtures including blank, duplicate, empty/no-reply, and placed-board cases; compare the complete M711 expected-value ranking with M709's list-materializing reference on a tiny legal fixture; independently enumerate physical tile-index rack subsets and verify exact probability/value parity within `1e-12`; verify legal root actions, score parity, deterministic ties, board immutability, and tile/public inventory invariants.

For each root, cap combined primary calculation plus independent physical-index value oracle at 20 seconds and 100,000 generated legal replies. A cap overrun is an incomplete root; no partial value enters the metric. Run development first and freeze all five exact values/oracle checks/analysis before opening heldout. If fewer than five development roots complete, stop without heldout. Heldout is computed once; at least 4/5 oracle-verified roots must complete to consider the registered decision diagnostic.

## Outcome criteria and falsification

Report every root's treatment-minus-baseline expected one-reply spread, action agreement, hidden-world count, root plays, generated reply counts, runtime, and oracle parity. Advancement of the local decision diagnostic requires at least 4/5 complete heldout roots, mean gain >=+1.0 across completed heldout roots, and at least 3 positive gains. If all complete heldout gains are <=0 with exact oracle parity, evidence is against this frozen one-reply policy on the registered low-complexity domain. Other misses are inconclusive or infeasible. No p-value or population strength estimate is claimed.

A positive local expected-score diagnostic is not proof of better competitive play against Macondo. Any engine-strength claim requires a separate fresh EX-182 matched-compute panel and repository promotion gates.

## Budget, source, and family rules

Local one-shot seeds 7110201-7110240 are unreserved pending Tier1 and a source/runtime freeze. No Macondo seed is consumed; next fresh Macondo seed remains 20296618. No default/champion/EX-182 change. M711 advances Search structure to streak 2; after disposition, the next substantive hypothesis must use a different family. M710 was infrastructure-only and did not alter the streak.

## External transfer and provenance

Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*, https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf, formalizes choosing one action per information set to avoid strategy fusion. M711 uses that observability constraint in a deterministic one-reply ranking; it neither copies ISMCTS nor claims its playing results transfer. The max-score batch primitive is existing Mitsake Rust code, tested in M710; no third-party code is copied.
