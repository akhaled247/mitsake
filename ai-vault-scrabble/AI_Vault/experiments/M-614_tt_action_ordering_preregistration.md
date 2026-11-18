# M-614 preregistration: transposition-table best-action ordering

**Date:** 2026-11-14. **Class:** exact-search mechanism and feasibility diagnostic; no playing-strength claim.

## Family and provenance

- **Primary family:** Search structure and endgame solving; consecutive-family streak advances from 1 to 2.
- **Secondary family:** Runtime and measurement infrastructure.
- Under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, the next substantive experiment after M614 must use a different primary family.
- External source audit: `M-613_external_search_audit.md`. The concrete transfer is to retain the best action in a transposition entry and promote it before other legal actions on a later visit. Macondo v0.13.9 (tag commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, GPL-3.0) uses a transposition hash-move bonus; its source also reports that its alternate MAGPIE-derived score/conservation/build-chain ordering used 20–25% more nodes on two wide positions. That is author-reported evidence and is not copied. Quackle's score-plus-leave candidate ordering is not treated as proof for full-width exact search.

## Hypothesis and mechanism

**Hypothesis:** Mitsake's bounded exact transposition entries currently retain only a value and bound. Persisting each fully searched node's best legal action and bringing that action to the front when the same state is revisited will improve alpha-beta ordering, reduce expanded nodes, and/or increase exact root completions under the same time budget.

The treatment may reorder only. It must never omit a legal move, change minimax values, convert an incomplete node into a complete one, or use a cached action that is absent from the current legal list. It must preserve the transposition bound semantics. This is a distinct mechanism from M613's streaming sibling generation and from static score/leave sorting.

## Frozen cohort generation

Before implementation, generate development and held-out exact endgame positions from local `GreedyAgent` self-play using default NWL23. Use local simulation seeds `61410001` through `61410256` in ascending order; these are **position-generation seeds only**, not competitive panel seeds. They were checked against `docs/plan/benchmark-seeds.md` and do not overlap a reserved external block.

Use a 1,800-second collector wall cap. For each game, capture at most the first state satisfying all of:

- bag empty;
- combined rack size from 8 through 12 tiles;
- game not terminal;
- at least 20 legal plays for the player to move under the frozen Python NWL23 move generator.

Deduplicate on lexicon, board, turn, scores, scoreless count, and sorted physical rack contents. Select the first 8 unique eligible states as development and the next 8 as held-out confirmation. Keep every attempted seed and rejection reason. Stop after 16 are selected or seed 61410256 is exhausted. If fewer than 16 unique eligible states are found, classify cohort feasibility as failed; do not lower criteria, replace states, or inspect exact-search outcomes. Freeze all selected state files, generator source, lexicon identity, and hashes before implementing the treatment.

The corpus is a controlled self-play distribution, not a representative Macondo trajectory sample. Results can establish a solver mechanism only; they cannot establish general playing strength.

## Arms and budget

- **A — current baseline:** full legal action generation, existing history ordering, current value/bound-only transposition entries.
- **B — TT action ordering:** same full legal move set, utility, history update, move generation, root order, and time cap; transposition entries additionally retain the best legal action. On a cache revisit that continues searching, promote a matching legal action before history order. All other actions retain stable baseline order.

Run both arms on every development state twice and, only if the frozen development advancement rule passes, run both arms on all held-out states twice. Use 6,000ms per call, one search thread, and rotate A/B call order by state and repetition. Total maximum is 64 calls. No benchmark seeds or Macondo game outcomes are used.

## Correctness, metrics, and gates

**Correctness is mandatory:**

- Existing and new small exact fixtures must have the same full legal action set, completed root utility, and optimal-action membership in A and B against the independent recursive oracle.
- Every promoted TT action must match an action in that node's complete current legal list. Invalid or missing cached actions are ignored.
- Incomplete or deadline-interrupted nodes must not store a complete value or best action as if all required children were searched. Existing bound classification remains correct for cutoff nodes.
- For any held-out state where both arms complete, exact root values must match.

**Mechanism evidence:**

- On development, B advances to held-out only if it produces at least two more exact root completions among the 16 calls, or at least 15% more median node expansions than A among paired incomplete calls; and
- In either case, B's median elapsed time must be no more than 10% slower on matched calls. If fewer than four paired calls are incomplete, the node criterion is unavailable and only the completion criterion can advance.
- B must report at least one successful legal TT-action promotion on the development cohort. Otherwise the proposed mechanism did not operate and the hypothesis is rejected for this corpus.

Apply the same frozen thresholds independently to the held-out cohort. A development pass with a held-out failure is not a verified mechanism improvement. Report per-state completions, values, selected legal actions, nodes, elapsed time, TT probes/hits, TT-action promotions, and all deadline outcomes. No post-result threshold or ordering changes.

## Falsification and stop conditions

Reject the hypothesis if action/value correctness fails, no cached action can be promoted, or development fails both the completion and node criteria. If development passes but held-out fails, classify as development-only or non-generalizing evidence and do not continue tuning on the held-out states. If fewer than 16 states are collected, stop before implementation and record feasibility failure.

The design is falsified for this cohort if TT-action ordering does not change action order/usefully reduce node work. A positive result licenses a fresh, separately preregistered broader endgame evaluation only. No production default, champion, ladder configuration, or EX-182 setting changes.

## Reproduction and artifacts

The cohort builder, source hashes, raw arm results, analyzer, and exact commands will be frozen in separate artifacts before each gated stage. The release solver and Python interpreter must be pinned to `mitsake/.venv`; record Rust/Python versions, OS, extension hash, NWL23 lexicon hash, worktree revision, and all source hashes. Preserve any incomplete run outputs rather than overwriting them.
