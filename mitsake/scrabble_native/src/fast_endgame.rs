//! Compact, allocation-light exact endgame solver for empty-bag positions.
//!
//! This module is a parallel implementation of the bounded exact spread
//! search in `endgame.rs`. It keeps only the information needed for exact
//! perfect-information minimax (board, rack counts, side to move, root-relative
//! score difference, consecutive-zero count) and reuses precomputed play scores
//! from the move generator instead of re-validating/scoring every child move.
//!
//! The legacy solver remains authoritative for the public unbounded API and
//! for parity testing; this module is intended to replace only the bounded
//! exact search once parity is established.

use std::collections::HashMap;
use std::hash::{BuildHasher, Hasher};
use std::time::{Duration, Instant};

use crate::board::{pack_cross_masks, update_cross_masks, CELLS};
use crate::endgame::{
    bag_empty_exact_eligible, validate_perspective, EndgameSolveResult, ExactSearchWorkStats,
};
use crate::game::GameSnapshot;
use crate::movegen::{generate_compact_plays, CompactPlay, CompactWorkspace};
use crate::rules::{LETTER_VALUES, ZERO_TURNS_TO_END};
use crate::score::{placement_scored_play, ScoredPlacement};
use crate::trie::Trie;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct FAction {
    score: i32,
    horizontal: bool,
    len: u8,
    hash: u16,
    packed: [u16; 7],
}

#[inline]
fn action_identity_hash(packed: &[u16; 7], len: u8, horizontal: bool) -> u16 {
    if len == 0 {
        return 0x5678;
    }
    let mut h = mix64((horizontal as u64) << 1 ^ (len as u64));
    for i in 0..len as usize {
        h = mix64(h ^ ((packed[i] as u64) << (i * 7)));
    }
    (h as usize & 0xffff) as u16
}

impl FAction {
    fn pass() -> Self {
        Self {
            score: 0,
            horizontal: true,
            len: 0,
            hash: 0x5678,
            packed: [0; 7],
        }
    }

    #[inline]
    fn is_pass(&self) -> bool {
        self.len == 0
    }

    #[inline]
    fn placements_len(&self) -> usize {
        self.len as usize
    }

    #[inline]
    fn placement(&self, index: usize) -> (usize, usize, u8, bool) {
        let code = self.packed[index];
        let row = (code & 0x0f) as usize;
        let col = ((code >> 4) & 0x0f) as usize;
        let letter = ((code >> 8) & 0x1f) as u8;
        let is_blank = (code >> 13) & 1 != 0;
        (row, col, letter, is_blank)
    }

    fn from_compact(play: &CompactPlay) -> Self {
        Self {
            score: play.score,
            horizontal: play.horizontal,
            len: play.len,
            hash: action_identity_hash(&play.packed, play.len, play.horizontal),
            packed: play.packed,
        }
    }

    #[inline]
    fn same_move(&self, other: &Self) -> bool {
        if self.len != other.len || self.horizontal != other.horizontal {
            return false;
        }
        for i in 0..self.len as usize {
            if self.packed[i] != other.packed[i] {
                return false;
            }
        }
        true
    }

    fn to_scored(
        &self,
        board: &[u8; CELLS],
        trie: &Trie,
    ) -> Result<Option<ScoredPlacement>, String> {
        if self.is_pass() {
            return Ok(None);
        }
        let mut placements = Vec::with_capacity(self.len as usize);
        for i in 0..self.len as usize {
            placements.push(self.placement(i));
        }
        placement_scored_play(board, &placements, self.horizontal, trie)
            .map(Some)
            .ok_or_else(|| "fast exact solver could not reconstruct selected play".to_string())
    }
}

