# M724 disposition: paired successive halving for root moves

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 1). **Disposition:** STOP_AT_SEEDFREE_INTEGRITY_GATE. The move-selection hypothesis remains untested.

## Completed

- Corrected a preregistration arithmetic error before native evaluation: 192 treatment discovery + 192 control discovery + 256 paired validation = **640 calls/root**, not 448. Amendment 01 preserves the design and metric.
- Pure helpers passed: M722 inherited budget tests 10/10, M723 inherited canonical-support tests 4/4, M724 schedule tests 3/3, and M724 top-12 integrity tests 2/2.
- First fixture frame 7240001-7240020 stopped at an implementation integrity check before native value calls: a full-legal ranking request did not guarantee the same order as a top-12 request. Amendment 02 corrected the implementation to validate legal-set equality and top-12 legality without imposing full-list order, then retired that frame.
- The one allowed fresh fixture frame 7240101-7240120 also stopped before native values. Python/Rust legal sets were equal and the returned candidate list was unique and legal, but it contained fewer than the required 12 actions (`top12_size_is_12: false`). The generic frozen probe artifact is `M-724_runtime_probe_attempt02.json` (SHA-256 `67ac316d19bd5ac9be06bb499471517afe0bd04b743e1557fbe1802a11534f3b`). The worker error and integrity subconditions are recorded in `M-724_runtime_failure_detail_attempt02.json`.

The preregistered amendment explicitly requires stopping if this replacement fixture fails any gate. Therefore do not run further fixtures, reserve target seeds, or change the candidate pool/eligibility. Both fixture frames are retired. Target frame 7240201-7240500 remains untouched and unreserved. No native depth-2 values, selected actions, statistical comparison, competitive games, strength evidence, or promotion evidence exist.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.venv\Scripts\python.exe scripts\m724_tier1.py
.venv\Scripts\python.exe scripts\m724_runtime_probe.py
```

The successful Tier1 artifact is `M-724_tier1_validation.json` (hash is recorded there). The first pre-amendment Tier1 artifact is preserved as `M-724_tier1_validation_attempt01.json`; the failed first probe is preserved as `M-724_runtime_probe_attempt01.json`. M724 helper and runner files remain as unverified research code. No production/default/champion/EX-182 changes.
