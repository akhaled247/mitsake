use crate::board::{cell_letter, BOARD_SIZE, CELLS};
use crate::trie::Trie;

const BINGO_BONUS: i32 = 50;

static LETTER_VALUES: [i32; 26] = [
    1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3, 1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10,
];

static PREMIUM_ROWS: [&str; 15] = [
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

#[inline]
pub(crate) fn premium_at(row: usize, col: usize) -> u8 {
    let ch = PREMIUM_ROWS[row].as_bytes()[col];
    match ch {
        b'.' => 0,
        b'2' => 1,
        b'3' => 2,
        b'D' => 3,
        b'T' => 4,
        _ => 0,
    }
}

#[derive(Clone, Copy)]
struct Occupant {
    letter_idx: u8,
    is_blank: bool,
    is_new: bool,
}

pub(crate) fn face_value(letter_idx: u8, is_blank: bool) -> i32 {
    if is_blank {
        0
    } else {
        LETTER_VALUES[letter_idx as usize]
    }
}

fn occupant_at(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    row: usize,
    col: usize,
) -> Option<Occupant> {
    for &(pr, pc, letter_idx, is_blank) in placed {
        if pr == row && pc == col {
            return Some(Occupant {
                letter_idx,
                is_blank,
                is_new: true,
            });
        }
    }
    let (letter_idx, is_blank) = cell_letter(board[row * BOARD_SIZE + col])?;
    Some(Occupant {
        letter_idx,
        is_blank,
        is_new: false,
    })
}

#[inline]
fn occupant_at_generated(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    row: usize,
    col: usize,
) -> Option<Occupant> {
    // Generated placements always occupy previously empty squares, so existing
    // board tiles can be decoded directly without scanning the placed slice.
    let cell = board[row * BOARD_SIZE + col];
    if cell != 0 {
        let (letter_idx, is_blank) = cell_letter(cell)?;
        return Some(Occupant {
            letter_idx,
            is_blank,
            is_new: false,
        });
    }
    for &(pr, pc, letter_idx, is_blank) in placed {
        if pr == row && pc == col {
            return Some(Occupant {
                letter_idx,
                is_blank,
                is_new: true,
            });
        }
    }
    None
}

fn accumulate_square(occ: Occupant, row: usize, col: usize, letter_sum: &mut i32, word_mult: &mut i32) {
    let mut value = face_value(occ.letter_idx, occ.is_blank);
    if occ.is_new {
        match premium_at(row, col) {
            1 => value *= 2,
            2 => value *= 3,
            3 => *word_mult *= 2,
            4 => *word_mult *= 3,
            _ => {}
        }
    }
    *letter_sum += value;
}

/// One occupant lookup per square: gap check, face byte, and premium eligibility.
fn collect_scored_span(
    start: usize,
    end: usize,
    fixed: usize,
    horizontal: bool,
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
) -> Option<(Vec<(usize, usize)>, Vec<u8>, i32)> {
    let n = end.saturating_sub(start) + 1;
    let mut span = Vec::with_capacity(n);
    let mut faces = Vec::with_capacity(n);
    let mut letter_sum = 0i32;
    let mut word_mult = 1i32;
    for idx in start..=end {
        let (row, col) = if horizontal {
            (fixed, idx)
        } else {
            (idx, fixed)
        };
        let occ = occupant_at(board, placed, row, col)?;
        if occ.letter_idx >= 26 {
            return None;
        }
        span.push((row, col));
        faces.push(b'A' + occ.letter_idx);
        accumulate_square(occ, row, col, &mut letter_sum, &mut word_mult);
    }
    Some((span, faces, letter_sum * word_mult))
}

fn main_span_range(
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
    board: &[u8; CELLS],
) -> (usize, usize, usize) {
    let row0 = placed[0].0;
    let col0 = placed[0].1;
    if axis_h {
        let row = row0;
        let mut start = placed.iter().map(|p| p.1).min().unwrap();
        let mut end = placed.iter().map(|p| p.1).max().unwrap();
        while start > 0 && board[row * BOARD_SIZE + (start - 1)] != 0 {
            start -= 1;
        }
        while end < BOARD_SIZE - 1 && board[row * BOARD_SIZE + (end + 1)] != 0 {
            end += 1;
        }
        (row, start, end)
    } else {
        let col = col0;
        let mut start = placed.iter().map(|p| p.0).min().unwrap();
        let mut end = placed.iter().map(|p| p.0).max().unwrap();
        while start > 0 && board[(start - 1) * BOARD_SIZE + col] != 0 {
            start -= 1;
        }
        while end < BOARD_SIZE - 1 && board[(end + 1) * BOARD_SIZE + col] != 0 {
            end += 1;
        }
        (col, start, end)
    }
}

fn cross_span(
    row: usize,
    col: usize,
    axis_h: bool,
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
) -> Option<(Option<Vec<u8>>, i32)> {
    let (dr, dc) = if axis_h { (1i32, 0) } else { (0, 1) };
    let mut start_r = row as i32;
    let mut start_c = col as i32;
    while start_r - dr >= 0
        && start_c - dc >= 0
        && (start_r - dr) < BOARD_SIZE as i32
        && (start_c - dc) < BOARD_SIZE as i32
    {
        let nr = (start_r - dr) as usize;
        let nc = (start_c - dc) as usize;
        if occupant_at(board, placed, nr, nc).is_none() {
            break;
        }
        start_r -= dr;
        start_c -= dc;
    }
    let mut end_r = row as i32;
    let mut end_c = col as i32;
    while end_r + dr >= 0
        && end_c + dc >= 0
        && (end_r + dr) < BOARD_SIZE as i32
        && (end_c + dc) < BOARD_SIZE as i32
    {
        let nr = (end_r + dr) as usize;
        let nc = (end_c + dc) as usize;
        if occupant_at(board, placed, nr, nc).is_none() {
            break;
        }
        end_r += dr;
        end_c += dc;
    }
    if start_r == end_r && start_c == end_c {
        return Some((None, 0));
    }
    let n = if axis_h {
        (end_r - start_r) as usize + 1
    } else {
        (end_c - start_c) as usize + 1
    };
    let mut word = Vec::with_capacity(n);
    let mut letter_sum = 0i32;
    let mut word_mult = 1i32;
    let mut cr = start_r;
    let mut cc = start_c;
    loop {
        let r = cr as usize;
        let c = cc as usize;
        let occ = occupant_at(board, placed, r, c)?;
        if occ.letter_idx >= 26 {
            return None;
        }
        word.push(b'A' + occ.letter_idx);
        accumulate_square(occ, r, c, &mut letter_sum, &mut word_mult);
        if cr == end_r && cc == end_c {
            break;
        }
        cr += dr;
        cc += dc;
    }
    Some((Some(word), letter_sum * word_mult))
}

fn evaluate_placement<const COLLECT_CROSSES: bool>(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
    trie: &Trie,
) -> Option<(i32, Vec<(usize, usize)>, Vec<u8>, Vec<Vec<u8>>)> {
    if placed.is_empty() {
        return None;
    }
    for &(r, c, _, _) in placed {
        if board[r * BOARD_SIZE + c] != 0 {
            return None;
        }
    }
    let (fixed, start, end) = main_span_range(placed, axis_h, board);
    let (span, main_word, mut total) = collect_scored_span(start, end, fixed, axis_h, board, placed)?;
    if main_word.len() < 2 || !trie.contains_word(&main_word) {
        return None;
    }
    let mut crosses = Vec::new();
    for &(pr, pc, _, _) in placed {
        let (cross_word, cross_score) = cross_span(pr, pc, axis_h, board, placed)?;
        if let Some(cw) = cross_word {
            if cw.len() < 2 || !trie.contains_word(&cw) {
                return None;
            }
            total += cross_score;
            if COLLECT_CROSSES {
                crosses.push(cw);
            }
        }
    }
    if placed.len() == 7 {
        total += BINGO_BONUS;
    }
    Some((total, span, main_word, crosses))
}

/// Check caller-supplied geometry before indexing the board. The generator
/// already enforces the axis, distinct squares and anchor during its walk.
pub fn valid_placement(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    horizontal: bool,
    enforce_connection: bool,
) -> bool {
    if placed.is_empty() || (enforce_connection && placed.len() > crate::rules::RACK_SIZE) {
        return false;
    }
    let (first_row, first_col, _, _) = placed[0];
    let mut used = 0u16;
    let mut touches = false;
    let mut center = false;
    for &(r, c, letter, _) in placed {
        if r >= BOARD_SIZE || c >= BOARD_SIZE || letter >= 26 ||
            (horizontal && r != first_row) || (!horizontal && c != first_col)
        {
            return false;
        }
        let bit = 1u16 << if horizontal { c } else { r };
        let i = r * BOARD_SIZE + c;
        if used & bit != 0 || board[i] != 0 {
            return false;
        }
        used |= bit;
        center |= r == crate::board::CENTER && c == crate::board::CENTER;
        touches |= (r > 0 && board[i - BOARD_SIZE] != 0)
            || (c > 0 && board[i - 1] != 0)
            || (r + 1 < BOARD_SIZE && board[i + BOARD_SIZE] != 0)
            || (c + 1 < BOARD_SIZE && board[i + 1] != 0);
    }
    !enforce_connection || touches || (center && crate::board::board_empty(board))
}

/// Score a generator-produced legal placement without validating words or
/// allocating word strings. The move generator already guarantees both the
/// main word and every cross word are valid, so only scoring arithmetic is
/// needed here.
pub fn placement_score_generated(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
) -> Option<i32> {
    if placed.is_empty() {
        return None;
    }
    for &(r, c, _, _) in placed {
        if board[r * BOARD_SIZE + c] != 0 {
            return None;
        }
    }
    let (fixed, start, end) = main_span_range(placed, axis_h, board);
    let mut letter_sum = 0i32;
    let mut word_mult = 1i32;
    for idx in start..=end {
        let (row, col) = if axis_h { (fixed, idx) } else { (idx, fixed) };
        let occ = occupant_at_generated(board, placed, row, col)?;
        if occ.letter_idx >= 26 {
            return None;
        }
        accumulate_square(occ, row, col, &mut letter_sum, &mut word_mult);
    }
    let mut total = letter_sum * word_mult;
    let (dr, dc) = if axis_h { (1i32, 0) } else { (0, 1) };
    for &(row, col, _, _) in placed {
        let mut start_r = row as i32;
        let mut start_c = col as i32;
        while start_r - dr >= 0
            && start_c - dc >= 0
            && (start_r - dr) < BOARD_SIZE as i32
            && (start_c - dc) < BOARD_SIZE as i32
        {
            let nr = (start_r - dr) as usize;
            let nc = (start_c - dc) as usize;
            if occupant_at_generated(board, placed, nr, nc).is_none() {
                break;
            }
            start_r -= dr;
            start_c -= dc;
        }
        let mut end_r = row as i32;
        let mut end_c = col as i32;
        while end_r + dr >= 0
            && end_c + dc >= 0
            && (end_r + dr) < BOARD_SIZE as i32
            && (end_c + dc) < BOARD_SIZE as i32
        {
            let nr = (end_r + dr) as usize;
            let nc = (end_c + dc) as usize;
            if occupant_at_generated(board, placed, nr, nc).is_none() {
                break;
            }
            end_r += dr;
            end_c += dc;
        }
        if start_r == end_r && start_c == end_c {
            continue;
        }
        let mut cross_sum = 0i32;
        let mut cross_mult = 1i32;
        let mut cr = start_r;
        let mut cc = start_c;
        loop {
            let r = cr as usize;
            let c = cc as usize;
            let occ = occupant_at_generated(board, placed, r, c)?;
            if occ.letter_idx >= 26 {
                return None;
            }
            accumulate_square(occ, r, c, &mut cross_sum, &mut cross_mult);
            if cr == end_r && cc == end_c {
                break;
            }
            cr += dr;
            cc += dc;
        }
        total += cross_sum * cross_mult;
    }
    if placed.len() == 7 {
        total += BINGO_BONUS;
    }
    Some(total)
}

/// Mirrors Python placement_score_total(..., enforce_connection=False).
pub fn placement_score_total(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
    trie: &Trie,
) -> Option<i32> {
    evaluate_placement::<false>(board, placed, axis_h, trie).map(|(score, _, _, _)| score)
}

#[derive(Clone)]
pub struct ScoredPlacement {
    pub score: i32,
    pub main_word: String,
    pub words: Vec<String>,
    pub row: usize,
    pub col: usize,
    pub horizontal: bool,
    pub placements: Vec<(usize, usize, u8, bool)>,
}

fn placement_tie_tuple(placed: &[(usize, usize, u8, bool)]) -> Vec<(usize, usize, char, bool)> {
    placed
        .iter()
        .map(|&(row, col, letter_idx, is_blank)| {
            (
                row,
                col,
                char::from_u32(b'A' as u32 + letter_idx as u32).unwrap_or('?'),
                is_blank,
            )
        })
        .collect()
}

pub fn tie_key_gt(a: &ScoredPlacement, b: &ScoredPlacement) -> bool {
    let dir_a = if a.horizontal { "H" } else { "V" };
    let dir_b = if b.horizontal { "H" } else { "V" };
    (
        a.main_word.as_str(),
        a.row,
        a.col,
        dir_a,
        placement_tie_tuple(&a.placements),
    ) > (
        b.main_word.as_str(),
        b.row,
        b.col,
        dir_b,
        placement_tie_tuple(&b.placements),
    )
}

pub fn beats_incumbent(candidate: &ScoredPlacement, incumbent: &ScoredPlacement) -> bool {
    if candidate.score != incumbent.score {
        return candidate.score > incumbent.score;
    }
    tie_key_gt(candidate, incumbent)
}

/// Full scored play metadata for best-play selection (mirrors Python ``score_placements``).
pub fn placement_scored_play(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
    trie: &Trie,
) -> Option<ScoredPlacement> {
    let (total, span, main_word, crosses) = evaluate_placement::<true>(board, placed, axis_h, trie)?;
    let main_word_str = String::from_utf8(main_word).unwrap_or_default();
    let mut words = Vec::with_capacity(1 + crosses.len());
    words.push(main_word_str.clone());
    for cw in crosses {
        words.push(String::from_utf8(cw).unwrap_or_default());
    }
    let (origin_row, origin_col) = span[0];
    Some(ScoredPlacement {
        score: total,
        main_word: main_word_str,
        words,
        row: origin_row,
        col: origin_col,
        horizontal: axis_h,
        placements: placed.to_vec(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::board::CELLS;
    use crate::trie::Trie;

    const TRIE_AT_HELLO: [u8; 69] = [
        0x0a, 0x00, 0x00, 0x00, 0x00, 0x03, 0x00, 0x01, 0x00, 0x00, 0x00, 0x07, 0x03, 0x00, 0x00,
        0x00, 0x13, 0x08, 0x00, 0x00, 0x00, 0x00, 0x01, 0x13, 0x02, 0x00, 0x00, 0x00, 0x01, 0x00,
        0x00, 0x01, 0x04, 0x04, 0x00, 0x00, 0x00, 0x00, 0x01, 0x0b, 0x05, 0x00, 0x00, 0x00, 0x00,
        0x01, 0x0b, 0x06, 0x00, 0x00, 0x00, 0x00, 0x01, 0x0e, 0x07, 0x00, 0x00, 0x00, 0x01, 0x00,
        0x00, 0x01, 0x00, 0x09, 0x00, 0x00, 0x00, 0x01, 0x00,
    ];

    fn test_trie() -> Trie {
        Trie::from_bytes(&TRIE_AT_HELLO).expect("fixture trie")
    }

    #[test]
    fn opening_at_scores_four() {
        let board = [0u8; CELLS];
        let placed = vec![(7, 7, 0, false), (7, 8, 19, false)];
        let trie = test_trie();
        let scored = placement_scored_play(&board, &placed, true, &trie).expect("legal AT");
        assert_eq!(scored.score, 4);
        assert_eq!(scored.main_word, "AT");
        assert_eq!(
            placement_score_total(&board, &placed, true, &trie),
            Some(4)
        );
    }

    #[test]
    fn hello_premiums_score_twenty_four() {
        let board = [0u8; CELLS];
        let placed = vec![
            (7, 3, 7, false),
            (7, 4, 4, false),
            (7, 5, 11, false),
            (7, 6, 11, false),
            (7, 7, 14, false),
        ];
        let trie = test_trie();
        let scored = placement_scored_play(&board, &placed, true, &trie).expect("HELLO");
        assert_eq!(scored.score, 24);
        assert_eq!(
            placement_score_total(&board, &placed, true, &trie),
            Some(24)
        );
    }

    fn cell(letter_idx: u8, is_blank: bool) -> u8 {
        let mut v = letter_idx + 1;
        if is_blank {
            v |= 0x80;
        }
        v
    }

    fn words_trie(words: &[&str]) -> Trie {
        let mut nodes: Vec<(bool, Vec<(u8, usize)>)> = vec![(false, Vec::new())];
        for word in words {
            let mut node = 0usize;
            for byte in word.bytes() {
                let letter = byte - b'A';
                let child =
                    if let Some((_, child)) = nodes[node].1.iter().find(|(l, _)| *l == letter) {
                        *child
                    } else {
                        let child = nodes.len();
                        nodes.push((false, Vec::new()));
                        nodes[node].1.push((letter, child));
                        child
                    };
                node = child;
            }
            nodes[node].0 = true;
        }
        let mut bytes = (nodes.len() as u32).to_le_bytes().to_vec();
        for (terminal, edges) in nodes {
            bytes.push(u8::from(terminal));
            bytes.push(edges.len() as u8);
            for (letter, child) in edges {
                bytes.push(letter);
                bytes.extend_from_slice(&(child as u32).to_le_bytes());
            }
        }
        Trie::from_bytes(&bytes).unwrap()
    }

    fn assert_score_only_full_parity(
        board: &[u8; CELLS],
        placed: &[(usize, usize, u8, bool)],
        axis_h: bool,
        trie: &Trie,
    ) {
        let total = placement_score_total(board, placed, axis_h, trie);
        let scored = placement_scored_play(board, placed, axis_h, trie);
        match (total, scored) {
            (None, None) => {}
            (Some(s), Some(p)) => assert_eq!(s, p.score),
            (Some(_), None) => panic!("score-only Some, full None"),
            (None, Some(_)) => panic!("score-only None, full Some"),
        }
    }

    #[test]
    fn blank_opening_at_zeroes_face_keeps_word_premium() {
        let board = [0u8; CELLS];
        let placed = vec![(7, 7, 0, true), (7, 8, 19, false)];
        let trie = test_trie();
        let scored = placement_scored_play(&board, &placed, true, &trie).expect("blank AT");
        assert_eq!(scored.score, 2);
        assert_eq!(scored.main_word, "AT");
        assert_eq!(scored.words, vec!["AT".to_string()]);
        assert_eq!(scored.row, 7);
        assert_eq!(scored.col, 7);
        assert!(scored.horizontal);
        assert_eq!(scored.placements, placed);
        assert_score_only_full_parity(&board, &placed, true, &trie);
    }

    #[test]
    fn occupied_dws_does_not_reapply_when_extending_at() {
        let mut board = [0u8; CELLS];
        board[7 * BOARD_SIZE + 7] = cell(0, false);
        let placed = vec![(7, 8, 19, false)];
        let trie = test_trie();
        let scored = placement_scored_play(&board, &placed, true, &trie).expect("extend AT");
        assert_eq!(scored.score, 2);
        assert_eq!(scored.main_word, "AT");
        assert_eq!(scored.row, 7);
        assert_eq!(scored.col, 7);
        assert_score_only_full_parity(&board, &placed, true, &trie);
    }

    #[test]
    fn crossing_ha_and_at_scores_cross_in_placement_order() {
        let mut board = [0u8; CELLS];
        board[6 * BOARD_SIZE + 7] = cell(7, false);
        let placed = vec![(7, 7, 0, false), (7, 8, 19, false)];
        let trie = words_trie(&["AT", "HA"]);
        let scored = placement_scored_play(&board, &placed, true, &trie).expect("AT x HA");
        assert_eq!(scored.main_word, "AT");
        assert_eq!(scored.words, vec!["AT".to_string(), "HA".to_string()]);
        assert_eq!(scored.score, 14);
        assert_eq!(scored.row, 7);
        assert_eq!(scored.col, 7);
        assert!(scored.horizontal);
        assert_score_only_full_parity(&board, &placed, true, &trie);
    }

    #[test]
    fn vertical_at_matches_horizontal_metadata_shape() {
        let board = [0u8; CELLS];
        let placed = vec![(7, 7, 0, false), (8, 7, 19, false)];
        let trie = test_trie();
        let scored = placement_scored_play(&board, &placed, false, &trie).expect("vertical AT");
        assert_eq!(scored.score, 4);
        assert_eq!(scored.main_word, "AT");
        assert!(!scored.horizontal);
        assert_eq!(scored.row, 7);
        assert_eq!(scored.col, 7);
        assert_score_only_full_parity(&board, &placed, false, &trie);
    }

    #[test]
    fn gap_and_overlap_reject_both_entry_points() {
        let mut board = [0u8; CELLS];
        let trie = test_trie();
        let gapped = vec![(7, 7, 0, false), (7, 9, 19, false)];
        assert_eq!(placement_score_total(&board, &gapped, true, &trie), None);
        assert!(placement_scored_play(&board, &gapped, true, &trie).is_none());
        board[7 * BOARD_SIZE + 7] = cell(0, false);
        let overlap = vec![(7, 7, 0, false), (7, 8, 19, false)];
        assert_eq!(placement_score_total(&board, &overlap, true, &trie), None);
        assert!(placement_scored_play(&board, &overlap, true, &trie).is_none());
        let mut invalid_board = [0u8; CELLS];
        invalid_board[7 * BOARD_SIZE + 8] = 0x80;
        let through_invalid = vec![(7, 7, 0, false), (7, 9, 19, false)];
        assert_eq!(
            placement_score_total(&invalid_board, &through_invalid, true, &trie),
            None
        );
        assert!(placement_scored_play(&invalid_board, &through_invalid, true, &trie).is_none());
    }

    #[test]
    fn invalid_placed_letter_index_rejects_both_entry_points() {
        let board = [0u8; CELLS];
        let trie = test_trie();
        let ordinary = vec![(7, 7, 26, false), (7, 8, 19, false)];
        assert_eq!(placement_score_total(&board, &ordinary, true, &trie), None);
        assert!(placement_scored_play(&board, &ordinary, true, &trie).is_none());
        let blank = vec![(7, 7, 26, true), (7, 8, 19, false)];
        assert_eq!(placement_score_total(&board, &blank, true, &trie), None);
        assert!(placement_scored_play(&board, &blank, true, &trie).is_none());
    }
}
