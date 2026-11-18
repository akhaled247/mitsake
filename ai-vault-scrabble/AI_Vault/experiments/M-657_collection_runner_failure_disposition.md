# M657 collection runner failure and disposition

**Date:** 2026-11-15  
**Primary family:** Evaluation/value models was preregistered, but the substantive model mechanism was never evaluated. This is infrastructure-only and does not alter the substantive-family streak.  
**Disposition:** Invalid collection attempt; close M657 without data or model inference.

## Observation

The first `collect` attempt invoked Macondo with no command-line arguments, piped `autoplay ...` and `quit` into stdin, and treated exit code 0 as a successful split. In Macondo v0.13.8, no-argument startup enters `ShellController.Loop`, which reads commands through `readline`. With the pipe closed after `communicate`, the process received EOF, exited normally, and never executed autoplay.

The preserved raw stdout logs in `M-657_data/{training,validation,test}/macondo.stdout.log` contain the shell prompt and graceful shutdown but no `Starting N games` acknowledgment. None of the six expected per-game/per-turn CSV files exists. The original `collection_result.json` records return code 0 and incorrectly labels each run complete. Its content is preserved unchanged as the failed attempt artifact.

Therefore, no Macondo game started, no game ID or label was generated/read, and no model was trained. This failure says nothing about the transformer hypothesis. The registered procedure retires the full seed block after any collection attempt, so seeds **20271228-20273227 remain retired** even though no game consumed one. Do not rerun or reassign them.

## Cause and correction

The source in `.tools/macondo-src/cmd/shell/main.go` confirms that nonempty command-line arguments are joined and dispatched through `ShellController.Execute`; only an empty argument list enters the readline loop. The runner now passes the autoplay command as a Macondo one-shot argument. The output validator rejects success unless all of these hold:

- stdout contains Macondo's `Starting N games` acknowledgment;
- both game and turn CSV files exist and parse;
- the game log contains exactly the requested number of unique IDs;
- the observed game ID set exactly matches the preregistered seed-derived IDs;
- the turn log is nonempty and has the expected columns, with no unexpected game IDs.

The existing `collection_result.json` also makes both `prepare` and `collect` refuse this workspace, preventing accidental reuse of the retired block even if someone regenerates a source freeze.

Regression tests cover the false-success transcript and a mismatched game seed. A safe `macondo.exe help` one-shot invocation confirmed argv command dispatch without starting a game. No actual autoplay was run after the failed attempt because the seed block is retired.

## Verification and limits

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_m657_dataset.py -q
```

Result: **6 passed**. This validates parsing, fail-closed collection-output checks, retired-workspace refusal, and existing synthetic replay/analysis fixtures. The corrected full autoplay pipeline remains unverified against a fresh seed block; any future use requires fresh preregistration and seeds, a precollection freeze, and the same fail-closed validation.

Corrected collector source SHA-256 at disposition: `7a0fe5ace1a82ad92d37ec3c7e896e817e735f86e9a07aafc2aaf8977aa00b03`.

## Preserved artifacts and next action

- Original attempt stdout and `M-657_data/collection_result.json` are retained unchanged.
- Original implementation freeze and preregistration amendments remain historical records of the attempted implementation.
- Corrected source and regression tests: `mitsake/scripts/m657_dataset.py`, `mitsake/tests/test_m657_dataset.py`.
- Seed reservation and retirement recorded in `docs/plan/benchmark-seeds.md`.
- Registry and routing updated; M657 is closed as infrastructure-invalid, not as a negative model result.
- The M655 Compute family streak remains 2. Before the next substantive experiment, compare at least three hypotheses from distinct families under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`; then preregister and reserve fresh seeds if required.

No default, champion, EX-182, benchmark criterion, or ladder state changed. No Macondo source, model weights, or data were copied into Mitsake.
