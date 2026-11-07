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
    let mut before = Vec::new();
    while cr >= 0 && cc >= 0 && cr < BOARD_SIZE as i32 && cc < BOARD_SIZE as i32 {
        let cell = board[cr as usize * BOARD_SIZE + cc as usize];
        if cell == 0 {
            break;
        }
        if let Some((letter_idx, _)) = cell_letter(cell) {
            before.push(b'A' + letter_idx);
        }
        cr -= dr;
        cc -= dc;
    }
    before.reverse();
    let (mut cr, mut cc) = (row as i32 + dr, col as i32 + dc);
    let mut after = Vec::new();
    while cr >= 0 && cc >= 0 && cr < BOARD_SIZE as i32 && cc < BOARD_SIZE as i32 {
        let cell = board[cr as usize * BOARD_SIZE + cc as usize];
        if cell == 0 {
            break;
        }
        if let Some((letter_idx, _)) = cell_letter(cell) {
            after.push(b'A' + letter_idx);
        }
        cr += dr;
        cc += dc;
    }
    trie.cross_letter_mask(&before, &after)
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
    let mut affected = [false; CELLS * 2];
    for &(row, col, _, _) in placements {
        let cell = row * BOARD_SIZE + col;
        affected[cell * 2] = true;
        affected[cell * 2 + 1] = true;
        for r in 0..BOARD_SIZE {
            affected[(r * BOARD_SIZE + col) * 2] = true;
        }
        for c in 0..BOARD_SIZE {
            affected[(row * BOARD_SIZE + c) * 2 + 1] = true;
        }
    }
    let mut updated = 0;
    for index in 0..affected.len() {
        if affected[index] {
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
}
