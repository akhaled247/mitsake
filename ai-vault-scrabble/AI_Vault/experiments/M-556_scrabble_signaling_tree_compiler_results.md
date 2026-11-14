# M556 results: physical rack and information-set reconstruction

**Status: compiler gate passed for the registered prefix.** Mitsake replayed the NWL23 transcript with all 27 scores matching and reconstructed the 84-tile board, including its two blanks. Physical tile subtraction produced all 12 published critical racks and exactly two bag tiles for each. The 12 root-rack-plus-bag combinations shared the same unseen tile pool `DEKMNOSYZ`; each critical bag pair was unique.

For every rack and both DITZ placements, the transition code verified score 14 and the documented Z square: 24/24 root placements. Enumerating each bag draw gave 48 hidden-draw branches. On each branch, both JELL placements parsed, were legal in `Game.apply`, and preserved tile invariants: 96/96 replies. Each of the two public DITZ actions produced one opponent information-set key across all root rack types and hidden draws, with the same two legal replies. Root continuation keys distinguished each root's private draw and observed reply.

Because the nine unseen faces are physically distinct and two are assigned to the bag, every specific rack/bag split has prior mass 1/36 under the conditional deal. The 12 critical rack types therefore carry total prior mass 1/3 in this restricted opponent-rack scenario. This is a calculation for the source's conditional setup, not a complete game prior or equilibrium result.

All 11 pre-run frozen hashes matched after evaluation. No paper payoff values were used. The experiment did not compile the remaining game tree, compute terminal spread values, solve the resulting extensive-form game, or measure strength. The output is a verified legal chance/observation prefix only.

Reproduce from repository root:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m556_scrabble_signaling_tree_compiler.py
```

Artifacts: preregistration, `M-556_implementation_freeze.json`, raw `M-556_scrabble_signaling_tree.json`, `M-556_integrity_audit.json`, and `M-556_postrun_structure_audit.json`.

**Next:** derive actual score-spread continuation values from Mitsake's game transitions for the eight branches of the actual MKNOSYZ rack, with bounded exact-search runtime. Do not use the source's win/tie/loss payoff table. If exact endgame continuation is infeasible, record that as a cost/representation failure before building a sequence-form policy solver.
