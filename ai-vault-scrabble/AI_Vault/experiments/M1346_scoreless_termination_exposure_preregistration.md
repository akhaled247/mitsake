# M1346 preregistration — scoreless termination exposure census

## Question

Count public decision states where consecutive scoreless turns make an immediate pass a tactical terminal choice. This is an outcome-blind prevalence census only. Do not inspect final game results, hidden racks, protocol-arm outcomes, or infer play quality.

## Source and rule scope

Scan only `decision_start.view` events in the public M1126 control traces, across the 40 registered clusters. The current player acts after 4 or 5 consecutive zeros. Record bag count, cluster/game identity, player, and a hash of public state. Do not read `decision_complete` or game-result events. At five zeros, a pass ends the game immediately under the six-zero rule; only bag-empty states permit exact opponent-rack inference by public tile conservation. Do not assume the opponent rack is known when the bag is nonempty.

## Gate

Report counts for streak 4 and 5, stratified by empty/nonempty bag and independent game cluster. Proceed to a separately registered tactical terminal-value test only if there are at least 10 distinct five-zero positions spanning at least 5 clusters. Otherwise close the route as too rare in this corpus. This census supports no strength claim and changes no engine code or defaults.
