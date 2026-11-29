# M873 three-family slate after M872

**Date:** 2026-11-22. M872's guard primitive passed but is infrastructure-only, so substantive family streak remains Root=2. The next substantive hypothesis must not be Root support.

## Divergent views

- **First-principles:** hidden-rack uncertainty is valuable only when observations change decisions or beliefs. Sample count cannot fix states where plausible racks induce the same opponent action.
- **Adversarial critic:** M840's persistent-type posterior barely improved Brier (0.0435% vs a frozen 5% gate) because chosen pools had little preferred-action disagreement. M844's board-conditioned likelihood implementation stopped before data. An unchanged passive cohort or noisy score likelihood would repeat old weaknesses.
- **Cross-domain:** POMCP (Silver & Veness, NeurIPS 2010) builds a history tree while sampling latent states from a belief and uses a generative simulator. It assumes the belief is correct; transferring the history/belief separation is useful, but the Scrabble action likelihood still needs validation. Source: https://proceedings.neurips.cc/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html .
- **Algorithm inventor:** use policy-disagreement as an experimental-design score over *public* positions. Prefer positions where candidate hidden racks and opponent policies imply different actions; then evaluate the frozen scorer on held-out seeds/positions. This targets identifiability rather than tuning posterior temperature on the same observations.
- **Experimental scientist:** split position templates before computing selection thresholds; compare active-disagreement selection against random positions matched on bag/phase and action count. Measure held-out latent-style and rack Brier, log loss, posterior calibration, and whether true rack/action remains in support. A synthetic pass is not playing-strength evidence.
- **Performance engineer:** exact action generation across many candidate racks may dominate. Bound the discovery pool, cache by public board/rack signature, and report cost per selected template before attempting game search.

## Candidate families

| Family | Candidate | Evidence and potential | Cost / uncertainty |
|---|---|---|---|
| Belief state / rack inference | Active information-state selection using counterfactual policy/action disagreement across candidate hidden racks; compare its held-out posterior quality with phase-matched random states. | Directly addresses M840's low identifiability and gives M844 a concrete state-selection mechanism; high strategic reach because rack beliefs feed reply search. | Medium implementation cost; benefit depends on action-model calibration and position generator generalization. |
| Search structure / endgame solving | Exact or bounded 1-tile-bag pre-endgame solve with hidden-world enumeration and endgame oracle, using the existing bagless search as a subroutine. | Macondo documents full 1-PEG enumeration and bagless alpha-beta/iterative deepening; Mitsake has bagless search work (M816-M822) but no verified strength result. | High branching/correctness cost; known competitive baseline exists; local implementation required. |
| Compute allocation / metareasoning | Anytime paired best-arm identification with a valid stopping rule for move comparisons, under a fixed per-decision CPU budget. | Could avoid spending equal simulations on clearly inferior moves; M759/M760 mixed, M862 stopped pre-run, and M782 fixed-budget screen was inconclusive. | Medium/high statistical and engineering burden; repeated allocation work risks limited novelty unless a new stopping guarantee is tested. |

## Selection

Select Belief, specifically **active identifiability sampling**, not another passive posterior-calibration cohort. It is a new mechanism after two Root attempts and responds to a documented failure explanation from M840. The smallest useful test is a seed-bound, held-out comparison of disagreement-selected public states against phase/action-count-matched random states, using a frozen opponent-policy mixture and an independent Bayesian posterior oracle. Before preregistration, inspect M840/M844 code and fixtures, verify that no equivalent active-state selector already exists, define the rack/style target and proper scoring rules, and apply M872's reservation guard to every game-factory call. No M873 seeds are reserved yet.

## External source transfer and limits

- Macondo's maintained documentation describes its default 2-ply Monte Carlo as top equity moves followed by random opponent racks/responses and random draws; it separately documents full 1-PEG enumeration and a bounded endgame search. URL: https://domino14.github.io/macondo/howitworks.html . Accessed 2026-11-22; live documentation, no immutable version. This is its stated method, not independent strength evidence.
- Macondo source repository is GPL-3.0 and credits MIT-licensed Blunder influence for endgame code. URL: https://github.com/domino14/macondo . Do not copy code into Mitsake; transfer only independently reimplemented concepts.
- Macondo author's engineering note describes alpha-beta, iterative deepening, Zobrist transpositions and difficulties with endgame heuristics. URL: https://www.cesardelsolar.com/posts/2023-06-14-scrabble-endgames-chess-techniques/ . It is implementation commentary, not a controlled benchmark.
- Quackle's public source exposes `endgame.cpp` and `preendgame.cpp`; URL: https://github.com/quackle/quackle . Inspect license/provenance before any code transfer. No code imported for M873.
- POMCP's published mechanism is belief-particle sampling plus history-based UCT with a black-box simulator; its assumptions and results concern POMDP benchmarks, not Scrabble. Version: Silver & Veness, NeurIPS 2010 proceedings, URL above.

All sources inspected 2026-11-22. Research notes record mechanisms and transfer limits; no external implementation was copied.
