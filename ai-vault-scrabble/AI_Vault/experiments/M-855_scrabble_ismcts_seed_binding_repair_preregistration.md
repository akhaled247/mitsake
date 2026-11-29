# M855 preregistration: seed-bound capture protocol repair

**Status:** preregistered before implementation. **Primary family:** Search structure and endgame solving. **Diversity exception:** correctness/protocol repair needed to finish M853's registered local merge-feasibility diagnostic. M853 had no comparative outcomes; M854's captured positions used retired seeds and are quarantined. This registration changes no hypothesis, root eligibility, world count, gate, or resource cap; it fixes seed/reservation binding and uses a new local frame.

## Hypothesis and retained protocol

Retain M853's hypothesis: different hidden opponent-rack/bag determinizations can reach the same future observable own decision state during short legal Scrabble rollouts, allowing shared information-set statistics without merging incompatible legal action support.

Retain exactly 8 roots, 16 worlds/root, first eligible state per local Greedy-vs-Greedy game, live at ply >=4, bag size 8-35, both racks full, >=12 legal root plays, unchanged Greedy root/opponent policy, one opponent reply and one own future decision, full legal action support, 4/8 repeated-key gate, and 600/570/300-second caps.

Use fresh local seeds **8550101-8550132**, each once. The worker must accept the reservation file and experiment ID on the command line, read the reservation, and assert that the active first/last seed exactly match it **before loading the lexicon or constructing any game**. The supervisor must derive its command arguments from that same frozen reservation. A seed-binding test must monkeypatch/count `Game.new` and prove mismatch rejects before any call. No compile/help/preflight step may create a game.

## Integrity and stop rules

Freeze corrected worker/supervisor/test source, reservation, local lexicon, and commands before capture. Audit all source hashes. Capture and freeze the complete root cohort before deterministic hidden-world sampling. Any seed mismatch, retired-seed invocation, duplicate seed, eligibility defect, source/cohort mismatch, invalid state, tile conservation error, illegal transition, key/action-support mismatch, or timeout stops and quarantines the run. No retries or replacement cohorts; preserve partial artifacts.

Capture hard cap 600s (worker stop 570s); rollout parent cap 300s. All 8 roots and 16 worlds/root must pass integrity. Mechanism gate remains at least 4/8 roots with a second own-decision observable key reached by two or more distinct opponent racks and identical complete legal action support. No outcome-driven filter changes.

## Interpretation

Local feasibility only. A pass would show repeated observable information states occur in this sample; it would not show stronger root choices, speed, or competitive strength. M794 remains the latest valid competitive screen. No official seeds, Macondo, cloud NWL23, production defaults, champion, or promotion changes. Keep M796 host and M815 rights boundaries.

External rationale remains the information-set statistics aggregation of Cowling et al. (2012) and the determinization strategy-fusion analysis of Long et al. (2010). No source code is copied. See M850 slate for source details.
