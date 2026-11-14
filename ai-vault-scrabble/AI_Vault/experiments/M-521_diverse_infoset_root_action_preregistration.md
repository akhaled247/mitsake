# M521 preregistration: diverse-position information-set root-action diagnostic

**Date:** 2026-11-13. **Class:** deterministic mechanism/sensitivity diagnostic; no strength or promotion claim.

## Motivation and hypothesis

M520's single reduced CAT/ART/CS fixture had zero counter-value variation across 24 refill orders, so its legal-information-set and clairvoyant values were identical. It did not test the intended mechanism. M521 independently samples a fixed position cohort from the standard tile distribution, uses six residual tiles and exhaustively enumerates their ordered refill worlds. Hypothesis: the hidden-refill information constraint produces nonzero exact value gaps and changes the preferred root action in at least one of 12 preregistered fixtures.

## Frozen fixture generation and analysis

- PRNG: Python `random.Random(520_521)`; lexicon is the exact 15-word M520 list; board words cycle through `CAT, RAT, SAT, CAR, TAR, CATS, RATS, STAR, TARS, SCAR, AT, TA`. Each word is placed horizontally through center at row 7, column 7 onward.
- For each board word, remove its physical tiles from `make_bag()`, shuffle the remaining standard English tile multiset, then deal root rack 7, opponent private rack 7, residual bag 6. Keep exactly 12 fixtures, in this order. No fixture is selected or dropped based on hidden-world values. Root-play eligibility is reported; an ineligible fixture counts against feasibility.
- Enumerate all 720 ordered residual-bag permutations, preserving multiplicity for duplicate tile faces. Generate all legal root moves and retain the top four by score with placement identity as deterministic tie-break. If fewer than two exist, record the fixture as ineligible; do not replace it.
- For each retained root move, query the native expected-reply diagnostic over all 720 shared root-refill orders. Its frozen opponent response slate is the top three score replies. Independently score every returned reply/world in Python. Require per-world native/Python equality within 1e-9 and exact agreement on the information-set reply choice.
- Legal information-set response: one reply per fixed observed opponent rack, minimizing the exact expected `(root counter score - reply score)` over all refill worlds. Clairvoyant comparator: minimize separately within each root-refill world. For each root candidate, add its immediate score and choose the root move maximizing each policy's expected value.

## Gates and interpretation

Sensitivity passes if at least 8/12 fixtures have two or more root plays and at least one candidate reply with nonzero world-value variance. Correctness passes if every evaluated native world value matches Python within 1e-9 and the selected information-set response agrees. The primary mechanism outcome is the number of eligible fixtures whose best root action differs between legal and clairvoyant policies. At least one reversal supports a root-level consequence in this finite cohort only. Zero reversals with sensitivity/correctness passing rejects the predicted root-action impact for this fixture distribution, not the validity of information-set semantics. Sensitivity failure or native mismatch is an evaluator/correctness failure, not a null strategic result.

One deterministic run, 300-second wall cap. Freeze the script, preregistration, Rust extension/source, Python bridge, lexicon, test and generator before evaluating. No Macondo seeds, tuning, fixture replacement, or production/default changes. Persist each generated rack/bag, all action values, response/world arrays, and hash audit.

## External mechanism references

- Cowling, Powley & Whitehouse (2012), [Information Set Monte Carlo Tree Search](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf): action choices must respect what the acting player observes.
- Silver & Veness (2010), [Monte-Carlo Planning in Large POMDPs](https://papers.nips.cc/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf): belief/history is the decision state under partial observability.

No external source code is copied. M520 is not pooled; its fixture and result are excluded from the M521 cohort.
