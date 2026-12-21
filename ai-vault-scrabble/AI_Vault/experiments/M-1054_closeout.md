# M-1054 closeout: paired depth-1 budget reserve

**Decision: revert candidate; clock gate failed and reference did not support a quality gain.** The frozen 300 ms full-choose ceiling was exceeded on 1/3 fresh phase positions (mid 314.7 ms; 14.5 ms over). Early/late were 294.6/293.0 ms with 10 ms native reserve. Champion also took 377.2 ms on that mid position, showing material position variance; that does not waive the candidate's registered per-position clock gate. Candidate completed 9/15/38 paired rounds (54/90/228 full root calls) with six roots and equal retained work.

On separate reference positions, candidate minus champion legacy depth-2 value was 0, -2.97, 0; early/late actions matched, mid differed. No strength inference. M-1053 before the return reserve had 302–304 ms and early paired delta +3.15 with bootstrap interval about [-60,+56]; this did not establish quality improvement. The paired depth-1 budget implementation, stats, and focused test were scoped-reverted after M-1054. Existing champion defaults and exact-endgame behavior remain. No match/official seeds; M1038 remains held.

Artifacts: `M-1053_profile.json`, `M-1054_profile.json`, preregistrations, and the historical runners. Next route: profile the existing higher-threshold exact endgame path on fresh reachable public endgame views before considering a local seat-swapped panel.
