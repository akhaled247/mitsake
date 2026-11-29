# M854 preregistration: M853 capture predicate correctness repair

**Status:** preregistered before the code correction and new data. **Primary family:** Search structure and endgame solving. **Diversity exception:** same-family correctness repair permitted to finish the M853 protocol; M853 had no outcome data because its capture predicate compared side-to-move player ID to a ply threshold. This registration corrects only that implementation defect, keeps M853 hypothesis/cohort filters/rollout/gates/resources unchanged, and uses a fresh local seed block. See `M-853_results.md` and `M-853_results.json`.

## Hypothesis and unchanged protocol

Retain M853's hypothesis: distinct hidden opponent-rack/bag splits can reach the same observable own decision state in short legal Scrabble rollouts, allowing information-set shared statistics without merging incompatible legal action support.

Use exactly M853's eligibility filters, eight-root cohort, 16 worlds/root, Greedy root and opponent policies, state/key checks, 4/8 merge feasibility gate, and local-only status. The sole implementation correction is to interpret ?turn >=4? as `ply >= 4`, using the loop ply index. Do not broaden or change other filters after viewing capture behavior.

Fresh local seeds: **8540101-8540132**, each at most once. Capture first eligible state per distinct Greedy-vs-Greedy game. Retire unused seeds with this registration; no replacement frame.

## Resource and integrity rules

Preserve M853's hard caps: capture parent 600s / worker 570s; rollout parent 300s; 8 roots; 16 hidden splits/root. Use local NWL23 only. Source/lexicon/state hashes and exact commands must freeze before capture. Freeze complete cohort and independently verify tile conservation, public unseen counts, state hashes and deterministic round-trip before world sampling.

Any capture defect, integrity mismatch, timeout, illegal transition, key/action-support mismatch or hidden-information leak stops the run. Preserve all artifacts; do not retry or tune. If fewer than eight eligible roots result after the fresh block, retire the block and stop without rollout. Registered merge gate remains >=4/8 roots with repeated observable key reached by >=2 distinct hidden opponent racks and identical legal action support.

## Interpretation

This is a correctness repair and local feasibility diagnostic only. A pass demonstrates repeated observable information states in the sampled rollouts, not better play, cost efficiency, or competitive strength. No official seed, Macondo, cloud NWL23 processing, production-default or champion change, or promotion is authorized. M794 remains the latest valid competitive result; M796 host and M815 cloud-rights boundaries remain.
