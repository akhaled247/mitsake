# M770 integrity-stop checkpoint

## Authority and current mission

The active owner directive is `docs/plan/mitsake-integration-efficiency-mission.md`, with `docs/spec/RESEARCH-DIVERSITY-POLICY.md` loaded as requested. The current worktree contains extensive pre-existing research changes; preserve them. Do not commit, push, reset, or clean. Champion and production defaults remain unchanged.

## Current empirical baseline

M752 is still opt-in. M755's four exploratory SIMMING clusters had mean spread +35.1 with a wide 95% cluster interval [-63.3,+133.5], and large observed CPU/wall margins; this is not confirmed strength superiority. M756 did not support uniform-32. M757's two-cluster paired allocation signal was underpowered. M759/M760 showed mixed, inconclusive paired-allocation strength and higher M760 cost. M761-M764 did not establish a stable paired-allocation efficiency gain. M766 found no costly-survivor concentration mechanism. M767 persistent workers reduced local geometric wall 3.3% and CPU 4.6%, missing its preregistered practical gate. See the individual dispositions and gap matrix.

## M770 result

M770 preregistered a fresh 32-cluster seat-swapped M752-package confirmation, with at least 28 integrity-valid clusters required and no retries/replacements. Seeds 20297272-20297297 completed with integrity. Seed 20297298 failed the frozen Macondo helper CPU coverage check: 23 Macondo helper calls were present in turn telemetry, 22 helper processes were observed, and CPU coverage was invalid. The serial driver exited 1 as required. Seeds 20297299-20297303 were not invoked. The full reserved block 20297272-20297303 is retired.

No M770 outcomes were opened or analyzed; the frozen aggregator was not run. The experiment is a process-measurement feasibility failure, with fewer than the required 28 valid clusters. There is no M770 strength or efficiency conclusion. Preserve all raw data. See `experiments/M-770_disposition.md`.

Post-stop hash audit matched 158/159 frozen inputs. The only mismatch is the benchmark seed ledger, intentionally amended after collection stopped to record retirement; frozen experiment sources and binaries match.

## Next action

Preregister and run a controlled process-census experiment to test whether the 10 ms `psutil` process-tree polling in `mitsake/scripts/m770_run_cluster.py` can miss short-lived Macondo helper processes. Compare observed PIDs and CPU accounting with an independent Windows process-creation/completion census under varied child lifetimes. Do not edit M770's frozen files or reuse its seed block. First establish the census mechanism and acceptance threshold; only then propose a fresh independent strength confirmation.

## Exact recovery checks

```powershell
cd C:\GitHub\scrabble
Get-Content ai-vault-scrabble\AI_Vault\experiments\M-770_collection_progress.jsonl
Get-Content ai-vault-scrabble\AI_Vault\experiments\M-770_data\20297298\process_record.json
```

Do not run `scripts/m770_aggregate.py`; the minimum sample was not reached and outcomes are sealed to this failed confirmation.
