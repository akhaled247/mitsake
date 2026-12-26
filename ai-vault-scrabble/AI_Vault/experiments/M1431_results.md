# M1431 — immediate opponent reply exposure

**Disposition: diagnostic inconclusive; no policy change.** For the 19 changed roots in M1430's action lock, replayed each public root and sampled 64 opponent racks uniformly from the public unseen multiset. Each rack sample was shared across the baseline and candidate afterboards; native NWL23 maximum reply score was computed without reading M1430 outcomes.

Candidate-minus-baseline mean immediate opponent maximum score was **+0.695 points**, with a wide 95% root-seed bootstrap interval **[−0.706,+2.008]**. Candidate exposure was higher on 13 roots, lower on 5, and equal on 1. On the known W→L case, the immediate max-reply estimate moved only +0.75; that measure does not explain the later opponent rackout bingo. A one-reply static score is therefore insufficient evidence for the observed multi-turn tempo failure.

No strength inference or engine change. Stop the bingo-afterstate selector. Any follow-up must evaluate full multi-turn tile flow and replies on fresh development roots before a serious-opponent match.

Evidence: `M1431_results.json`; runner `mitsake/scripts/m1431_opponent_reply_exposure.py`.
