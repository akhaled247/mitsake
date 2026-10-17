//! Champion depth-1 search (legacy rollout, max_score reply).

use crate::board::CELLS;
use crate::board::{pack_cross_masks, BOARD_SIZE};
use crate::evaluate::{cmp_play_rank, remaining_letters};
use crate::movegen::{generate_plays_all, generate_plays_max_score};
use crate::py_rng::shuffle_strings;
use crate::rules::Tile;
use crate::score::ScoredPlacement;
use crate::trie::Trie;
use pyo3::prelude::*;

fn rack_counts_from_tokens(tokens: &[String]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for t in tokens {
        if let Some(tile) = Tile::from_token(t) {
            if tile.rack_blank {
                counts[26] += 1;
            } else {
                counts[tile.letter_idx as usize] += 1;
            }
        }
    }
    counts
}

fn sample_opponent(
    py: Python<'_>,
    unseen: &[(String, u32)],
    size: usize,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    let mut pool = Vec::new();
    for (letter, count) in unseen {
        for _ in 0..*count {
            pool.push(letter.clone());
        }
    }
    let new_state = shuffle_strings(py, rng_state, &mut pool)?;
    let take = size.min(pool.len());
    Ok((pool.into_iter().take(take).collect(), new_state))
}

fn apply_score_sacrifice_guard(
    chosen: &ScoredPlacement,
    equity_top: &ScoredPlacement,
    enabled: bool,
) -> ScoredPlacement {
    if !enabled || chosen.score >= equity_top.score {
        return chosen.clone();
    }
    equity_top.clone()
}

pub fn search_choose_legacy(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    seed: u64,
    candidates: usize,
    trials: usize,
    reject_sacrifice: bool,
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>)> {
    let all = generate_plays_all(board, rack_counts, cross_masks, trie);
    if all.plays.is_empty() {
        return Ok((None, rng_state));
    }
    let mut ranked = all.plays;
    ranked.sort_by(|a, b| cmp_play_rank(board, rack_counts, b, a));
    ranked.truncate(candidates.min(ranked.len()));
    let equity_top = ranked[0].clone();

    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    let mut rng = rng_state;

    for play in &ranked {
        let mut board_after = *board;
        for &(row, col, letter_idx, is_blank) in &play.placements {
            let tile = Tile {
                letter_idx,
                is_blank,
                rack_blank: false,
            };
            board_after[row * BOARD_SIZE + col] = tile.to_board_cell();
        }
        let (leave_letters, leave_blanks) = remaining_letters(rack_counts, &play.placements);
        let leave = crate::evaluate::leave_value(&leave_letters, &leave_blanks);
        let mut total = 0.0;
        for _ in 0..trials {
            let (sampled, new_rng) =
                sample_opponent(py, unseen, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            let reply_counts = rack_counts_from_tokens(&sampled);
            let reply_masks = pack_cross_masks(&board_after, trie);
            let reply = generate_plays_max_score(&board_after, &reply_counts, &reply_masks, trie);
            let value = play.score as f64 - reply.max_score as f64 + leave;
            total += value;
        }
        let mean = total / trials as f64;
        if mean > best_value {
            best_value = mean;
            best = play.clone();
        } else if mean == best_value && cmp_play_rank(board, rack_counts, play, &best) == std::cmp::Ordering::Greater {
            best = play.clone();
        }
    }
    let chosen = apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice);
    let _ = seed;
    Ok((Some(chosen), rng))
}
