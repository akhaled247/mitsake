# M779 disposition: collector startup integrity failure

**Status:** stopped before any panel process/game. No strength inference and no aggregate.

## Frozen claim and stop

M779 compared the M752 spread objective with the newly supported empirical W/D/L objective under parallel legacy-fixed rollouts. Its corrected 177-entry source freeze passed, and the seedless native-extension loader smoke passed. The collection runner attempted seed 20297364, but the cluster runner exited with code 2 before creating the seed's artifact directory or either arm directory. The registered first-integrity-stop rule retires the entire seed block 20297364-20297391. No panel, turn trace, helper trace, or game was produced; no outcome file was opened and no aggregate was run.

## Cause and limits

Static audit identified the startup error: `m779_run_all.py` pointed to `m777_run_cluster.py` instead of its matching M779 runner. That runner's frozen seed range ended at 20297363, so it rejected 20297364 with argparse exit code 2 before creating the M779 cluster directory. The captured stderr was not persisted, which initially obscured this source-level cause. No treatment or control panel began, so this does not test the utility or imply anything about playing strength.

This was a collector routing defect. Preserve the source files, source freeze, progress record, and empty data directory. Do not retry any M779 seed, modify the frozen scripts, create an aggregate, or use prior M777 control data.

## Seed and promotion disposition

- Seed 20297364 was dispatched once to the cluster runner but no game process started; 20297365-20297391 were not dispatched.
- Retire 20297364-20297391 under the frozen first-failure rule.
- Next fresh official seed: 20297392.
- No M779 strength or efficiency conclusion; no production default, champion, or promotion change.

## Follow-up

Before another strength panel, require a new collector's seedless preflight to assert the exact experiment-specific runner path, expected seed membership, Macondo binary/helper paths, reservation, and native-extension resolution. Persist child stdout/stderr and exact argv/cwd digests even on startup errors. M780 implements these safeguards. The empirical W/D/L objective remains untested against Macondo in the parallel M752 package.
