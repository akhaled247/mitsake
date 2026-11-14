# M-426 results: native root action and state transition audit

## Findings

On state 20267171:10, Python and Rust enumerate exactly 1,388 root plays each, with no move-set differences. The M423 fallback is present in both full root lists. Applying it succeeds in both engines and yields identical state: P0 rack `CI`, P1 rack `NT`, scores 433?390, player 0 to move, nonterminal.

Thus the counterexample is not explained by root move omission, fallback illegality, or Python/Rust one-ply transition mismatch. The native root loop's value for this specific action under its shared alpha-beta/transposition context was not captured, so the search-value fault is not yet localized.

## Protocol note

Two initial diagnostic launches were excluded: one supplied the serialized `Game` dict where the native apply bridge required a packed snapshot; the next used a nonexistent `Tile.from_token` helper. The script was corrected, frozen and hash-verified, then the reported run succeeded. No solver behavior was changed.

## Consequence and next step

Both exact solvers remain disqualified as strength/regret oracles. M427 will add diagnostic-only root-loop value capture for the fallback action and compare the shared-window/transposition result with an isolated full-window child solve. This should distinguish a root alpha-beta/TT fault from result selection/utility handling. No M417 test access or strength claim.
