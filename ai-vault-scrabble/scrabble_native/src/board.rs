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

pub fn cross_mask_index(row: usize, col: usize, horizontal: bool) -> usize {
    let dir = if horizontal { 0 } else { 1 };
    (row * BOARD_SIZE + col) * 2 + dir
}
