# M-957 POST_HOC_DEVELOPMENT budget reshape (12×8 vs 8×12)

**POST_HOC_DEVELOPMENT. Exploratory tuning data only. Not confirmation.**
Does **not** authorize adoption, default change, keep/revert, or promotion.
Does **not** overwrite preregistered M-957 artifacts.

## Verdict

- 8×12 plausible for a **fresh** prospective comparison: **False**.
- Fail reasons: **['support_loss', 'extra_work']**.
- Equal-work proven: **False**.

## Input hashes (verified before collection)

- positions.jsonl `12919df313839bb4f546f69e171b3db8100e8e080bd8042e8fc3332ff05bbd68`
- positions.meta.json `d5dcd3f085d00a71b1467347439494a4c3a4526236bc6a425b9c702dda40b8e9`
- source_freeze.json `5152a82ca867c9ad671bcd5da1c91254636bb71a663ee236ef9ac2c78a334fb9`
- raw_diagnostic.json `2d0f3fb93cf396bced590a311536e2a40ff694fd0c28a75ba136897d351520d4`
- protocol `2ee163c6ae244ba52fb80b7b29110be8256628765e1b3fe9a1f2edb2e235408a`
- lexicon `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`
- this script `868215d6e1675b45d2f986a6f30103682083eca2024267d3e511d178b31702e3`
- extension `08c0989a0b0132600a50b41c6d49ce77e064ffbb11cf9faeeffec10d8eb34254`
- M-957 engine freeze match: **True**
- engine mismatches: `{}`

## SearchAgent seeds

Both arms use search_seed = game_seed + 957000, matching M-957 production. A new SearchAgent is constructed per arm so RNG state does not leak. This pairs configuration, not independent sampling noise.
Per-state seeds are `game_seed + 957000` for **both** arms.

## Work and wall (candidate / production)

- Nominal work (`support_count × trials`) geometric ratio: **1.01335 (95% t CI [0.971474, 1.05703])**.
- Actual completed full trials geometric ratio: **1.01335 (95% t CI [0.971474, 1.05703])**.
- Decision wall geometric ratio: **0.996395 (95% t CI [0.921989, 1.0768])**.
- Arithmetic mean ratios (nominal/full/wall): 1.01728 / 1.01728 / 1.00884.
- Equal-work positions: **0/20**. Proven overall: **False**.
- Cap hits production/candidate: **0/0**. Candidate fallback positions: **0**.

## Holdout value on shared 48 worlds (union evaluator)

- Selected-move 48-world mean delta (8×12 − 12×8): **0.27005 (95% t CI [-0.585767, 1.12587])**.
- Selected-move union rank delta (8×12 − 12×8; lower is better): **-0.4 (95% t CI [-1.74448, 0.944483])**.
- Selected-move 24/24 cross-fit utility delta: **0.27005 (95% t CI [-0.585767, 1.12587])**.
- Support 24/24 cross-fit utility delta: **0.139126 (95% t CI [-0.420377, 0.698629])**.
- Fraction of positions whose production support contains the union 48-world best: **1 (Wilson 95% CI [0.838875, 1])**.
- Fraction whose 8×12 support contains the union 48-world best: **0.95 (Wilson 95% CI [0.763869, 0.991119])**.
- Support-count delta (8×12 − 12×8): **-5.6 (95% t CI [-6.23339, -4.96661])**.
- Same selected move: **18/20**.

## Selection vs value-evaluation reuse

SearchAgent selection uses each arm's own runtime trials on that arm's support. Holdout utilities reuse one shared 48-world native diagnostic on the union of both supports. SearchAgent trial values are not the 48-world matrix.

Deterministic halves worlds[0:24] and worlds[24:48]. Among an arm's actual support (or the singleton selected move), choose the highest half-mean (lowest union index on ties) and score that choice on the complementary half; average the two directions.

## Limitations

n=20 ply-12 Greedy public states; native two-ply utilities are not match outcomes; working-tree engine source hashes matched the M-957 freeze; small-cohort t intervals on continuous metrics; binary support-contains-union-best uses two-sided 95% Wilson interval (M948 convention); POST_HOC_DEVELOPMENT cannot authorize adoption.

## Per-seed work/wall ratios

