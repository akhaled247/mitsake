//! Heuristic equity (mirrors scrabble_engine.evaluate).

use crate::board::{BOARD_SIZE, CELLS};
use crate::rules::RACK_SIZE;
use crate::score::ScoredPlacement;

const OPEN_TW_PENALTY: f64 = 3.0;

static TILE_LEAVE: [f64; 26] = [
    0.8, -0.5, 0.2, 0.5, 1.0, -0.6, -0.2, -0.8, 0.7, -2.0, -0.5, 0.6, 0.2, 0.6, 0.5, -0.3, -3.0,
    0.9, 2.5, 0.8, 0.3, -1.0, -0.8, -1.2, -0.4, -2.5,
];
const BLANK_LEAVE: f64 = 18.0;

fn is_triple_word(row: usize, col: usize) -> bool {
    const ROWS: [&str; 15] = [
        "T..2...T...2..T",
        ".D...3...3...D.",
        "..D...2.2...D..",
        "2..D...2...D..2",
        "....D.....D....",
        ".3...3...3...3.",
        "..2...2.2...2..",
        "T..2...D...2..T",
        "..2...2.2...2..",
        ".3...3...3...3.",
        "....D.....D....",
        "2..D...2...D..2",
        "..D...2.2...D..",
        ".D...3...3...D.",
        "T..2...T...2..T",
    ];
    ROWS[row].as_bytes()[col] == b'T'
}

pub fn leave_value(letters: &[u8], blanks: &[bool]) -> f64 {
    if letters.is_empty() {
        return 0.0;
    }
    if let Some(macondo) = crate::klv2::leave_value_macondo(letters, blanks) {
        return macondo;
    }
    heuristic_leave_value(letters, blanks)
}

fn heuristic_leave_value(letters: &[u8], blanks: &[bool]) -> f64 {
    let mut value = 0.0;
    let mut counts = [0u32; 27];
    for (i, &letter_idx) in letters.iter().enumerate() {
        let idx = if blanks[i] {
            26usize
        } else {
            letter_idx as usize
        };
        counts[idx] += 1;
        value += if blanks[i] {
            BLANK_LEAVE
        } else {
            TILE_LEAVE[letter_idx as usize]
        };
    }
    for idx in 0..27 {
        let count = counts[idx];
        if count <= 1 {
            continue;
        }
        let letter = if idx == 26 {
            '?'
        } else {
            (b'A' + idx as u8) as char
        };
        if letter != 'S' && letter != 'E' && letter != 'A' && letter != 'I'
            && letter != 'O' && letter != '?'
        {
            value -= 1.5 * f64::from(count - 1);
        }
        if (letter == 'S' || letter == 'E') && count > 2 {
            value -= f64::from(count - 2);
        }
    }
    let vowels = (0..letters.len())
        .filter(|&i| !blanks[i] && matches!(letters[i], 0 | 4 | 8 | 14 | 20))
        .count() as u32;
    let consonants = (0..letters.len())
        .filter(|&i| !blanks[i] && !matches!(letters[i], 0 | 4 | 8 | 14 | 20))
        .count() as u32;
    if vowels == 0 && consonants >= 2 {
        value -= 2.5;
    }
    if consonants == 0 && vowels >= 2 {
        value -= 2.0;
    }
    let q = counts[(b'Q' - b'A') as usize];
    let u = counts[(b'U' - b'A') as usize];
    if q > 0 && u == 0 {
        value -= 5.0;
    }
    if q > 0 && u > 0 {
        value += 1.5;
    }
    value
}

pub fn exposure_penalty(board: &[u8; CELLS], placements: &[(usize, usize, u8, bool)]) -> f64 {
    let new_squares: std::collections::HashSet<(usize, usize)> =
        placements.iter().map(|&(r, c, _, _)| (r, c)).collect();
    let mut opened = 0u32;
    for &(row, col, _, _) in placements {
        for (dr, dc) in [(0i32, 1), (0, -1), (1, 0), (-1, 0)] {
            let nr = row as i32 + dr;
            let nc = col as i32 + dc;
            if nr < 0 || nc < 0 || nr >= BOARD_SIZE as i32 || nc >= BOARD_SIZE as i32 {
                continue;
            }
            let ur = nr as usize;
            let uc = nc as usize;
            if new_squares.contains(&(ur, uc)) {
                continue;
            }
            if board[ur * BOARD_SIZE + uc] == 0 && is_triple_word(ur, uc) {
                opened += 1;
            }
        }
    }
    OPEN_TW_PENALTY * opened as f64
}

