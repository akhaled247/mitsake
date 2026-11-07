use crate::board::{
    anchors, board_empty, cell_letter, coord, cross_mask_index, BLANK_RACK_IDX, BOARD_SIZE, CELLS,
    CENTER,
};
use crate::evaluate::remaining_letters;
use crate::score::{
    beats_incumbent, placement_score_total, placement_scored_play, ScoredPlacement,
};
use crate::trie::Trie;
use std::cell::{Cell, RefCell};
use std::collections::HashMap;
use std::thread;
use std::time::Instant;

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

/// Immutable board-only data used by move generation. A depth-2 search asks for
/// replies on the same post-root board with many different racks, so anchors
/// and per-lane anchor indexes can be shared across those calls.
pub struct MovegenBoardContext {
    board: [u8; CELLS],
    anchor_set: std::collections::HashSet<(usize, usize)>,
    lane_anchor_indexes: Vec<Vec<usize>>,
}

impl MovegenBoardContext {
    pub fn new(board: &[u8; CELLS]) -> Self {
        let anchor_set: std::collections::HashSet<(usize, usize)> =
            anchors(board).into_iter().collect();
        let mut lane_anchor_indexes = vec![Vec::new(); 2 * BOARD_SIZE];
        for (direction_index, horizontal) in [true, false].into_iter().enumerate() {
            for fixed in 0..BOARD_SIZE {
                let indexes = (0..BOARD_SIZE)
                    .filter(|&index| {
                        let (row, col) = coord(fixed, index, horizontal);
                        anchor_set.contains(&(row, col))
                    })
                    .collect();
                lane_anchor_indexes[direction_index * BOARD_SIZE + fixed] = indexes;
            }
        }
        Self {
            board: *board,
            anchor_set,
            lane_anchor_indexes,
        }
    }

    fn lane_anchor_indexes(&self, horizontal: bool, fixed: usize) -> &[usize] {
        let direction_index = if horizontal { 0 } else { 1 };
        &self.lane_anchor_indexes[direction_index * BOARD_SIZE + fixed]
    }
}

thread_local! {
    static MOVEGEN_CONTEXT_CACHE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_CONTEXT_CACHE: RefCell<HashMap<[u8; CELLS], MovegenBoardContext>> = RefCell::new(HashMap::new());
    static MOVEGEN_CONTEXTS_BUILT: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_CONTEXTS_REUSED: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_DEADLINE: Cell<Option<Instant>> = const { Cell::new(None) };
    static MOVEGEN_DEADLINE_INTERRUPTED: Cell<bool> = const { Cell::new(false) };
    #[cfg(test)]
    static MOVEGEN_TEST_VISIT_BUDGET: Cell<Option<usize>> = const { Cell::new(None) };
    #[cfg(test)]
    static MOVEGEN_TEST_VISIT_COUNT: Cell<usize> = const { Cell::new(0) };
}

/// Installs a cooperative deadline for GADDAG traversals on the current thread.
/// The normal move-generation APIs remain exhaustive when no guard is active.
pub struct MovegenDeadlineGuard {
    previous_deadline: Option<Instant>,
    previous_interrupted: bool,
}

impl MovegenDeadlineGuard {
    pub fn new(deadline: Option<Instant>) -> Self {
        let previous_deadline = MOVEGEN_DEADLINE.with(|slot| slot.replace(deadline));
        let previous_interrupted = MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.replace(false));
        Self {
            previous_deadline,
            previous_interrupted,
        }
    }

    pub fn was_interrupted(&self) -> bool {
        MOVEGEN_DEADLINE_INTERRUPTED.with(Cell::get)
    }
}

impl Drop for MovegenDeadlineGuard {
    fn drop(&mut self) {
        MOVEGEN_DEADLINE.with(|slot| slot.set(self.previous_deadline));
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(self.previous_interrupted));
    }
}

fn movegen_deadline_expired() -> bool {
    if MOVEGEN_DEADLINE_INTERRUPTED.with(Cell::get) {
        return true;
    }
    #[cfg(test)]
    if MOVEGEN_TEST_VISIT_BUDGET.with(|slot| {
        let Some(remaining) = slot.get() else {
            return false;
        };
        MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(count.get() + 1));
        if remaining == 0 {
            return true;
        }
        slot.set(Some(remaining - 1));
        false
    }) {
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(true));
        return true;
    }
    let expired = MOVEGEN_DEADLINE.with(|slot| {
        slot.get()
            .is_some_and(|deadline| Instant::now() >= deadline)
    });
    if expired {
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(true));
    }
    expired
}

pub struct MovegenContextCacheGuard;

impl MovegenContextCacheGuard {
    pub fn new(enabled: bool) -> Self {
        MOVEGEN_CONTEXT_CACHE.with(|cache| cache.borrow_mut().clear());
        MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(0));
        MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(0));
        MOVEGEN_CONTEXT_CACHE_ENABLED.with(|flag| flag.set(enabled));
        Self
    }

    pub fn stats(&self) -> (u32, u32) {
        let built = MOVEGEN_CONTEXTS_BUILT.with(Cell::get);
        let reused = MOVEGEN_CONTEXTS_REUSED.with(Cell::get);
        (built, reused)
    }
}

