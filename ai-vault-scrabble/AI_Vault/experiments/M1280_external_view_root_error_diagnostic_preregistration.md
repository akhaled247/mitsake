# M1280: root-error decomposition on valid Macondo panel views

Outcome-blind development diagnostic. Read only M1272 raw-arm public turn telemetry; do not read M1272 terminal scores/W-D-L, guarded-arm outcomes, M1253 outcomes, or hidden-information fields.

## Frozen sample and method

From `M1272_panel_raw_turns.jsonl`, use `agent_id=search`, `event_type=completed_decision`, and played `move_kind=play`. Phase by public `bag_count_before`: early >=45, middle 20–44, late 7–19. Select four distinct seed clusters per phase. Order eligible cluster IDs by SHA-256 of `M1280:cluster:<seed>`, allocate the first four to early, next four to middle, final four to late. Within a phase/cluster, choose the row closest to target bag count 65/32/13, ties by game_index then turn_index. No outcome fields enter routing.

For each of 12 views, regenerate all legal plays and freeze (a) production-equivalent top six equity roots, (b) top six immediate-score roots, and their deduplicated union (at most 12). Resolve the actual logged action against generated legal moves. Run 16 independently seeded raw production-style SearchAgent choices (6 equity roots × 4 depth1 trials; guard disabled; 2,000 ms decision deadline, 20 ms reserve; exact endgame threshold 6; four workers) to estimate choice instability.

Evaluate each union root on 32 fresh common opponent-rack worlds with the existing native legacy depth-two reference. Share both the rack and evaluator seed across roots within each world. Use fresh namespace 128008041 and disjoint bit-partitioned seed fields; no official seed block is used.

## Diagnostic quantities

- Sampling instability: modal action share across 16 raw SearchAgent runs and action frequencies.
- Evaluator disagreement: static equity-top and immediate-score-top reference regret against the best depth-two-reference value within the union.
- Candidate omission: depth-two-reference value difference between the union-best root and equity-six-best root; report whether the union-best was outside production six.
- Trace reconciliation: whether the logged played action is legal and belongs to production six/union; a mismatch is a runner/config discrepancy, not presumed override.
- Report charged search time, calls exceeding 2,050 ms, per-phase results, and 20,000 source-cluster bootstrap intervals for view-level value quantities.

This diagnostic does not use game outcomes and does not establish that its depth-two reference predicts wins. No source/default change or external-strength claim is authorized. The reference-policy limitation and incomplete union coverage of all legal moves must be stated.
