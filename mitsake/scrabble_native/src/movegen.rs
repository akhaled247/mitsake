use crate::board::{
    anchors, board_empty, cell_letter, coord, cross_mask_index, BLANK_RACK_IDX, BOARD_SIZE, CELLS,
    CENTER,
};
use crate::evaluate::remaining_letters;
use crate::rules::RACK_SIZE;
use crate::score::{
    beats_incumbent, face_value, placement_score_total, placement_scored_play, premium_at,
    ScoredPlacement,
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

pub struct StreamingPlaysResult {
    pub generation_complete: bool,
    pub deadline_interrupted: bool,
    pub generated: usize,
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

    /// Derive a child-board context by updating anchors touched by a placement.
    /// The caller supplies the completed child board and the cells placed on it.
    /// All other anchor memberships are unchanged because anchors depend only on
    /// occupancy and orthogonal adjacency.
    #[cfg(test)]
    pub fn after_placements(
        &self,
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> Self {
        let mut affected = [false; CELLS];
        for &(row, col, _, _) in placements {
            debug_assert!(row < BOARD_SIZE && col < BOARD_SIZE);
            let cell = row * BOARD_SIZE + col;
            debug_assert_eq!(
                self.board[cell], 0,
                "placement must fill an empty parent cell"
            );
            debug_assert_ne!(board[cell], 0, "placement must occupy its child cell");
            affected[cell] = true;
            if row > 0 {
                affected[cell - BOARD_SIZE] = true;
            }
            if row + 1 < BOARD_SIZE {
                affected[cell + BOARD_SIZE] = true;
            }
            if col > 0 {
                affected[cell - 1] = true;
            }
            if col + 1 < BOARD_SIZE {
                affected[cell + 1] = true;
            }
        }

        let mut anchor_set = self.anchor_set.clone();
        let mut changed_anchors = Vec::with_capacity(placements.len() * 5);
        for (cell, is_affected) in affected.iter().copied().enumerate() {
            if !is_affected {
                continue;
            }
            let row = cell / BOARD_SIZE;
            let col = cell % BOARD_SIZE;
            let is_anchor = board[cell] == 0
                && ((row > 0 && board[cell - BOARD_SIZE] != 0)
                    || (row + 1 < BOARD_SIZE && board[cell + BOARD_SIZE] != 0)
                    || (col > 0 && board[cell - 1] != 0)
                    || (col + 1 < BOARD_SIZE && board[cell + 1] != 0));
            let was_anchor = anchor_set.contains(&(row, col));
            if is_anchor {
                anchor_set.insert((row, col));
            } else {
                anchor_set.remove(&(row, col));
            }
            if is_anchor != was_anchor {
                changed_anchors.push((row, col, is_anchor));
            }
        }
        if board_empty(board) {
            anchor_set.clear();
            anchor_set.insert((CENTER, CENTER));
        }

        let mut lane_anchor_indexes = self.lane_anchor_indexes.clone();
        for (row, col, new_anchor) in changed_anchors {
            set_lane_anchor(&mut lane_anchor_indexes[row], col, new_anchor);
            set_lane_anchor(&mut lane_anchor_indexes[BOARD_SIZE + col], row, new_anchor);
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

#[cfg(test)]
fn set_lane_anchor(indexes: &mut Vec<usize>, index: usize, present: bool) {
    match indexes.binary_search(&index) {
        Ok(position) if !present => {
            indexes.remove(position);
        }
        Err(position) if present => indexes.insert(position, index),
        _ => {}
    }
}

thread_local! {
    static MOVEGEN_CONTEXT_CACHE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_CONTEXT_CACHE: RefCell<HashMap<[u8; CELLS], MovegenBoardContext>> = RefCell::new(HashMap::new());
    static MOVEGEN_CONTEXTS_BUILT: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_CONTEXTS_REUSED: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_DEADLINE: Cell<Option<Instant>> = const { Cell::new(None) };
    static MOVEGEN_DEADLINE_INTERRUPTED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_NODE_COUNT_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_NODE_COUNT: Cell<u64> = const { Cell::new(0) };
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

struct MovegenNodeCountGuard;

impl MovegenNodeCountGuard {
    fn new() -> Self {
        MOVEGEN_NODE_COUNT.with(|count| count.set(0));
        MOVEGEN_NODE_COUNT_ENABLED.with(|enabled| enabled.set(true));
        Self
    }

    fn count(&self) -> u64 {
        MOVEGEN_NODE_COUNT.with(Cell::get)
    }
}

impl Drop for MovegenNodeCountGuard {
    fn drop(&mut self) {
        MOVEGEN_NODE_COUNT_ENABLED.with(|enabled| enabled.set(false));
    }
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

/// Prime the opt-in per-decision context cache for a child board formed by a
/// move. Repeated reply racks for that candidate then reuse the delta-derived
/// context instead of rebuilding anchors and lane indexes from scratch.
#[cfg(test)]
pub fn cache_child_context_after_placements(
    parent: &[u8; CELLS],
    child: &[u8; CELLS],
    placements: &[(usize, usize, u8, bool)],
) {
    if !MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return;
    }
    MOVEGEN_CONTEXT_CACHE.with(|cache| {
        let mut cache = cache.borrow_mut();
        if cache.contains_key(child) {
            MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
            return;
        }
        if !cache.contains_key(parent) {
            cache.insert(*parent, MovegenBoardContext::new(parent));
            MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
        }
        let child_context = cache
            .get(parent)
            .expect("parent movegen context is cached")
            .after_placements(child, placements);
        cache.insert(*child, child_context);
        MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
    });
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
    track_softmax: bool,
    softmax_compact_dedup: bool,
    softmax_temperature: f64,
    softmax_max: f64,
    softmax_sum: f64,
    softmax_observed_value: Option<f64>,
    softmax_observed_key: u128,
    softmax_seen: std::collections::HashSet<u128>,
    softmax_sample_rng: Option<u64>,
    softmax_sampled: Option<(f64, ScoredPlacement)>,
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
    if MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_max_score_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    context,
                )
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_max_score_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    cache.get(board).expect("inserted movegen context"),
                )
            }
        });
    }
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
            );
        }
    }
    MaxScoreResult {
        max_score: acc.running_max,
        count: acc.running_count,
    }
}

