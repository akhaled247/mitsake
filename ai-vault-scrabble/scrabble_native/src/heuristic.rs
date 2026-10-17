//! Heuristic agent (max equity).

use crate::board::CELLS;
use crate::evaluate::best_by_equity;
use crate::movegen::generate_plays_all;
use crate::score::ScoredPlacement;
use crate::trie::Trie;

pub fn heuristic_choose(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> Option<ScoredPlacement> {
    let all = generate_plays_all(board, rack_counts, cross_masks, trie);
    if all.plays.is_empty() {
        return None;
    }
    best_by_equity(board, rack_counts, &all.plays)
}
