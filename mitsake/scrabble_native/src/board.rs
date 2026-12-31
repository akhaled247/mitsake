pub const BOARD_SIZE: usize = 15;
pub const CENTER: usize = 7;
pub const CELLS: usize = BOARD_SIZE * BOARD_SIZE;
pub const BLANK_RACK_IDX: usize = 26;

#[inline]
pub fn cell_letter(cell: u8) -> Option<(u8, bool)> {
    if cell == 0 {
        return None;
    }
    let blank = (cell & 0x80) != 0;
    let idx = (cell & 0x7f) as usize;
    if idx < 1 || idx > 26 {
        return None;
    }
    Some(((idx - 1) as u8, blank))
}

#[inline]
pub fn coord(fixed: usize, index: usize, horizontal: bool) -> (usize, usize) {
    if horizontal {
        (fixed, index)
    } else {
        (index, fixed)
    }
}

pub fn board_empty(board: &[u8; CELLS]) -> bool {
    if board[CENTER * BOARD_SIZE + CENTER] != 0 {
        return false;
    }
    board.iter().all(|c| *c == 0)
}

pub fn anchors(board: &[u8; CELLS]) -> Vec<(usize, usize)> {
    if board_empty(board) {
        return vec![(CENTER, CENTER)];
    }
    let mut out = Vec::new();
    for row in 0..BOARD_SIZE {
        for col in 0..BOARD_SIZE {
            if board[row * BOARD_SIZE + col] != 0 {
                continue;
            }
            for (dr, dc) in [(0i32, 1), (0, -1), (1, 0), (-1, 0)] {
                let nr = row as i32 + dr;
                let nc = col as i32 + dc;
                if nr >= 0
                    && nc >= 0
                    && (nr as usize) < BOARD_SIZE
                    && (nc as usize) < BOARD_SIZE
                    && board[(nr as usize) * BOARD_SIZE + (nc as usize)] != 0
                {
                    out.push((row, col));
                    break;
                }
            }
        }
    }
    out
}

use crate::trie::Trie;

pub fn pack_cross_masks(board: &[u8; CELLS], trie: &Trie) -> Vec<u32> {
    let mut masks = Vec::with_capacity(CELLS * 2);
    for row in 0..BOARD_SIZE {
        for col in 0..BOARD_SIZE {
            for horizontal in [true, false] {
                masks.push(cross_mask_at(board, row, col, horizontal, trie));
            }
        }
    }
    masks
}

fn cross_mask_at(
    board: &[u8; CELLS],
    row: usize,
    col: usize,
    horizontal: bool,
    trie: &Trie,
) -> u32 {
    if board[row * BOARD_SIZE + col] != 0 {
        return 0;
    }
    let (dr, dc) = if horizontal { (1i32, 0) } else { (0, 1) };
    let (mut cr, mut cc) = (row as i32 - dr, col as i32 - dc);
    // Every contiguous run fits within one board dimension, so keep these
    // bounded cross-word buffers on the stack instead of allocating per cell.
    let mut before = [0u8; BOARD_SIZE];
    let mut before_len = 0;
    while cr >= 0 && cc >= 0 && cr < BOARD_SIZE as i32 && cc < BOARD_SIZE as i32 {
        let cell = board[cr as usize * BOARD_SIZE + cc as usize];
        if cell == 0 {
            break;
        }
        if let Some((letter_idx, _)) = cell_letter(cell) {
            before[before_len] = b'A' + letter_idx;
            before_len += 1;
        }
        cr -= dr;
        cc -= dc;
    }
    before[..before_len].reverse();
    let (mut cr, mut cc) = (row as i32 + dr, col as i32 + dc);
    let mut after = [0u8; BOARD_SIZE];
    let mut after_len = 0;
    while cr >= 0 && cc >= 0 && cr < BOARD_SIZE as i32 && cc < BOARD_SIZE as i32 {
        let cell = board[cr as usize * BOARD_SIZE + cc as usize];
        if cell == 0 {
            break;
        }
        if let Some((letter_idx, _)) = cell_letter(cell) {
            after[after_len] = b'A' + letter_idx;
            after_len += 1;
        }
        cr += dr;
        cc += dc;
    }
    trie.cross_letter_mask(&before[..before_len], &after[..after_len])
}

/// Update cross checks after a placement, preserving every unaffected entry.
/// Horizontal move-generation masks check vertical words in the same column;
/// vertical masks check horizontal words in the same row.
pub fn update_cross_masks(
    board: &[u8; CELLS],
    masks: &mut [u32],
    placements: &[(usize, usize, u8, bool)],
    trie: &Trie,
) -> usize {
    debug_assert_eq!(masks.len(), CELLS * 2);
    // A cross mask is a function only of the contiguous perpendicular occupied
    // segment adjacent to that empty cell. Placing tiles can therefore change
    // masks only on the newly occupied squares themselves and on the empty
    // boundary squares immediately beyond the runs containing each placement.
    // Tracking those boundaries avoids rescanning/recomputing entire rows and
    // columns after every move.
    let mut dirty = [0u64; (CELLS * 2 + 63) / 64];
    let mut mark = |index: usize| {
        dirty[index >> 6] |= 1u64 << (index & 63);
    };
    for &(row, col, _, _) in placements {
        let cell = row * BOARD_SIZE + col;
        masks[cell * 2] = 0;
        masks[cell * 2 + 1] = 0;

        let mut r = row;
        while r > 0 && board[(r - 1) * BOARD_SIZE + col] != 0 {
            r -= 1;
        }
        if r > 0 {
            mark(((r - 1) * BOARD_SIZE + col) * 2);
        }
        let mut r = row;
        while r + 1 < BOARD_SIZE && board[(r + 1) * BOARD_SIZE + col] != 0 {
            r += 1;
        }
        if r + 1 < BOARD_SIZE {
            mark(((r + 1) * BOARD_SIZE + col) * 2);
        }

        let mut c = col;
        while c > 0 && board[row * BOARD_SIZE + c - 1] != 0 {
            c -= 1;
        }
        if c > 0 {
            mark((row * BOARD_SIZE + c - 1) * 2 + 1);
        }
        let mut c = col;
        while c + 1 < BOARD_SIZE && board[row * BOARD_SIZE + c + 1] != 0 {
            c += 1;
        }
        if c + 1 < BOARD_SIZE {
            mark((row * BOARD_SIZE + c + 1) * 2 + 1);
        }
    }
    let mut updated = 0;
    for (word_index, &bits) in dirty.iter().enumerate() {
        let mut bits = bits;
        while bits != 0 {
            let bit = bits.trailing_zeros() as usize;
            bits &= bits - 1;
            let index = word_index * 64 + bit;
            if index >= CELLS * 2 {
                break;
            }
            let cell = index / 2;
            masks[index] = cross_mask_at(
                board,
                cell / BOARD_SIZE,
                cell % BOARD_SIZE,
                index % 2 == 0,
                trie,
            );
            updated += 1;
        }
    }
    updated
}

