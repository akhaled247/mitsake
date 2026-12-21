# M-1014 — depth-2 leave-weighted rack sampling closeout

**Status:** CLOSED / DUPLICATE OF EX-200.

## Reason

M-1014 proposed `leave_weighted_rack_sample=0.25` vs `0.0` on a fresh seedless **12×64** spread court. That is the **same KLV2-weighted opponent-rack draw** already evaluated in **EX-200** (`search_leave_weighted_rack_sample=0.25`). EX-200 **10-game confirm** vs Macondo SIMMING: mean spread **−43.2** (95% CI **−109.4 to +23.0**), classified **crushed** / **no promotion**. **EX-203** at **0.35** remained ambiguous and unconfirmed. Reopening on new fixtures is a retune of a closed idea, not a new behavior change.

## Artifact verification (outcome-blind)

| Artifact | Present |
| --- | --- |
| `M-1014_profile.json` | **No** |
| `M-1014_profile.md` | **No** |
| Official benchmark seeds | **No** |
| Macondo panel | **No** |
| `--execute` / pytest on evaluation fixtures | **No** |

## Cycle cleanup

- Removed unrun runner `mitsake/scripts/m1014_depth2_leave_weighted_rack_sample_local_screen.py` and `mitsake/tests/test_m1014_depth2_leave_weighted_rack_sample_screen.py`.
- Prereg `M-1014_depth2_leave_weighted_rack_sample_local_screen_preregistration.md` retained with status appendix.

## Prior evidence (authoritative)

`ai-vault-scrabble/AI_Vault/experiments/EX-200_confirm10_results.md` — crushed; no promotion.