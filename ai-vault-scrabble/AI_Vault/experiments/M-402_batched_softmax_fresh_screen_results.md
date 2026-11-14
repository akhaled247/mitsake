# M-402 batched normalized rack posterior — screen ineligible for confirm

## Disposition

Both five-game panels on matched seeds `20267100-20267104` completed with no truncation. M-310 passed both: control 5/5, 59/59 unseen-multiset checks; treatment 5/5, 66/66 checks; zero exclusions and privacy violations in either arm.

The frozen advancement gates failed in two ways:

- Treatment mean spread was **-64.8** and score rate was 0.40. The registered non-crushing rule requires mean spread greater than -40 and score rate greater than 0.15; the spread condition failed.
- Weighted mean complete decision compute was **4,901 ms** for treatment versus **5,780 ms** for control, a **-15.2%** difference. The registered +/-5% compute-match gate failed. Treatment consumed 24.70 seconds of logged posterior time across 59 updates, with 3,776 particle proposals and seven fallbacks; it completed 41,808 full depth-2 trials versus 40,279 control trials.

Paired treatment-minus-control spreads were `[-145, +181, -141, +7, +52]`, mean **-9.2** points (paired t 95% interval **[-180.3, +161.9]**). With five games this is highly uncertain and does not support a strength conclusion. The treatment's W-D-L was 2-0-3 versus control 1-0-4. Deadline overruns were 26/66 treatment decisions and 27/59 control decisions. None of these exploratory outcomes overrides the failed preregistered gates.

## Interpretation

The batched treatment did not pass the fresh-screen advancement court, and the conditional 20-game confirm and hasty guardrail were not run. Seeds `20267105-20267129` are retired unused; no replacements. The screen does not falsify the M-314 held-out likelihood result or M-316 exact-output speedup. It does show that this integrated package, on this five-game sample, failed both the frozen absolute non-crushing gate and the whole-decision compute-matching gate. Do not tune the particle count, deadline, or advancement criteria on these seeds.

The measured compute mismatch is ineligible for interpreting the paired spread as an equal-compute strength comparison. Decision durations and panel telemetry are retained as diagnostic evidence only. Keep the model opt-in; no champion, production default, or EX-182 change.

## Reproduction and artifacts

The frozen treatment/control settings are in `M-402_implementation_freeze.json`; the serial panel commands used `ex043_macondo_panel.py`, seed base 20267100, five games, identical settings except opponent rack model (`uniform` versus `observed_play_softmax_posterior`). Both raw panels, public turn traces, M-310 audits, tests, preregistration, source freeze and per-file hashes are retained. The focused posterior test command completed with 17 passing tests before collection.
