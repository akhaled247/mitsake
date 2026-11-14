# M554 results: pre-endgame signaling equilibrium reproduction

**Status: narrow mechanism reproduction passed.** Using the authors' published NWL2023 position, Mitsake's parser replayed 27 legal transcript moves and matched all 27 recorded scores. The resulting board contained 84 tiles. Both DITZ candidates scored 14 and placed Z at the documented squares (N8 and H14); JELL at N2 and 14B were present in the legal reply generator with scores 32 and 35. The branch continuation placements were also checked for legal board geometry.

The source's stated 2x2 continuation payoff matrix `[[0,-1],[-1,+1]]` was solved independently. The equilibrium assigned probability 2/3 to each player's first action, value -1/3, and exploitability gap 1.1e-16. A pure root choice has worst-case value -1, so the mixed strategy improves the source model's guarantee by 2/3. The payoff matrix is transcribed from the paper's documented continuation outcomes; this experiment does not independently solve the entire extensive-form game.

**Critical limit:** the source assumes a deliberately constructed final-round position, perfect reasoning, and a win/tie prize-equity objective that ignores spread. It does not show an improvement under Mitsake's EX-182 spread utility or against Macondo. It is a high-upside lead for rare pre-endgame search, not a production recommendation. The broader CFR response package EX-241 remains rejected after a -54.8 paired treatment/control mean; M554 is only a tiny exact subgame mechanism, not a revival of that package.

Retry1 froze nine implementation/source inputs; all hashes matched. The original freeze gate used a nonexistent lexicon path, and the first launch used an incorrect cwd-relative script path; both were corrected before any source-position checks and are preserved in the retry amendment/freeze. No engine defaults, champion, or promotion state changed.

Primary sources: Ballard & Chow, [*Bluffing in Scrabble* (2025)](https://timothychow.net/scrabble.pdf), and its [extended derivation](https://timothychow.net/EquilibriumPuzzle_extended.pdf). No source code was copied.

**Next:** audit the existing exact endgame and pre-endgame search boundaries, then test whether a small information-set solver can solve additional naturally occurring low-bag states under Mitsake's spread objective. Keep discovery states separate from fresh confirmation and do not repeat generic CFR.
