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
                if board[row * BOARD_SIZE + col] != 0 {
                    masks.push(0);
                    continue;
                }
                let (dr, dc) = if horizontal { (1i32, 0) } else { (0, 1) };
                let mut before: Vec<u8> = Vec::new();
                let mut cr = row as i32 - dr;
                let mut cc = col as i32 - dc;
                while cr >= 0
                    && cc >= 0
                    && cr < BOARD_SIZE as i32
                    && cc < BOARD_SIZE as i32
                {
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
                let mut after: Vec<u8> = Vec::new();
                cr = row as i32 + dr;
                cc = col as i32 + dc;
                while cr >= 0
                    && cc >= 0
                    && cr < BOARD_SIZE as i32
                    && cc < BOARD_SIZE as i32
                {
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
                masks.push(trie.cross_letter_mask(&before, &after));
            }
        }
    }
    masks
}

pub fn cross_mask_index(row: usize, col: usize, horizontal: bool) -> usize {
    let dir = if horizontal { 0 } else { 1 };
    (row * BOARD_SIZE + col) * 2 + dir
}

#[cfg(test)]
mod tests {
    use super::*;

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
}
