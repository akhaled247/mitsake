# M475: identical-state bounded-PVS solver replay

## Question and scope

M474 failed its whole-game additional exact-completion gate: the control path had six eligible decisions and six completions; treatment had one and one. Because root mode may change whole-game paths and therefore exposure, this result does not identify conditional solver efficiency. M475 replays every distinct exact-eligible state captured in M474 under both root modes on the *same reconstructed state*. This is a retrospective mechanism diagnostic only. Its states are development data; it cannot support competitive-strength claims or promotion.

## Hypothesis

Bounded root PVS (mode 13) increases the probability of completing exact minimax within a fixed time budget on identical eligible endgame states, relative to baseline mode 0, without changing a completed score or returning an illegal action.

## Frozen inputs and treatment

- Inputs are the M474 control and treatment JSONL traces, SHA-256 `1290ae1e922ec6d4190f729c295901baa7c903c29d97e7d73942ee282f13abf7` and `8d22e8989e34f9d9a79d086d0408877cf03de14888e049beb6d25a093d943a6b`.
- Eligible states have empty bag and combined rack sizes <=6. Duplicate state fingerprints are evaluated once.
- Reconstruct public states from the board, scores, acting rack, opponent rack size, and consecutive-zero history in the trace. With empty bag, unseen tiles determine the opponent rack.
- For each state, run bounded exact solve modes 0 and 13 at 100, 300, and 900 ms, in that order, from equivalent game snapshots; preserve the last completed root action.
- Script SHA-256: `195161a340ab25dc6b82cffa45d0b5390478651e0b00879c83b76773d4e307cc`.

## Measures and falsification

Primary diagnostic: paired completion difference (mode 13 minus mode 0) by identical state and budget, especially 900 ms. Secondary: reported and wall time, node counts, legal action validity, and score agreement when both modes complete.

The hypothesis is unsupported if mode 13 has no positive completion difference at 900 ms, or if any completed pair disagrees on exact score. Any illegal action or reconstruction invariant failure invalidates the run and requires diagnosis before interpretation. This small, retrospectively selected sample is descriptive; no p-value, broad generalization, new screen, confirmation, or strength claim will be made.

## Reproduction

From repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m475_identical_endgame_pvs_replay.py --panel-dir .\ai-vault-scrabble\AI_Vault\experiments\M-474-panel --output .\ai-vault-scrabble\AI_Vault\experiments\M-475_identical_endgame_pvs_replay.json --budgets-ms 100,300,900
```