pub fn cross_mask_index(row: usize, col: usize, horizontal: bool) -> usize {
    let dir = if horizontal { 0 } else { 1 };
    (row * BOARD_SIZE + col) * 2 + dir
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::trie::Trie;

    fn test_trie(words: &[&str]) -> Trie {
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

    #[test]
    fn empty_board_single_center_anchor() {
        let board = [0u8; CELLS];
        assert_eq!(anchors(&board), vec![(CENTER, CENTER)]);
    }

    #[test]
    fn occupied_square_has_neighbor_anchors() {
        let mut board = [0u8; CELLS];
        board[CENTER * BOARD_SIZE + CENTER] = 1; // 'A'
        let a = anchors(&board);
        assert!(a.contains(&(CENTER, CENTER - 1)));
        assert!(a.contains(&(CENTER, CENTER + 1)));
    }

    #[test]
    fn incremental_cross_masks_match_full_recompute_for_crossings_and_blanks() {
        let trie = test_trie(&[
            "CAT", "CAR", "BAR", "BAT", "ART", "TAR", "ATE", "RATE", "RAT",
        ]);
        let mut board = [0u8; CELLS];
        board[7 * BOARD_SIZE + 6] = b'C' - b'A' + 1;
        board[7 * BOARD_SIZE + 8] = b'T' - b'A' + 1;
        board[6 * BOARD_SIZE + 7] = b'A' - b'A' + 1;
        let mut masks = pack_cross_masks(&board, &trie);

        let placements = [(7, 7, b'A' - b'A', false), (7, 9, b'R' - b'A', true)];
        for &(row, col, letter, is_blank) in &placements {
            board[row * BOARD_SIZE + col] = (letter + 1) | if is_blank { 0x80 } else { 0 };
        }
        let updated = update_cross_masks(&board, &mut masks, &placements, &trie);
        assert!(updated < CELLS * 2);
        assert_eq!(masks, pack_cross_masks(&board, &trie));

        let second = [(8, 7, b'T' - b'A', false)];
        board[8 * BOARD_SIZE + 7] = b'T' - b'A' + 1;
        update_cross_masks(&board, &mut masks, &second, &trie);
        assert_eq!(masks, pack_cross_masks(&board, &trie));
    }

    #[test]
    fn cross_mask_stack_buffers_handle_maximum_adjacent_runs() {
        let word = "AAAAAAAAAAAAAAA";
        let trie = test_trie(&[word]);
        let mut board = [0u8; CELLS];
        for index in 0..BOARD_SIZE {
            if index != CENTER {
                board[CENTER * BOARD_SIZE + index] = 1;
                board[index * BOARD_SIZE + CENTER] = 1;
            }
        }

        let expected_a = 1u32 << (b'A' - b'A');
        assert_eq!(
            cross_mask_at(&board, CENTER, CENTER, true, &trie),
            expected_a
        );
        assert_eq!(
            cross_mask_at(&board, CENTER, CENTER, false, &trie),
            expected_a
        );
    }

    #[test]
    fn incremental_cross_masks_match_full_recompute_over_occupancy_sequence() {
        let trie = test_trie(&[
            "AA", "AB", "AC", "AT", "BA", "BAR", "BAT", "CA", "CAR", "CAT", "RA", "RAT", "TA",
            "TAR", "ATE", "RATE",
        ]);
        let mut board = [0u8; CELLS];
        let mut masks = pack_cross_masks(&board, &trie);
        let mut state = 0x5eed_u32;
        let mut placed = 0;

        while placed < 40 {
            state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
            let row = 4 + (state as usize % 7);
            state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
            let col = 4 + (state as usize % 7);
            let cell = row * BOARD_SIZE + col;
            if board[cell] != 0 {
                continue;
            }

            let letter = ((state >> 16) % 26) as u8;
            let is_blank = state & 0x8000 != 0;
            board[cell] = (letter + 1) | if is_blank { 0x80 } else { 0 };
            let placement = [(row, col, letter, is_blank)];
            let updated = update_cross_masks(&board, &mut masks, &placement, &trie);

            assert!(updated > 0);
            assert_eq!(
                masks,
                pack_cross_masks(&board, &trie),
                "incremental masks diverged after placement {placed} at ({row}, {col})"
            );
            placed += 1;
        }
    }
}