impl Drop for MovegenContextCacheGuard {
    fn drop(&mut self) {
        MOVEGEN_CONTEXT_CACHE_ENABLED.with(|flag| flag.set(false));
        MOVEGEN_CONTEXT_CACHE.with(|cache| cache.borrow_mut().clear());
    }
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
    track_bingo_patterns: bool,
    bingo_patterns: std::collections::BTreeSet<[u8; 27]>,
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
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
    let cached = MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get);
    if cached {
        MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            let context = if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                context
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                cache.get(board).expect("inserted movegen context")
            };
            generate_plays_best_with_context(board, rack_counts, cross_masks, trie, context)
        })
    } else {
        let context = MovegenBoardContext::new(board);
        generate_plays_best_with_context(board, rack_counts, cross_masks, trie, &context)
    }
}

#[cfg(test)]
mod movegen_context_tests {
    use super::{
        generate_plays_all, generate_plays_all_parallel, generate_plays_best,
        generate_plays_best_with_context, MovegenBoardContext, MovegenContextCacheGuard,
        MovegenDeadlineGuard, MOVEGEN_TEST_VISIT_BUDGET, MOVEGEN_TEST_VISIT_COUNT,
    };
    use crate::board::{BOARD_SIZE, CELLS, CENTER};
    use crate::trie::Trie;
    use std::cell::Cell;
    use std::time::Instant;

    fn trie(words: &[&str]) -> Trie {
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

    fn assert_same(old: &super::BestPlayResult, cached: &super::BestPlayResult) {
        assert_eq!(old.count, cached.count);
        assert_eq!(
            old.best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score)),
            cached
                .best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score))
        );
    }

    #[test]
    fn cached_board_context_matches_uncached_results_and_reuses_repeated_board() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let uncached_guard = MovegenContextCacheGuard::new(false);
        let old_empty = generate_plays_best(&board, &rack, &masks, &lexicon);
        drop(uncached_guard);
        let guard = MovegenContextCacheGuard::new(true);
        let cached_empty = generate_plays_best(&board, &rack, &masks, &lexicon);
        let cached_empty_again = generate_plays_best(&board, &rack, &masks, &lexicon);
        assert_same(&old_empty, &cached_empty);
        assert_same(&old_empty, &cached_empty_again);

        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let mut rack2 = [0i32; 27];
        rack2[0] = 1;
        rack2[18] = 1;
        rack2[4] = 1;
        rack2[26] = 1;
        let context = MovegenBoardContext::new(&board);
        let old_occupied =
            generate_plays_best_with_context(&board, &rack2, &masks, &lexicon, &context);
        let cached_occupied = generate_plays_best(&board, &rack2, &masks, &lexicon);
        assert_same(&old_occupied, &cached_occupied);
        let (_, reused) = guard.stats();
        assert_eq!(
            reused, 1,
            "repeated lookup of the same board must reuse its context"
        );
    }

    #[test]
    fn parallel_lane_generation_matches_serial_ordered_play_list() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let serial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let parallel = generate_plays_all_parallel(&board, &rack, &masks, &lexicon, 4).plays;
        let key = |plays: &[super::ScoredPlacement]| {
            plays
                .iter()
                .map(|play| (play.placements.clone(), play.horizontal, play.score))
                .collect::<Vec<_>>()
        };
        assert_eq!(key(&serial), key(&parallel));

        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let serial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let parallel = generate_plays_all_parallel(&board, &rack, &masks, &lexicon, 4).plays;
        assert_eq!(key(&serial), key(&parallel));
    }

    #[test]
    fn future_deadline_preserves_exhaustive_movegen_results() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let exhaustive = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let deadline_guard =
            MovegenDeadlineGuard::new(Some(Instant::now() + std::time::Duration::from_secs(30)));
        let bounded = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        assert_eq!(exhaustive.len(), bounded.len());
        assert!(!deadline_guard.was_interrupted());
    }

    #[test]
    fn expired_deadline_stops_traversal_and_marks_the_partial_result() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let deadline_guard =
            MovegenDeadlineGuard::new(Some(Instant::now() - std::time::Duration::from_millis(1)));
        let partial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        assert!(deadline_guard.was_interrupted());
        assert!(partial.is_empty());
    }

    #[test]
    fn deadline_can_return_legal_partial_root_and_reply_results_with_bounded_visits() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let mut partial_root = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let plays = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted() && !plays.is_empty() {
                partial_root = Some((plays, checks, budget));
                break;
            }
        }
        let (partial_root, root_checks, root_budget) =
            partial_root.expect("a deadline after the first legal root must retain it");
        assert!(partial_root.iter().all(|play| play.score > 0));
        assert!(root_checks <= root_budget + 1);

        let mut partial_reply = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let reply = generate_plays_best(&board, &rack, &masks, &lexicon).best;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted() && reply.is_some() {
                partial_reply = Some((reply, checks, budget));
                break;
            }
        }
        let (partial_reply, reply_checks, reply_budget) =
            partial_reply.expect("a deadline after the first legal reply must retain it");
        assert!(partial_reply.unwrap().score > 0);
        assert!(reply_checks <= reply_budget + 1);
    }
}

