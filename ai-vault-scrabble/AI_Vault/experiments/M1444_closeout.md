# M1444 closeout: shared-prefix harness smoke

**Correctness smoke passed; no strength inference.**

On fresh development seed 14449101 with two independently instantiated default SearchAgents, the shared-prefix harness replayed the same single Macondo HASTY-CGP decision into both identical states. All 23 shared plies matched; the arms had identical terminal scores (371–489) and end reason. The 11 shared Macondo calls accrued equal logical decision time to each arm (3,696.4 ms each).

The forced-divergence fixture replaced the right arm's first legal action at ply 0, then finished both branches independently (22 independently requested opponent decisions). The left branch scored 371–489 and the right 445–447. This exercises branch isolation and continuation; it is not a policy or strength comparison.

Host time is not a performance result: M1443 was concurrently active on the same machine during the smoke. M1444's goal was correctness, not timing. No production source/default, official seed, or match outcome was touched.

Attempts 01 and 02 stopped before producing any move because v0.13.8 lacked `winpct.csv` and v1.0.8's shell lacked the old `script` command. Attempt 03 used the existing v1.0.8 CGP helper and passed. Frozen v4 input hashes still match across 23 files. Evidence: `M1444_smoke.json`, `M1444_source_freeze_v4.json`, `M1444_attempt01_failure.md`, `M1444_attempt02_failure.md`, and the preregistration.

Next use requires a separately preregistered candidate comparison. Shared opponent calls must be charged to both arms, and strength/adoption still requires a fresh serious-opponent panel under the applicable clock.