| seed | search_seed | K12 | K8 | nom_p | nom_c | full_p | full_c | wall_p_ms | wall_c_ms | work_ratio | wall_ratio | cap_p | cap_c |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20298795 | 21255795 | 17 | 11 | 136 | 132 | 136 | 132 | 1454.7 | 1549.5 | 0.970588 | 1.06519 | False | False |
| 20298796 | 21255796 | 19 | 12 | 152 | 144 | 152 | 144 | 1133.7 | 1053.5 | 0.947368 | 0.92925 | False | False |
| 20298797 | 21255797 | 16 | 11 | 128 | 132 | 128 | 132 | 1898.3 | 1381.1 | 1.03125 | 0.727576 | False | False |
| 20298798 | 21255798 | 17 | 13 | 136 | 156 | 136 | 156 | 671.9 | 841.0 | 1.14706 | 1.25161 | False | False |
| 20298799 | 21255799 | 16 | 12 | 128 | 144 | 128 | 144 | 653.0 | 666.9 | 1.125 | 1.02122 | False | False |
| 20298800 | 21255800 | 20 | 12 | 160 | 144 | 160 | 144 | 1895.9 | 1643.2 | 0.9 | 0.86672 | False | False |
| 20298801 | 21255801 | 15 | 9 | 120 | 108 | 120 | 108 | 333.9 | 325.1 | 0.9 | 0.973775 | False | False |
| 20298802 | 21255802 | 16 | 10 | 128 | 120 | 128 | 120 | 522.1 | 495.6 | 0.9375 | 0.949196 | False | False |
| 20298803 | 21255803 | 17 | 11 | 136 | 132 | 136 | 132 | 541.2 | 528.5 | 0.970588 | 0.976577 | False | False |
| 20298804 | 21255804 | 17 | 12 | 136 | 144 | 136 | 144 | 394.6 | 432.5 | 1.05882 | 1.09611 | False | False |
| 20298805 | 21255805 | 15 | 11 | 120 | 132 | 120 | 132 | 970.8 | 1018.8 | 1.1 | 1.04941 | False | False |
| 20298806 | 21255806 | 19 | 13 | 152 | 156 | 152 | 156 | 445.6 | 485.3 | 1.02632 | 1.08919 | False | False |
| 20298807 | 21255807 | 17 | 12 | 136 | 144 | 136 | 144 | 418.8 | 452.1 | 1.05882 | 1.07952 | False | False |
| 20298808 | 21255808 | 16 | 12 | 128 | 144 | 128 | 144 | 367.8 | 384.5 | 1.125 | 1.04527 | False | False |
| 20298809 | 21255809 | 15 | 9 | 120 | 108 | 120 | 108 | 3185.9 | 2020.2 | 0.9 | 0.634106 | False | False |
| 20298810 | 21255810 | 20 | 14 | 160 | 168 | 160 | 168 | 921.1 | 1241.7 | 1.05 | 1.34815 | False | False |
| 20298811 | 21255811 | 20 | 14 | 160 | 168 | 160 | 168 | 670.3 | 747.7 | 1.05 | 1.11548 | False | False |
| 20298812 | 21255812 | 15 | 12 | 120 | 144 | 120 | 144 | 1705.0 | 1734.4 | 1.2 | 1.01724 | False | False |
| 20298813 | 21255813 | 19 | 12 | 152 | 144 | 152 | 144 | 1055.3 | 1011.2 | 0.947368 | 0.958226 | False | False |
| 20298814 | 21255814 | 20 | 12 | 160 | 144 | 160 | 144 | 1638.3 | 1610.5 | 0.9 | 0.983077 | False | False |

## Per-seed selected-move holdout

| seed | prod_move | cand_move | prod_48 | cand_48 | prod_rank | cand_rank | union_best_in_p | union_best_in_c |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20298795 | L10 TORQUE 32 | L10 TORQUE 32 | 11.5513 | 11.5513 | 12 | 12 | True | False |
| 20298796 | D5 CARYOTIN 84 | D5 CARYOTIN 84 | 81.3464 | 81.3464 | 1 | 1 | True | True |
| 20298797 | L7 EX 39 | L7 EX 39 | -0.0084 | -0.0084 | 10 | 10 | True | True |
| 20298798 | 13M RUT 32 | 13M RUT 32 | -10.0682 | -10.0682 | 1 | 1 | True | True |
| 20298799 | O8 DOBLONS 33 | O8 DOBLONS 33 | 32.3619 | 32.3619 | 1 | 1 | True | True |
| 20298800 | 6A SAUTEED 74 | 6A SAUTEED 74 | 65.8551 | 65.8551 | 1 | 1 | True | True |
| 20298801 | D2 VUM 24 | D2 VUM 24 | 6.3707 | 6.3707 | 2 | 2 | True | True |
| 20298802 | 11A REVUE 24 | 11A REVUE 24 | 18.4017 | 18.4017 | 1 | 1 | True | True |
| 20298803 | 13I POORI 20 | 13I POORI 20 | 23.0938 | 23.0938 | 2 | 2 | True | True |
| 20298804 | 12H KIT 26 | 12H KIT 26 | 6.7148 | 6.7148 | 2 | 2 | True | True |
| 20298805 | B7 DOTH 34 | B7 DOTH 34 | 24.4317 | 24.4317 | 3 | 3 | True | True |
| 20298806 | 4B GAUZIER 34 | 4B GAUZIER 34 | 29.3027 | 29.3027 | 1 | 1 | True | True |
| 20298807 | 4L PYIN 18 | 4L PYIN 18 | -1.3540 | -1.3540 | 1 | 1 | True | True |
| 20298808 | E10 VAPING 24 | 15G TAP 34 | 10.1016 | 7.7819 | 2 | 6 | True | True |
| 20298809 | 8K MATCH 43 | 8K MATCH 43 | 42.7358 | 42.7358 | 1 | 1 | True | True |
| 20298810 | 6I UNSATED 71 | 6I UNSATED 71 | 55.0295 | 55.0295 | 1 | 1 | True | True |
| 20298811 | N2 GLIAS 30 | 6F GOA 23 | 23.4141 | 31.1348 | 14 | 2 | True | True |
| 20298812 | K5 SOX 38 | K5 SOX 38 | 27.9179 | 27.9179 | 1 | 1 | True | True |
| 20298813 | 3B WIVE 20 | 3B WIVE 20 | 22.4523 | 22.4523 | 2 | 2 | True | True |
| 20298814 | F1 RESCUEE 65 | F1 RESCUEE 65 | 53.9025 | 53.9025 | 1 | 1 | True | True |