fn generate_plays_max_score_with_context(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> MaxScoreResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return MaxScoreResult {
            max_score: 0,
            count: 0,
        };
    }
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                anchor_indexes,
                &mut acc,
                cross_masks,
                None,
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
        cache_child_context_after_placements, generate_plays_all, generate_plays_all_parallel,
        generate_plays_best, generate_plays_best_static_equity, generate_plays_best_with_context,
        generate_plays_max_score,
        MovegenBoardContext, MovegenContextCacheGuard, MovegenDeadlineGuard,
        MOVEGEN_TEST_VISIT_BUDGET, MOVEGEN_TEST_VISIT_COUNT,
    };
    use crate::board::{pack_cross_masks, BOARD_SIZE, CELLS, CENTER};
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

    fn apply_fixture_placements(
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> [u8; CELLS] {
        let mut child = *board;
        for &(row, col, letter, blank) in placements {
            child[row * BOARD_SIZE + col] = (letter + 1) | if blank { 0x80 } else { 0 };
        }
        child
    }

    fn assert_incremental_context_matches(
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> [u8; CELLS] {
        let child = apply_fixture_placements(board, placements);
        let incremental = MovegenBoardContext::new(board).after_placements(&child, placements);
        let rebuilt = MovegenBoardContext::new(&child);
        assert_eq!(incremental.board, rebuilt.board);
        assert_eq!(incremental.anchor_set, rebuilt.anchor_set);
        assert_eq!(incremental.lane_anchor_indexes, rebuilt.lane_anchor_indexes);
        child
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
    fn incremental_child_context_matches_full_rebuild_on_occupancy_regimes() {
        let empty = [0u8; CELLS];
        let opening = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let opening_board = assert_incremental_context_matches(&empty, &opening);

        let midgame = [
            (CENTER - 1, CENTER, 2, false),
            (CENTER + 1, CENTER, 19, true),
            (CENTER, CENTER - 1, 0, false),
        ];
        let midgame_board = assert_incremental_context_matches(&opening_board, &midgame);

        let mut crowded_board = [0u8; CELLS];
        let crowded_forced_empty = [1 * BOARD_SIZE + 7, 2 * BOARD_SIZE + 7, 3 * BOARD_SIZE + 7];
        for row in 2..BOARD_SIZE - 2 {
            for col in 2..BOARD_SIZE - 2 {
                let cell = row * BOARD_SIZE + col;
                if (row * 17 + col * 13) % 4 == 0 && !crowded_forced_empty.contains(&cell) {
                    crowded_board[cell] = ((row + col) % 26 + 1) as u8;
                }
            }
        }
        let crowded = [(1, 7, 4, false), (2, 7, 19, false), (3, 7, 0, true)];
        assert_incremental_context_matches(&crowded_board, &crowded);

        let mut board = midgame_board;
        let mut state = 0x9e37_79b9_u32;
        for step in 0..64 {
            let mut chosen = None;
            for _ in 0..CELLS * 2 {
                state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                let cell = (state as usize) % CELLS;
                if board[cell] != 0 {
                    continue;
                }
                let row = cell / BOARD_SIZE;
                let col = cell % BOARD_SIZE;
                let connected = (row > 0 && board[cell - BOARD_SIZE] != 0)
                    || (row + 1 < BOARD_SIZE && board[cell + BOARD_SIZE] != 0)
                    || (col > 0 && board[cell - 1] != 0)
                    || (col + 1 < BOARD_SIZE && board[cell + 1] != 0);
                if connected {
                    chosen = Some((row, col));
                    break;
                }
            }
            let (row, col) = chosen.expect("fixture growth has an adjacent empty cell");
            let placement = [(row, col, (step % 26) as u8, step % 7 == 0)];
            board = assert_incremental_context_matches(&board, &placement);
        }
    }

    #[test]
    fn incremental_context_preserves_cached_move_outputs() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let parent = [0u8; CELLS];
        let placements = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let child = apply_fixture_placements(&parent, &placements);
        let context = MovegenBoardContext::new(&parent).after_placements(&child, &placements);
        let rebuilt = MovegenBoardContext::new(&child);
        let masks = pack_cross_masks(&child, &lexicon);
        let mut rack = [0i32; 27];
        rack[2] = 1;
        rack[4] = 1;
        rack[18] = 1;
        rack[26] = 1;
        let expected = generate_plays_best_with_context(&child, &rack, &masks, &lexicon, &rebuilt);
        let actual = generate_plays_best_with_context(&child, &rack, &masks, &lexicon, &context);
        assert_same(&expected, &actual);
    }

    #[test]
    fn primed_child_context_matches_full_reply_results_and_is_reused() {
        let lexicon = trie(&["AT", "ATE", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let parent = [0u8; CELLS];
        let placements = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let child = apply_fixture_placements(&parent, &placements);
        let masks = pack_cross_masks(&child, &lexicon);
        let mut racks = [[0i32; 27]; 3];
        racks[0][2] = 1;
        racks[0][4] = 1;
        racks[1][18] = 1;
        racks[1][0] = 1;
        racks[2][26] = 1;
        racks[2][19] = 1;
        let expected: Vec<_> = racks
            .iter()
            .map(|rack| generate_plays_max_score(&child, rack, &masks, &lexicon))
            .collect();

        let guard = MovegenContextCacheGuard::new(true);
        cache_child_context_after_placements(&parent, &child, &placements);
        let actual: Vec<_> = racks
            .iter()
            .map(|rack| generate_plays_max_score(&child, rack, &masks, &lexicon))
            .collect();

        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.max_score, plain.max_score);
            assert_eq!(cached.count, plain.count);
        }
        assert_eq!(guard.stats(), (2, 3));
    }

    #[test]
    #[ignore = "bounded release-mode EX-256 timing batch"]
    fn benchmark_incremental_child_context_construction() {
        let empty = [0u8; CELLS];
        let opening = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let opening_child = apply_fixture_placements(&empty, &opening);

        let mut midgame_parent = [0u8; CELLS];
        for col in (CENTER - 5)..=(CENTER + 5) {
            midgame_parent[CENTER * BOARD_SIZE + col] = ((col % 26) + 1) as u8;
        }
        let midgame = [(CENTER - 1, CENTER, 2, false), (CENTER + 1, CENTER, 19, true)];
        let midgame_child = apply_fixture_placements(&midgame_parent, &midgame);

        let mut crowded_parent = [0u8; CELLS];
        let forced_empty = [7, BOARD_SIZE + 7, 2 * BOARD_SIZE + 7];
        for row in 1..BOARD_SIZE - 1 {
            for col in 1..BOARD_SIZE - 1 {
                let cell = row * BOARD_SIZE + col;
                if (row * 17 + col * 13) % 3 != 0 && !forced_empty.contains(&cell) {
                    crowded_parent[cell] = ((row + col) % 26 + 1) as u8;
                }
            }
        }
        let crowded = [(0, 7, 4, false), (1, 7, 19, false), (0, 8, 0, true)];
        let crowded_child = apply_fixture_placements(&crowded_parent, &crowded);

        let fixtures = vec![
            ("opening", empty, opening_child, opening.to_vec()),
            ("midgame", midgame_parent, midgame_child, midgame.to_vec()),
            ("crowded", crowded_parent, crowded_child, crowded.to_vec()),
        ];
        let operations = 10_000usize;
        let mut fixture_median_ratios = Vec::new();
        for (name, parent, child, placements) in fixtures {
            let parent_context = MovegenBoardContext::new(&parent);
            let mut full_ns = Vec::new();
            let mut incremental_ns = Vec::new();
            for repetition in 0..3 {
                let full = || {
                    let started = Instant::now();
                    for _ in 0..operations {
                        std::hint::black_box(MovegenBoardContext::new(std::hint::black_box(
                            &child,
                        )));
                    }
                    started.elapsed().as_nanos()
                };
                let incremental = || {
                    let started = Instant::now();
                    for _ in 0..operations {
                        std::hint::black_box(parent_context.after_placements(
                            std::hint::black_box(&child),
                            std::hint::black_box(&placements),
                        ));
                    }
                    started.elapsed().as_nanos()
                };
                let (full_elapsed, incremental_elapsed) = if repetition % 2 == 0 {
                    (full(), incremental())
                } else {
                    let incremental_elapsed = incremental();
                    let full_elapsed = full();
                    (full_elapsed, incremental_elapsed)
                };
                full_ns.push(full_elapsed);
                incremental_ns.push(incremental_elapsed);
            }
            let ratios: Vec<f64> = incremental_ns
                .iter()
                .zip(&full_ns)
                .map(|(incremental, full)| *incremental as f64 / *full as f64)
                .collect();
            let mut sorted_ratios = ratios.clone();
            sorted_ratios.sort_by(f64::total_cmp);
            fixture_median_ratios.push(sorted_ratios[sorted_ratios.len() / 2]);
            println!(
                "EX-256 {name}: full_ns={full_ns:?} incremental_ns={incremental_ns:?} ratios={ratios:?} median_ratio={} operations_per_repeat={operations}",
                sorted_ratios[sorted_ratios.len() / 2]
            );
        }
        let geometric_mean = (fixture_median_ratios
            .iter()
            .map(|ratio| ratio.ln())
            .sum::<f64>()
            / fixture_median_ratios.len() as f64)
            .exp();
        println!("EX-256 aggregate_geometric_mean_ratio={geometric_mean}");
    }

    #[test]
    #[ignore = "bounded release-mode EX-257 synthetic reply-work timing batch"]
    fn benchmark_incremental_context_reply_work() {
        type ChildFixture = (
            [u8; CELLS],
            [u8; CELLS],
            Vec<(usize, usize, u8, bool)>,
            Vec<u32>,
        );

        fn add_fixture(
            fixtures: &mut Vec<ChildFixture>,
            parent: &[u8; CELLS],
            placements: Vec<(usize, usize, u8, bool)>,
            lexicon: &Trie,
        ) {
            let child = apply_fixture_placements(parent, &placements);
            let masks = pack_cross_masks(&child, lexicon);
            fixtures.push((*parent, child, placements, masks));
        }

        fn run_fixture_group(
            fixtures: &[ChildFixture],
            racks: &[[i32; 27]],
            prime: bool,
            lexicon: &Trie,
        ) -> (u128, Vec<Vec<(i32, i32)>>, (u32, u32)) {
            let guard = MovegenContextCacheGuard::new(true);
            let started = Instant::now();
            if prime {
                for (parent, child, placements, _) in fixtures {
                    cache_child_context_after_placements(parent, child, placements);
                }
            }
            let mut outputs = Vec::with_capacity(fixtures.len());
            for (_, child, _, masks) in fixtures {
                let mut child_outputs = Vec::with_capacity(racks.len());
                for rack in racks {
                    let result = generate_plays_max_score(child, rack, masks, lexicon);
                    child_outputs.push((result.max_score, result.count));
                }
                outputs.push(child_outputs);
            }
            let elapsed = started.elapsed().as_nanos();
            (elapsed, outputs, guard.stats())
        }

        fn lexicon_for_bench() -> Trie {
            trie(&[
                "AT", "ATE", "CAT", "CATS", "SAT", "TAS", "SEA", "TEA", "EAT", "ACT",
                "CAST", "SCAT", "EATS", "SEAT", "TACE",
            ])
        }

        let lexicon = lexicon_for_bench();
        let mut fixtures = Vec::new();
        let opening = [0u8; CELLS];
        for i in 0..12u8 {
            add_fixture(
                &mut fixtures,
                &opening,
                vec![
                    (CENTER, CENTER, i, false),
                    (CENTER, CENTER + 1, (i + 1) % 26, false),
                ],
                &lexicon,
            );
        }

        let mut midgame = [0u8; CELLS];
        midgame[CENTER * BOARD_SIZE + CENTER - 1] = 3;
        midgame[CENTER * BOARD_SIZE + CENTER] = 1;
        midgame[CENTER * BOARD_SIZE + CENTER + 1] = 20;
        for i in 0..12u8 {
            let col = CENTER + (i as usize % 3) - 1;
            add_fixture(
                &mut fixtures,
                &midgame,
                vec![
                    (CENTER - 1, col, i, false),
                    (CENTER - 2, col, (i + 1) % 26, i % 7 == 0),
                ],
                &lexicon,
            );
        }

        let mut crowded = [0u8; CELLS];
        for col in 0..BOARD_SIZE {
            crowded[BOARD_SIZE + col] = (col % 26 + 1) as u8;
        }
        for i in 0..12u8 {
            let col = i as usize;
            add_fixture(
                &mut fixtures,
                &crowded,
                vec![
                    (0, col, i, false),
                    (0, col + 1, (i + 1) % 26, i % 7 == 0),
                ],
                &lexicon,
            );
        }

        let mut racks = vec![[0i32; 27]; 32];
        for (rack_idx, rack) in racks.iter_mut().enumerate() {
            for tile_idx in 0..5 {
                let face = [0usize, 2, 4, 18, 19][(rack_idx * 3 + tile_idx * 2) % 5];
                rack[face] += 1;
            }
            if rack_idx % 4 == 0 {
                rack[26] = 1;
                rack[0] = rack[0].saturating_sub(1);
            }
        }

        let mut fixture_ratios = Vec::new();
        for (name, range) in [
            ("opening", 0..12),
            ("midgame", 12..24),
            ("crowded", 24..36),
        ] {
            let mut control_times = Vec::new();
            let mut treatment_times = Vec::new();
            let group = &fixtures[range];
            for repetition in 0..3 {
                let (control, treatment) = if repetition % 2 == 0 {
                    let control = run_fixture_group(group, &racks, false, &lexicon);
                    let treatment = run_fixture_group(group, &racks, true, &lexicon);
                    (control, treatment)
                } else {
                    let treatment = run_fixture_group(group, &racks, true, &lexicon);
                    let control = run_fixture_group(group, &racks, false, &lexicon);
                    (control, treatment)
                };
                assert_eq!(control.1, treatment.1);
                assert_eq!(control.2, (12, 12 * 31));
                assert_eq!(treatment.2, (13, 12 * 32));
                control_times.push(control.0);
                treatment_times.push(treatment.0);
                if repetition == 0 {
                    assert_eq!(control.2.0, 12);
                    assert_eq!(treatment.2.0, 13);
                }
            }
            let ratios = treatment_times
                .iter()
                .zip(&control_times)
                .map(|(treatment, control)| *treatment as f64 / *control as f64)
                .collect::<Vec<_>>();
            let mut sorted = ratios.clone();
            sorted.sort_by(f64::total_cmp);
            let median = sorted[sorted.len() / 2];
            fixture_ratios.push(median);
            println!(
                "EX-257 {name}: control_ns={control_times:?} treatment_ns={treatment_times:?} ratios={ratios:?} median_ratio={median}"
            );
        }
        let geometric_mean = (fixture_ratios.iter().map(|x| x.ln()).sum::<f64>()
            / fixture_ratios.len() as f64)
            .exp();
        println!("EX-257 aggregate_geometric_mean_ratio={geometric_mean}");
    }

    #[test]
    fn cached_max_score_context_matches_uncached_and_reuses_board() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;
        let mut alternate_rack = [0i32; 27];
        alternate_rack[2] = 1;
        alternate_rack[19] = 1;
        alternate_rack[0] = 1;

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let expected = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let expected_alternate =
            generate_plays_max_score(&board, &alternate_rack, &masks, &lexicon);
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let cached = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let cached_alternate = generate_plays_max_score(&board, &alternate_rack, &masks, &lexicon);
        let cached_again = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.max_score, cached.max_score);
        assert_eq!(expected.count, cached.count);
        assert_eq!(expected_alternate.max_score, cached_alternate.max_score);
        assert_eq!(expected_alternate.count, cached_alternate.count);
        assert_eq!(expected.max_score, cached_again.max_score);
        assert_eq!(expected.count, cached_again.count);
        assert_eq!(guard.stats(), (1, 2));
    }

    #[test]
    fn cached_max_score_parity_spans_board_crossings_blanks_and_racks() {
        let lexicon = trie(&[
            "AT", "ATE", "ATEA", "CAT", "CATS", "DOG", "SAT", "SEA", "TAS",
        ]);
        let empty = [0u8; CELLS];
        let mut single = [0u8; CELLS];
        single[CENTER * BOARD_SIZE + CENTER] = 19;
        let mut crossing = [0u8; CELLS];
        crossing[(CENTER - 1) * BOARD_SIZE + CENTER] = 3; // C
        crossing[CENTER * BOARD_SIZE + CENTER - 1] = 3; // C
        crossing[CENTER * BOARD_SIZE + CENTER] = 1; // A
        crossing[CENTER * BOARD_SIZE + CENTER + 1] = 20; // T
        crossing[(CENTER + 1) * BOARD_SIZE + CENTER] = 20; // T
        let boards = [empty, single, crossing];
        let mut racks = [[0i32; 27]; 4];
        racks[0][0] = 1;
        racks[0][19] = 1;
        racks[0][4] = 1;
        racks[1][2] = 1;
        racks[1][14] = 1;
        racks[1][6] = 1;
        racks[2][26] = 1;
        racks[2][0] = 1;
        racks[2][19] = 1;
        racks[3][25] = 2; // No lexicon word can be made from ZZ.

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let mut expected = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                expected.push(generate_plays_max_score(board, rack, &masks, &lexicon));
            }
        }
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let mut actual = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                actual.push(generate_plays_max_score(board, rack, &masks, &lexicon));
            }
        }
        assert_eq!(actual.len(), expected.len());
        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.max_score, plain.max_score);
            assert_eq!(cached.count, plain.count);
        }
        assert_eq!(
            guard.stats(),
            (boards.len() as u32, (boards.len() * 3) as u32)
        );
    }

    #[test]
    fn cached_static_equity_context_matches_uncached_and_reuses_board() {
        let lexicon = trie(&[
            "AT", "ATE", "ATEA", "CAT", "CATS", "DOG", "SAT", "SEA", "TAS",
        ]);
        let empty = [0u8; CELLS];
        let mut single = [0u8; CELLS];
        single[CENTER * BOARD_SIZE + CENTER] = 19;
        let mut crossing = [0u8; CELLS];
        crossing[(CENTER - 1) * BOARD_SIZE + CENTER] = 3;
        crossing[CENTER * BOARD_SIZE + CENTER - 1] = 3;
        crossing[CENTER * BOARD_SIZE + CENTER] = 1;
        crossing[CENTER * BOARD_SIZE + CENTER + 1] = 20;
        crossing[(CENTER + 1) * BOARD_SIZE + CENTER] = 20;
        let boards = [empty, single, crossing];
        let mut racks = [[0i32; 27]; 4];
        racks[0][0] = 1;
        racks[0][19] = 1;
        racks[0][4] = 1;
        racks[1][2] = 1;
        racks[1][14] = 1;
        racks[1][6] = 1;
        racks[2][26] = 1;
        racks[2][0] = 1;
        racks[2][19] = 1;
        racks[3][25] = 2;

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let mut expected = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                expected.push(generate_plays_best_static_equity(
                    board, rack, &masks, &lexicon,
                ));
            }
        }
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let mut actual = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                actual.push(generate_plays_best_static_equity(
                    board, rack, &masks, &lexicon,
                ));
            }
        }
        assert_eq!(actual.len(), expected.len());
        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.count, plain.count);
            match (&cached.best, &plain.best) {
                (Some(cached), Some(plain)) => {
                    assert_eq!(cached.score, plain.score);
                    assert_eq!(cached.main_word, plain.main_word);
                    assert_eq!(cached.words, plain.words);
                    assert_eq!(cached.placements, plain.placements);
                }
                (None, None) => {}
                _ => panic!("cached static-equity result changed play availability"),
            }
        }
        assert_eq!(guard.stats(), (boards.len() as u32, (boards.len() * 3) as u32));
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

    #[test]
    fn interrupted_best_reply_can_underestimate_exhaustive_maximum_m579() {
        let lexicon = trie(&["AT", "ATE", "JAR"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[4] = 1;
        rack[9] = 1;
        rack[17] = 1;
        rack[19] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let exhaustive = generate_plays_best(&board, &rack, &masks, &lexicon)
            .best
            .expect("fixture has a legal reply");

        let mut counterexample = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let partial = generate_plays_best(&board, &rack, &masks, &lexicon).best;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted()
                && partial
                    .as_ref()
                    .is_some_and(|play| play.score < exhaustive.score)
            {
                counterexample = Some((partial.unwrap(), budget, checks));
                break;
            }
        }
        let (partial, budget, checks) = counterexample
            .expect("bounded-prefix best reply should be below the exhaustive maximum");
        println!(
            "M579 partial_score={} exhaustive_score={} visit_budget={} visited={}",
            partial.score, exhaustive.score, budget, checks
        );
        assert!(partial.score > 0);
        assert!(partial.score < exhaustive.score);
        assert!(checks <= budget + 1);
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

struct ShadowLaneTask {
    anchors: std::collections::HashSet<(usize, usize)>,
    anchor_indexes: Vec<usize>,
    horizontal: bool,
    fixed: usize,
    upper_bound: i32,
}

#[derive(Default, Clone)]
pub struct BestPlayAuditStats {
    pub nodes: u64,
    pub anchor_tasks_total: u32,
    pub anchor_tasks_visited: u32,
    pub intervals_screened: u32,
    pub exact_interval_assignments: u32,
    pub anchor_bounds: Vec<(usize, usize, bool, i32)>,
    pub bound_ms: f64,
    pub search_ms: f64,
}

fn premium_multipliers(row: usize, col: usize) -> (i32, i32) {
    match premium_at(row, col) {
        1 => (2, 1), // double letter
        2 => (3, 1), // triple letter
        3 => (1, 2), // double word
        4 => (1, 3), // triple word
        _ => (1, 1),
    }
}

fn max_rack_assignment(
    coefficients: &[i32],
    allowed_masks: &[u32],
    rack_tiles: &[(u8, i32, bool)],
) -> Option<i32> {
    let n = coefficients.len();
    if n == 0 || n > rack_tiles.len() || n > 7 || rack_tiles.len() > 7 {
        return None;
    }
    let states = 1usize << rack_tiles.len();
    const NEG: i32 = i32::MIN / 4;
    let mut dp = [NEG; 128];
    dp[0] = 0;
    for cell in 0..n {
        let mut next = [NEG; 128];
        for used in 0..states {
            if dp[used] == NEG || used.count_ones() as usize != cell {
                continue;
            }
            for (tile_idx, &(letter_idx, value, is_blank)) in rack_tiles.iter().enumerate() {
                let bit = 1usize << tile_idx;
                if used & bit != 0 || (!is_blank && allowed_masks[cell] & (1u32 << letter_idx) == 0)
                {
                    continue;
                }
                let score = dp[used] + value * coefficients[cell];
                let slot = &mut next[used | bit];
                *slot = (*slot).max(score);
            }
        }
        dp = next;
    }
    dp.iter()
        .enumerate()
        .filter(|(mask, score)| mask.count_ones() as usize == n && **score != NEG)
        .map(|(_, score)| *score)
        .max()
}

#[derive(Clone, Copy)]
struct ShadowIntervalData {
    start: usize,
    end: usize,
    base_score: i32,
    quick_bound: i32,
    tile_count: usize,
    coefficients: [i32; 7],
    allowed_masks: [u32; 7],
}

fn shadow_interval_data(
    board: &[u8; CELLS],
    rack_tiles: &[(u8, i32, bool)],
    cross_masks: &[u32],
    horizontal: bool,
    fixed: usize,
    start: usize,
    end: usize,
) -> Option<ShadowIntervalData> {
    let cell_at = |index: usize| {
        let (row, col) = coord(fixed, index, horizontal);
        (row, col, board[row * BOARD_SIZE + col])
    };
    if (start > 0 && cell_at(start - 1).2 != 0) || (end + 1 < BOARD_SIZE && cell_at(end + 1).2 != 0)
    {
        return None;
    }

    let mut main_existing = 0;
    let mut word_multiplier = 1;
    let mut cross_existing = 0;
    let mut tile_count = 0usize;
    let mut letter_multipliers = [0; 7];
    let mut cross_word_multipliers = [0; 7];
    let mut has_cross_words = [false; 7];
    let mut max_values = [0; 7];
    let mut allowed_masks = [0; 7];
    for index in start..=end {
        let (row, col, cell) = cell_at(index);
        if cell != 0 {
            if let Some((letter, blank)) = cell_letter(cell) {
                main_existing += face_value(letter, blank);
            }
            continue;
        }
        if tile_count == 7 || tile_count >= rack_tiles.len() {
            return None;
        }
        let (letter_multiplier, square_word_multiplier) = premium_multipliers(row, col);
        word_multiplier *= square_word_multiplier;

        let (dr, dc) = if horizontal { (1i32, 0i32) } else { (0, 1) };
        let mut adjacent_score = 0;
        let mut has_cross_word = false;
        for sign in [-1i32, 1] {
            let (mut r, mut c) = (row as i32 + sign * dr, col as i32 + sign * dc);
            while r >= 0 && c >= 0 && r < BOARD_SIZE as i32 && c < BOARD_SIZE as i32 {
                let adjacent = board[r as usize * BOARD_SIZE + c as usize];
                if adjacent == 0 {
                    break;
                }
                has_cross_word = true;
                if let Some((letter, blank)) = cell_letter(adjacent) {
                    adjacent_score += face_value(letter, blank);
                }
                r += sign * dr;
                c += sign * dc;
            }
        }
        cross_existing += adjacent_score * square_word_multiplier;
        let mask_index = cross_mask_index(row, col, horizontal);
        let allowed = cross_masks.get(mask_index).copied().unwrap_or(0);
        if allowed == 0 {
            return None;
        }
        let max_compatible_value = rack_tiles
            .iter()
            .filter(|&&(letter, _, is_blank)| is_blank || allowed & (1u32 << letter) != 0)
            .map(|&(_, value, _)| value)
            .max()?;
        letter_multipliers[tile_count] = letter_multiplier;
        cross_word_multipliers[tile_count] = square_word_multiplier;
        has_cross_words[tile_count] = has_cross_word;
        allowed_masks[tile_count] = allowed;
        // This relaxed per-square maximum is a safe, cheap upper bound. It
        // may reuse a physical rack tile and is used only to screen intervals.
        max_values[tile_count] = max_compatible_value;
        tile_count += 1;
    }

    if tile_count == 0 {
        return None;
    }
    let mut coefficients = [0; 7];
    let mut quick_tile_score = 0;
    for index in 0..tile_count {
        let cross_multiplier = if has_cross_words[index] {
            letter_multipliers[index] * cross_word_multipliers[index]
        } else {
            0
        };
        coefficients[index] = letter_multipliers[index] * word_multiplier + cross_multiplier;
        quick_tile_score += max_values[index] * coefficients[index];
    }
    let base_score =
        main_existing * word_multiplier + cross_existing + if tile_count == 7 { 50 } else { 0 };
    Some(ShadowIntervalData {
        start,
        end,
        base_score,
        quick_bound: base_score + quick_tile_score,
        tile_count,
        coefficients,
        allowed_masks,
    })
}

fn shadow_lane_anchor_bounds(
    board: &[u8; CELLS],
    rack_tiles: &[(u8, i32, bool)],
    cross_masks: &[u32],
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
) -> ([i32; BOARD_SIZE], u32, u32) {
    let mut best_by_anchor = [0; BOARD_SIZE];
    let mut anchor_prefix = [0usize; BOARD_SIZE + 1];
    for index in 0..BOARD_SIZE {
        anchor_prefix[index + 1] =
            anchor_prefix[index] + usize::from(anchor_indexes.binary_search(&index).is_ok());
    }
    let mut intervals = Vec::new();
    for start in 0..BOARD_SIZE {
        for end in start..BOARD_SIZE {
            if anchor_prefix[end + 1] == anchor_prefix[start] {
                continue;
            }
            if let Some(data) = shadow_interval_data(
                board,
                rack_tiles,
                cross_masks,
                horizontal,
                fixed,
                start,
                end,
            ) {
                intervals.push(data);
            }
        }
    }
    intervals.sort_by(|a, b| b.quick_bound.cmp(&a.quick_bound));
    let interval_count = intervals.len() as u32;
    let mut exact_assignments = 0u32;
    for interval in intervals {
        if !anchor_indexes.iter().any(|&index| {
            index >= interval.start
                && index <= interval.end
                && interval.quick_bound > best_by_anchor[index]
        }) {
            continue;
        }
        exact_assignments += 1;
        let assigned = max_rack_assignment(
            &interval.coefficients[..interval.tile_count],
            &interval.allowed_masks[..interval.tile_count],
            rack_tiles,
        );
        let Some(assigned) = assigned else { continue };
        let bound = interval.base_score + assigned;
        for &index in anchor_indexes {
            if index >= interval.start && index <= interval.end {
                best_by_anchor[index] = best_by_anchor[index].max(bound);
            }
        }
    }
    (best_by_anchor, interval_count, exact_assignments)
}

fn new_best_scan_acc() -> ScanAcc {
    ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
    }
}

/// Best-play shadow-bound audit path. This is diagnostic-only and leaves the
/// exhaustive generator/default path untouched.
pub fn generate_plays_best_shadow_audit(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> (BestPlayResult, BestPlayAuditStats) {
    let started = Instant::now();
    let anchor_list = anchors(board);
    if anchor_list.is_empty() {
        return (
            BestPlayResult {
                best: None,
                count: 0,
            },
            BestPlayAuditStats::default(),
        );
    }
    let mut rack_tiles = Vec::with_capacity(RACK_SIZE);
    for letter in 0..26 {
        for _ in 0..rack_counts[letter].max(0) {
            rack_tiles.push((letter as u8, face_value(letter as u8, false), false));
        }
    }
    for _ in 0..rack_counts[26].max(0) {
        rack_tiles.push((0, 0, true));
    }
    rack_tiles.truncate(RACK_SIZE);

    let mut tasks = Vec::with_capacity(2 * BOARD_SIZE);
    let mut intervals_screened = 0u32;
    let mut exact_interval_assignments = 0u32;
    let mut all_anchor_bounds = Vec::with_capacity(anchor_list.len() * 2);
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let mut lane_anchors = std::collections::HashSet::new();
            let mut anchor_indexes: Vec<usize> = Vec::new();
            for &(row, col) in &anchor_list {
                if (horizontal && row != fixed) || (!horizontal && col != fixed) {
                    continue;
                }
                let index = if horizontal { col } else { row };
                lane_anchors.insert((row, col));
                anchor_indexes.push(index);
            }
            if !anchor_indexes.is_empty() {
                anchor_indexes.sort_unstable();
                let (bounds, lane_intervals, lane_exact_assignments) = shadow_lane_anchor_bounds(
                    board,
                    &rack_tiles,
                    cross_masks,
                    horizontal,
                    fixed,
                    &anchor_indexes,
                );
                intervals_screened = intervals_screened.saturating_add(lane_intervals);
                exact_interval_assignments =
                    exact_interval_assignments.saturating_add(lane_exact_assignments);
                let upper_bound = anchor_indexes
                    .iter()
                    .map(|&index| bounds[index])
                    .max()
                    .unwrap_or(0);
                for &index in &anchor_indexes {
                    let (row, col) = coord(fixed, index, horizontal);
                    all_anchor_bounds.push((row, col, horizontal, bounds[index]));
                }
                tasks.push(ShadowLaneTask {
                    anchors: lane_anchors,
                    anchor_indexes,
                    horizontal,
                    fixed,
                    upper_bound,
                });
            }
        }
    }
    let bound_ms = started.elapsed().as_secs_f64() * 1000.0;
    tasks.sort_by(|a, b| {
        b.upper_bound
            .cmp(&a.upper_bound)
            .then_with(|| a.horizontal.cmp(&b.horizontal))
            .then_with(|| a.fixed.cmp(&b.fixed))
    });

    let mut acc = new_best_scan_acc();
    let mut counts = *rack_counts;
    let mut tasks_visited = 0u32;
    let search_started = Instant::now();
    for task in &tasks {
        if acc
            .best
            .as_ref()
            .is_some_and(|best| task.upper_bound < best.score)
        {
            break;
        }
        scan_line(
            board,
            trie,
            &mut counts,
            &task.anchors,
            task.horizontal,
            task.fixed,
            &task.anchor_indexes,
            &mut acc,
            cross_masks,
            None,
        );
        tasks_visited += 1;
    }
    let search_ms = search_started.elapsed().as_secs_f64() * 1000.0;
    (
        BestPlayResult {
            best: acc.best,
            count: acc.running_count,
        },
        BestPlayAuditStats {
            nodes: 0,
            anchor_tasks_total: tasks.len() as u32,
            anchor_tasks_visited: tasks_visited,
            intervals_screened,
            exact_interval_assignments,
            anchor_bounds: all_anchor_bounds,
            bound_ms,
            search_ms,
        },
    )
}

