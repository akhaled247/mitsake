# M556 preregistration: compile the Scrabble signaling information sets

**Date:** 2026-11-13. **Class:** game-state/compiler correctness diagnostic; no strength claim.

## Source audit and motivation

M555 verified only finite payoff-matrix solving. A primary-source re-read found that Ballard & Chow's published policy conditions on 12 possible private rack types; the quoted 2/3 probabilities differ between M-racks and D-racks. The paper also conditions its strategic explanation on a favorable draw and uses win/tie/loss utility while explicitly ignoring spread. M554's one 2x2 matrix reproduction therefore does not validate the full information-set game.

Primary source/version: Ballard & Chow, *Bluffing in Scrabble*, August 2025, https://timothychow.net/scrabble.pdf, especially sections 5-6 and Appendix A. Transfer target: represent physical rack/bag deals and public-action observation correctly before attempting any equilibrium solve. No source code or source payoff values will be copied.

## Hypothesis

The 12 critical rack worlds can be reconstructed from the published NWL23 board plus Scrabble's physical tile inventory. Mitsake's legal transition code can then generate each root DITZ action, chance draw, and JELL reply while grouping opponent decision nodes across hidden root-draw outcomes that produce the same public history and opponent private rack. This would establish the correct chance/information structure required by a future sequence-form solver.

## Frozen procedure

1. Replay M554's 27-ply transcript with Mitsake's NWL23 parser and verify every listed score and the 84-tile board.
2. Enumerate the six five-letter subsets of `E,K,N,O,S,Y`; construct each of the six M-racks (`M` + subset + `Z`) and six D-racks (`D` + subset + `Z`). Keep all 12 as listed in the paper; do not filter based on outcomes.
3. For each rack, subtract the board, root rack, and fixed opponent rack `FJLLLQW` from the standard physical tile bag. Require exactly two remaining physical tiles, no negative tile counts, and the standard 100-tile/two-blank invariant.
4. For each rack and each DITZ location (`8K`, `H11`), verify legality, exact score, and Z placement. For each distinct physical draw (preserving duplicate-copy probability), apply the real transition; then verify both JELL placements (`N2`, `14B`) by legal parser and `Game.apply`.
5. Check information-set identities: for a fixed public DITZ placement and fixed opponent rack `FJLLLQW`, opponent response nodes across different hidden root draws must share one information-set key and legal action set. Root continuation nodes after the reply must distinguish the root's private draw and public reply. Record draw probabilities and all public/private observations.
6. Hash-freeze this preregistration, implementation, M554 board source, tile bag implementation, lexicon, and relevant transition code before running. Post-run hashes must match.

## Gates and falsification

Pass only if all 27 scores match; all 12 rack variants have a physically valid two-tile bag; all 24 root placements score/land correctly; every physical draw branch and all legal JELL replies apply without invariant failure; opponent information-set grouping is identical across hidden draw variants; and root continuation information distinguishes private draw. Any mismatch fails the compiler gate. Do not patch the frozen implementation after seeing outcomes; amend and refreeze before retry.

This experiment builds no payoff matrix and solves no strategy. In particular it must not consume the published 2x2 payoff table. A pass means only that a small Scrabble chance/information-set tree can be represented faithfully. A later experiment must derive leaf utilities from actual Mitsake game transitions, test sequence-form against independent policy enumeration, and only then consider held-out strength evaluation.

## Resource and promotion boundary

No benchmark seeds, engine defaults, champion entry, EX-182 criteria, or production code are changed. No competitive panel is permitted from this diagnostic result alone.
