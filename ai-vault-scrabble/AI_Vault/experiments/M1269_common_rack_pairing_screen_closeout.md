# M1269 closeout: common rack pairing at fixed work

On 40 outcome-blind M1126 game-0 views, common-rack 6x4 choices changed
20.94% of selections relative to independent-rack 6x4. The mean independent
depth-2 reference value difference was +0.344 points/decision, with a
hierarchical cluster/choice/world bootstrap 95% interval of [-0.086,+0.839].
The interval crosses zero, so the preregistered value gate failed.

Both arms completed exactly 24 root-world evaluations for every choice and
selected legal moves. Maximum decision wall time was 821.74 ms. Common sampling
used 0.870 times the independent arm's geometric-mean decision wall time. The
speed benefit is descriptive; it did not establish stronger move selection.
No strength inference or production/default change follows.

Evidence: `M1269_common_rack_pairing_freeze.json`,
`M1269_common_rack_pairing_screen.json`, and
`M1269_common_rack_pairing_progress.jsonl`. Runner:
`../../../mitsake/scripts/m1269_common_rack_pairing_screen.py`.
Preregistration: `M1269_common_rack_pairing_preregistration.md`.
