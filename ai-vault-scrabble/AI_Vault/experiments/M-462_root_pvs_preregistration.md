# M462: Root-level principal-variation search

## Hypothesis and source transfer

The static root-ordering line has traded mean node savings for damaging tails (M458-M461). M462 changes the search procedure instead of another move-ordering rule. In mode 13, search the first baseline-ordered root action with the full window. Probe each later action with a one-point null window around the current incumbent; if that probe suggests a better result, re-search it with the full window. Utility values are integral, so a one-point window is exact for this threshold test. The candidate still searches every legal action and must return the exact same root utility.

This follows minimal-window / principal-variation search: later subtrees are presumed inferior until a null-window probe disproves it, in which case a wider re-search is required. The original analysis formalizes the minimal-window test and re-search rule (Marsland & Schaeffer, IJCAI 1985, https://ijcai.org/proceedings/1985/210). Macondo documents alpha-beta plus transposition tables and aspiration windows in its endgame solver (https://domino14.github.io/macondo/howitworks.html); this M462 transfer is specifically root-level PVS in mitsake's exhaustive solver.

## Data, procedure, and gates

- Reuse the 36 audited M458 development positions across 18 groups for an in-sample mechanism screen only.
- Compare exact baseline root mode 0 against root PVS mode 13, alternating order by row with fresh solver tables.
- Require legal selected moves and baseline-identical exact utility on every row.
- Report node/time geometric means, group macro ratios, and re-search behavior if instrumented.
- Development gate: wall GM <=0.90, at least 60% of groups faster, and no group macro wall ratio >2.0. A pass only warrants a fresh preregistered confirmation cohort.
- Analysis cap: 1,200 seconds. No production-default change.

## Falsification

If root PVS does not reduce runtime under the frozen gate, reject this root-only variant. Utility or legality mismatch invalidates the implementation. Do not tune null-window width or re-search conditions on this reused cohort.

## Reproduction

Freeze this registration, M458 audit/results/traces/manifests, analyzer, Rust/Python source, compiled native extension, runtime, and NWL23. Verify hashes before analysis.
