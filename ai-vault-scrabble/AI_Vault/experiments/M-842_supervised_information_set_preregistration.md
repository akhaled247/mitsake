# M842 preregistration: watchdog-supervised Scrabble information-set feasibility

**Date:** 2026-11-22. **Primary family:** Search structure and endgame solving. **Secondary:** runtime / measurement infrastructure. **Substantive streak:** 1. **Stage:** local NWL23 feasibility/correctness diagnostic only.

## Hypothesis

The M839 resource stop was caused by an unpreemptible synchronous legal-move call plus missing durable progress, rather than by an inherently infeasible narrow information-set audit. A fresh ten-seed local frame, run as a direct child under the M841 parent watchdog, will either produce a legal eligible fixture and complete the bounded exact audit within the hard parent deadline, or yield durable evidence identifying the stage and progress reached.

## Frozen treatment

- Reuse the frozen M839 transition/oracle implementation without edits: exact physical-instance enumeration versus duplicate-token weighted grouping and the same all-gates-required semantics. M839's acquisition helper does not enforce two eligibility clauses written in its preregistration, so the M842 wrapper additionally filters the top-ranked root actions to require each action draw fewer than all three bag tiles and leave the opponent at least one legal play. This is a preregistered correctness repair in the new wrapper; the two qualifying actions remain the top two in the existing equity/score/tie order.
- A new M842 worker imports M839, substitutes only a fresh source frame **8421001-8421010**, raises its cooperative internal wall cap to 105 seconds, and emits flushed progress after every ten applied source-game moves. It does not print hidden rack/bag assignments or persist them.
- A separate M842 parent invokes that worker through the tested M841 direct-child supervisor with a **120-second hard wall deadline** and durable stdout/stderr/lifecycle logs. No grandchildren are permitted. Parent timeout is terminal; no retry or extension on this frame.
- The child may persist only the selected public fixture, legal root action identities, aggregate unseen-tile counts, seed/ply provenance, lexicon hash, and diagnostic results. Hidden source-game rack/bag splits are never persisted.
- Local NWL23 only. No cloud, network, Macondo, external helper, competitive/official seed, or opponent outcome data.

## Gates and classification

1. **Integrity and source:** M839 frozen implementation hash is verified; M842 wrapper tests pass; exact source freeze and fresh-frame reservation precede all M842 seeds.
2. **Supervision:** parent returns within 120 seconds; terminal lifecycle event exists; direct child is reaped; logs are durable. Timeout counts as an operational resource stop, never as strategic falsification.
3. **Fixture:** if found, all M839 legality, 100-tile conservation, eligibility, and public-only persistence checks pass.
4. **Exact audit:** if fixture is found, all M839 exact physical/grouped value, probability-mass, observation-partition, action-support, shared-node, and tile-invariant gates pass within the same hard deadline.

All gates yield `FEASIBILITY_PASS`. A timeout or ten-seed fixture shortfall yields `RESOURCE_STOP` or `FIXTURE_SHORTFALL` and closes this frame. Any correctness mismatch yields `CORRECTNESS_FAILURE`. No partial result can be promoted or treated as strength evidence. No repeated search, seed extension, or threshold adjustment.

## Falsification and limits

If the child repeatedly makes no progress before the parent deadline, the hypothesis that a simple direct-child watchdog is sufficient is falsified for this pipeline; the next experiment must change fixture construction or state representation. If a fixture is obtained but exact enumeration exceeds the cap, only the feasibility of this exact 720-world audit is falsified. Passing proves a narrow observation-sharing/correctness seam, not MCTS convergence, useful move quality, or competitive strength.

## Resource and reproduction

One supervised worker, one attempt, max 120 seconds, no background process. M841 watchdog tests/results remain the supervisor evidence. Run M842 wrapper focused tests, freeze all source/input hashes, verify the freeze, then run the parent once. Artifacts: freeze, seed reservation, parent/child logs, public fixture if any, result, disposition, manifest. M839 seeds 8391001-8391010 remain retired and are not read or reused as data.