pub fn generate_plays_best_with_context(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> BestPlayResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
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
    let lanes = movegen_lanes(&anchor_set);
    let mut acc = all_plays_acc();
    let mut counts = *rack_counts;
    for (horizontal, fixed, anchor_indexes) in lanes {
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
    AllPlaysResult { plays: acc.all }
}

/// Generate the root play list by independent board lanes. Each lane owns its
/// rack scratch and deduplication set; merging in lane order preserves the
/// serial generator's stable output and removes duplicates shared across lanes.
pub fn generate_plays_all_parallel(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    workers: usize,
) -> AllPlaysResult {
    let anchor_set: std::collections::HashSet<(usize, usize)> =
        anchors(board).into_iter().collect();
    if anchor_set.is_empty() {
        return AllPlaysResult { plays: Vec::new() };
    }
    let lanes = movegen_lanes(&anchor_set);
    let worker_count = workers.max(1).min(lanes.len());
    let lane_results = thread::scope(|scope| {
        let mut handles = Vec::with_capacity(worker_count);
        for worker in 0..worker_count {
            let lanes_ref = &lanes;
            let anchor_ref = &anchor_set;
            handles.push(scope.spawn(move || {
                let mut local = Vec::new();
                for (lane_index, (horizontal, fixed, anchor_indexes)) in lanes_ref
                    .iter()
                    .enumerate()
                    .filter(|(index, _)| *index % worker_count == worker)
                {
                    let mut acc = all_plays_acc();
                    let mut counts = *rack_counts;
                    scan_line(
                        board,
                        trie,
                        &mut counts,
                        anchor_ref,
                        *horizontal,
                        *fixed,
                        anchor_indexes,
                        &mut acc,
                        cross_masks,
                    );
                    local.push((lane_index, acc.all));
                }
                local
            }));
        }
        let mut combined = Vec::with_capacity(lanes.len());
        for handle in handles {
            combined.extend(handle.join().expect("parallel movegen worker panicked"));
        }
        combined
    });
    let mut lane_results = lane_results;
    lane_results.sort_by_key(|(lane_index, _)| *lane_index);
    let mut seen = std::collections::HashSet::new();
    let mut plays = Vec::new();
    for (_, lane_plays) in lane_results {
        for play in lane_plays {
            let mut identity = play.placements.clone();
            identity.sort();
            if seen.insert(identity) {
                plays.push(play);
            }
        }
    }
    AllPlaysResult { plays }
}

fn all_plays_acc() -> ScanAcc {
    ScanAcc {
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
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
    }
}

fn movegen_lanes(
    anchor_set: &std::collections::HashSet<(usize, usize)>,
) -> Vec<(bool, usize, Vec<usize>)> {
    let mut lanes = Vec::new();
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if !anchor_indexes.is_empty() {
                lanes.push((horizontal, fixed, anchor_indexes));
            }
        }
    }
    lanes
}

/// Collect played-letter multisets for seven-tile plays without scoring or
/// retaining every placement. The caller supplies seven blanks so this
/// enumerates all board-feasible bingo words and expands blank substitutions.
pub fn generate_bingo_letter_patterns(
    board: &[u8; CELLS],
    cross_masks: &[u32],
    trie: &Trie,
) -> std::collections::BTreeSet<[u8; 27]> {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return std::collections::BTreeSet::new();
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
        track_bingo_patterns: true,
        bingo_patterns: std::collections::BTreeSet::new(),
    };
    let mut counts = [0i32; 27];
    counts[BLANK_RACK_IDX] = 7;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if !anchor_indexes.is_empty() {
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
    }
    acc.bingo_patterns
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
        if acc.track_bingo_patterns {
            if placed.len() == 7 {
                let mut pattern = [0u8; 27];
                for &(_, _, letter, _) in placed {
                    pattern[letter as usize] += 1;
                }
                acc.bingo_patterns.insert(pattern);
            }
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
                acc.topk
                    .sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
                acc.topk.truncate(acc.topk_k);
            }
            return;
        }
        if acc.track_equity {
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.seen.insert(key);
                acc.running_count += 1;
                let (leave_letters, leave_blanks) = remaining_letters(&acc.orig_counts, placed);
                let static_equity = scored.score as f64
                    + crate::evaluate::leave_value(&leave_letters, &leave_blanks);
                if acc.best.is_none() || static_equity > acc.best_equity {
                    acc.best_equity = static_equity;
                    acc.best = Some(scored.clone());
                }
                if acc.topk_k > 0 {
                    acc.topk.push((static_equity, scored));
                    acc.topk
                        .sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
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
        if movegen_deadline_expired() {
            return;
        }
        if index > 0 || !placed.is_empty() {
            if trie.is_terminal(node) {
                let next_empty =
                    index == BOARD_SIZE || cell_at(board, fixed, index, horizontal) == 0;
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
