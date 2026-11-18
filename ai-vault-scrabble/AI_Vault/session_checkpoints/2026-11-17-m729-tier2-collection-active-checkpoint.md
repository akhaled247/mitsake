# 2026-11-17 checkpoint: M729 target collection active

## Verified before collection

- Tier 1: 40 focused tests passed; supervisor/collector scripts compiled; EX043 and supervisor CLI help passed.
- Windows PID liveness correction and the collector provenance correction are preserved by append-only amendments. Original M728 repair freeze and M729 source freeze/reservation artifacts are unchanged.
- Tier 2: 20 fresh local positions ? 4 arms = 80/80 legal actions, zero decisions over 6,000ms, treatment median full-trial throughput ratios 1.0/1.0/1.0, runtime 111.378s. Artifact: `experiments/M-729_tier2_runtime.json`.
- M729 implementation freeze SHA-256 `87957eda2cd5c7c5aa30e3cfa7ae5ea6a439152d61074ab812bb042195dee220`; base seed reservation SHA-256 `550cbbd2c9f77d2ed427740570498cde863b9cd01edc437d0b1e8fbcec179207`. The 30 HASTY and 30 SIMMING seeds were reserved after gates.
- First collector invocation failed in preflight before manifest creation because it compared canonical freeze hash to file-byte hash. No Macondo child launched and no target seed was used. Corrected canonical-chain checks are frozen in `M-729_implementation_freeze_amendment01.json`, with linked seed-retention amendment `M-729_seed_reservation_amendment01.json`; the original freeze/reservation remain intact. Focused chain/collector tests pass.
- Analysis script `mitsake/scripts/m729_analyze.py` is frozen by `experiments/M-729_analysis_freeze.json` (base SHA-256 `0cdfdaed27e2300a84eb31b5586ad4bac8ed841d9c5b29e7ed0484ed01e6bb06`) and schema amendments 01-03; latest script SHA-256 `268b0c59be1ab462fe5ec1b2d7ad0a60a4cc1c1d9b6e8e9c44c91099ec7518b7`; Analysis amendments 04-08 add synthetic schema/bootstrap checks, diagnostics-only labeling, truthful log-visibility disclosure, score/arm integrity, and preregistered cost/latency reporting. They do not change the paired spread estimand or thresholds. Amendment 01 records visible control-log spreads during monitoring and confirms no metric/threshold changes. Amendments 02-03 correct report-field assumptions from static source inspection; no outcome contrasts were used. Run only this latest frozen script after collection completes.

## Live collection state

One-shot command: `mitsake/.venv/Scripts/python.exe scripts/m729_collect.py` (run from `C:/GitHub/scrabble/mitsake`). Unified exec session ID at this point: 36826. Do not launch it again. The durable outer manifest is `experiments/M-729_collection_manifest.json`; per-arm panel logs are under `experiments/bench-external/`, worker state under `experiments/worker-state/`.

Latest observed manifest: status RUNNING; HASTY max-score COMPLETE with 30 games; HASTY shared-T4 RUNNING; six remaining arms NOT_STARTED. The collector itself enforces a 7,200-second wall cap, writes atomic state, and stops on any failure. Continue polling the active process and inspect manifest/logs only for liveness/integrity. Never restart or replace seeds.

## After collector exits

1. Record terminal process exit and manifest status. If incomplete, reconcile with `scripts/m729_reconcile.py`; preserve all outputs and do not relaunch.
2. If complete, verify all eight arm states/log hashes and run the frozen one-shot scorer: `mitsake/.venv/Scripts/python.exe scripts/m729_analyze.py`. It requires 30 paired games per profile, exact seeds, pinned runtime, matched seat schedule, complete terminal games, and recorded artifact digests.
3. Write M729 disposition, update registry/session log/todo/current routing, retire the full seed blocks, and select the next primary family different from Opponent action/reply. No champion/default/EX-182 promotion is authorized.

No playing-strength conclusion is available yet.
