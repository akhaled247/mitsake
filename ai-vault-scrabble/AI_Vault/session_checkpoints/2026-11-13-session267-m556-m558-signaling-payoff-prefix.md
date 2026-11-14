# Session 267 - Scrabble signaling prefix, exact-tail failure, and terminal leaves

M556 source-audited Ballard & Chow (August 2025), then reconstructed the 84-tile NWL23 board and all 12 critical rack/bag worlds. Mitsake checked 27/27 transcript scores, 24 DITZ placements, 48 hidden draws, and 96 JELL transitions. Opponent nodes share an information set across hidden root draws/types for each public DITZ; all 11 frozen inputs matched. This is a chance/information-set prefix only.

M557 exact full-spread tail search on eight actual-rack post-JELL states completed 0/8 at 2s and 0/8 at 6s. The retry expanded 104,127-163,127 nodes per branch; 22/22 and 25/25 frozen hashes matched. Do not repeat at a higher budget unchanged.

M558 enumerated all 96 type/action/draw/reply states and applied all legal whole-rack plays. Twenty-four terminal go-outs were verified: M-rack 8K/14B leads +54 and H11/14B ties at 0; D-rack 8K/N2 ties at 0 and H11/N2 leads +54. Six variants per pattern. The other 72 branches have no immediate go-out and remain unknown, not losses. All 13 frozen hashes matched; no payoff matrix, seeds, equilibrium, or strength claims.

Artifacts: M556 preregistration/results/raw/structural+integrity audits; M557 preregistration/amendment/two raw runs/freezes/audits/results; M558 preregistration/freeze/raw/terminal summary/integrity/results, all under `AI_Vault/experiments/`.

Next M559: calculate conservative spread bounds for the 72 unresolved leaves, then test whether any rack-type policy conclusion is invariant across those values using the exact 24 terminal leaves. Do not use the published prize-equity matrix, do not interpret unknown branches as losses, and do not run a strength panel unless the payoff structure is sufficiently identified. No seeds consumed; champion/default/EX-182 unchanged.
