use crate::board::{
    anchors, board_empty, cell_letter, coord, cross_mask_index, BLANK_RACK_IDX, BOARD_SIZE,
    CENTER, CELLS,
};
use crate::evaluate::remaining_letters;
use crate::score::{beats_incumbent, placement_score_total, placement_scored_play, ScoredPlacement};
use crate::trie::Trie;

pub struct MaxScoreResult {
    pub max_score: i32,
    pub count: i32,
}

pub struct BestPlayResult {
    pub best: Option<ScoredPlacement>,
    pub count: i32,
}

pub struct AllPlaysResult {
    pub plays: Vec<ScoredPlacement>,
}

struct ScanAcc {
    running_max: i32,
    running_count: i32,
    seen: std::collections::HashSet<Vec<(usize, usize, u8, bool)>>,
    best: Option<ScoredPlacement>,
    track_best: bool,
    track_all: bool,
    /// EX-206: track best by score + leave(remaining rack) instead of score.
    track_equity: bool,
    best_equity: f64,
    orig_counts: [i32; 27],
    /// EX-215: also keep the top-K static-equity plays (empty Vec when off).
    topk: Vec<(f64, ScoredPlacement)>,
    topk_k: usize,
    topk_by_score: bool,
    all: Vec<ScoredPlacement>,
}

