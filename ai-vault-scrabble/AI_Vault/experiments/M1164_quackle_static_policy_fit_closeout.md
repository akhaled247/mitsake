# M1164: Quackle static-policy fit

**Status:** COMPLETE / DETERMINISTIC TOP-1 ASSUMPTION REJECTED / NO ENGINE CHANGE.

Across 616 legal Quackle play decisions from the 80 M1126 games (bag >=20), the observed move ranked first by Mitsake's `score + KLV2 leave` on **34.1%** of turns (cluster-bootstrap 95% CI [30.5%,37.8%]); it ranked in the top five on **71.8%** ([68.0%,75.4%]) and top 23 on **99.0%** ([98.2%,99.7%]). Mean static rank was 4.42, median 2; the best static value exceeded the observed move by 3.97 points on average. Immediate maximum-score rate was 33.0%.

This rejects the deterministic top-static-play assumption as a faithful Quackle model under Mitsake's KLV2, while confirming that almost all observed plays remain within a plausible static candidate shortlist. It does not identify Quackle's internal evaluator or simulation decision distribution; KLV2 differs from Quackle internals, and retrospective outcome strata are confounded. The IJCAI 2007 opponent model uses a deterministic static-rank filter; a rank-calibrated likelihood is a distinct follow-up, but it needs held-out rack prediction and root-transfer evidence before implementation or play claims.

No engine source, policy, default, match, or official seed changed. Artifacts: preregistration, runner, and result JSON. Reference: Richards and Amir, [Opponent Modeling in Scrabble (IJCAI 2007)](https://www.ijcai.org/proceedings/2007/239).