/// Run either exact exhaustive or shadow-ordered best-play generation while
/// counting traversal nodes for the local M-346 mechanism audit.
pub fn generate_plays_best_audited(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    shadow: bool,
) -> (BestPlayResult, BestPlayAuditStats) {
    let node_guard = MovegenNodeCountGuard::new();
    let (result, mut stats) = if shadow {
        generate_plays_best_shadow_audit(board, rack_counts, cross_masks, trie)
    } else {
        let started = Instant::now();
        let result = generate_plays_best(board, rack_counts, cross_masks, trie);
        (
            result,
            BestPlayAuditStats {
                search_ms: started.elapsed().as_secs_f64() * 1000.0,
                ..BestPlayAuditStats::default()
            },
        )
    };
    stats.nodes = node_guard.count();
    drop(node_guard);
    (result, stats)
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
    if MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_best_static_equity_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    context,
                )
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_best_static_equity_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    cache.get(board).expect("inserted movegen context"),
                )
            }
        });
    }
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

fn generate_plays_best_static_equity_with_context(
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
        track_best: false,
        track_all: false,
        track_equity: true,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                anchor_indexes,
                &mut acc,
                cross_masks,
                None,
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
pub fn generate_plays_softmax_probability(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    observed_key: &[(usize, usize, u8, bool)],
    temperature: f64,
    compact_dedup: bool,
) -> (f64, usize) {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return (0.0, 0);
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let observed_compact_key = compact_placement_key(observed_key);
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_equity: false,
        track_softmax: true,
        softmax_compact_dedup: compact_dedup,
        softmax_temperature: temperature,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: observed_compact_key,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
            );
        }
    }
    let probability = acc.softmax_observed_value.map_or(0.0, |value| {
        ((value - acc.softmax_max) / temperature).exp() / acc.softmax_sum
    });
    (probability, acc.running_count as usize)
}

