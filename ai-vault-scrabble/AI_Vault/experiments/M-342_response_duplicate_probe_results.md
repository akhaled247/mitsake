# M-342 results: exact response-state duplication

**Disposition:** H342a falsified on the registered local workload. Do not prototype a per-decision exact response memo table as the next move-generation optimization.

## Results

- 20/20 positions completed; no errors or cap hits.
- Probe on/off action and full-trial counts matched on every paired call.
- Paired median full-call overhead: **+0.12%**; quality gate passed.
- Across 3,072 median probe-on response calls, exact duplicate count was **0**. Median duplicate fraction and duplicate-call time fraction were both **0%**; the preregistered falsification criterion held on 20/20 positions.

The probe compared the complete board, all 27 rack counts, and all cross masks, and did not reuse generated moves. This rules out only exact repeated-state memoization on this fixed-work workload. It does not rule out partial reuse, rack-independent board data, or state duplication in other search regimes. The input is the same 20 local softmax states used by M-335 through M-341; this is mechanism evidence, not playing-strength evidence.

## Next

Proceed to a correctness-first study of anchor-wise move-generation bounds. Macondo v0.13.9's shadow generator schedules anchors by optimistic bounds and stops when no remaining bound can beat the incumbent. Mitsake's current best-play path scans all lanes and retains the best move. The next experiment must first prove that a proposed bound is admissible against exhaustive per-anchor move scores; only then test whether its ordering is selective enough to save work.

## Artifacts

- Preregistration: [M-342](M-342_response_duplicate_probe_preregistration.md)
- Raw paired data: `M-342_response_duplicate_probe.json`
- Harness: `mitsake/scripts/m342_response_duplicate_probe.py`
- Diagnostic key/counters: `mitsake/scrabble_native/src/search.rs`; opt-in bridge in `mitsake/scrabble_native/src/lib.rs` and `mitsake/scrabble_engine/native_bridge.py`.
- Reproduction: `cd mitsake; python scripts/m342_response_duplicate_probe.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-335_local_softmax_states_333040.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-342_response_duplicate_probe.json`
- No competitive seeds consumed; champion/defaults and EX-182 remain unchanged.