#[inline]
fn mix64(mut x: u64) -> u64 {
    x = x.wrapping_add(0x9e37_79b9_7f4a_7c15);
    x = (x ^ (x >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
    x = (x ^ (x >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
    x ^ (x >> 31)
}

const HASH_SEED1: u64 = 0x243f_6a88_85a3_08d3;
const HASH_SEED2: u64 = 0x1319_8a2e_0370_7344;

#[inline]
fn cell_hash1(sq: usize, cell: u8) -> u64 {
    mix64(HASH_SEED1 ^ ((sq as u64) << 8) ^ (cell as u64))
}
#[inline]
fn cell_hash2(sq: usize, cell: u8) -> u64 {
    mix64(HASH_SEED2 ^ ((sq as u64) << 8) ^ (cell as u64))
}
#[inline]
fn rack_hash1(player: usize, idx: usize, count: u8) -> u64 {
    mix64(
        HASH_SEED1
            ^ 0x1111_1111_0000_0000
            ^ ((player as u64) << 40)
            ^ ((idx as u64) << 16)
            ^ (count as u64),
    )
}
#[inline]
fn rack_hash2(player: usize, idx: usize, count: u8) -> u64 {
    mix64(
        HASH_SEED2
            ^ 0x2222_2222_0000_0000
            ^ ((player as u64) << 40)
            ^ ((idx as u64) << 16)
            ^ (count as u64),
    )
}
#[inline]
fn turn_hash1(turn: usize) -> u64 {
    mix64(HASH_SEED1 ^ 0x3333_3333 ^ (turn as u64))
}
#[inline]
fn turn_hash2(turn: usize) -> u64 {
    mix64(HASH_SEED2 ^ 0x4444_4444 ^ (turn as u64))
}
#[inline]
fn zeros_hash1(zeros: u8) -> u64 {
    mix64(HASH_SEED1 ^ 0x5555_5555 ^ (zeros as u64))
}
#[inline]
fn zeros_hash2(zeros: u8) -> u64 {
    mix64(HASH_SEED2 ^ 0x6666_6666 ^ (zeros as u64))
}

#[derive(Clone)]
struct FNode {
    board: [u8; CELLS],
    racks: [[u8; 27]; 2],
    turn: u8,
    // Root-relative score difference (root player minus opponent).
    score_diff: i32,
    zeros: u8,
    h1: u64,
    h2: u64,
    masks: [u32; CELLS * 2],
}

impl FNode {
    fn from_snapshot(snap: &GameSnapshot, root_player: usize, trie: &Trie) -> Self {
        let mut racks = [[0u8; 27]; 2];
        for player in 0..2 {
            for tile in &snap.racks[player] {
                let idx = if tile.rack_blank {
                    26
                } else {
                    tile.letter_idx as usize
                };
                racks[player][idx] = racks[player][idx].saturating_add(1);
            }
        }
        let mut h1 = 0u64;
        let mut h2 = 0u64;
        for (sq, &cell) in snap.board.iter().enumerate() {
            if cell != 0 {
                h1 ^= cell_hash1(sq, cell);
                h2 ^= cell_hash2(sq, cell);
            }
        }
        for player in 0..2 {
            for idx in 0..27 {
                let count = racks[player][idx];
                if count != 0 {
                    h1 ^= rack_hash1(player, idx, count);
                    h2 ^= rack_hash2(player, idx, count);
                }
            }
        }
        h1 ^= turn_hash1(snap.turn);
        h2 ^= turn_hash2(snap.turn);
        h1 ^= zeros_hash1(snap.consecutive_zeros as u8);
        h2 ^= zeros_hash2(snap.consecutive_zeros as u8);
        let packed_masks = pack_cross_masks(&snap.board, trie);
        let mut masks = [0u32; CELLS * 2];
        masks.copy_from_slice(&packed_masks);
        Self {
            board: snap.board,
            racks,
            turn: snap.turn as u8,
            score_diff: snap.scores[root_player] - snap.scores[1 - root_player],
            zeros: snap.consecutive_zeros as u8,
            h1,
            h2,
            masks,
        }
    }

    #[inline]
    fn rack_face(&self, player: usize) -> i32 {
        let mut total = 0i32;
        for idx in 0..26 {
            total += self.racks[player][idx] as i32 * LETTER_VALUES[idx];
        }
        total
    }

    #[inline]
    fn rack_tile_count(&self, player: usize) -> i32 {
        self.racks[player].iter().map(|&c| c as i32).sum()
    }

    fn to_counts_i32(&self) -> [i32; 27] {
        let mut counts = [0i32; 27];
        for idx in 0..27 {
            counts[idx] = self.racks[self.turn as usize][idx] as i32;
        }
        counts
    }
}

// Trust generated legal moves: update board/racks/score/hash/zero state only.
// Returns Some(terminal root-relative score difference) if the move ends the game.
fn apply_action(
    node: &mut FNode,
    action: &FAction,
    root_player: usize,
    trie: &Trie,
) -> Option<i32> {
    let mover = node.turn as usize;
    let player = mover;
    let mut placements_buf = [(0usize, 0usize, 0u8, false); 7];
    let len = action.placements_len();
    for i in 0..len {
        let (row, col, letter_idx, is_blank) = action.placement(i);
        placements_buf[i] = (row, col, letter_idx, is_blank);
        let sq = row * 15 + col;
        let old = node.board[sq];
        let new_cell = if is_blank {
            (letter_idx + 1) | 0x80
        } else {
            letter_idx + 1
        };
        if old != 0 {
            // Defensive: generated plays should never overlap; keep hashes sound.
            node.h1 ^= cell_hash1(sq, old);
            node.h2 ^= cell_hash2(sq, old);
        }
        node.board[sq] = new_cell;
        node.h1 ^= cell_hash1(sq, new_cell);
        node.h2 ^= cell_hash2(sq, new_cell);
        let rack_idx = if is_blank { 26 } else { letter_idx as usize };
        let old_count = node.racks[player][rack_idx];
        if old_count > 0 {
            node.h1 ^= rack_hash1(player, rack_idx, old_count);
            node.h2 ^= rack_hash2(player, rack_idx, old_count);
            let new_count = old_count - 1;
            node.racks[player][rack_idx] = new_count;
            if new_count != 0 {
                node.h1 ^= rack_hash1(player, rack_idx, new_count);
                node.h2 ^= rack_hash2(player, rack_idx, new_count);
            }
        }
    }
    let score = action.score;
    if mover == root_player {
        node.score_diff += score;
    } else {
        node.score_diff -= score;
    }
    let old_zeros = node.zeros;
    let new_zeros = if score == 0 {
        old_zeros.saturating_add(1)
    } else {
        0
    };
    if new_zeros != old_zeros {
        node.h1 ^= zeros_hash1(old_zeros) ^ zeros_hash1(new_zeros);
        node.h2 ^= zeros_hash2(old_zeros) ^ zeros_hash2(new_zeros);
        node.zeros = new_zeros;
    }
    let rackout = len > 0 && node.rack_tile_count(mover) == 0;
    let six_zeros = !rackout && new_zeros >= ZERO_TURNS_TO_END as u8;
    let old_turn = node.turn;
    // Update turn hash before any terminal return (state is discarded then, but
    // keep invariant consistent for hash-consistency debugging).
    let new_turn = 1u8 - old_turn;
    node.h1 ^= turn_hash1(old_turn as usize) ^ turn_hash1(new_turn as usize);
    node.h2 ^= turn_hash2(old_turn as usize) ^ turn_hash2(new_turn as usize);
    node.turn = new_turn;
    if rackout {
        let other = 1 - mover;
        let other_face = node.rack_face(other);
        if mover == root_player {
            return Some(node.score_diff + 2 * other_face);
        } else {
            return Some(node.score_diff - 2 * other_face);
        }
    }
    if six_zeros {
        let root_face = node.rack_face(root_player);
        let opp_face = node.rack_face(1 - root_player);
        return Some(node.score_diff - root_face + opp_face);
    }
    if len > 0 {
        update_cross_masks(&node.board, &mut node.masks, &placements_buf[..len], trie);
    }
    None
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum BoundKind {
    Exact,
    Lower,
    Upper,
}

#[derive(Clone, Copy)]
struct TTEntry {
    value: i32,
    bound: BoundKind,
    best: FAction,
    has_best: bool,
}

#[derive(Clone, Copy, PartialEq, Eq)]
struct TTKey {
    h1: u64,
    h2: u64,
    score_diff: i32,
}

impl std::hash::Hash for TTKey {
    #[inline]
    fn hash<H: Hasher>(&self, state: &mut H) {
        state.write_u64(mix64(self.h1 ^ self.h2.rotate_left(29) ^ (self.score_diff as u64)));
    }
}

struct FastHasherBuilder;
struct FastHasher(u64);
impl BuildHasher for FastHasherBuilder {
    type Hasher = FastHasher;
    #[inline]
    fn build_hasher(&self) -> FastHasher {
        FastHasher(0x9e37_79b9_7f4a_7c15)
    }
}
impl Hasher for FastHasher {
    #[inline]
    fn write(&mut self, bytes: &[u8]) {
        let mut value = 0xff51afd7ed558ccdu64;
        for &byte in bytes {
            value = value.rotate_left(5) ^ (byte as u64);
        }
        self.0 = self.0.wrapping_add(value).wrapping_mul(0x94d0_49bb_1331_11eb);
    }
    #[inline]
    fn write_u64(&mut self, value: u64) {
        self.0 = (self.0.rotate_left(5) ^ value).wrapping_mul(0x94d0_49bb_1331_11eb);
    }
    #[inline]
    fn finish(&self) -> u64 {
        self.0
    }
}

#[inline]
fn classify_bound(value: i32, alpha_original: i32, beta_original: i32) -> BoundKind {
    if value <= alpha_original {
        BoundKind::Upper
    } else if value >= beta_original {
        BoundKind::Lower
    } else {
        BoundKind::Exact
    }
}

#[inline]
fn probe_entry(entry: TTEntry, alpha: &mut i32, beta: &mut i32) -> Option<i32> {
    match entry.bound {
        BoundKind::Exact => Some(entry.value),
        BoundKind::Lower if entry.value >= *beta => Some(entry.value),
        BoundKind::Upper if entry.value <= *alpha => Some(entry.value),
        BoundKind::Lower => {
            *alpha = (*alpha).max(entry.value);
            None
        }
        BoundKind::Upper => {
            *beta = (*beta).min(entry.value);
            None
        }
    }
}

struct SearchCtx<'a> {
    root_player: usize,
    trie: &'a Trie,
    deadline: Instant,
    timed_out: bool,
    nodes: u64,
    workspace: CompactWorkspace,
    tt: HashMap<TTKey, TTEntry, FastHasherBuilder>,
    history: Vec<u32>,
    action_pool: Vec<Vec<FAction>>,
}

impl<'a> SearchCtx<'a> {
    fn new(root_player: usize, trie: &'a Trie, deadline: Instant) -> Self {
        Self {
            root_player,
            trie,
            deadline,
            timed_out: false,
            nodes: 0,
            workspace: CompactWorkspace::new(),
            tt: HashMap::with_hasher(FastHasherBuilder),
            history: vec![0u32; 1 << 16],
            action_pool: Vec::new(),
        }
    }

    #[inline]
    fn check_time(&mut self) -> bool {
        if self.timed_out {
            return false;
        }
        if Instant::now() >= self.deadline {
            self.timed_out = true;
            return false;
        }
        true
    }

    fn order_actions(
        &self,
        actions: &mut Vec<FAction>,
        _player: usize,
        tt_best: Option<FAction>,
        rack_len: usize,
    ) {
        actions.sort_by(|a, b| {
            let ar = if rack_len > 0 && a.len as usize == rack_len { 1u8 } else { 0u8 };
            let br = if rack_len > 0 && b.len as usize == rack_len { 1u8 } else { 0u8 };
            let ha = if a.is_pass() { 0 } else { self.history[a.hash as usize] };
            let hb = if b.is_pass() { 0 } else { self.history[b.hash as usize] };
            br.cmp(&ar)
                .then_with(|| b.score.cmp(&a.score))
                .then_with(|| hb.cmp(&ha))
        });
        if let Some(best) = tt_best {
            if let Some(index) = actions.iter().position(|action| action.same_move(&best)) {
                if index > 0 {
                    let action = actions.remove(index);
                    actions.insert(0, action);
                }
            }
        }
    }

    fn alphabeta(
        &mut self,
        node: &FNode,
        alpha: i32,
        beta: i32,
        remaining_tiles: usize,
    ) -> Option<i32> {
        self.nodes += 1;
        if !self.check_time() {
            return None;
        }
        let maximizing = node.turn as usize == self.root_player;
        let key = TTKey {
            h1: node.h1,
            h2: node.h2,
            score_diff: node.score_diff,
        };
        let alpha_original = alpha;
        let beta_original = beta;
        let mut a = alpha;
        let mut b = beta;
        let mut tt_best = None;
        if let Some(entry) = self.tt.get(&key).copied() {
            if entry.has_best {
                tt_best = Some(entry.best);
            }
            if let Some(value) = probe_entry(entry, &mut a, &mut b) {
                return Some(value);
            }
            if a >= b {
                return Some(a);
            }
        }
        let counts = node.to_counts_i32();
        let mut actions = self
            .action_pool
            .pop()
            .unwrap_or_else(|| Vec::with_capacity(64));
        actions.clear();
        {
            let generated = self
                .workspace
                .generate(&node.board, &counts, &node.masks, self.trie);
            actions.reserve(generated.len() + 1);
            for play in generated {
                actions.push(FAction::from_compact(play));
            }
        }
        actions.push(FAction::pass());
        let rack_len: usize = node.racks[node.turn as usize]
            .iter()
            .map(|&count| count as usize)
            .sum();
        self.order_actions(&mut actions, node.turn as usize, tt_best, rack_len);
        let mut best_action: Option<FAction> = None;
        let height_bonus = ((remaining_tiles as u32) * (remaining_tiles as u32)).max(1);
        let value = if maximizing {
            let mut best = -1_000_000_000i32;
            for action in &actions {
                let mut child = node.clone();
                let terminal = apply_action(&mut child, action, self.root_player, self.trie);
                let value = match terminal {
                    Some(value) => value,
                    None => {
                        let child_remaining = remaining_tiles.saturating_sub(action.placements_len());
                        self.alphabeta(&child, a, b, child_remaining)?
                    }
                };
                if value > best {
                    best = value;
                    best_action = Some(*action);
                }
                if best > a {
                    a = best;
                }
                if a >= b {
                    if !action.is_pass() {
                        let h = &mut self.history[action.hash as usize];
                        *h = h.saturating_add(height_bonus);
                    }
                    break;
                }
            }
            best
        } else {
            let mut best = 1_000_000_000i32;
            for action in &actions {
                let mut child = node.clone();
                let terminal = apply_action(&mut child, action, self.root_player, self.trie);
                let value = match terminal {
                    Some(value) => value,
                    None => {
                        let child_remaining = remaining_tiles.saturating_sub(action.placements_len());
                        self.alphabeta(&child, a, b, child_remaining)?
                    }
                };
                if value < best {
                    best = value;
                    best_action = Some(*action);
                }
                if best < b {
                    b = best;
                }
                if a >= b {
                    if !action.is_pass() {
                        let h = &mut self.history[action.hash as usize];
                        *h = h.saturating_add(height_bonus);
                    }
                    break;
                }
            }
            best
        };
        let bound = classify_bound(value, alpha_original, beta_original);
        let entry = TTEntry {
            value,
            bound,
            best: best_action.unwrap_or_else(FAction::pass),
            has_best: best_action.is_some(),
        };
        // Keep the table bounded; clear if it becomes very large.
        if self.tt.len() > 4_000_000 {
            self.tt.clear();
        }
        self.tt.insert(key, entry);
        self.action_pool.push(actions);
        Some(value)
    }

    fn evaluate_root_actions(
        &mut self,
        root_node: &FNode,
        root_remaining: usize,
        actions: &[FAction],
        maximizing: bool,
    ) -> (Option<(i32, usize, FAction)>, bool) {
        let mut best: Option<(i32, usize, FAction)> = None;
        let mut alpha = -1_000_000_000i32;
        let mut beta = 1_000_000_000i32;
        let mut first = true;
        for (index, action) in actions.iter().enumerate() {
            if self.timed_out || Instant::now() >= self.deadline {
                self.timed_out = true;
                return (best, false);
            }
            let mut child = root_node.clone();
            let terminal = apply_action(&mut child, action, self.root_player, self.trie);
            let child_remaining = root_remaining.saturating_sub(action.placements_len());
            let value = match terminal {
                Some(value) => Some(value),
                None => {
                    if first {
                        self.alphabeta(&child, alpha, beta, child_remaining)
                    } else if maximizing {
                        match self.alphabeta(
                            &child,
                            alpha,
                            alpha.saturating_add(1),
                            child_remaining,
                        ) {
                            None => None,
                            Some(probe_value) => {
                                if probe_value > alpha {
                                    self.alphabeta(&child, alpha, 1_000_000_000, child_remaining)
                                } else {
                                    Some(probe_value)
                                }
                            }
                        }
                    } else {
                        match self.alphabeta(
                            &child,
                            beta.saturating_sub(1),
                            beta,
                            child_remaining,
                        ) {
                            None => None,
                            Some(probe_value) => {
                                if probe_value < beta {
                                    self.alphabeta(&child, -1_000_000_000, beta, child_remaining)
                                } else {
                                    Some(probe_value)
                                }
                            }
                        }
                    }
                }
            };
            let Some(value) = value else {
                return (best, false);
            };
            first = false;
            let better = match &best {
                None => true,
                Some((best_value, _, _)) => {
                    if maximizing {
                        value > *best_value
                    } else {
                        value < *best_value
                    }
                }
            };
            if better {
                best = Some((value, index, *action));
                if maximizing {
                    alpha = alpha.max(value);
                } else {
                    beta = beta.min(value);
                }
            }
        }
        (best, true)
    }
}

fn select_fallback(actions: &[FAction]) -> FAction {
    // Mirror legacy `select_fallback(..., policy=0)`: highest immediate score,
    // last maximum on ties (Rust Iterator::max_by_key behavior), Pass fallback.
    let mut best: Option<FAction> = None;
    for action in actions {
        match best {
            None => best = Some(*action),
            Some(ref current) => {
                if action.score >= current.score {
                    best = Some(*action);
                }
            }
        }
    }
    best.unwrap_or_else(FAction::pass)
}

#[inline]
fn is_expired(deadline: Instant) -> bool {
    Instant::now() >= deadline
}

/// Bounded exact spread search with compact state and precomputed play scores.
pub fn solve_fast_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    _lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    preserve_completed_root_action: bool,
    root_order: u8,
) -> Result<(EndgameSolveResult, bool, f64, ExactSearchWorkStats), String> {
    let started = Instant::now();
    let deadline = started + budget;
    let mut stats = ExactSearchWorkStats::default();
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let root_node = FNode::from_snapshot(snap, root_player, trie);
    let root_remaining: usize = root_node.racks[0].iter().map(|&c| c as usize).sum::<usize>()
        + root_node.racks[1].iter().map(|&c| c as usize).sum::<usize>();
    let counts = root_node.to_counts_i32();
    let generated = generate_compact_plays(&root_node.board, &counts, &root_node.masks, trie);
    stats.generated_actions += generated.len() as u64 + 1;
    let mut actions: Vec<FAction> = Vec::with_capacity(generated.len() + 1);
    for play in &generated {
        actions.push(FAction::from_compact(play));
    }
    actions.push(FAction::pass());
    let fallback = select_fallback(&actions);
    let make_fallback = |incumbent: Option<(&FAction, i32)>,
                         nodes: u64,
                         stats_snapshot: &ExactSearchWorkStats|
     -> Result<(EndgameSolveResult, bool, f64, ExactSearchWorkStats), String> {
        let (action, score_diff) = match incumbent {
            Some((action, value)) => (*action, value),
            None => (fallback, 0),
        };
        let best_play = action.to_scored(&root_node.board, trie)?;
        let is_pass = action.is_pass();
        let result = EndgameSolveResult {
            score_diff,
            best_play,
            is_pass,
            nodes,
        };
        Ok((
            result,
            false,
            started.elapsed().as_secs_f64() * 1000.0,
            *stats_snapshot,
        ))
    };
    if is_expired(deadline) {
        return make_fallback(None, 0, &stats);
    }
    let maximizing = root_node.turn as usize == root_player;
    let _ = root_order;
    {
        // Order root actions by rack-out potential first, then tile count and
        // immediate score. This changes pruning only and never the exact value.
        let root_rack_len: usize = root_node.racks[root_node.turn as usize]
            .iter()
            .map(|&c| c as usize)
            .sum();
        let mut keyed: Vec<(u8, u8, i32, usize)> = Vec::with_capacity(actions.len());
        for (index, action) in actions.iter().enumerate() {
            let rackout = if action.len as usize == root_rack_len && root_rack_len > 0 {
                1u8
            } else {
                0u8
            };
            keyed.push((rackout, action.len, action.score, index));
        }
        keyed.sort_unstable_by(|a, b| {
            b.0.cmp(&a.0)
                .then_with(|| b.1.cmp(&a.1))
                .then_with(|| b.2.cmp(&a.2))
                .then_with(|| a.3.cmp(&b.3))
        });
        actions = keyed.iter().map(|&(_, _, _, i)| actions[i]).collect();
    }
    let requested_workers = std::env::var("MITSAKE_SEARCH_PARALLEL_WORKERS")
        .ok()
        .and_then(|value| value.parse::<usize>().ok())
        .unwrap_or(4)
        .max(1);
    let available_workers = std::thread::available_parallelism()
        .map(|count| count.get())
        .unwrap_or(1);
    let parallel_eligible = !preserve_completed_root_action
        && budget >= Duration::from_millis(20)
        && actions.len() >= 4
        && requested_workers > 1
        && available_workers > 1;
    let worker_count = if parallel_eligible {
        requested_workers.min(available_workers).min(actions.len()).max(1)
    } else {
        1
    };
    let (overall_best, complete, total_nodes) = if worker_count <= 1 {
        let mut ctx = SearchCtx::new(root_player, trie, deadline);
        let (best, complete) =
            ctx.evaluate_root_actions(&root_node, root_remaining, &actions, maximizing);
        (best, complete, ctx.nodes)
    } else {
        let mut chunks: Vec<Vec<(usize, FAction)>> =
            (0..worker_count).map(|_| Vec::new()).collect();
        for (index, action) in actions.iter().enumerate() {
            chunks[index % worker_count].push((index, *action));
        }
        let results = std::thread::scope(|scope| {
            let mut handles = Vec::with_capacity(worker_count);
            for chunk in chunks.iter() {
                let chunk_actions: Vec<FAction> =
                    chunk.iter().map(|&(_, action)| action).collect();
                let root_node_ref = &root_node;
                let trie_ref = trie;
                let worker_deadline = deadline;
                handles.push(scope.spawn(move || {
                    let mut ctx = SearchCtx::new(root_player, trie_ref, worker_deadline);
                    let (best, complete) = ctx.evaluate_root_actions(
                        root_node_ref,
                        root_remaining,
                        &chunk_actions,
                        maximizing,
                    );
                                let mapped = best.map(|(value, local_index, action)| {
                        (value, chunk[local_index].0, action)
                    });
                    (mapped, complete, ctx.nodes)
                }));
            }
            handles
                .into_iter()
                .map(|handle| handle.join().expect("fast endgame worker panicked"))
                .collect::<Vec<_>>()
        });
        let mut overall_best: Option<(i32, usize, FAction)> = None;
        let mut complete = true;
        let mut total_nodes = 0u64;
        for (best, worker_complete, nodes) in results {
            total_nodes += nodes;
            complete &= worker_complete;
            let Some((value, index, action)) = best else {
                continue;
            };
            let take = match &overall_best {
                None => true,
                Some((best_value, best_index, _)) => {
                    if maximizing {
                        value > *best_value || (value == *best_value && index < *best_index)
                    } else {
                        value < *best_value || (value == *best_value && index < *best_index)
                    }
                }
            };
            if take {
                overall_best = Some((value, index, action));
            }
        }
        (overall_best, complete && overall_best.is_some(), total_nodes)
    };
    if !complete || overall_best.is_none() {
        if preserve_completed_root_action {
            if let Some((value, _, action)) = overall_best.as_ref() {
                return make_fallback(Some((action, *value)), total_nodes, &stats);
            }
        }
        return make_fallback(None, total_nodes, &stats);
    }
    let (best_value, _, action) = overall_best.unwrap();
    stats.completed_root_actions = actions.len() as u64;
    let best_play = action.to_scored(&root_node.board, trie)?;
    let result = EndgameSolveResult {
        score_diff: best_value,
        best_play,
        is_pass: action.is_pass(),
        nodes: total_nodes,
    };
    Ok((result, true, started.elapsed().as_secs_f64() * 1000.0, stats))
}