/// Sample one legal play from the full static-equity softmax support in one scan.
/// The online weighted reservoir keeps O(1) reply storage and never ranks the list.
pub fn generate_plays_softmax_sample(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    temperature: f64,
    seed: u64,
) -> (Option<ScoredPlacement>, usize) {
    if !temperature.is_finite() || temperature <= 0.0 {
        return (None, 0);
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return (None, 0);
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
        track_softmax: true,
        softmax_compact_dedup: true,
        softmax_temperature: temperature,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: Some(seed),
        softmax_sampled: None,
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
                None,
            );
        }
    }
    (
        acc.softmax_sampled.map(|(_, play)| play),
        acc.running_count as usize,
    )
}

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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                None,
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
            None,
        );
    }
    AllPlaysResult { plays: acc.all }
}

/// Stream unique legal plays in normal GADDAG lane order. The callback can
/// stop generation after a proven search cutoff; deadline interruption is
/// reported separately from that intentional stop.
pub fn generate_plays_all_streaming<F>(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    deadline: Option<Instant>,
    mut on_play: F,
) -> StreamingPlaysResult
where
    F: FnMut(&ScoredPlacement) -> bool,
{
    let anchor_set: std::collections::HashSet<(usize, usize)> =
        anchors(board).into_iter().collect();
    if anchor_set.is_empty() {
        return StreamingPlaysResult {
            generation_complete: true,
            deadline_interrupted: false,
            generated: 0,
        };
    }
    let lanes = movegen_lanes(&anchor_set);
    let mut acc = all_plays_acc();
    let mut counts = *rack_counts;
    let mut generated = 0usize;
    let mut callback = |play: &ScoredPlacement| {
        generated += 1;
        on_play(play)
    };
    let guard = MovegenDeadlineGuard::new(deadline);
    let mut generation_complete = true;
    for (horizontal, fixed, anchor_indexes) in lanes {
        if scan_line(
            board,
            trie,
            &mut counts,
            &anchor_set,
            horizontal,
            fixed,
            &anchor_indexes,
            &mut acc,
            cross_masks,
            Some(&mut callback),
        ) {
            generation_complete = false;
            break;
        }
        if guard.was_interrupted() {
            generation_complete = false;
            break;
        }
    }
    let deadline_interrupted = guard.was_interrupted();
    drop(guard);
    StreamingPlaysResult {
        generation_complete,
        deadline_interrupted,
        generated,
    }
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
                        None,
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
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
                    None,
                );
            }
        }
    }
    acc.bingo_patterns
}

