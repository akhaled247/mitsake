# Bag-empty exact WDL certification retry: predeclared fresh-root protocol

**Status:** exploration/development retry, fixed before outcome inspection. No
official seeds, default change, or strength claim. Fresh roots use seeds starting
`963000000` (not `958000000` or any prior seed range).

## Fixed cohort and mechanism

- Collect `128` fresh local roots at first bag-empty state with combined rack
  tiles `7–10` and `|margin| <= 30`; parallel deterministic seed ranges starting
  at `963000000`; no outcome filtering.
- Candidate set: top-6 static-equity plays plus champion action if outside.
- For each candidate child, run native bounded WDL proof
  (`native_prove_endgame_outcome_bounded`) with **2,000 ms per-candidate budget**
  (10-tile cap). Conservative certification rule:
  - if control is proven win, keep control;
  - else if any candidate is proven win, choose the first proven-win candidate;
  - else if control is proven loss and any candidate is proven draw, choose the
    first proven-draw candidate;
  - otherwise keep control.
- Reference WDL for both control and selected actions: **3,000 ms** bounded
  proof per action (terminal child scored directly). Reference unresolved roots
  are retained and reported; primary estimate uses resolved pairs.
- Static terminal spread proxy: deterministic bag-empty static-equity playout
  for control and selected action.
- Record candidate proof coverage, reference resolution, changed actions,
  selection wall time, proof time, and total elapsed cost. No 2,000 ms cap is
  imposed (owner high-time development policy).

## Prespecified advancement gates

1. Candidate proof completion at least `95%` of attempts.
2. Reference WDL resolved on at least `90%` of roots.
3. Non-trivial activation: at least `7/128` changed actions.
4. Primary: paired reference WDL delta (selected minus champion) has positive
   mean and 20,000-resample bootstrap 95% CI lower bound `> 0`.
5. Secondary support: static terminal spread delta mean `>= 0`.

Any failed gate closes this local retry without a Macondo promotion panel or
default change. Passing gates authorizes only a separately bounded development
follow-up, not official confirmation or promotion.
