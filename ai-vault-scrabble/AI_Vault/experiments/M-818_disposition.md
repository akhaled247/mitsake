# M818 disposition: fresh runtime confirmation for parallel bagless search

**Status: wall-time gate failed; four-worker route is not a supported efficiency improvement.** This was a preregistered new-cohort diagnostic, not a playing-strength experiment.

## Integrity and result

The one-shot local capture found eight eligible legal positions on seeds `8180101-8180110` (seeds 8180102 and 8180107 did not produce eligible states). The frozen serial and four-worker M817 routes were each run once per state with the same 6,000 ms cap, candidate policy, and per-pair agent seed. Arms alternated order. There was no Macondo helper, match, external transfer, or official seed.

- Native fixed-depth action/value and deterministic interruption checks passed before collection; release build and all eight focused Python tests passed.
- All 16 selected moves applied legally and preserved tile invariants. Treatment/control actions matched 8/8. Same-budget completed depth matched 7/8; treatment reached depth six where control reached five on one position.
- Median paired wall ratio was **0.9926**, failing the preregistered <=0.75 gate. Maximum wall ratio was **1.2851**.
- Geometric mean process-CPU ratio was **1.0224**, passing the <=1.35 ceiling but showing no aggregate CPU reduction. Maximum CPU ratio was **1.2977**.

The M817 wall improvement did not generalize to this independent cohort. This closes the tested four-worker bagless PVS runtime package as a no-go for efficiency at these settings. Keep it default-off as a correctness-verified research stepping stone; do not retune using M816 or M818 states. The measured stratum is restricted to reachable bag-empty positions with 7-10 total rack tiles; no full-game or strength inference follows.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests\test_m808_bagless_horizon_agent.py -q
.\.venv\Scripts\python.exe scripts\m818_parallel_bagless_fresh_runtime_confirmation.py --preflight
.\.venv\Scripts\python.exe scripts\m818_parallel_bagless_fresh_runtime_confirmation.py
```

The one-shot runner refuses artifact overwrite. Source, position, result, progress, and hash-manifest files are in `external_runs/M818/`. M816/M817 data were not used as M818 positions.

## Decision

Close the four-worker bagless PVS efficiency route; preserve default `bagless_horizon_workers=1` and all champion settings. Next perform a preregistered, exploratory root-candidate support audit using the already recorded M816 decisions. Count whether pinned Macondo's selected action was in Mitsake's frozen top-12 support and rank it against wider existing candidate sets. This is a small development diagnosis only, with no new Macondo call and no inferential or strength claim. If support is adequate, route effort to evaluation/search valuation; if not, prioritize candidate coverage. A future competitive panel remains subject to the M796 host stop and M815 NWL23 cloud-rights boundary.
