# M-238: chess quiescence search transfer

## Survey result

The strongest relevant untried chess mechanism in this slice is selective horizon extension. Don F. Beal's primary paper, [*A Generalised Quiescence Search Algorithm*](https://doi.org/10.1016/0004-3702(90)90072-8), generalizes quiescence search beyond chess and motivates extending only when tactical disruption is active. The underlying search concern is the horizon effect: a fixed-depth evaluator can stop immediately after a volatile tactical event.

Scrabble's direct tactical event is an opponent bingo. EX-226 sampled bingo-capable racks but did not selectively continue a line after an actual bingo; EX-213 extended every line to depth four and was crushed. EX-231 will test one tactical extension only: after the sampled opponent's first reply uses all seven rack tiles, extend that trial from two plies to four. Other trial lines stay at depth two. The 1,200 ms decision cap stays fixed, so the added work must displace less useful work or fall back through existing cap behavior.

This is an original Scrabble adaptation of Beal's selective quiescence idea. No source code or data tables are copied. EX-231 preregisters extension activation and diagnostic counts; no EX-213 evaluator or EX-230 rack model is enabled.
