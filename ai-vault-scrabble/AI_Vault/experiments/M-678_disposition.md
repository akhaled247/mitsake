# M678 disposition: rack-support bitset component

**Date:** 2026-11-16. **Class:** runtime/correctness infrastructure stepping-stone; no family streak change. **Result:** compatibility component passed exact support checks and showed a large synthetic microbenchmark gain. Full shared GADDAG traversal remains unimplemented and unverified.

## Correctness

Five tests passed. They exhaust every feasible token-count requirement for two physical rack supports, including repeated natural tiles and blanks; compare all resulting bitsets with an independent per-rack `Counter` oracle; verify incremental path updates; and test sibling-path independence and invalid inputs.

Command from `mitsake/`: `\.venv\Scripts\python.exe -m pytest tests/test_m678_rack_support.py -q` (5 passed).

## Deterministic microbenchmark

The frozen benchmark issued 100,000 deterministic requirements (301,688 distinct-token transitions) against a 27-rack support drawn from a 10-tile physical pool. Aggregate compatible-rack checksums agreed. Bitset processing took **0.196s**; the per-rack `Counter` oracle took **19.726s**, a **100.4x** ratio on this synthetic compatibility kernel. Freeze: `M-678_implementation_freeze.json`; output: `M-678_bitset_microbenchmark.json`.

This measures only compatibility-mask updates, not Scrabble move generation. It does not show that path sharing reduces GADDAG node visits, preserves all legal-move identities, improves exact action likelihood latency, or strengthens play. Realistic rack support in M676 included 63/210 old-rack hypotheses, larger than this 27-rack fixture; performance transfer is unknown.

## Disposition and next step

No game seeds, hidden labels, or Macondo data were used. Next fresh Macondo seed remains **20296238**. No production/default/champion/EX-182 or ladder changes.

The component result supports proceeding to a separate GADDAG integration prototype. The next slate compares that integration with policy-free belief support and observation-consistent late-bag search. The integration must prove exact legal move identities, per-rack action probabilities, blank/duplicate handling, and deduplication before runtime is interpreted.
