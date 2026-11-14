# M591 results: corrected E4+S8 equal-clock screen

**Disposition:** Integrity gate passed in both arms. Exploratory descriptive comparison only; this is not evidence of general strength improvement or promotion eligibility.

## Integrity

Both arms completed all five fresh games on seeds 20270183?20270187. The 15 frozen source/binary/data hashes matched after execution. Each arm had five terminal playouts, zero truncations, zero detected helper/error log events, zero illegal actions, and zero Mitsake decisions above 1200ms. Turn streams contained 126 control and 133 treatment rows with contiguous per-game indices and terminal final turns. Control ran 240.8s; treatment ran 269.5s. The timing/telemetry details and artifact hashes are in `M-591_preanalysis_integrity.json`.

## Exploratory results

Control (`equity_score_union`) finished 4?0?1, score rate 0.80, mean search spread +90.0. Treatment (`equity4_score8`) also finished 4?0?1, score rate 0.80, mean spread +128.4. Paired treatment-minus-control spread differences by seed were -56, -23, +109, +82, and +80; mean +38.4, median +80. Treatment completed 3,809 full depth-2 trials versus 5,058 for control, across 66 versus 62 decisions. Decision-weighted search time averaged 703.8ms vs 728.5ms. The configured candidate limit was 12 in both arms; the panel did not record actual per-decision root counts.

This five-pair result is noisy: wins and score rate were identical, two paired spreads favored control and three favored treatment. The positive average spread difference is exploratory and has no uncertainty interval or significance test. It does not establish a strength gain. Reduced completed work in treatment is a cost signal that needs interpretation; the current data cannot distinguish shortlist efficiency from position/game-length effects. Do not change defaults or champion.

## Follow-up

Run an independent 20-pair confirmation on fresh seeds under the frozen EX-182 promotion court, with candidate pool as the only treatment change, and predeclare the court's primary strength metric and advancement threshold. If the registered criterion is not met, keep E4+S8 opt-in and diagnose whether lower completed trial counts explain the screen.

## Reproduction

Preregistration: `M-591_e4s8_equal_clock_preregistration.md`; freeze: `M-591_implementation_freeze.json`; integrity gate: `M-591_preanalysis_integrity.json`; raw panel and turn streams: `M-591_{control,treatment}_panel.{json,jsonl}`; concise machine-readable results: `M-591_exploratory_results.json`.
