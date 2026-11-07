---
title: M-234 bingo-aware world sampling survey
agent_load: optional
---

# M-234 survey: target opponent bingo threats

EX-225 finished ambiguous at -39.2 (95% CI -90.82..+12.42), score rate .35. Its complete confirm replay audit shows large opponent turns across phases: FAThEAd 100 at turn2 (seed20264009), HYPERONS92 at turn4 (20264017), JOYANCEs104 at turn6 (20264011), SuNDERED149 at turn10 (20264015), and CURLIEST149 at turn9 (20264020). This is not all explained by cap-hit timing or terminal transitions. The next mechanism should increase the resolution of bingo-capable hidden racks while retaining the uniform unseen-rack objective.

Primary source reviewed: González Romero et al., [*Heuristics and Fishing in Scrabble*, ECAI 2012 Computer Games Workshop](https://www.lirmm.fr/ecai2012/images/stories/ecai_doc/pdf/workshop/W33_ComputerGames.pdf), pp.62–70. Heuri evaluates a rack leave by summing draw probabilities over lexically useful rack multisets and bingo rewards; its eight-letter extension accounts for a board letter enabling a seven-tile play. This supports exact combinatorial probability mass for rare tactical rack classes rather than posterior likelihood tempering. A second primary source, [Sheppard, *World-championship-caliber Scrabble*](https://ijcai.org/proceedings/2007/239), describes hidden-rack sampling and identifies whether the opponent can bingo as a tactically relevant event. No source code or data tables were copied.

Transfer: derive a canonical set of bingo-capable seven-tile rack multisets from the existing NWL23 lexicon (including blank substitutions). For each sampled hidden rack, classify membership in this set. Compute its exact hypergeometric mass from current unseen tile counts; draw fixed counts in bingo-capable and other strata and weight the two means by their exact masses. The objective remains the same uniform-rack expected rollout value. The primary intervention is the allocation/weighting of the eight opponent-rack samples, not an evaluator coefficient, posterior temperature, or reply policy. Board playability is not part of the stratum; this is a conservative threat prior class, and the simulated reply generator still decides whether the sampled rack can actually bingo on the candidate board.

Before implementation, validate the rack-class index against brute-force tiny bags, exact mass against enumeration including blanks/duplicate copies, and unbiased weighted trial expectation on a toy payoff. Freeze strata and draw allocation in EX-226 preregistration. Profile index memory and lookup at trie initialization. Keep the legal-state transition model from EX-225 on, exact-endgame threshold6, and all other EX-182 court settings fixed. No GPL Macondo source enters the tree.
