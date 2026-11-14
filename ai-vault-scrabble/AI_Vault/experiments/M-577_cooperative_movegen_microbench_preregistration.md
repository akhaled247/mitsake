# M577 preregistration: cooperative movegen capped-work microbench

**Status:** preregistered before collection. **Type:** paired local mechanism screen; no strength, playing-policy, or promotion claim.

## Hypothesis

M576 found response-heavy states alongside states where opponent reply generation takes nearly as much time. The existing cooperative movegen deadline may return from expensive move generation closer to the search cap, allowing the outer search to preserve more completed trials under a fixed clock. Predict at least a 10% gain in median completed depth-2 trials on 5 of 8 states, with no more than two states losing over 10%. If movegen deadline interruption never occurs, the proposed mechanism was not exercised and the result is inconclusive for effectiveness.

## Frozen procedure

- Reuse the exact eight states selected by the M576 rule, same source trace and M341 prior ordering.
- Compare only `search_cooperative_movegen_deadline=False` versus `True`.
- Per state and condition: one warmup, then five paired measured decisions. Use the same SearchAgent seed and reset RNG identically within each pair; alternate treatment order by state and repetition.
- Fixed setup: 12 candidates, 8 trials, depth 2, 1,200 ms native cap, 1,200 ms total decision deadline, 300 ms reserve, equity/score union candidate pool, uniform opponent rack model. Diagnostic stage timers disabled.
- Record full decision time, native call time, completed depth-2 trials, cap-hit flag, cooperative movegen interruption, and returned action. Check every returned action against the legal root move set reconstructed from the same public state.

## Gates and interpretation

All 8 states and all 40 paired measurements must complete; every returned action must be legal; no decision may exceed 1,200 ms. Otherwise the quality gate fails and treatment conclusions are withheld.

Conditional on quality, support the work-efficiency mechanism only if cooperative movegen interrupts in at least 4 states and the >=10% median completed-trial gain occurs in >=5 states, with >10% losses in no more than 2 states. Falsify the proposed gain in this state set if interruptions occur in >=4 states but median trials improve in at most 2 states or degrade in >=5. Other results are inconclusive. These thresholds are screening criteria, not strength evidence.

No game seeds are consumed. M576 states are reused development data; no competitive strength comparison, action-value analysis, or production-default change is authorized.

## Reproduction

From repository root:

```powershell
python -m py_compile mitsake/scripts/m577_cooperative_movegen_microbench.py
python mitsake/scripts/m577_cooperative_movegen_microbench.py --output-json ai-vault-scrabble/AI_Vault/experiments/M-577_cooperative_movegen_microbench.json
```

