# M810 disposition: opt-in route reaches the Macondo panel

**Outcome:** panel-entrypoint integration passed. **Competitive status:** no match ran; no seeds were reserved or consumed. **Promotion:** none; production defaults remain unchanged.

## Results

- Added default-off `--search-bagless-horizon-endgame` to `ex043_macondo_panel.py`.
- Threaded the option through the panel call, `play_search_vs_macondo`, `_search_agent`, and the existing `SearchAgent` guard.
- Added `search_bagless_horizon_endgame` to panel JSON for explicit arm identification.
- Focused harness tests passed: 6 selected tests from `tests/test_bench_external.py`. They exercise CLI visibility, panel forwarding/reporting for both default-off and explicit opt-in, match-to-agent forwarding, and constructor activation under the registered Rust/depth-2/12-candidate/6s/equity-score-union configuration.
- M808/M809 focused suite passed: `tests/test_m808_bagless_horizon_agent.py` — 7 passed.
- A mocked panel integration test intercepted the game function; it did not invoke Macondo or play a game. No official or local competitive seed was consumed.

## Execution-host reconnaissance

The Colab bridge's read-only authentication/session diagnostic passed. A short requested-T4 smoke run observed `Tesla T4, 15360 MiB, driver 580.82.07`; the plugin confirmed runtime cleanup. Its notebook is `AI_Vault/external_runs/colab-smoke/codex-1795322044-03d4b7-log.ipynb`. This proves one successful GPU allocation only; no CPU model, stable assignment, engine build, or competitive readiness was established. No Mitsake source, Macondo asset, or NWL23 data was uploaded.

The repository's NWL23 attribution restricts the local export to engine-development use and notes NASPA licensing for tournament use. NASPA's public licensing pages describe community/developer categories and direct developers to contact NASPA for details; the public pages do not resolve whether this project's licence covers ephemeral Colab processing. Resolve the existing licence scope before sending NWL23 or derived Macondo lexicon assets to the cloud. Sources: https://www.scrabbleplayers.org/wiki/index.php?title=Licensing and https://www.scrabbleplayers.org/wiki/index.php?title=NWL2023.

## Reproduction

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' -m pytest tests/test_bench_external.py -k 'bagless or ex043_cli_accepts_adaptive_late_depth or macondo_match_adaptive_late_depth' -q
& '.venv/Scripts/python.exe' -m pytest tests/test_m808_bagless_horizon_agent.py -q
```

## Continuation

The candidate can now be selected through the authoritative panel command. Next establish a reproducible Linux build and panel-runtime path on an authorized host, including Macondo helper CPU/lifecycle telemetry and exact v0.13.9/data fingerprints. Do not reserve or invoke seed 20297485 until that preflight and the cloud-use rights check pass. The route remains opt-in; M794 is still the latest valid competitive screen and did not pass advancement.
