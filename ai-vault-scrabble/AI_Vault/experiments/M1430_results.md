# M1430 results — pre-endgame bingo-afterstate terminal screen

**Disposition: CLOSED / REGISTERED SCREEN FAILED / NO ENGINE CHANGE.** The 12-root activation preflight changed 2 actions. The 80 fresh paired local self-play roots changed 19 actions (23.8%). All root actions were locked before terminal outcomes were evaluated; all paired branches completed legally and terminally. Main seeds 143000001–143000080 were not match seeds and were not entered in the match registry.

The candidate branch scored **40–1–39 W-D-L** against baseline **41–0–39**, with paired match-point delta **−0.00625/root** (95% root-seed bootstrap CI **[−0.0375,+0.01875]**) and mean spread delta **−2.1**. It failed three registered advancement criteria: match-point point estimate, interval, and spread. No serious-opponent or champion inference is permitted.

Among the 19 changed roots, outcome transitions were 10 W→W, 7 L→L, 1 W→L, and 1 L→D; mean spread delta was **−8.84**. Candidate actions had mean static-equity delta **+3.84** against the production choice, so the static-equity floor did not protect game results.

The W→L case (seed 143000031) is diagnostic, not a revised criterion. Search chose `15H EYRIE 30`; the proxy chose `F4 YEH 18`, with estimated after-refill seven-letter anagram probabilities 0.406 vs 0.609 and static-equity delta +0.219. Under the paired continuation, baseline finished +41 while the candidate lost by 108. The candidate branch ended after an opponent 86-point bingo; the baseline branch gave Search a reply before termination. This exposes a missing tempo/opponent-reply term in the proxy. The route is closed; do not tune the bingo probability threshold or promote this policy.

Artifacts: `M1430_preendgame_bingo_afterstate_preregistration.md`, `M1430_smoke.json`, `M1430_preflight.json`, `M1430_actions_locked.json`, `M1430_progress.jsonl`, `M1430_results.json`; runner `mitsake/scripts/m1430_bingo_afterstate_terminal_screen.py`.
