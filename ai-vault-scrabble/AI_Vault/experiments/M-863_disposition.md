# M863 disposition: stopped before confirmation runner

**Outcome: no algorithm result.** The confirmation runner was not invoked; no registered confirmation labels were consumed. M863 did not test or adjudicate the independent-evaluation hypothesis.

## Execution record

- v01 freeze stopped during checksum audit because one source hash had a transcription error. No tests or runner ran.
- v02 repeated the pre-execution stop with a second transcription error in the same digest. No tests or runner ran.
- Amendments 01-02 preserve both failures. v03 checksum validation succeeded for all five frozen inputs.
- Under v03, focused tests returned 2 passed / 1 failed in 1.143 seconds. The failing assertion exposed a test helper reporting 80 control calls instead of the registered 240 (40 per policy x 3 policies x 2 roots). The code's control sampling loop requests the registered observations, but the frozen independent work-count check did not count all policy samples. Since v03 was declared the final source attempt, do not edit, rerun, or execute the M863 runner.
- The frozen primary outcome file was never created. Confirmation labels 8630129-8630640 are retired unused; development labels 8630001-8630128 also remain unused.

## Classification

This is a Tier-1 verification/protocol failure, not a falsification or pass of the algorithmic hypothesis. The primary family was Evaluation. The hypothesis remains unresolved; M827/M828 cross-fit-control-variate negative evidence remains relevant but does not adjudicate M863's distinct freeze-then-evaluate mechanism. No Scrabble transfer, strength evidence, champion change, or production change.

## Continuation

Start M864 with a new three-family slate under the current `RESEARCH-DIVERSITY-POLICY.md`. Do not repair or replay M863, reuse its labels, or treat its test output as outcome evidence. Keep M794 as the latest valid competitive screen and retain `champion-guarded-legacy-depth1`.
