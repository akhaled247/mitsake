use crate::board::{BOARD_SIZE, CELLS};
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
fn premium_at(row: usize, col: usize) -> u8 {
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
}

fn face_value(letter_idx: u8, is_blank: bool) -> i32 {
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
            });
        }
    }
    let cell = board[row * BOARD_SIZE + col];
    if cell == 0 {
        return None;
    }
    let blank = (cell & 0x80) != 0;
    let letter_idx = (cell & 0x7f) - 1;
    Some(Occupant {
        letter_idx,
        is_blank: blank,
    })
}

fn score_word(
    span: &[(usize, usize)],
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    new_squares: &[(usize, usize, u8, bool)],
) -> i32 {
    let mut letter_sum = 0i32;
    let mut word_mult = 1i32;
    for &(row, col) in span {
        let occ = occupant_at(board, placed, row, col).expect("gap in word");
        let mut value = face_value(occ.letter_idx, occ.is_blank);
        let is_new = new_squares
            .iter()
            .any(|&(r, c, _, _)| r == row && c == col);
        if is_new {
            match premium_at(row, col) {
                1 => value *= 2,
                2 => value *= 3,
                3 => word_mult *= 2,
                4 => word_mult *= 3,
                _ => {}
            }
        }
        letter_sum += value;
    }
    letter_sum * word_mult
}

fn cross_span(
    row: usize,
    col: usize,
    axis_h: bool,
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
) -> (Vec<(usize, usize)>, Option<Vec<u8>>) {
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
        return (vec![(row, col)], None);
    }
    let mut span = Vec::new();
    let mut cr = start_r;
    let mut cc = start_c;
    loop {
        span.push((cr as usize, cc as usize));
        if cr == end_r && cc == end_c {
            break;
        }
        cr += dr;
        cc += dc;
    }
    let mut word = Vec::with_capacity(span.len());
    for &(r, c) in &span {
        let occ = occupant_at(board, placed, r, c).unwrap();
        word.push(b'A' + occ.letter_idx);
    }
    (span, Some(word))
}

/// Mirrors Python placement_score_total(..., enforce_connection=False).
pub fn placement_score_total(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    axis_h: bool,
    trie: &Trie,
) -> Option<i32> {
    if placed.is_empty() {
        return None;
    }
    let row0 = placed[0].0;
    let col0 = placed[0].1;
    for &(r, c, _, _) in placed {
        if board[r * BOARD_SIZE + c] != 0 {
            return None;
        }
    }

    let (span, main_word) = if axis_h {
        let row = row0;
        let mut start = placed.iter().map(|p| p.1).min().unwrap();
        let mut end = placed.iter().map(|p| p.1).max().unwrap();
        while start > 0 && board[row * BOARD_SIZE + (start - 1)] != 0 {
            start -= 1;
        }
        while end < BOARD_SIZE - 1 && board[row * BOARD_SIZE + (end + 1)] != 0 {
            end += 1;
        }
        let span: Vec<(usize, usize)> = (start..=end).map(|col| (row, col)).collect();
        let mut faces = Vec::with_capacity(span.len());
        for &(r, c) in &span {
            if occupant_at(board, placed, r, c).is_none() {
                return None;
            }
            let occ = occupant_at(board, placed, r, c).unwrap();
            faces.push(b'A' + occ.letter_idx);
        }
        (span, faces)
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
        let span: Vec<(usize, usize)> = (start..=end).map(|row| (row, col)).collect();
        let mut faces = Vec::with_capacity(span.len());
        for &(r, c) in &span {
            if occupant_at(board, placed, r, c).is_none() {
                return None;
            }
            let occ = occupant_at(board, placed, r, c).unwrap();
            faces.push(b'A' + occ.letter_idx);
        }
        (span, faces)
    };

    if main_word.len() < 2 || !trie.contains_word(&main_word) {
        return None;
    }

    let mut total = score_word(&span, board, placed, placed);
    for &(pr, pc, _, _) in placed {
        let (cross_span, cross_word) = cross_span(pr, pc, axis_h, board, placed);
        if let Some(cw) = cross_word {
            if cw.len() < 2 || !trie.contains_word(&cw) {
                return None;
            }
            total += score_word(&cross_span, board, placed, placed);
        }
    }
    if placed.len() == 7 {
        total += BINGO_BONUS;
    }
    Some(total)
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
    if placed.is_empty() {
        return None;
    }
    let row0 = placed[0].0;
    let col0 = placed[0].1;
    for &(r, c, _, _) in placed {
        if board[r * BOARD_SIZE + c] != 0 {
            return None;
        }
    }

    let (span, main_word) = if axis_h {
        let row = row0;
        let mut start = placed.iter().map(|p| p.1).min().unwrap();
        let mut end = placed.iter().map(|p| p.1).max().unwrap();
        while start > 0 && board[row * BOARD_SIZE + (start - 1)] != 0 {
            start -= 1;
        }
        while end < BOARD_SIZE - 1 && board[row * BOARD_SIZE + (end + 1)] != 0 {
            end += 1;
        }
        let span: Vec<(usize, usize)> = (start..=end).map(|col| (row, col)).collect();
        let mut faces = Vec::with_capacity(span.len());
        for &(r, c) in &span {
            if occupant_at(board, placed, r, c).is_none() {
                return None;
            }
            let occ = occupant_at(board, placed, r, c).unwrap();
            faces.push(b'A' + occ.letter_idx);
        }
        (span, faces)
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
        let span: Vec<(usize, usize)> = (start..=end).map(|row| (row, col)).collect();
        let mut faces = Vec::with_capacity(span.len());
        for &(r, c) in &span {
            if occupant_at(board, placed, r, c).is_none() {
                return None;
            }
            let occ = occupant_at(board, placed, r, c).unwrap();
            faces.push(b'A' + occ.letter_idx);
        }
        (span, faces)
    };

    if main_word.len() < 2 || !trie.contains_word(&main_word) {
        return None;
    }

    let main_word_str = String::from_utf8(main_word).unwrap_or_default();
    let mut total = score_word(&span, board, placed, placed);
    let mut words = vec![main_word_str.clone()];
    for &(pr, pc, _, _) in placed {
        let (cross_span, cross_word) = cross_span(pr, pc, axis_h, board, placed);
        if let Some(cw) = cross_word {
            if cw.len() < 2 || !trie.contains_word(&cw) {
                return None;
            }
            words.push(String::from_utf8(cw).unwrap_or_default());
            total += score_word(&cross_span, board, placed, placed);
        }
    }
    if placed.len() == 7 {
        total += BINGO_BONUS;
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
    }
}
