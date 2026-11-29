# M838 disposition: shared information-set MCTS passed the synthetic witness

**Outcome:** the registered strategy-fusion diagnostic passed after a frozen postrun gate-mapping correction. This remains a synthetic algorithm result, not Scrabble strength evidence.

## Result

On the ambiguous balanced witness, shared-node ISMCTS selected the exact shared-policy action `EXIT` in **32/32** independent 10,000-simulation runs. Perfect-information determinization selected the fused but infeasible `CONTINUE` action in **32/32**. On the skewed-prior control, ISMCTS selected `CONTINUE` in **32/32**; when the hidden state was revealed, it also selected `CONTINUE` in **32/32**. Ambiguous ISMCTS used exactly one guess node, while determinization created two hidden-state-specific guess nodes. All values were finite. Runtime was **5.20 seconds** for 128 runs.

The first runner wrote `all_gates_pass=false` because its generic `correct_action_count` field measures accuracy against the shared-policy oracle for both algorithms, then mistakenly used that count to require the determinization control to select the intentionally fused action. The preregistration explicitly requires the control to choose `CONTINUE`. We preserved the original results and froze an independent gate audit; it counted per-run actions directly and found all preregistered criteria passed. No algorithm seed was rerun, and no thresholds or scoring rules changed. See `M-838_postrun_correction01.md`, `M-838_correction_freeze.json`, and `M-838_results_correction01.json`.

## Interpretation

The result demonstrates the intended mechanism on a small finite witness: shared information-state statistics prevent the search from treating one hidden-state-dependent action as available at an information set where the acting player cannot distinguish states. The skewed-prior and revealed-state controls show that the shared-node agent does not always retreat to the conservative action. This does not prove equilibrium convergence, prevent every strategy-fusion failure, or establish Scrabble feasibility.

## Next experiment

Preregister a separate local Scrabble feasibility diagnostic. Use a fresh legal, nonterminal NWL23 position with nonempty bag and small public unseen support; implement only the observation-keyed decision interface needed for a bounded two-own-decision search. Verify tile conservation, action legality, identical observations map to shared nodes, distinct observations remain separate, exact tiny-tree parity, and runtime before any competitive test. Keep it opt-in and local; no Macondo, official seed, production default, champion, or promotion change is authorized by M838.
