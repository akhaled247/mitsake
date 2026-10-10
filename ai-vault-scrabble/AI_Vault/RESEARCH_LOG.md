# Research log

## 2026-10-10

Environment first, then sources, then code. Internet search and page retrieval worked. Compilers for Rust, C++, and Go did not.

The engine literature that we could actually open agrees on a pipeline: generate every legal move, rank by score plus a leave value, then spend simulations on the top of that list. Sheppard's 2002 abstract is explicit that a chess tree does not fit, because the opponent's rack is hidden and the branch factor is large. Quackle and Macondo both document a short Monte Carlo (about two plies) rather than a full-game tree. The 2025 BestBot post, seen only as a search snippet, says their tests preferred five plies and that they prune with a t-test. That is a hypothesis to copy only after our own two-ply runner is fast enough to test the depth. It is not a result we measured.

GADDAG is the published fast generator (Gordon 1994, used by Quackle and Macondo). The first generator here is a trie walk limited to anchor lines. It was chosen because it is small enough to check against an independent enumerator. At about 40 ms and a few hundred moves on ENABLE, it is fast enough for one-ply matches and slow for large simulations. D-003 records the revisit condition.

CSW24 was not fetched. ENABLE was, under the public-domain statement in R-09, and every result in `BASELINE_RESULTS.md` is an ENABLE result.

No paper in this log was used as source code.
