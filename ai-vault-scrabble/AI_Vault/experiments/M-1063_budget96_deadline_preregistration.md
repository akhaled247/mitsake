# M1063 preregistration: whole-decision deadline on E4+S8 budget96

Status: prospective local exploratory comparison; no champion/default claim. M1038 remains reserved and untouched.

## Source-backed question and intervention
M1062 trace seed 20301548, candidate seat 1, forfeited at 15,979.268 ms charged against a 15,000 ms clock while ahead by 183. The final legal choice took 2,513.068 ms with about 1,534 ms remaining; fixed rollout cap was 1,200 ms but did not bound whole-decision wall. M1063 freezes seven replay views in `M-1063_budget96_clock_replay_freeze.json` before counterfactual evaluation. A paired replay screen compared unchanged E4+S8 against the same package with existing absolute `total_decision_deadline_ms=1100`, 100 ms reserve, and cooperative movegen deadline. The intervention completed all 7 decisions legally, 0 ms recorded deadline overrun, same multi-root admission; actions differed on 2/7 views, including a late loss view. See `M-1063_budget96_deadline_replay.json`.

Compare frozen baseline E4+S8 budget96 against that whole-decision deadline package in four fresh NWL23/WESPA-double seat-swapped clusters, seeds **20301567-20301570**, same 15,000 ms cumulative game clock per side, same clock-forfeit rule, one local worker. Primary descriptive outcome: candidate W/D points and paired cluster rates. Report exact games, forfeit count/overrun, spread excluding forfeits, charged clocks and actual whole-game wall, legality/completion and candidate search work. No significance or promotion claim at N=4. No tuning or replacement seeds. Persist each game before proceeding and summarize only after all 8 games; any interrupted arm remains retired.

Proceed only if clean CLI/import, native release compatibility, legal replay decisions, deadline cap/fallback handling, and >=2-root activation pass. No official or external panel; no NWL23 cloud transfer; no M1038 changes.
