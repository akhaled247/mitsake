# M816 disposition: bagless endgame reference diagnostic

**Outcome:** the registered directional alignment prediction was observed, but the result is small, local, and non-inferential. No candidate promotion or general-strength claim.

## Integrity and findings

- The frozen procedure captured eight fresh local bagless states in the 7-10 combined-rack-tile band from seeds 8160102-8160110 (two of ten attempted games had no eligible capture). Positions, result rows, source freeze, and direct Macondo helper traces are recorded in `external_runs/M816/`; M816 source-freeze hashes reverified after collection.
- All 8/8 default and treatment moves and all 8/8 Macondo moves applied legally and preserved tile invariants. Macondo returned successfully on every state, with no timeout. The positions' complete racks and empty bag imply `unseen <= 7`, so pinned Macondo v0.13.9 `SIMMING_BOT` used its source-defined endgame branch; this is a search-policy reference, not a proof of exact optimality.
- Action agreement with Macondo was 6/8 for M808/M809 bagless horizon treatment and 4/8 for default control: a descriptive +2-state difference. The treatment had zero fallback calls and completed depths `[6,4,5,5,6,6,4,6]`.
- Treatment was expensive in this local single-worker Mitsake configuration: mean decision wall 3,954 ms (median 4,325 ms; maximum 6,060 ms) and mean process CPU 3,848 ms, versus control 160 ms mean wall / 152 ms CPU. The treatment's mean wall was about 24.7x control on these endgame positions.
- Macondo helper wall averaged 958 ms (median 239 ms), but its CPU averaged 9,945 ms with a 72,953 ms maximum. The host exposed 16 logical CPUs; pinned Macondo source defaults endgame threads to `runtime.NumCPU()`. This is not a compute-matched comparison: Mitsake's route was single-worker while Macondo used up to 16 workers. The apparent wall advantage of Macondo cannot be attributed to a more efficient serial algorithm.

## Interpretation

The alignment result weakly supports deeper common-horizon continuations as a useful endgame decision mechanism. Eight states do not establish a reliable effect, and exact move agreement does not measure score regret. The 6-second serial implementation is too costly to adopt on the basis of this evidence; it increases decision work substantially over the local default. The most actionable new bottleneck is that M808's common-horizon root continuation is serial while Macondo's endgame solver uses multicore parallel search. A parallel implementation must preserve the same common-depth action/value and interruption behavior while reporting both wall time and CPU. No benchmark seed, Macondo cloud process, external data transfer, or full game was used.

## Reproduction and next step

Run the registered local diagnostic with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m816_bagless_endgame_oracle_diagnostic.py --preflight`, then without `--preflight`. Input/output hashes and host details are in `external_runs/M816/m816_artifact_manifest.json`.

Next: preregister a default-off parallel root-continuation feasibility experiment against the serial M808 implementation. Reuse M816 only as a development/performance fixture, require exact serial/parallel action and completed-depth parity, measure CPU overhead as well as wall speed, and do not present it as competitive strength evidence. The unresolved NASPA cloud scope remains unchanged; keep NWL23 local and official seed 20297485 unreserved. Champion/defaults unchanged.