fn compact_placement_key(placed: &[(usize, usize, u8, bool)]) -> u128 {
    let count = placed.len().min(7);
    let mut items = [0u16; 7];
    for (index, &(row, col, letter, blank)) in placed.iter().take(count).enumerate() {
        let cell = row * BOARD_SIZE + col;
        items[index] = ((cell as u16) << 6) | ((letter as u16) << 1) | u16::from(blank);
    }
    items[..count].sort_unstable();
    let mut key = (count as u128) << 98;
    for (index, item) in items[..count].iter().enumerate() {
        key |= (*item as u128) << (index * 14);
    }
    key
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
    mut stream_callback: Option<&mut dyn FnMut(&ScoredPlacement) -> bool>,
) -> bool {
    let stopped = Cell::new(false);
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
        if acc.track_softmax {
            let compact_key = compact_placement_key(placed);
            if acc.softmax_compact_dedup {
                if !acc.softmax_seen.insert(compact_key) {
                    return;
                }
            } else {
                let mut legacy_key = placed.to_vec();
                legacy_key.sort_unstable();
                if acc.seen.contains(&legacy_key) {
                    return;
                }
                acc.seen.insert(legacy_key);
            }
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.running_count += 1;
                let value = crate::evaluate::equity(board, &acc.orig_counts, &scored);
                if compact_key == acc.softmax_observed_key {
                    acc.softmax_observed_value = Some(value);
                }
                if acc.softmax_sum == 0.0 {
                    acc.softmax_max = value;
                    acc.softmax_sum = 1.0;
                } else if value > acc.softmax_max {
                    acc.softmax_sum = acc.softmax_sum
                        * ((acc.softmax_max - value) / acc.softmax_temperature).exp()
                        + 1.0;
                    acc.softmax_max = value;
                } else {
                    acc.softmax_sum += ((value - acc.softmax_max) / acc.softmax_temperature).exp();
                }
                if let Some(state) = acc.softmax_sample_rng.as_mut() {
                    // SplitMix64 supplies a deterministic, independent-looking uniform
                    // for this unique move key without retaining or sorting all replies.
                    let mut z = *state ^ compact_key as u64 ^ (compact_key >> 64) as u64;
                    z = z.wrapping_add(0x9E3779B97F4A7C15);
                    z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
                    z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB);
                    z ^= z >> 31;
                    *state = state.wrapping_add(0x9E3779B97F4A7C15);
                    let uniform = ((z >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
                    let weight = ((value - acc.softmax_max) / acc.softmax_temperature).exp();
                    if uniform * acc.softmax_sum <= weight {
                        acc.softmax_sampled = Some((value, scored));
                    }
                }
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
                if let Some(callback) = stream_callback.as_deref_mut() {
                    stopped.set(callback(&scored));
                    return;
                }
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
        stopped: &Cell<bool>,
    ) {
        if MOVEGEN_NODE_COUNT_ENABLED.with(Cell::get) {
            MOVEGEN_NODE_COUNT.with(|count| count.set(count.get().saturating_add(1)));
        }
        if movegen_deadline_expired() {
            return;
        }
        if index > 0 || !placed.is_empty() {
            if trie.is_terminal(node) {
                let next_empty =
                    index == BOARD_SIZE || cell_at(board, fixed, index, horizontal) == 0;
                if next_empty {
                    record(placed);
                    if stopped.get() {
                        return;
                    }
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
                        stopped,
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
                    stopped,
                );
                placed.pop();
                counts[letter_idx as usize] = on_rack;
                if stopped.get() {
                    return;
                }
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
                    stopped,
                );
                placed.pop();
                if stopped.get() {
                    counts[BLANK_RACK_IDX] = blanks;
                    return;
                }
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
            &stopped,
        );
        if stopped.get() {
            return true;
        }
    }
    false
}

#[cfg(test)]
mod compact_placement_key_tests {
    use super::compact_placement_key;

    #[test]
    fn compact_keys_are_order_independent_and_distinguish_legal_fields() {
        let a = vec![(7, 7, 0, false), (7, 8, 4, true), (7, 9, 19, false)];
        let mut reversed = a.clone();
        reversed.reverse();
        assert_eq!(compact_placement_key(&a), compact_placement_key(&reversed));
        assert_ne!(
            compact_placement_key(&a),
            compact_placement_key(&[(7, 7, 0, false)])
        );
        assert_ne!(
            compact_placement_key(&[(7, 7, 0, false)]),
            compact_placement_key(&[(7, 7, 0, true)])
        );
        assert_ne!(
            compact_placement_key(&[(0, 0, 0, false)]),
            compact_placement_key(&[(14, 14, 0, false)])
        );
        let seven = (0..7)
            .map(|i| (i, 14 - i, i as u8, i == 6))
            .collect::<Vec<_>>();
        assert_ne!(
            compact_placement_key(&seven),
            compact_placement_key(&seven[..6])
        );
    }
}

#[cfg(test)]
mod softmax_stream_tests {
    use super::{generate_plays_all, generate_plays_softmax_sample};
    use crate::board::CELLS;
    use crate::trie::Trie;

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

    #[test]
    fn streaming_softmax_returns_only_unique_legal_full_support_actions() {
        let lexicon = trie(&["A", "AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let all = generate_plays_all(&board, &rack, &masks, &lexicon);
        assert!(!all.plays.is_empty());
        let mut sampled = std::collections::HashSet::new();
        for seed in 0..256u64 {
            let (play, count) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, seed);
            let play = play.expect("playable rack must yield a reply");
            assert_eq!(count, all.plays.len());
            assert!(all.plays.iter().any(|candidate| {
                candidate.placements == play.placements && candidate.horizontal == play.horizontal
            }));
            let (again, _) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, seed);
            assert_eq!(
                play.placements,
                again.expect("same seed is deterministic").placements
            );
            sampled.insert((play.placements, play.horizontal));
        }
        assert!(sampled.len() > 1);
    }

    #[test]
    fn streaming_softmax_preserves_no_play_result() {
        let lexicon = trie(&["AT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[25] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let (play, count) = generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, 9);
        assert!(play.is_none());
        assert_eq!(count, 0);
    }

    #[test]
    fn streaming_softmax_matches_full_support_probabilities() {
        let lexicon = trie(&["A", "AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let all = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let utilities = all
            .iter()
            .map(|play| crate::evaluate::equity(&board, &rack, play))
            .collect::<Vec<_>>();
        let maximum = utilities.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        const DRAWS: usize = 100_000;
        let conditions = [
            ("fixed_t4", 4.0),
            ("fixed_t6", 6.0),
            (
                "phase_high_bag",
                crate::search::streamed_reply_temperature(-1.0, 13, 3),
            ),
            (
                "phase_low_bag",
                crate::search::streamed_reply_temperature(-1.0, 12, 3),
            ),
        ];
        for (label, temperature) in conditions {
            let weights = utilities
                .iter()
                .map(|value| ((value - maximum) / temperature).exp())
                .collect::<Vec<_>>();
            let total: f64 = weights.iter().sum();
            let expected = weights
                .iter()
                .map(|weight| weight / total)
                .collect::<Vec<_>>();
            let mut observed = vec![0usize; all.len()];
            for seed in 0..DRAWS as u64 {
                let (picked, count) = generate_plays_softmax_sample(
                    &board,
                    &rack,
                    &masks,
                    &lexicon,
                    temperature,
                    seed,
                );
                assert_eq!(count, all.len(), "{label}: legal support count");
                let picked = picked.unwrap();
                let index = all
                    .iter()
                    .position(|candidate| {
                        candidate.placements == picked.placements
                            && candidate.horizontal == picked.horizontal
                    })
                    .expect("sample must belong to the complete legal set");
                observed[index] += 1;
            }
            let (replay, count) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, temperature, 17);
            let (again, _) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, temperature, 17);
            assert_eq!(count, all.len(), "{label}: deterministic replay support");
            assert_eq!(
                replay.unwrap().placements,
                again.unwrap().placements,
                "{label}: deterministic fixed-seed replay"
            );
            let total_variation = observed
                .iter()
                .zip(expected.iter())
                .map(|(count, probability)| ((*count as f64 / DRAWS as f64) - probability).abs())
                .sum::<f64>()
                / 2.0;
            println!("{label}: tau={temperature} total_variation={total_variation:.8}");
            assert!(
                total_variation <= 0.02,
                "{label}: TV distance {total_variation}"
            );
        }
    }
}