pub fn remaining_letters(
    rack_counts: &[i32; 27],
    placements: &[(usize, usize, u8, bool)],
) -> (Vec<u8>, Vec<bool>) {
    let mut pool: Vec<(u8, bool)> = Vec::new();
    for idx in 0..26usize {
        for _ in 0..rack_counts[idx] {
            pool.push((idx as u8, false));
        }
    }
    for _ in 0..rack_counts[26] {
        pool.push((0, true));
    }
    for &(_, _, letter_idx, is_blank) in placements {
        let mut found: Option<usize> = None;
        for (i, &(l, b)) in pool.iter().enumerate() {
            if is_blank && b {
                found = Some(i);
                break;
            }
            if !is_blank && !b && l == letter_idx {
                found = Some(i);
                break;
            }
        }
        if let Some(i) = found {
            pool.remove(i);
        }
    }
    let letters = pool.iter().map(|(l, _)| *l).collect();
    let blanks = pool.iter().map(|(_, b)| *b).collect();
    (letters, blanks)
}

/// Compute the post-play leave and whether it came from the KLV2 table.
/// Legal Scrabble racks contain at most `RACK_SIZE` tiles; unusual oversized
/// inputs keep the general allocation-based behavior.
#[inline]
fn leave_after_play_components(
    rack_counts: &[i32; 27],
    placements: &[(usize, usize, u8, bool)],
) -> (Option<f64>, f64) {
    let rack_size: usize = rack_counts.iter().map(|&count| count.max(0) as usize).sum();
    if rack_size > RACK_SIZE {
        let (letters, blanks) = remaining_letters(rack_counts, placements);
        let macondo = crate::klv2::leave_value_macondo(&letters, &blanks);
        let leave = macondo.unwrap_or_else(|| heuristic_leave_value(&letters, &blanks));
        return (macondo, leave);
    }

    let mut remaining = *rack_counts;
    for &(_, _, letter_idx, is_blank) in placements {
        let idx = if is_blank {
            26
        } else if (letter_idx as usize) < 26 {
            letter_idx as usize
        } else {
            continue;
        };
        if remaining[idx] > 0 {
            remaining[idx] -= 1;
        }
    }

    let mut letters = [0u8; RACK_SIZE];
    let mut blanks = [false; RACK_SIZE];
    let mut len = 0;
    for (idx, &count) in remaining[..26].iter().enumerate() {
        for _ in 0..count.max(0) {
            letters[len] = idx as u8;
            len += 1;
        }
    }
    for _ in 0..remaining[26].max(0) {
        blanks[len] = true;
        len += 1;
    }
    let macondo = crate::klv2::leave_value_macondo(&letters[..len], &blanks[..len]);
    let leave = macondo.unwrap_or_else(|| heuristic_leave_value(&letters[..len], &blanks[..len]));
    (macondo, leave)
}

#[cfg(test)]
#[inline]
fn leave_after_play(
    rack_counts: &[i32; 27],
    placements: &[(usize, usize, u8, bool)],
) -> f64 {
    leave_after_play_components(rack_counts, placements).1
}

pub fn equity(board: &[u8; CELLS], rack_counts: &[i32; 27], play: &ScoredPlacement) -> f64 {
    let (macondo_leave, leave) = leave_after_play_components(rack_counts, &play.placements);
    let exposure = if macondo_leave.is_some() {
        0.0
    } else {
        exposure_penalty(board, &play.placements)
    };
    play.score as f64 + leave - exposure
}

