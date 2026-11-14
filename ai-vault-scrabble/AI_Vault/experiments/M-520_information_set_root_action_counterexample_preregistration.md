# M520 preregistration: exact information-set root-action counterexample

**Date:** 2026-11-13. **Class:** deterministic mechanism/correctness diagnostic; no strength or promotion claim.

## Independent basis and hypothesis

The information-set MCTS literature identifies strategy fusion: determinized states in one information set must share an action unless the acting player observes the distinction. POMDP planning instead conditions a policy on the acting player's observations/belief history. Transfer to Mitsake: after a root play, the opponent can condition its reply on its own private rack, but cannot condition on the root's hypothetical refill. M507 repaired a known selector leak and validated per-reply values. M520 asks whether that information constraint materially changes *root action ranking* in a small legal Scrabble fixture, beyond reproducing the existing native per-reply parity.

Primary hypothesis: on at least one exact fixture with two or more legal root moves, evaluating the opponent reply as an information-set policy (one reply per observed opponent rack, shared across root-refill worlds) selects a different root move than the clairvoyant policy (reply can vary with hidden root-refill world). All scores are exhaustively enumerated; no Monte Carlo or tuned parameters.

## Frozen comparison and algorithm

- Build a tiny fixed NWL23-compatible lexicon/board/rack/residual-bag fixture using the existing Python legal move generator and scorer.
- Enumerate at least two legal root plays. For each, enumerate all possible opponent private racks and root post-play refill orders with exact multiset probabilities.
- Information-set policy: for each observable opponent rack, choose one legal reply minimizing its expected `root_counter_score - opponent_reply_score` across root-refill worlds. The reply may differ across opponent racks.
- Clairvoyant diagnostic: choose the minimizing reply separately for each joint opponent-rack/root-refill world. This is a deliberately privileged lower-bound comparator, never a legal policy.
- For each root play, calculate exact expected resulting spread under both policies, then select the maximizing root play. Persist all action/reply/world values so the result can be independently recomputed.
- Verify one production-native expected-reply value for every legal reply and every fixed root-refill world on the discovered fixture against independent Python enumeration within 1e-9; require identical information-set reply selection for each opponent rack.

## Preregistered outcomes and falsification

Mechanism-positive requires: (1) exhaustive Python oracle invariants and probability mass are exact; (2) native/Python per-reply values and policy choices match within 1e-9; and (3) at least one root-action ranking reversal between legal information-set and clairvoyant policies. If (1)-(2) pass but no reversal occurs over the frozen fixture search, conclude only that this fixture family did not show material root-action impact; do not broaden the search after inspecting outcomes. A native mismatch is an implementation/correctness failure, not an algorithm result. The fixture-search budget is one preregistered deterministic enumeration capped at 120 seconds, with fixed lexicon, board templates, racks and bag multisets recorded before opening resulting policy comparisons.

### Frozen fixture instantiation

Use one reduced rack-state Scrabble kernel fixture (a deliberately tiny rack, not a legal full-game snapshot): lexicon `AT, TA, CAT, CATS, AS, SAT, RAT, RATS, ART, TAR, STAR, TARS, CAR, CARS, SCAR`; board is `CAT` horizontally at row 7, columns 7-9; root rack `ART`; opponent's observed private rack `CS`; residual refill multiset `E, I, N, R`; and all 24 equally weighted permutations of that multiset as root-refill worlds. Enumerate all legal root plays from this board/rack. For each root play, apply its placements, remove used tiles from `ART`, pass that pre-refill rack and all 24 common worlds to the existing native expected-reply diagnostic, whose candidate slate is the frozen top three score replies. Independently enumerate all legal root counters in Python for each returned reply/world. Use the same top-three reply slate for both information-set and clairvoyant comparisons so candidate generation is not a confound. Exact probabilities are uniform over the 24 refill orders. The fixed opponent rack is an explicit private observation; its policy is constant over root-refill worlds.

This instantiation intentionally isolates response information without estimating hidden-rack belief quality, tile-draw economics outside the four-world toy bag, or the full-game strength effect.

## Limits and next step

This is not a strength estimate. The clairvoyant policy is a diagnostic bound and the legal policy's opponent objective is a simplified score response. A positive result supports only that the hidden-information constraint can change root decisions on the tested fixture; it does not show that eight worlds are accurate or that `counter_search_expected` improves play. A Macondo screen requires a separate preregistration and fresh seeds. No code/default/champion/promotion changes are authorized by this diagnostic.

## External sources

- Cowling, Powley & Whitehouse (2012), [Information Set Monte Carlo Tree Search](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf): information-set action selection addresses strategy fusion by sharing choices across hidden states consistent with the player's information.
- Silver & Veness (2010), [Monte-Carlo Planning in Large POMDPs](https://papers.nips.cc/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf): particle-belief planning selects actions from the agent's belief/history rather than privileged state samples.
- Macondo author description, [How Macondo works](https://domino14.github.io/macondo/howitworks.html): source-level context for Scrabble move generation and approximate endgame evaluation; no code copied.
