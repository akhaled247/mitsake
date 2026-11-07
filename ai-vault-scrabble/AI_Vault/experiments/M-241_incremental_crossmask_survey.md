# M-241: word-game move-generation transfer

## Survey result

Gordon's primary paper [*A Faster Scrabble Move Generation Algorithm*](https://doi.org/10.1002/spe.4380240205) describes GADDAG traversal and the use of cross-check sets to prune illegal letter extensions. Appel and Jacobson's [*The World's Fastest Scrabble Program*](https://doi.org/10.1145/42411.42420) likewise computes cross-checks before move generation. These sources motivate keeping cross-check masks readily available as the board changes.

Mitsake's Rust depth-2 rollout currently rebuilds all 450 cross-mask entries after every simulated move. A placement only changes cross masks for empty cells in the same rows and columns as the newly placed tiles. The proposed EX-232 transfer recomputes only those affected entries and keeps the previous masks for all other cells. This targets cost inside the fixed 1,200 ms trial cap, where additional complete trials may improve the selected move.

The incremental updater is an original implementation. It will be checked against the full recomputation on varied boards before the strength panel; no external code or data is copied.