pub fn generate_plays_max_score(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> MaxScoreResult {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return MaxScoreResult {
            max_score: 0,
            count: 0,
        };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: false,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    MaxScoreResult {
        max_score: acc.running_max,
        count: acc.running_count,
    }
}

pub fn generate_plays_best(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayResult {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_equity: false,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

/// Best play by static equity: score + leave(remaining rack) (EX-206 inner-eval).
///
/// Mirrors Macondo's truncated-MC inner move model: both simulated sides pick
/// the best static play, not the max-scoring one. Leave scale follows the
/// active leave table (klv2 when loaded, coarse fallback otherwise).
pub fn generate_plays_best_static_equity(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayResult {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: true,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

/// Top-K plays by static equity: score + leave(remaining rack), with their
/// equity values (EX-215 stochastic reply distribution).
pub fn generate_plays_topk_static_equity(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    k: usize,
) -> Vec<(f64, ScoredPlacement)> {
    if k == 0 {
        return Vec::new();
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return Vec::new();
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: true,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: k,
        topk_by_score: false,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    acc.topk
}

/// Top-K plays by score only (EX-216). No leave lookup.
pub fn generate_plays_topk_score(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    k: usize,
) -> Vec<(f64, ScoredPlacement)> {
    if k == 0 {
        return Vec::new();
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return Vec::new();
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: false,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: k,
        topk_by_score: true,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    acc.topk
}

pub fn generate_plays_all(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> AllPlaysResult {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return AllPlaysResult { plays: Vec::new() };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: true,
        track_equity: false,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
            );
        }
    }
    AllPlaysResult {
        plays: acc.all,
    }
}

fn scan_line(
    board: &[u8; CELLS],
    trie: &Trie,
    counts: &mut [i32; 27],
    anchors: &std::collections::HashSet<(usize, usize)>,
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
    acc: &mut ScanAcc,
    cross_masks: &[u32],
) {
    let board_empty = board_empty(board);

    let mask_at = |index: usize| -> u32 {
        let (row, col) = coord(fixed, index, horizontal);
        let idx = cross_mask_index(row, col, horizontal);
        cross_masks.get(idx).copied().unwrap_or(0)
    };

    let covers = |placed: &[(usize, usize, u8, bool)]| -> bool {
        if board_empty {
            return placed
                .iter()
                .any(|&(row, col, _, _)| row == CENTER && col == CENTER);
        }
        placed
            .iter()
            .any(|&(row, col, _, _)| anchors.contains(&(row, col)))
    };

    let mut record = |placed: &[(usize, usize, u8, bool)]| {
        if placed.is_empty() || !covers(placed) {
            return;
        }
        let key: Vec<(usize, usize, u8, bool)> = {
            let mut k = placed.to_vec();
            k.sort_by(|a, b| (a.0, a.1, a.2, a.3).cmp(&(b.0, b.1, b.2, b.3)));
            k
        };
        if acc.seen.contains(&key) {
            return;
        }
        if acc.topk_by_score {
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.seen.insert(key);
                acc.running_count += 1;
                acc.topk.push((scored.score as f64, scored));
                acc.topk.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
                acc.topk.truncate(acc.topk_k);
            }
            return;
        }
        if acc.track_equity {
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.seen.insert(key);
                acc.running_count += 1;
                let (leave_letters, leave_blanks) = remaining_letters(&acc.orig_counts, placed);
                let static_equity =
                    scored.score as f64 + crate::evaluate::leave_value(&leave_letters, &leave_blanks);
                if acc.best.is_none() || static_equity > acc.best_equity {
                    acc.best_equity = static_equity;
                    acc.best = Some(scored.clone());
                }
                if acc.topk_k > 0 {
                    acc.topk.push((static_equity, scored));
                    acc.topk.sort_by(|a, b| {
                        b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal)
                    });
                    acc.topk.truncate(acc.topk_k);
                }
            }
            return;
        }
        if acc.track_best {
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.seen.insert(key);
                acc.running_count += 1;
                if acc.best.is_none() || beats_incumbent(&scored, acc.best.as_ref().unwrap()) {
                    acc.best = Some(scored);
                }
            }
            return;
        }
        if acc.track_all {
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.seen.insert(key);
                acc.running_count += 1;
                acc.all.push(scored);
            }
            return;
        }
        if let Some(total) = placement_score_total(board, placed, horizontal, trie) {
            acc.seen.insert(key);
            acc.running_count += 1;
            if total > acc.running_max {
                acc.running_max = total;
            }
        }
    };

    fn cell_at(board: &[u8; CELLS], fixed: usize, index: usize, horizontal: bool) -> u8 {
        let (row, col) = coord(fixed, index, horizontal);
        board[row * BOARD_SIZE + col]
    }

    fn walk(
        trie: &Trie,
        board: &[u8; CELLS],
        counts: &mut [i32; 27],
        horizontal: bool,
        fixed: usize,
        node: u32,
        index: usize,
        placed: &mut Vec<(usize, usize, u8, bool)>,
        mask_at: &dyn Fn(usize) -> u32,
        record: &mut dyn FnMut(&[(usize, usize, u8, bool)]),
    ) {
        if index > 0 || !placed.is_empty() {
            if trie.is_terminal(node) {
                let next_empty = index == BOARD_SIZE || cell_at(board, fixed, index, horizontal) == 0;
                if next_empty {
                    record(placed);
                }
            }
        }
        if index >= BOARD_SIZE {
            return;
        }
        let cell = cell_at(board, fixed, index, horizontal);
        if cell != 0 {
            if let Some((letter_idx, _)) = cell_letter(cell) {
                if let Some(child) = trie.child(node, letter_idx) {
                    walk(
                        trie,
                        board,
                        counts,
                        horizontal,
                        fixed,
                        child,
                        index + 1,
                        placed,
                        mask_at,
                        record,
                    );
                }
            }
            return;
        }
        let mask = mask_at(index);
        let (row, col) = coord(fixed, index, horizontal);
        let (letters, children) = trie.edges(node);
        for (pos, &letter_idx) in letters.iter().enumerate() {
            if (mask & (1u32 << letter_idx)) == 0 {
                continue;
            }
            let on_rack = counts[letter_idx as usize];
            if on_rack > 0 {
                counts[letter_idx as usize] = on_rack - 1;
                placed.push((row, col, letter_idx, false));
                walk(
                    trie,
                    board,
                    counts,
                    horizontal,
                    fixed,
                    children[pos],
                    index + 1,
                    placed,
                    mask_at,
                    record,
                );
                placed.pop();
                counts[letter_idx as usize] = on_rack;
            }
        }
        let blanks = counts[BLANK_RACK_IDX];
        if blanks > 0 {
            for (pos, &letter_idx) in letters.iter().enumerate() {
                if (mask & (1u32 << letter_idx)) == 0 {
                    continue;
                }
                counts[BLANK_RACK_IDX] = blanks - 1;
                placed.push((row, col, letter_idx, true));
                walk(
                    trie,
                    board,
                    counts,
                    horizontal,
                    fixed,
                    children[pos],
                    index + 1,
                    placed,
                    mask_at,
                    record,
                );
                placed.pop();
            }
            counts[BLANK_RACK_IDX] = blanks;
        }
    }

    let last_anchor = anchor_indexes[anchor_indexes.len() - 1];
    for start in 0..=last_anchor {
        if start > 0 && cell_at(board, fixed, start - 1, horizontal) != 0 {
            continue;
        }
        if anchor_indexes.iter().all(|&a| a < start) {
            continue;
        }
        let mut placed: Vec<(usize, usize, u8, bool)> = Vec::new();
        walk(
            trie,
            board,
            counts,
            horizontal,
            fixed,
            0,
            start,
            &mut placed,
            &mask_at,
            &mut record,
        );
    }
}