pub fn compare_equity(a: f64, b: f64, play_a: &ScoredPlacement, play_b: &ScoredPlacement) -> bool {
    if a != b {
        return a > b;
    }
    if play_a.score != play_b.score {
        return play_a.score > play_b.score;
    }
    crate::score::tie_key_gt(play_a, play_b)
}

fn placement_tie_tuple(
    play: &ScoredPlacement,
) -> (
    String,
    usize,
    usize,
    String,
    Vec<(usize, usize, char, bool)>,
) {
    let dir = if play.horizontal { "H" } else { "V" }.to_string();
    let placements = play
        .placements
        .iter()
        .map(|&(row, col, letter_idx, is_blank)| {
            (
                row,
                col,
                char::from_u32(b'A' as u32 + letter_idx as u32).unwrap_or('?'),
                is_blank,
            )
        })
        .collect();
    (play.main_word.clone(), play.row, play.col, dir, placements)
}

/// Sort key matching Python ``(equity, score, tie_key(move))`` for ``max(..., reverse=True)``.
pub fn play_sort_key(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    play: &ScoredPlacement,
) -> (
    f64,
    i32,
    (
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, char, bool)>,
    ),
) {
    (
        equity(board, rack_counts, play),
        play.score,
        placement_tie_tuple(play),
    )
}

pub fn cmp_play_rank(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    a: &ScoredPlacement,
    b: &ScoredPlacement,
) -> std::cmp::Ordering {
    let ea = equity(board, rack_counts, a);
    let eb = equity(board, rack_counts, b);
    match eb.partial_cmp(&ea).unwrap_or(std::cmp::Ordering::Equal) {
        std::cmp::Ordering::Equal => {}
        ord => return ord,
    }
    match b.score.cmp(&a.score) {
        std::cmp::Ordering::Equal => {}
        ord => return ord,
    }
    if crate::score::tie_key_gt(a, b) {
        std::cmp::Ordering::Less
    } else if crate::score::tie_key_gt(b, a) {
        std::cmp::Ordering::Greater
    } else {
        std::cmp::Ordering::Equal
    }
}

pub fn best_by_equity(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: &[ScoredPlacement],
) -> Option<ScoredPlacement> {
    // Match Python ``max(..., key=...)``: among ties, keep the first maximal element.
    let mut best = plays.first()?;
    for candidate in plays.iter().skip(1) {
        if cmp_play_rank(board, rack_counts, candidate, best) == std::cmp::Ordering::Greater {
            best = candidate;
        }
    }
    Some(best.clone())
}

#[cfg(test)]
mod tests {
    use super::{leave_after_play, leave_value, remaining_letters};

    #[test]
    fn stack_leave_matches_allocation_path_for_racks_and_plays() {
        let mut state = 0x9e37_79b9u32;
        for _ in 0..20_000 {
            let mut rack = [0i32; 27];
            for _ in 0..7 {
                state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                rack[(state % 27) as usize] += 1;
            }

            let mut pool = Vec::new();
            for (idx, &count) in rack.iter().enumerate() {
                for _ in 0..count {
                    pool.push(idx);
                }
            }
            let mut placements = Vec::new();
            let play_len = pool.len().min((state as usize) % 8);
            for i in 0..play_len {
                state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                let j = (state as usize) % pool.len();
                let idx = pool.swap_remove(j);
                placements.push((7, i, if idx == 26 { 0 } else { idx as u8 }, idx == 26));
            }

            let (letters, blanks) = remaining_letters(&rack, &placements);
            let expected = leave_value(&letters, &blanks);
            let actual = leave_after_play(&rack, &placements);
            assert_eq!(actual, expected, "rack={rack:?}, placements={placements:?}");
        }
    }

    #[test]
    fn oversized_racks_keep_general_allocation_behavior() {
        let mut rack = [0i32; 27];
        rack[0] = 8;
        rack[26] = 2;
        let placements = [(7, 0, 0, false), (7, 1, 0, true)];
        let (letters, blanks) = remaining_letters(&rack, &placements);
        assert_eq!(
            leave_after_play(&rack, &placements),
            leave_value(&letters, &blanks)
        );
    }
}
