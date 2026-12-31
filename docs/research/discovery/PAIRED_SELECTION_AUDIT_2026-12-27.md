# Selection in small external screens

Exploratory retrospective review for SCI-TRANSFER-01 on 2026-12-27 UTC.
Under an independent, fair sign per paired deal, conditional on the
observed magnitudes and the observed relation between spread and match
points, these four successful screens admit **31.6% to 41.4%** of sign
assignments. Even when the unconditional difference has mean zero in
that model, the conditional mean among qualifiers is +0.0764 to +0.0972
match points per game. This makes a positive screening result alone a
poor basis for choosing a mechanism.

| Screen → confirmation | Only reported search setting changed within each stage | Screen → confirmation ΔMP | Joint passes / 1,048,576 | Pass fraction | Mean ΔMP given pass | Panel revisions |
|---|---|---:|---:|---:|---:|---|
| M1417 → M1418 | 6 → 12 candidates | +.0750 → −.0083 | 434,229 | .414113 | .087998 | 80530a55 both |
| M1451 → M1460 | Subtract opponent leave | +.0750 → −.0292 | 387,998 | .370024 | .076391 | 8c92a731 both |
| M1466 → M1468 | Pair rack samples | +.1125 → −.0250 | 378,518 | .360983 | .097158 | 8c92a731 both |
| M1473 → M1474 | Equity → Pareto pool | +.0500 → +.0042 | 331,704 | .316338 | .086101 | 3726466e → 2a9e76f0 |

## Independent reconstruction

Source directory [experiment archive](../../../ai-vault-scrabble/AI_Vault/experiments/).
For every ID above, use the matching `*preregistration.md`, both
`_main_{control,candidate}_{audit,panel}.json`, `_source_freeze.json` and
`_summary.json`. I checked each panel digest against the arm audit, each
two-game deal against its two seat assignments, and reconstructed both
differences from the final Search spreads including half credit for ties.
All 320 paired deal IDs were distinct across the eight stages. The
reconstructed values matched each individual summary row and both means.

The four screen plans require both audits to pass, ΔMP ≥ .02 and
Δspread > 0 on 20 deals. The respective confirmation plans require both
audits, ΔMP ≥ .03, a positive lower 95% bootstrap endpoint and positive
Δspread on 60 new deals. All four missed confirmation. No thresholds
were changed.

I used an integer convolution over all 20 original deal pairs. The
[earlier analysis](PLATEAU_2026-12-27.md) split the list in halves.
For each screen, start with one way to reach (0, 0). For each cluster
write a = 4 × ΔMP and b = 2 × Δspread. Replace every mass w at (x, y)
by masses w at **both** (x + a, y + b) and (x − a, y − b), summing
multiplicities including zero increments. Keep 50x ≥ 4 × 20 and y > 0.
Sum retained mass for the numerator and take the weighted mean of x/80
within it. All four pass counts agree exactly with the earlier method.

I compared the recorded settings for search, opponent, lexicon, seat
pairing, protocol and workers between arms and across stages, excluding
measured warm-up and diagnostic output. The common engine source paths
in the respective freezes match within each pair (170, 172, 173 and 174
paths). M1473/M1474 used freeze revisions d3f20b49 and dfd3ccc2.
The M1417/M1418 source maps lack a compiled extension hash, so these
checks cannot establish full binary identity. The M1451
[amendment](../../../ai-vault-scrabble/AI_Vault/experiments/M1451_protocol_amendment_01.md)
reports the binary digest matching M1460. M1466/M1468 and M1473/M1474
have matching recorded extension digests within each pair.

Independent symmetric signs are a sensitivity assumption. The real
arms were not assigned by flipping those signs. The calculation does
not estimate the false discovery rate, infer outcomes for unconfirmed
screens, or validate any internal proxy. For the current endgame question
the [public prefix review](PAIRED_PREFIX_2026-12-27.md) shows a second
reason to measure the effects of individual decisions before running a larger panel.
