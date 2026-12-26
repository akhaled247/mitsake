# M1384 preregistration — transpose-equivariant root ranking

## Question

Does transposing an ordinary Scrabble position change depth-1 top-six support or chosen action after every returned move is mapped back, beyond equivalent exact ties? The board premium layout and game rules are invariant under main-diagonal transpose. M1313 found equal-value order/support differences at tied boundaries but no top-action mismatch on eight actual roots; M1338 established legal-move parity, not selection equivariance. This screen targets that unresolved mechanism.

## Frozen cohort and method

Use M1372 public SearchAgent roots only. Exclude exposed cluster 20303149 and all M1381 smoke/pilot/confirmation plus M1383 roots. Read only public position/state fields and source cluster/turn identifiers. For each remaining source-game cluster, deterministically retain one eligible root. Keep roots whose native static-equity values for ranks 6 and 7 tie within 1e-9; order eligible clusters by SHA256 of `M1384|cluster|seed`, and take the first 20. If fewer than 20 exist, stop as infeasible. Root selection uses no outcomes or hidden-state fields.

For each root, construct its main-diagonal transposed public view. Independently compute the equity top-six support, then choose a move on original and transposed views using the same 6x4 depth-1 SearchAgent configuration, identical engine seed, 1,800ms cap, exact threshold 6, score guard, and max-score reply. Map transposed placements back and compare legal move identities. Report exact mapped support agreement, static-value tie multiplicity, changed selected actions, and p50/p95/max time. Preserve order, support, trial counts, hashes, and errors. Do not generate hidden worlds or open game outcomes.

## Falsification and advance rule

If <=2/20 mapped chosen actions differ, close: no evidence that transpose tie handling materially changes the policy. If >2/20 differ, inspect whether mismatches arise from boundary-support changes or within-support sampled ranking, then preregister an independent fresh terminal comparison before any value inference. No source/default changes from this diagnostic. Fresh local engine seeds 138440001–138440020; no official benchmark seeds.

## Amendment 01 — exact boundary-tie cohort infeasible

An outcome-blind scan found only one unused public root with an exact native equity rank-six/rank-seven tie, fewer than the 20 registered roots. No root action search or outcome evaluation occurred. Use the first 40 unused M1372 source clusters by the registered SHA256 cluster order, with one public root/cluster, regardless of tie status. Report rank-six/rank-seven gaps and boundary tie counts. Keep the same transpose transform, depth-1 6x4 actions, cap and metrics. Advance to a separately preregistered terminal diagnostic only if more than 4/40 mapped action choices differ. Engine seed range is 138440001–138440040.

## Amendment 02 — combine disjoint public panel roots

Only nine globally unique M1372 source clusters remain unused after M1381–M1383; the 40-root M1372-only sample is infeasible. No actions/outcomes were opened. Add the 32 M1350 control source clusters using only completed SearchAgent public-view rows and routing identifiers, never result fields or hidden-state fields. Merge with the nine remaining M1372 clusters, tag source dataset to preserve cluster uniqueness, deterministically choose the first 40 distinct composite clusters by SHA256, and retain one public root per cluster. Same transform, policies, clock, mapping, and >4/40 advance threshold. This is a diagnostic only; no strength/terminal inference from these older panels.
