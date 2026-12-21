# M1153 preregistration: chosen-play refill opportunity vs draw variance

Status: preregistered before processing M1126 refill worlds. Retrospective diagnostic only; no game seeds or policy changes.

## Question

M1134 found fewer bingoable racks and board opportunities for Mitsake than Quackle Toronto, despite near-equal selected bingo rates. M1135 found lower KLV2 values in Mitsake's selected leaves. Separate two explanations for the early/middle gap: (a) Mitsake's chosen play leaves a weaker expected post-refill rack, or (b) the realized draws happened to be worse than expectation.

## Cohort and information boundary

Use all M1126 depth-2 trace decisions by Mitsake and Quackle Toronto with bag >=20, a legal recorded play, and a later decision-start by the same actor (needed to observe the realized refilled rack). The selected action must be regenerated as legal on the start board. Use only that actor's own rack, public board, public unseen tile multiset, bag count, and recorded action to calculate expectations. The later own rack is used only as the realized refill diagnostic. Game outcomes label retrospective strata and do not affect eligibility or sampling. No opponent private rack is used.

## Measurement

For each eligible decision, apply its recorded play. Sample 12 worlds by first drawing the hidden opponent rack uniformly from public unseen tiles, then drawing the actor's refill from the remaining bag, without replacement. Test whether the refilled seven-tile rack has a legal seven-tile play on the immediate post-play board. Also test the realized next-own-turn rack on that same post-play board. Record root action tile count and phase (early bag >=45; middle bag 20-44).

Summarize expected sampled and realized bingo opportunity by actor, phase, and actor-relative game outcome. Use a 10,000-replicate cluster bootstrap over the 40 independent seat-swapped game pairs for confidence intervals of the early+middle Mitsake-minus-Quackle expected-opportunity gap and Mitsake realized-minus-expected residual. Seed 1153. Preserve per-decision data and verify tile conservation, legal action, seven-tile refill, and sampled-world inventory.

## Decision use

This is causal decomposition evidence only in the limited sense of a public-pool refill expectation conditional on each actor's selected action; outcome-stratified actor comparisons remain confounded by different boards, racks, and actions. If Mitsake's expected opportunity is materially lower, investigate selected-play rack development; if expected rates are similar and realized residual is negative, draw variance is a stronger explanation. No production implementation or strength claim follows directly.

No M1126 fixture is excluded based on outcomes. No official seeds, external opponent calls, or champion changes.
