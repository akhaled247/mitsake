# M1288 closeout: registered cohort infeasible

M1288 did not run its value screen. After excluding the 28 clusters used by M1286 and M1287, the preregistered M1284 control data contain eight eligible win clusters and four eligible loss clusters. M1288 requires six of each. The shortfall makes its fixed 12-cluster cohort infeasible; changing the balance after observing availability would change the registered design.

The implementation-only smoke used excluded cluster 20302871. Python and Rust returned the same six candidate roots. The native release build succeeded; focused Python and Rust checks passed (8 and 1 tests). After installing missing packages into the local venv, the full suite completed: 2,025 passed, 11 skipped, 13 failed. Failures concerned unavailable Macondo, stale installed CLI/extension paths, and existing seed registry expectations. No baseline replay was obtained, so the full-suite baseline exception is not claimed. M1289 separately evaluated the candidate and failed its value gate; its implementation was reverted.

The engine change was reverted after the M1289 proxy gate failed. Any future late root admission mechanism requires a materially different, prospectively registered hypothesis and a serious-opponent panel before any default change.

Evidence: `M1288_late_score_root_replacement_preflight.json`; protocol: `M1288_late_score_root_replacement_screen_preregistration.md`.
