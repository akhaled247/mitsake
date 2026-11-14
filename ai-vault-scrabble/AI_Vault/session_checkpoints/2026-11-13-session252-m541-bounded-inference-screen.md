# Session 252 - M541 bounded inference screen

## State

M539 established exact history reconstruction and a small opened-state posterior signal but exceeded its 3s decision context. M540 source inspection found Macondo v0.13.9 passes `context.Background()` to leaf-budgeted inference. An isolated one-line parent-context change confirmed cancellation propagation. M541 tested that variant on the same five opened fixtures at budget10/cap3s.

M541: all 5 exact parity and inference gates passed, no process timeout; only 1/5 calls met the preregistered <=3.5s process-wall gate. Inference used 4-7/10 mini-sims; positive true-leave LiftBits in 2/5. Gate failed feasibility. Same opened states are discovery only. All freeze hashes pass. Production/default/champion/EX-182 unchanged. No seeds used; next competitive seed 20269698.

## Next action: M542 fresh cohort

Register a distinct fresh-history collection beginning at 20269698 before running. Use the existing Macondo v0.13.9 SIMMING_BOT public-state panel harness, freeze exact opponent/runtime/search settings and a bounded game count, preserve complete turn JSONL with public boards and search racks, and do not inspect candidate outcomes during collection. Then select fresh post-opponent-turn states by preregistered rules and reconstruct GCG histories with exact parity. Only after a valid fresh cohort exists, register an adaptive inference experiment with a strict decision/process deadline. Keep M530/M538/M539/M541 opened states as discovery data. No promotion or default changes without official ladder evidence.
