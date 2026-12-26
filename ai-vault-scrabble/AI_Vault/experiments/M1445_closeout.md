# M1445 closeout: MAGPIE RLAMC activation screen

**CLOSED / ACTIVATION GATE FAILED.** The pinned MAGPIE v0.2.0 `rsimulate` profile changed many choices, but breached the prospectively registered two-second per-call wall ceiling and had extremely low completed support. Do not advance this exact profile to terminal-value or external-game testing.

On 12 distinct public bag-4-to-7 roots selected by the registered hash rule from M1089's completed public decision log, control `simulate` and candidate `rsimulate` used the same seven plies, 1.2-second engine limit, four workers, public state and per-root seed. All 24 calls returned legal choices and positive iteration counts; RLAMC changed 10/12 choices. Every call reported the expected time-limit status. Control median/p95/max wall was 1,417/1,627/1,627 ms, with median/minimum 24,784/12,144 iterations. RLAMC median/p95/max wall was 1,472/4,108/4,108 ms, with median/minimum only 130/14 iterations. Its changed choices therefore do not establish reliable value, and the maximum exceeded the preregistered 2,000 ms ceiling.

The gate failed exactly as registered. No setting or threshold was retuned, no outcome fields were used, and no terminal-value or game comparison was run. This is a feasibility result on a historical development cohort, not a strength claim about MAGPIE or Mitsake. The local official binary/data are pinned in `M1445_results.json`; NWL23 remained local.

The initial filter failure and two startup-handshake attempts are preserved. The parser correction did not alter selection or decision criteria. A one-time NWL23 rack-table build required a longer setup allowance; setup was outside all choice timing.

Artifacts: `M1445_magpie_rlamc_activation_preregistration.md`, amendments 01–03, `M1445_attempt01_preflight.json`, `M1445_attempt01.stdout.log`, `M1445_attempt02_startup.log`, `M1445_results.json`, `M1445_main.stdout.log`, and `mitsake/scripts/m1445_magpie_rlamc_activation_screen.py`.
