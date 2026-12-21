# M1149 corrected actor-relative score audit

**Corrected routing result: prioritize earlier phases, not late lead conversion.** M1126 trace `scores` are actor-relative: `scores[0]` is the current actor and `scores[1]` the opponent. After correcting M1149 to use this convention at Mitsake decisions, all 80 games reached a bag<=7 view. Only **5/36 losses (13.9%)** had a positive Mitsake lead there; the 40-cluster bootstrap 95% interval was **[3.2%,25.0%]**. Mean lead at bag<=7 was **-76.0** in losses and **+104.3** in wins.

The original seat-indexed M1149 result and the initial M1150 sequence outputs are invalid and preserved with integrity-stop notes. The score-coordinate correction does not change the registered routing criterion; it reverses the earlier routing conclusion. The M1150 20-game cohort no longer applies and its sequence analysis is closed with no inference. No implementation, default or seed changed.

Corrected script/results: `M1149_corrected_score_perspective_diagnostic.py` and `M1149_corrected_score_perspective_results.json`. Source convention is documented in the integrity stop and confirmed by paired M1126 traces.
