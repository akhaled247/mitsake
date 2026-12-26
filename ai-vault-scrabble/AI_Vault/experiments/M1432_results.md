# M1432 — M1430 terminal tempo decomposition

Retrospective replay of all 80 M1430 root pairs verified each locked root/action and reproduced both terminal branches. Nineteen pairs changed at the root. All branches ended by playout; candidate branches averaged 0.68 fewer turns from the root and used 0.47 fewer tiles on the root move. Mean actor spread delta on changed roots was −8.84.

Rackout identity changed in both directions: relative to the root actor, 5 changed from self-rackout to opponent-rackout, 4 from opponent to self, and 10 retained the same side. This does not support a simple one-direction bag-tempo correction. Together with M1431, the small sample shows that a one-reply max-score estimate does not explain the harmful multi-turn branches.

This is a post-hoc decomposition of already opened M1430 outcomes, not a strength result and not a new policy test. The bingo-afterstate route remains closed. Evidence: `M1432_results.json`; runner `mitsake/scripts/m1432_terminal_tempo_decomposition.py`.
