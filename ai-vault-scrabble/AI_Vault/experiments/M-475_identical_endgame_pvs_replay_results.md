# M475 results: identical-state bounded-PVS replay

**Disposition:** conditional speed effect is visible at 300 ms on this retrospective sample, but no completion advantage remains at the 900 ms budget closest to the in-game exact-solver allowance. No strength claim; this does not reopen the failed M474 gate.

## Method and correctness

M475 replayed all seven distinct exact-eligible states in the M474 paired panel. Each reconstructed public state was solved in both modes (0 and 13) at 100, 300, and 900 ms with the same rack, board, scores, player, and consecutive-zero state. The 42 solve calls completed. Every returned move was legal; whenever both modes completed, their exact scores matched. No seeds or states were added after preregistration. These are retrospective development states, so counts are descriptive and cannot support a strength or promotion claim.

## Results

| Budget | Mode 0 complete | Mode 13 complete | PVS-only completions | Mode 0-only completions |
|---:|---:|---:|---:|---:|
| 100 ms | 5/7 | 5/7 | 0 | 0 |
| 300 ms | 5/7 | 6/7 | 1 | 0 |
| 900 ms | 7/7 | 7/7 | 0 | 0 |

At 900 ms, both modes completed every state. PVS used fewer nodes on four states and more on two (one tie); it therefore reduced work on some instances but did not change completion at this budget. The 300 ms one-state advantage is too small and retrospective to establish a general effect. The panel-level 1-versus-6 completion difference in M474 came from unequal endgame exposure across divergent game paths, not conditional solve failure on common states.

## Conclusion and continuation

M475 does not support a 20-game screen or any default change. Close the M474 exact-completion hypothesis as a whole-game effect; retain the narrower conditional 300 ms observation as a diagnostic. Do not repeat M475 on the same states. A next search direction must be materially different from bounded endgame ordering, and must respect the documented failures of rack-belief posterior cost, MCCFR/ISMCTS response, complete-game rollout, and CVaR root selection.

## Reproduction and artifacts

- Preregistration: [`M-475_identical_endgame_pvs_replay_preregistration.md`](M-475_identical_endgame_pvs_replay_preregistration.md)
- Frozen replay script: [`../../../mitsake/scripts/m475_identical_endgame_pvs_replay.py`](../../../mitsake/scripts/m475_identical_endgame_pvs_replay.py)
- Results JSON: [`M-475_identical_endgame_pvs_replay.json`](M-475_identical_endgame_pvs_replay.json)
- Source M474 traces and hashes are listed in the preregistration.
