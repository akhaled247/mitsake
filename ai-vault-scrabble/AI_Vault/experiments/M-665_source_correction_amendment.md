# M665 source correction: Macondo starter identity

**Date:** 2026-11-16, after ID-only collection audit and before root/value construction.

The first source freeze's replay asserted that the first Macondo turn belonged to player 1 (`actor == ply % 2`). The ID-only audited turn logs falsified that assumption: Macondo's deterministic games can begin with either seat. No move scores, target values, or root states were evaluated; the failed replay stopped on the first row before building the root artifact. Both seats must remain valid starters, while turns must alternate thereafter. The collector now checks only alternation against the previous actor and takes the current actor from the row. Root scores are maintained by seat, so no score orientation changes.

The original implementation freeze and raw inputs remain immutable. A corrective source freeze binds the revised replay implementation and the already frozen raw logs before root values are accessed. This is a data-independent parser correction; it does not alter seed selection, eligibility, root selection, search arms, oracle, or statistical analysis. If the correction freeze cannot verify exact raw input hashes and untouched held-out inputs, retire M665 without value analysis.

# M665 replay correction 2: exchanges before the empty-bag phase

The first corrected replay then stopped on a legal logged exchange at bag size 16. It had incorrectly treated any exchange anywhere in a game's replay as impossible. Exchanges are legal with at least seven bag tiles and do not change the board or score; they cannot occur in an eligible bag-empty root. The replay now validates exchange availability and bag minimum, leaves the public board unchanged, and continues score reconciliation. The failure occurred before the first root artifact was written and before any exact oracle or agent values were read. The seed blocks, root rule, treatment, and metrics are unchanged. Preserve both earlier freezes and bind this source correction as a second append-only freeze before constructing roots.

The initial M665 analysis attempt used the full-action unpruned oracle and was interrupted before a complete root outcome was written. The development-only feasibility evidence and revised exact alpha-beta oracle are specified in `M-665_budget_amendment.md`. The revised implementation is frozen in an append-only retry freeze before any complete development root outcomes.

# M665 development execution correction: stale full-vector reference

The first frozen development execution produced 173/173 `INVALID` rows because the alpha-beta oracle refactor left an obsolete assignment that referenced the removed all-action value map. The failure was detected in the saved exception records; no exact regret values were produced. Both agents did execute and their decisions are not retained by the failed rows. Preserve the failed result and disposition as an implementation error. Remove the stale reference and run one deterministic development retry under a new source freeze and new analysis/result filenames. This does not inspect or unlock any held-out values and does not permit parameter changes.

The corrected freeze lineage audit recognizes that the already value-blind public roots were constructed under the prior retry freeze (an ancestor of the current analysis-only correction). Their root JSON hashes are carried forward unchanged; no root extraction is repeated and no source generation is retroactively claimed.

# M665 development retry interruption: search-state overhead

The amended analysis retry was stopped before results were written after the first root's exact minimax remained computationally impractical with `Game.to_dict`/`Game.from_dict` cloning and invariant scans at every node. The run consumed compute but created no paired-result rows and no exact root value was retained. Keep its retry analysis freeze as an audit artifact. The alpha-beta algorithm and node/time limits are unchanged; the implementation now uses a compact bag-empty state, direct legal play/pass transitions, board/rack copies, exact terminal settlement, and exact-only transposition entries. Verify equivalence to the canonical `Game.apply` solver on frozen deterministic fixtures before any new root evaluation. A new source freeze and analysis retry are required.
