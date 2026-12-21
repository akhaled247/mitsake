# M1094 Quackle Toronto competitive panel

Preregistered 2026-12-14 after M1093 completed the required replay and equal cumulative-clock feasibility gates. This is a small exploratory competitive panel, not a champion-promotion court.

## Arms and resources

- Mitsake current champion profile, four workers.
- Quackle Toronto from source pin `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, `ComputerParameters{2,false}`, one thread.
- English NWL23 generated locally from the authorized repository source; no lexicon upload. Same rule set and local host. The thread-count difference is explicit; compare under equal cumulative decision wall, not equal compute.
- Frozen Quackle adapter SHA-256 `B202DDA4E8D72150AD1E7A81DD7CA1907EBFA85810F1EDC6F9EB08294DFC5DC4`; runner SHA-256 `A857F3C9C9F0C7472224B3A328EF60771B7ACB933269C66074242BDC4B7CFA85`; binary SHA-256 `3133AE1BDEC87E74FB301E214D20ED2566B2F8F1D84672DE4CAF5674D44CE735`.

## Design and primary analysis

- Fresh seed clusters **20301805–20301824** (20 clusters; 40 games). Each seed is used once per seat assignment, with Mitsake seats 0 and 1.
- Primary outcome: per-game match points for Mitsake (win 1, draw 0.5, loss 0), summarized as a rate. Report wins/draws/losses and a two-sided 95% percentile cluster-bootstrap interval, resampling the 20 paired seed clusters 10,000 times with bootstrap RNG seed 1094. The two games in a cluster stay together in every resample.
- Supporting outcome: mean final spread. No alternate primary, interim analysis, outcome-based stopping, tuning, replacement seed, or promotion.
- Clock: each side gets 60,000 ms cumulative `Game::haveComputerPlay` wall per game. Full adapter/IPC wall is charged. The 2,000 ms cooperative dispatch is not a hard per-turn cap. A side exceeding 60,000 ms forfeits; any forfeit or integrity failure invalidates inference for the planned panel.
- Every game must have a zero child return code, terminal state, complete actor-only public decision views, replay-legal moves, board/actor/score/bag continuity, privacy audit, and both clocks within cap. Progress and raw outputs are durable per game and cluster.
- Consume the seed block only after all 40 games, all audits, and the final paired summary succeed. Otherwise retain the entire block as `INVOKED_RETIRED`. No retries or replacement seeds.

## Invocation

After verifying output paths are absent and the seed row is `INVOKED_RETIRED`, run `.tools/quackle-35e11bb/m1094_runner.py --panel 20301805 20 M1094_panel`. The runner writes per-game stdout/stderr/process/trace files, one durable JSONL cluster-progress row per complete pair, then the frozen summary. Do not run another feasibility-only pair. Keep M627 history and M1038 hold unchanged.
