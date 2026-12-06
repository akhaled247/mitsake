> **Scope correction:** M942 used the M736 batch helper, which directly calls `legal_state_trial_value`; that diagnostic already performs exact terminal settlement in both binaries. It bypasses the legacy `depth2_trial_value` path changed by M936. Therefore the identical M942 choices do not measure the M936 production correction. See `disposition.md`; M944 is the corrected production-path diagnostic.

# M942 bagless outplay value diagnostic

Both frozen arms completed all 100 NWL23 Greedy self-play seeds (9421001–9421100), under identical one-core diagnostic settings. The paired cohort contained **38** reachable bagless states with at least one immediate outplay.

## Integrity result

- Legal root actions checked: **20,688**.
- Immediate outplay candidates: **310**; treatment equaled root score plus exact WESPA terminal rack settlement in **310/310**.
- Non-outplay candidates: **20,378**; treatment/control values were unchanged in **20378/20378**.
- State IDs, legal action IDs, candidate classifications, and move scores matched. Integrity gate passed.

## Move-selection diagnostic

Both arms chose an immediate outplay in **76.3%** of states (29/38). The selected action was identical in all **38/38** paired states. Paired seed-cluster change in outplay-choice rate was **0.0%** (95% t interval [0.0%, 0.0%], 35 contributing game seeds).

The exact terminal correction changed the intended values without changing the selected move in this fresh, Greedy-self-play stratum. This does not show that the correction is strategically irrelevant outside this stratum or under stronger play.

## Runtime and scope

Descriptive total diagnostic wall ratio (treatment/control) was **1.0014**: 144.07s vs 144.27s. This includes deterministic Python game generation and is not production search latency or a per-game thinking-time estimate.

No match-strength conclusion, default change, champion promotion, or performance claim is authorized. A separate matched-game comparison would be required to establish competitive effect. Raw arm outputs, source freeze, analysis input lock, and hashes are preserved in this directory.
