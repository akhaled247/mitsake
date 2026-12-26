# M1363 closeout — Python depth-one T=6 reply route rejected on clock

**Disposition: stop before terminal evaluation; no strength inference.** The T=6 full-support softmax reply model activated legally in the Python reference path, but on the first fresh screen root it took 8,408.7 ms for 24 trials, versus 131.4 ms for native max-score 6x4. Both selected `O1 MENTION 30`; the action did not change. The preregistered 2,050 ms clock gate failed, so the remaining 18 roots and terminal continuation were not run.

The one-root activation smoke on seed 13630103 was legal, selected the same action, and remained within the cap. It is retained as a screen row. Seeds 13630101 and 13630102 were retired after runner/construction failures; seed 13630104 is the over-clock screen root. No official seeds, hidden outcomes, or M1350 result fields were used. No champion default changed. The Python algorithm is too slow for this production route; a separate native implementation is required before the policy can be judged.

Evidence: `M1363_depth1_reply_policy_smoke.json`, `M1363_depth1_reply_policy_remaining.json`, preregistration and amendments, and `mitsake/scripts/m1363_depth1_reply_policy_screen.py`.
