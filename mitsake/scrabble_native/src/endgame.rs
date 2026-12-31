//! Exact endgame minimax when the bag is empty and ≤6 tiles remain on both racks.

use std::cmp::Reverse;
use std::collections::HashMap;
use std::hash::Hash;

use crate::board::{anchors, board_empty, cross_mask_index, pack_cross_masks, CELLS};
use crate::game::{apply_pass, apply_play, GameSnapshot};
use crate::movegen::generate_plays_all_streaming;
use crate::movegen::{generate_plays_all, MovegenDeadlineGuard};
use crate::rules::{Tile, LETTER_VALUES};
use crate::score::ScoredPlacement;
use crate::trie::Trie;
use pyo3::Python;
use std::time::{Duration, Instant};

pub const EXACT_ENDGAME_TILE_THRESHOLD: usize = 6;

#[derive(Clone)]
pub struct EndgameSolveResult {
    pub score_diff: i32,
    pub best_play: Option<ScoredPlacement>,
    pub is_pass: bool,
    pub nodes: u64,
}

#[derive(Clone)]
pub struct EndgameOutcomeSolveResult {
    /// Some(1)=win, Some(0)=draw, Some(-1)=loss, None=unproven.
    pub category: Option<i8>,
    pub best_play: Option<ScoredPlacement>,
    pub is_pass: bool,
    pub nodes: u64,
}

#[derive(Clone, Debug, Default)]
pub struct ExactRootActionProbe {
    pub action_found: bool,
    pub action_index: Option<usize>,
    pub apply_succeeded: Option<bool>,
    pub alpha_in: Option<i32>,
    pub beta_in: Option<i32>,
    pub alpha_after_probe: Option<i32>,
    pub beta_after_probe: Option<i32>,
    pub memo_value: Option<i32>,
    pub memo_bound: Option<String>,
    pub returned_value: Option<i32>,
    pub root_best_before: Option<i32>,
    pub root_best_after: Option<i32>,
}

#[derive(Clone, Debug, Default)]
pub struct ExactChildWindowStats {
    pub nodes: u64,
    pub tt_probes: u64,
    pub tt_hits: u64,
    pub tt_cutoffs: u64,
    pub maximizing_cutoffs: u64,
    pub minimizing_cutoffs: u64,
}

#[derive(Clone, Copy, Debug, Default)]
pub struct Peg1ContinuationStats {
    pub nodes: u64,
    pub terminal_leaves: u64,
    pub greedy_leaves: u64,
    pub tt_probes: u64,
    pub tt_hits: u64,
    pub tt_cutoffs: u64,
    pub tt_cross_world_probes: u64,
    pub tt_cross_world_hits: u64,
    pub completed_depth: u8,
    pub worlds_completed: u32,
    pub lmr_reductions: u64,
    pub lmr_researches: u64,
    pub aspiration_fail_low: u64,
    pub aspiration_fail_high: u64,
    pub aspiration_researches: u64,
    pub pvs_scouts: u64,
    pub pvs_researches: u64,
}

pub fn bag_empty_exact_eligible(snap: &GameSnapshot, max_rack_tiles: usize) -> bool {
    if snap.over || !snap.bag.is_empty() || snap.racks.iter().any(Vec::is_empty) {
        return false;
    }
    snap.racks[0].len() + snap.racks[1].len() <= max_rack_tiles
}

// Validate before indexing, utility arithmetic or an early timeout fallback.
// A panic while the Python entry point holds TRIE would poison later searches.
pub(crate) fn validate_perspective(snap: &GameSnapshot, root_player: usize) -> Result<(), String> {
    if root_player > 1 || snap.turn > 1 {
        return Err("root player and turn must be 0 or 1".to_string());
    }
    if !crate::rules::valid_scores(snap.scores) {
        return Err("scores outside supported game range".to_string());
    }
    Ok(())
}

fn clone_for_search(snap: &GameSnapshot) -> GameSnapshot {
    GameSnapshot {
        endgame_mode: snap.endgame_mode.clone(),
        turn: snap.turn,
        scores: snap.scores,
        consecutive_zeros: snap.consecutive_zeros,
        over: false,
        end_reason: None,
        racks: [snap.racks[0].clone(), snap.racks[1].clone()],
        bag: snap.bag.clone(),
        board: snap.board,
        rng_state: Python::attach(|py| snap.rng_state.clone_ref(py)),
    }
}

fn utility(snap: &GameSnapshot, root_player: usize) -> i32 {
    snap.scores[root_player] - snap.scores[1 - root_player]
}

fn rack_counts(rack: &[Tile]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for tile in rack {
        if tile.rack_blank {
            counts[26] += 1;
        } else {
            counts[tile.letter_idx as usize] += 1;
        }
    }
    counts
}

fn sorted_rack_tokens(rack: &[Tile]) -> Vec<String> {
    let mut tokens: Vec<String> = rack.iter().map(|t| t.token()).collect();
    tokens.sort();
    tokens
}

#[derive(Clone, Debug, Hash, PartialEq, Eq)]
struct StateKey {
    lex_generation: u64,
    root_player: usize,
    board: [u8; CELLS],
    rack0: Vec<String>,
    rack1: Vec<String>,
    bag: Vec<String>,
    turn: usize,
    scores: (i32, i32),
    consecutive_zeros: u32,
    over: bool,
    end_reason: Option<String>,
    endgame_mode: String,
}

#[cfg(test)]
#[derive(Clone, Debug, Hash, PartialEq, Eq)]
struct CompactStateKeyPrototype {
    lex_generation: u64,
    root_player: usize,
    board: [u8; CELLS],
    rack0: [u8; 27],
    rack1: [u8; 27],
    bag: [u8; 27],
    turn: usize,
    scores: (i32, i32),
    consecutive_zeros: u32,
    over: bool,
    end_reason: Option<String>,
    endgame_mode: String,
}

#[cfg(test)]
fn compact_tile_counts(tiles: &[Tile]) -> [u8; 27] {
    let mut counts = [0u8; 27];
    for tile in tiles {
        let index = if tile.rack_blank {
            26
        } else {
            tile.letter_idx as usize
        };
        counts[index] = counts[index].checked_add(1).expect("tile count overflow");
    }
    counts
}

#[cfg(test)]
impl CompactStateKeyPrototype {
    fn from_snapshot(snap: &GameSnapshot, root_player: usize, lex_generation: u64) -> Self {
        Self {
            lex_generation,
            root_player,
            board: snap.board,
            rack0: compact_tile_counts(&snap.racks[0]),
            rack1: compact_tile_counts(&snap.racks[1]),
            bag: compact_tile_counts(&snap.bag),
            turn: snap.turn,
            scores: (snap.scores[0], snap.scores[1]),
            consecutive_zeros: snap.consecutive_zeros,
            over: snap.over,
            end_reason: snap.end_reason.clone(),
            endgame_mode: snap.endgame_mode.clone(),
        }
    }
}

fn state_key(snap: &GameSnapshot, root_player: usize, lex_generation: u64) -> StateKey {
    // The exact solver is bagless. Pre-endgame continuations draw by popping
    // a deterministic stack, so only racks may be canonicalized as multisets.
    StateKey {
        lex_generation,
        root_player,
        board: snap.board,
        rack0: sorted_rack_tokens(&snap.racks[0]),
        rack1: sorted_rack_tokens(&snap.racks[1]),
        bag: snap.bag.iter().map(Tile::token).collect(),
        turn: snap.turn,
        scores: (snap.scores[0], snap.scores[1]),
        consecutive_zeros: snap.consecutive_zeros,
        over: snap.over,
        end_reason: snap.end_reason.clone(),
        endgame_mode: snap.endgame_mode.clone(),
    }
}

fn state_key_main_diagonal(snap: &GameSnapshot, root_player: usize, lex_generation: u64) -> StateKey {
    let mut key = state_key(snap, root_player, lex_generation);
    let mut transposed = [0u8; CELLS];
    for row in 0..15 {
        for col in 0..15 {
            transposed[col * 15 + row] = key.board[row * 15 + col];
        }
    }
    if transposed < key.board {
        key.board = transposed;
    }
    key
}

/// Research-only exact solve using a main-diagonal canonical value key.
/// Coordinate-bearing action caching is not used by this solver.
pub fn solve_exact_main_diagonal_key(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    root_order: u8,
    internal_order: u8,
) -> Result<EndgameSolveResult, String> {
    solve_exact_with_key(
        snap,
        root_player,
        lex_generation,
        trie,
        max_rack_tiles,
        root_order,
        internal_order,
        state_key_main_diagonal,
    )
}

#[derive(Clone)]
enum Action {
    Play(ScoredPlacement),
    Pass,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum BoundKind {
    Exact,
    Lower,
    Upper,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct TranspositionEntry {
    value: i32,
    bound: BoundKind,
}

#[derive(Clone, Debug, Hash, PartialEq, Eq)]
struct HistoryKey {
    player: usize,
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
    main_word: String,
}

fn classify_bound(value: i32, alpha_original: i32, beta_original: i32) -> BoundKind {
    if value <= alpha_original {
        BoundKind::Upper
    } else if value >= beta_original {
        BoundKind::Lower
    } else {
        BoundKind::Exact
    }
}

fn probe_entry(entry: TranspositionEntry, alpha: &mut i32, beta: &mut i32) -> Option<i32> {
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

fn history_key(action: &Action, player: usize) -> Option<HistoryKey> {
    match action {
        Action::Pass => None,
        Action::Play(play) => Some(HistoryKey {
            player,
            placements: play.placements.clone(),
            horizontal: play.horizontal,
            main_word: play.main_word.clone(),
        }),
    }
}

fn order_actions(actions: &mut [Action], player: usize, history: &HashMap<HistoryKey, u64>) {
    actions.sort_by_key(|action| {
        Reverse(
            history_key(action, player)
                .and_then(|key| history.get(&key).copied())
                .unwrap_or(0),
        )
    });
}

fn order_root_actions(actions: &mut [Action], maximizing: bool, rack_len: usize, mode: u8) {
    if mode == 0 {
        return;
    }
    actions.sort_by(|a, b| {
        let actor_score_order = |left: &Action, right: &Action, favorable_first: bool| {
            let left_score = action_score(left);
            let right_score = action_score(right);
            let cmp = left_score.cmp(&right_score);
            if favorable_first ^ !maximizing {
                cmp.reverse()
            } else {
                cmp
            }
        };
        match mode {
            1 => actor_score_order(a, b, true),
            2 => {
                let left_out = matches!(a, Action::Play(play) if play.placements.len() == rack_len);
                let right_out =
                    matches!(b, Action::Play(play) if play.placements.len() == rack_len);
                right_out
                    .cmp(&left_out)
                    .then_with(|| {
                        let left_tiles = match a {
                            Action::Play(play) => play.placements.len(),
                            Action::Pass => 0,
                        };
                        let right_tiles = match b {
                            Action::Play(play) => play.placements.len(),
                            Action::Pass => 0,
                        };
                        right_tiles.cmp(&left_tiles)
                    })
                    .then_with(|| actor_score_order(a, b, true))
            }
            3 => actor_score_order(a, b, false),
            _ => std::cmp::Ordering::Equal,
        }
    });
}

fn order_internal_actions(
    actions: &mut [Action],
    player: usize,
    root_player: usize,
    history: &HashMap<HistoryKey, u64>,
    mode: u8,
) {
    if mode == 0 {
        order_actions(actions, player, history);
        return;
    }
    let maximizing = player == root_player;
    actions.sort_by(|a, b| {
        let ah = history_key(a, player)
            .and_then(|key| history.get(&key).copied())
            .unwrap_or(0);
        let bh = history_key(b, player)
            .and_then(|key| history.get(&key).copied())
            .unwrap_or(0);
        let history_order = bh.cmp(&ah);
        let score_cmp = action_score(a).cmp(&action_score(b));
        let favorable_score_order = if maximizing {
            score_cmp.reverse()
        } else {
            score_cmp
        };
        match mode {
            1 => history_order.then(favorable_score_order),
            2 => favorable_score_order.then(history_order),
            3 => history_order.then(favorable_score_order.reverse()),
            _ => history_order,
        }
    });
}

fn record_cutoff(
    action: &Action,
    player: usize,
    remaining_tiles: usize,
    history: &mut HashMap<HistoryKey, u64>,
) {
    if let Some(key) = history_key(action, player) {
        let depth_bonus = (remaining_tiles as u64).saturating_mul(remaining_tiles as u64);
        let score = history.entry(key).or_insert(0);
        *score = score.saturating_add(depth_bonus.max(1));
    }
}

fn legal_actions(snap: &GameSnapshot, trie: &Trie) -> Vec<Action> {
    let deadline_guard = MovegenDeadlineGuard::new(None);
    let cross_masks = pack_cross_masks(&snap.board, trie);
    let actions = legal_actions_with_cross_masks(snap, trie, &cross_masks);
    drop(deadline_guard);
    actions
}

fn legal_actions_with_cross_masks(
    snap: &GameSnapshot,
    trie: &Trie,
    cross_masks: &[u32],
) -> Vec<Action> {
    let deadline_guard = MovegenDeadlineGuard::new(None);
    let actions = legal_actions_for_rack(&snap.board, &snap.racks[snap.turn], trie, cross_masks);
    drop(deadline_guard);
    actions
}

fn legal_actions_for_rack(
    board: &[u8; CELLS],
    rack: &[Tile],
    trie: &Trie,
    cross_masks: &[u32],
) -> Vec<Action> {
    let counts = rack_counts(rack);
    let all = generate_plays_all(board, &counts, cross_masks, trie);
    let mut out: Vec<Action> = all.plays.into_iter().map(Action::Play).collect();
    out.push(Action::Pass);
    out
}

fn legal_actions_until(
    snap: &GameSnapshot,
    trie: &Trie,
    deadline: Option<Instant>,
) -> (Vec<Action>, bool) {
    let player = snap.turn;
    let deadline_guard = MovegenDeadlineGuard::new(deadline);
    let masks = pack_cross_masks(&snap.board, trie);
    let counts = rack_counts(&snap.racks[player]);
    let all = generate_plays_all(&snap.board, &counts, &masks, trie);
    let mut out: Vec<Action> = all.plays.into_iter().map(Action::Play).collect();
    out.push(Action::Pass);
    let complete = !deadline_guard.was_interrupted();
    drop(deadline_guard);
    (out, complete)
}

fn apply_action(snap: &mut GameSnapshot, action: &Action, trie: &Trie) -> Result<(), String> {
    match action {
        Action::Pass => apply_pass(snap).map_err(|e| e.0),
        Action::Play(play) => {
            apply_play(snap, play.placements.clone(), play.horizontal, trie).map_err(|e| e.0)
        }
    }
}

fn alphabeta(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, TranspositionEntry>,
    history: &mut HashMap<HistoryKey, u64>,
    internal_order: u8,
    alpha: i32,
    beta: i32,
    nodes: &mut u64,
) -> Result<i32, String> {
    alphabeta_with_key(
        snap,
        root_player,
        lex_generation,
        trie,
        memo,
        history,
        internal_order,
        alpha,
        beta,
        nodes,
        state_key,
    )
}

fn alphabeta_with_key<K, KeyFn>(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<K, TranspositionEntry>,
    history: &mut HashMap<HistoryKey, u64>,
    internal_order: u8,
    mut alpha: i32,
    mut beta: i32,
    nodes: &mut u64,
    key_fn: KeyFn,
) -> Result<i32, String>
where
    K: Clone + Eq + Hash,
    KeyFn: Fn(&GameSnapshot, usize, u64) -> K + Copy,
{
    *nodes += 1;
    let key = key_fn(snap, root_player, lex_generation);
    let alpha_original = alpha;
    let beta_original = beta;
    if let Some(&cached) = memo.get(&key) {
        if let Some(value) = probe_entry(cached, &mut alpha, &mut beta) {
            return Ok(value);
        }
        if alpha >= beta {
            return Ok(alpha);
        }
    }
    if snap.over {
        let value = utility(snap, root_player);
        memo.insert(
            key,
            TranspositionEntry {
                value,
                bound: BoundKind::Exact,
            },
        );
        return Ok(value);
    }
    let mut actions = legal_actions(snap, trie);
    order_internal_actions(
        &mut actions,
        snap.turn,
        root_player,
        history,
        internal_order,
    );
    let remaining_tiles = snap.racks[0].len() + snap.racks[1].len();
    let value = if snap.turn == root_player {
        let mut best = -1_000_000_000;
        let mut a = alpha;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie)
                .map_err(|error| format!("exact search legal child failed to apply: {error}"))?;
            let v = alphabeta_with_key(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                internal_order,
                a,
                beta,
                nodes,
                key_fn,
            )?;
            best = best.max(v);
            a = a.max(best);
            if a >= beta {
                record_cutoff(action, snap.turn, remaining_tiles, history);
                break;
            }
        }
        best
    } else {
        let mut best = 1_000_000_000;
        let mut b = beta;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie)
                .map_err(|error| format!("exact search legal child failed to apply: {error}"))?;
            let v = alphabeta_with_key(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                internal_order,
                alpha,
                b,
                nodes,
                key_fn,
            )?;
            best = best.min(v);
            b = b.min(best);
            if alpha >= b {
                record_cutoff(action, snap.turn, remaining_tiles, history);
                break;
            }
        }
        best
    };
    memo.insert(
        key,
        TranspositionEntry {
            value,
            bound: classify_bound(value, alpha_original, beta_original),
        },
    );
    Ok(value)
}

#[derive(Clone, Copy, Debug, Default)]
pub struct ExactSearchWorkStats {
    pub generated_actions: u64,
    pub completed_root_actions: u64,
    pub alpha_beta_cutoffs: u64,
    pub streamed_cutoff_nodes: u64,
    pub deadline_movegen_interruptions: u64,
    pub tt_action_probes: u64,
    pub tt_action_hits: u64,
    pub tt_action_promotions: u64,
    pub tt_action_misses: u64,
    pub mtdf_passes: u64,
}

#[derive(Clone)]
enum CachedAction {
    Play(HistoryKey),
    Pass(usize),
}

fn cached_action(action: &Action, player: usize) -> CachedAction {
    match action {
        Action::Pass => CachedAction::Pass(player),
        Action::Play(_) => {
            CachedAction::Play(history_key(action, player).expect("play has a history key"))
        }
    }
}

fn cached_action_matches(cached: &CachedAction, action: &Action, player: usize) -> bool {
    match cached {
        CachedAction::Pass(cached_player) => {
            matches!(action, Action::Pass) && *cached_player == player
        }
        CachedAction::Play(cached_key) => history_key(action, player).as_ref() == Some(cached_key),
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum VisitActionResult {
    Continue,
    Cutoff,
    Incomplete,
}

#[allow(clippy::too_many_arguments)]
fn visit_action_until(
    action: &Action,
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, TranspositionEntry>,
    action_memo: &mut HashMap<StateKey, CachedAction>,
    history: &mut HashMap<HistoryKey, u64>,
    nodes: &mut u64,
    deadline: Instant,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    stats: &mut ExactSearchWorkStats,
    best: &mut i32,
    best_action: &mut Option<Action>,
    alpha: &mut i32,
    beta: &mut i32,
) -> Result<VisitActionResult, String> {
    if Instant::now() >= deadline {
        return Ok(VisitActionResult::Incomplete);
    }
    let mut child = clone_for_search(snap);
    apply_action(&mut child, action, trie)
        .map_err(|error| format!("exact search legal child failed to apply: {error}"))?;
    let value = if child.over {
        Some(utility(&child, root_player))
    } else {
        alphabeta_until_mode(
            &child,
            root_player,
            lex_generation,
            trie,
            memo,
            action_memo,
            history,
            *alpha,
            *beta,
            nodes,
            deadline,
            internal_order,
            streaming,
            tt_action_ordering,
            stats,
        )?
    };
    let Some(value) = value else {
        return Ok(VisitActionResult::Incomplete);
    };
    if snap.turn == root_player {
        if value > *best {
            *best = value;
            *best_action = Some(action.clone());
        }
        *alpha = (*alpha).max(*best);
        if *alpha >= *beta {
            record_cutoff(
                action,
                snap.turn,
                snap.racks[0].len() + snap.racks[1].len(),
                history,
            );
            stats.alpha_beta_cutoffs += 1;
            return Ok(VisitActionResult::Cutoff);
        }
    } else {
        if value < *best {
            *best = value;
            *best_action = Some(action.clone());
        }
        *beta = (*beta).min(*best);
        if *alpha >= *beta {
            record_cutoff(
                action,
                snap.turn,
                snap.racks[0].len() + snap.racks[1].len(),
                history,
            );
            stats.alpha_beta_cutoffs += 1;
            return Ok(VisitActionResult::Cutoff);
        }
    }
    Ok(VisitActionResult::Continue)
}

fn alphabeta_until(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, TranspositionEntry>,
    history: &mut HashMap<HistoryKey, u64>,
    alpha: i32,
    beta: i32,
    nodes: &mut u64,
    deadline: Instant,
) -> Result<Option<i32>, String> {
    let mut stats = ExactSearchWorkStats::default();
    let mut action_memo = HashMap::new();
    alphabeta_until_mode(
        snap,
        root_player,
        lex_generation,
        trie,
        memo,
        &mut action_memo,
        history,
        alpha,
        beta,
        nodes,
        deadline,
        0,
        false,
        false,
        &mut stats,
    )
}

fn alphabeta_until_mode(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, TranspositionEntry>,
    action_memo: &mut HashMap<StateKey, CachedAction>,
    history: &mut HashMap<HistoryKey, u64>,
    mut alpha: i32,
    mut beta: i32,
    nodes: &mut u64,
    deadline: Instant,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    stats: &mut ExactSearchWorkStats,
) -> Result<Option<i32>, String> {
    if Instant::now() >= deadline {
        return Ok(None);
    }
    *nodes += 1;
    let key = state_key(snap, root_player, lex_generation);
    let alpha_original = alpha;
    let beta_original = beta;
    if let Some(&cached) = memo.get(&key) {
        if let Some(value) = probe_entry(cached, &mut alpha, &mut beta) {
            return Ok(Some(value));
        }
        if alpha >= beta {
            return Ok(Some(alpha));
        }
    }
    let cached_best_action = if tt_action_ordering {
        stats.tt_action_probes += 1;
        action_memo
            .get(&key)
            .cloned()
            .inspect(|_| stats.tt_action_hits += 1)
    } else {
        None
    };
    if snap.over {
        let value = utility(snap, root_player);
        memo.insert(
            key,
            TranspositionEntry {
                value,
                bound: BoundKind::Exact,
            },
        );
        return Ok(Some(value));
    }
    let maximizing = snap.turn == root_player;
    let mut best = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    let mut best_action: Option<Action> = None;
    let mut current_alpha = alpha;
    let mut current_beta = beta;
    let mut incomplete = false;
    let mut cutoff = false;
    if streaming {
        let mut callback_error: Option<String> = None;
        let generated = generate_plays_all_streaming(
            &snap.board,
            &rack_counts(&snap.racks[snap.turn]),
            &pack_cross_masks(&snap.board, trie),
            trie,
            Some(deadline),
            |play| match visit_action_until(
                &Action::Play(play.clone()),
                snap,
                root_player,
                lex_generation,
                trie,
                memo,
                action_memo,
                history,
                nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
                &mut best,
                &mut best_action,
                &mut current_alpha,
                &mut current_beta,
            ) {
                Ok(VisitActionResult::Continue) => false,
                Ok(VisitActionResult::Cutoff) => {
                    cutoff = true;
                    true
                }
                Ok(VisitActionResult::Incomplete) => {
                    incomplete = true;
                    true
                }
                Err(error) => {
                    callback_error = Some(error);
                    true
                }
            },
        );
        if let Some(error) = callback_error {
            return Err(error);
        }
        stats.generated_actions += generated.generated as u64;
        if generated.deadline_interrupted {
            stats.deadline_movegen_interruptions += 1;
            return Ok(None);
        }
        if incomplete {
            return Ok(None);
        }
        if !generated.generation_complete {
            if !cutoff {
                return Ok(None);
            }
            stats.streamed_cutoff_nodes += 1;
        } else {
            match visit_action_until(
                &Action::Pass,
                snap,
                root_player,
                lex_generation,
                trie,
                memo,
                action_memo,
                history,
                nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
                &mut best,
                &mut best_action,
                &mut current_alpha,
                &mut current_beta,
            )? {
                VisitActionResult::Continue => {}
                VisitActionResult::Cutoff => {}
                VisitActionResult::Incomplete => incomplete = true,
            }
        }
    } else {
        let (mut actions, generation_complete) = legal_actions_until(snap, trie, Some(deadline));
        stats.generated_actions += actions.len() as u64;
        if !generation_complete {
            stats.deadline_movegen_interruptions += 1;
            return Ok(None);
        }
        if internal_order == 0 {
            order_actions(&mut actions, snap.turn, history);
        }
        if let Some(cached) = cached_best_action.as_ref() {
            if let Some(index) = actions
                .iter()
                .position(|action| cached_action_matches(cached, action, snap.turn))
            {
                if index > 0 {
                    let action = actions.remove(index);
                    actions.insert(0, action);
                    stats.tt_action_promotions += 1;
                }
            } else {
                stats.tt_action_misses += 1;
            }
        }
        for action in &actions {
            match visit_action_until(
                action,
                snap,
                root_player,
                lex_generation,
                trie,
                memo,
                action_memo,
                history,
                nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
                &mut best,
                &mut best_action,
                &mut current_alpha,
                &mut current_beta,
            )? {
                VisitActionResult::Continue => {}
                VisitActionResult::Cutoff => break,
                VisitActionResult::Incomplete => {
                    incomplete = true;
                    break;
                }
            }
        }
    }
    if incomplete {
        return Ok(None);
    }
    let value = best;
    if Instant::now() >= deadline {
        return Ok(None);
    }
    memo.insert(
        key.clone(),
        TranspositionEntry {
            value,
            bound: classify_bound(value, alpha_original, beta_original),
        },
    );
    if tt_action_ordering {
        if let Some(action) = best_action.as_ref() {
            action_memo.insert(key, cached_action(action, snap.turn));
        }
    }
    Ok(Some(value))
}

fn incomplete_root_result(
    fallback: &Action,
    incumbent: Option<&Action>,
    incumbent_value: i32,
    nodes: u64,
) -> EndgameSolveResult {
    let action = incumbent.unwrap_or(fallback);
    let (best_play, is_pass) = match action {
        Action::Pass => (None, true),
        Action::Play(play) => (Some(play.clone()), false),
    };
    EndgameSolveResult {
        score_diff: if incumbent.is_some() {
            incumbent_value
        } else {
            0
        },
        best_play,
        is_pass,
        nodes,
    }
}

/// Deadline-bounded exact minimax. Incomplete searches return a deterministic
/// legal immediate-score fallback and are explicitly marked incomplete.
pub fn solve_exact_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    preserve_completed_root_action: bool,
    root_order: u8,
) -> Result<(EndgameSolveResult, bool, f64), String> {
    let mut stats = ExactSearchWorkStats::default();
    solve_exact_bounded_internal(
        snap,
        root_player,
        lex_generation,
        trie,
        max_rack_tiles,
        budget,
        preserve_completed_root_action,
        root_order,
        0,
        false,
        false,
        0,
        &mut stats,
    )
}

/// Prove a final win/draw/loss category without searching for the exact spread.
/// The root must be the player to move. Each action is tested with integer
/// null windows at 0/1; incomplete proof returns the legal immediate-score
/// fallback and never labels it as a proven category.
pub fn solve_outcome_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
) -> Result<(EndgameOutcomeSolveResult, bool, f64), String> {
    let started = Instant::now();
    let deadline = started + budget;
    if root_player != snap.turn {
        return Err("outcome solver requires root player to move".to_string());
    }
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("outcome solver requires an eligible unfinished empty-bag position".to_string());
    }
    let (mut actions, generation_complete) = legal_actions_until(snap, trie, Some(deadline));
    let fallback = select_fallback(&actions, snap, root_player, 0);
    let mut nodes = 0u64;
    let fallback_result = |category, action: &Action, nodes| {
        let (best_play, is_pass) = match action {
            Action::Pass => (None, true),
            Action::Play(play) => (Some(play.clone()), false),
        };
        EndgameOutcomeSolveResult { category, best_play, is_pass, nodes }
    };
    if !generation_complete || Instant::now() >= deadline {
        return Ok((fallback_result(None, &fallback, nodes), false,
                   started.elapsed().as_secs_f64() * 1000.0));
    }

    // Rack-outs and high-tile plays often settle favorable outcomes quickly;
    // this changes order only and keeps the complete legal action set.
    order_root_actions(&mut actions, true, snap.racks[root_player].len(), 2);
    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut action_memo: HashMap<StateKey, CachedAction> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut stats = ExactSearchWorkStats::default();

    for action in &actions {
        if Instant::now() >= deadline {
            return Ok((fallback_result(None, &fallback, nodes), false,
                       started.elapsed().as_secs_f64() * 1000.0));
        }
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie)
            .map_err(|error| format!("exact solver legal action failed to apply: {error}"))?;
        let value = if child.over {
            Some(utility(&child, root_player))
        } else {
            alphabeta_until_mode(
                &child, root_player, lex_generation, trie, &mut memo, &mut action_memo,
                &mut history, 0, 1, &mut nodes, deadline, 0, false, false, &mut stats,
            )?
        };
        let Some(value) = value else {
            return Ok((fallback_result(None, &fallback, nodes), false,
                       started.elapsed().as_secs_f64() * 1000.0));
        };
        if value >= 1 {
            return Ok((fallback_result(Some(1), action, nodes), true,
                       started.elapsed().as_secs_f64() * 1000.0));
        }
    }

    // A complete first pass proves no move wins. Now prove a draw if one
    // exists; the shared TT retains only correctly classified alpha-beta bounds.
    for action in &actions {
        if Instant::now() >= deadline {
            return Ok((fallback_result(None, &fallback, nodes), false,
                       started.elapsed().as_secs_f64() * 1000.0));
        }
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie)
            .map_err(|error| format!("exact solver legal action failed to apply: {error}"))?;
        let value = if child.over {
            Some(utility(&child, root_player))
        } else {
            alphabeta_until_mode(
                &child, root_player, lex_generation, trie, &mut memo, &mut action_memo,
                &mut history, -1, 0, &mut nodes, deadline, 0, false, false, &mut stats,
            )?
        };
        let Some(value) = value else {
            return Ok((fallback_result(None, &fallback, nodes), false,
                       started.elapsed().as_secs_f64() * 1000.0));
        };
        if value >= 0 {
            return Ok((fallback_result(Some(0), action, nodes), true,
                       started.elapsed().as_secs_f64() * 1000.0));
        }
    }
    Ok((fallback_result(Some(-1), &fallback, nodes), true,
        started.elapsed().as_secs_f64() * 1000.0))
}

/// Prove the W/D/L category of a fixed state from a player's perspective.
/// Unlike `solve_outcome_bounded`, the player need not be on turn; this is
/// used to assess a selected root action after applying it to a child state.
pub fn prove_outcome_value_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
) -> Result<(Option<i8>, u64, bool, f64), String> {
    let started = Instant::now();
    let deadline = started + budget;
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("outcome proof requires an eligible unfinished empty-bag position".to_string());
    }
    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut action_memo: HashMap<StateKey, CachedAction> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut stats = ExactSearchWorkStats::default();
    let mut nodes = 0u64;

    let win_value = alphabeta_until_mode(
        snap, root_player, lex_generation, trie, &mut memo, &mut action_memo,
        &mut history, 0, 1, &mut nodes, deadline, 0, false, false, &mut stats,
    )?;
    let Some(win_value) = win_value else {
        return Ok((None, nodes, false, started.elapsed().as_secs_f64() * 1000.0));
    };
    if win_value >= 1 {
        return Ok((Some(1), nodes, true, started.elapsed().as_secs_f64() * 1000.0));
    }

    let draw_value = alphabeta_until_mode(
        snap, root_player, lex_generation, trie, &mut memo, &mut action_memo,
        &mut history, -1, 0, &mut nodes, deadline, 0, false, false, &mut stats,
    )?;
    let Some(draw_value) = draw_value else {
        return Ok((None, nodes, false, started.elapsed().as_secs_f64() * 1000.0));
    };
    let category = if draw_value >= 0 { 0 } else { -1 };
    Ok((Some(category), nodes, true, started.elapsed().as_secs_f64() * 1000.0))
}

const DFPN_INFINITY: u64 = u64::MAX / 8;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct DfpnNumbers {
    proof: u64,
    disproof: u64,
}

impl DfpnNumbers {
    fn unknown() -> Self {
        Self { proof: 1, disproof: 1 }
    }

    fn proven() -> Self {
        Self { proof: 0, disproof: DFPN_INFINITY }
    }

    fn disproven() -> Self {
        Self { proof: DFPN_INFINITY, disproof: 0 }
    }
}

#[derive(Clone, Default)]
struct DfpnEntry {
    children: Vec<DfpnNumbers>,
}

#[derive(Clone, Copy, Debug, Default)]
pub struct DfpnWorkStats {
    pub nodes: u64,
    pub expanded_states: u64,
    pub generated_actions: u64,
    pub tt_entries: u64,
}

fn dfpn_aggregate(children: &[DfpnNumbers], or_node: bool) -> DfpnNumbers {
    if children.is_empty() {
        return DfpnNumbers::disproven();
    }
    if or_node {
        DfpnNumbers {
            proof: children.iter().map(|value| value.proof).min().unwrap_or(DFPN_INFINITY),
            disproof: children.iter().fold(0u64, |sum, value| {
                sum.saturating_add(value.disproof).min(DFPN_INFINITY)
            }),
        }
    } else {
        DfpnNumbers {
            proof: children.iter().fold(0u64, |sum, value| {
                sum.saturating_add(value.proof).min(DFPN_INFINITY)
            }),
            disproof: children.iter().map(|value| value.disproof).min().unwrap_or(DFPN_INFINITY),
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn dfpn_search_until(
    snap: &GameSnapshot,
    root_player: usize,
    target: i32,
    lex_generation: u64,
    trie: &Trie,
    table: &mut HashMap<StateKey, DfpnEntry>,
    phi: u64,
    delta: u64,
    deadline: Instant,
    node_limit: u64,
    stats: &mut DfpnWorkStats,
) -> Result<Option<DfpnNumbers>, String> {
    if Instant::now() >= deadline || stats.nodes >= node_limit {
        return Ok(None);
    }
    stats.nodes += 1;
    if snap.over {
        return Ok(Some(if utility(snap, root_player) >= target {
            DfpnNumbers::proven()
        } else {
            DfpnNumbers::disproven()
        }));
    }

    let key = state_key(snap, root_player, lex_generation);
    let or_node = snap.turn == root_player;
    let cached_children = table.get(&key).map(|entry| entry.children.clone());
    if let Some(children) = &cached_children {
        let numbers = dfpn_aggregate(children, or_node);
        if numbers.proof == 0 || numbers.disproof == 0 {
            return Ok(Some(numbers));
        }
    }

    let (actions, generation_complete) = legal_actions_until(snap, trie, Some(deadline));
    if !generation_complete {
        return Ok(None);
    }
    stats.generated_actions = stats.generated_actions.saturating_add(actions.len() as u64);
    let mut children = match cached_children {
        Some(values) if values.len() == actions.len() => values,
        _ => {
            stats.expanded_states = stats.expanded_states.saturating_add(1);
            vec![DfpnNumbers::unknown(); actions.len()]
        }
    };

    loop {
        let numbers = dfpn_aggregate(&children, or_node);
        if numbers.proof == 0 || numbers.disproof == 0 {
            table.insert(key, DfpnEntry { children });
            stats.tt_entries = table.len() as u64;
            return Ok(Some(numbers));
        }
        if numbers.proof >= phi || numbers.disproof >= delta {
            table.insert(key, DfpnEntry { children });
            stats.tt_entries = table.len() as u64;
            return Ok(Some(numbers));
        }
        if Instant::now() >= deadline || stats.nodes >= node_limit {
            return Ok(None);
        }

        let mut order: Vec<usize> = (0..children.len()).collect();
        if or_node {
            order.sort_by_key(|&index| (children[index].proof, index));
        } else {
            order.sort_by_key(|&index| (children[index].disproof, index));
        }
        let best_index = order[0];
        let best = children[best_index];
        let second = order.get(1).map(|&index| children[index]).unwrap_or_else(|| {
            DfpnNumbers { proof: DFPN_INFINITY, disproof: DFPN_INFINITY }
        });
        let (child_phi, child_delta) = if or_node {
            let other_disproof = numbers.disproof.saturating_sub(best.disproof);
            (
                phi.min(second.proof.saturating_add(1).min(DFPN_INFINITY)),
                delta.saturating_sub(other_disproof).max(best.disproof.saturating_add(1).min(DFPN_INFINITY)),
            )
        } else {
            let other_proof = numbers.proof.saturating_sub(best.proof);
            (
                phi.saturating_sub(other_proof).max(best.proof.saturating_add(1).min(DFPN_INFINITY)),
                delta.min(second.disproof.saturating_add(1).min(DFPN_INFINITY)),
            )
        };

        let mut child = clone_for_search(snap);
        apply_action(&mut child, &actions[best_index], trie).map_err(|error| {
            format!("DFPN child legal action failed to apply: {error}")
        })?;
        let child_numbers = dfpn_search_until(
            &child, root_player, target, lex_generation, trie, table,
            child_phi.max(1), child_delta.max(1), deadline, node_limit, stats,
        )?;
        let Some(child_numbers) = child_numbers else {
            return Ok(None);
        };
        children[best_index] = child_numbers;
    }
}

/// Outcome-focused root policy using depth-first proof-number search.
/// Incomplete search returns a legal immediate-score fallback and no category.
pub fn solve_outcome_dfpn_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    node_limit: u64,
) -> Result<(EndgameOutcomeSolveResult, bool, f64, DfpnWorkStats), String> {
    let started = Instant::now();
    let deadline = started + budget;
    if root_player != snap.turn {
        return Err("DFPN outcome solver requires root player to move".to_string());
    }
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("DFPN outcome solver requires an eligible unfinished empty-bag position".to_string());
    }
    let (mut actions, generation_complete) = legal_actions_until(snap, trie, Some(deadline));
    let fallback = select_fallback(&actions, snap, root_player, 0);
    let mut stats = DfpnWorkStats::default();
    let make_result = |category, action: &Action, nodes| {
        let (best_play, is_pass) = match action {
            Action::Pass => (None, true),
            Action::Play(play) => (Some(play.clone()), false),
        };
        EndgameOutcomeSolveResult { category, best_play, is_pass, nodes }
    };
    if !generation_complete || Instant::now() >= deadline {
        return Ok((make_result(None, &fallback, stats.nodes), false,
                   started.elapsed().as_secs_f64() * 1000.0, stats));
    }
    order_root_actions(&mut actions, true, snap.racks[root_player].len(), 2);

    for target in [1, 0] {
        let mut table: HashMap<StateKey, DfpnEntry> = HashMap::new();
        for action in &actions {
            if Instant::now() >= deadline {
                stats.tt_entries = stats.tt_entries.max(table.len() as u64);
                return Ok((make_result(None, &fallback, stats.nodes), false,
                           started.elapsed().as_secs_f64() * 1000.0, stats));
            }
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie).map_err(|error| {
                format!("DFPN root legal action failed to apply: {error}")
            })?;
            let proved = if child.over {
                utility(&child, root_player) >= target
            } else {
                let result = dfpn_search_until(
                    &child, root_player, target, lex_generation, trie, &mut table,
                    DFPN_INFINITY, DFPN_INFINITY, deadline, node_limit, &mut stats,
                )?;
                let Some(numbers) = result else {
                    stats.tt_entries = stats.tt_entries.max(table.len() as u64);
                    return Ok((make_result(None, &fallback, stats.nodes), false,
                               started.elapsed().as_secs_f64() * 1000.0, stats));
                };
                if numbers.disproof == 0 {
                    false
                } else if numbers.proof == 0 {
                    true
                } else {
                    stats.tt_entries = stats.tt_entries.max(table.len() as u64);
                    return Ok((make_result(None, &fallback, stats.nodes), false,
                               started.elapsed().as_secs_f64() * 1000.0, stats));
                }
            };
            if proved {
                stats.tt_entries = stats.tt_entries.max(table.len() as u64);
                return Ok((make_result(Some(target as i8), action, stats.nodes), true,
                           started.elapsed().as_secs_f64() * 1000.0, stats));
            }
        }
        stats.tt_entries = stats.tt_entries.max(table.len() as u64);
    }
    Ok((make_result(Some(-1), &fallback, stats.nodes), true,
        started.elapsed().as_secs_f64() * 1000.0, stats))
}

pub fn solve_exact_bounded_diagnostic(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    preserve_completed_root_action: bool,
    root_order: u8,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
) -> Result<(EndgameSolveResult, bool, f64, ExactSearchWorkStats), String> {
    let mut stats = ExactSearchWorkStats::default();
    let (result, complete, elapsed) = solve_exact_bounded_internal(
        snap,
        root_player,
        lex_generation,
        trie,
        max_rack_tiles,
        budget,
        preserve_completed_root_action,
        root_order,
        internal_order,
        streaming,
        tt_action_ordering,
        0,
        &mut stats,
    )?;
    Ok((result, complete, elapsed, stats))
}

/// Research-only diagnostic seam for comparing a frozen symbolic fallback.
/// Policy 0 is the production immediate-score fallback; policy 1 is M669 QD.
pub fn solve_exact_bounded_diagnostic_with_fallback(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    preserve_completed_root_action: bool,
    root_order: u8,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    fallback_policy: u8,
) -> Result<(EndgameSolveResult, bool, f64, ExactSearchWorkStats), String> {
    if fallback_policy > 1 {
        return Err("unsupported exact-search fallback policy".to_string());
    }
    let mut stats = ExactSearchWorkStats::default();
    let (result, complete, elapsed) = solve_exact_bounded_internal(
        snap,
        root_player,
        lex_generation,
        trie,
        max_rack_tiles,
        budget,
        preserve_completed_root_action,
        root_order,
        internal_order,
        streaming,
        tt_action_ordering,
        fallback_policy,
        &mut stats,
    )?;
    Ok((result, complete, elapsed, stats))
}

fn solve_exact_bounded_internal(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    budget: Duration,
    preserve_completed_root_action: bool,
    root_order: u8,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    fallback_policy: u8,
    stats: &mut ExactSearchWorkStats,
) -> Result<(EndgameSolveResult, bool, f64), String> {
    let started = Instant::now();
    let deadline = started + budget;
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let (actions, generation_complete) = legal_actions_until(snap, trie, Some(deadline));
    stats.generated_actions += actions.len() as u64;
    let fallback = select_fallback(&actions, snap, snap.turn, fallback_policy);
    if !generation_complete || Instant::now() >= deadline {
        return Ok((
            incomplete_root_result(&fallback, None, 0, 0),
            false,
            started.elapsed().as_secs_f64() * 1000.0,
        ));
    }

    if root_order == 14 {
        return solve_exact_mtdf_bounded(
            snap,
            root_player,
            lex_generation,
            trie,
            &fallback,
            budget,
            started,
            deadline,
            internal_order,
            streaming,
            tt_action_ordering,
            stats,
        );
    }

    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut action_memo: HashMap<StateKey, CachedAction> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut nodes = 0u64;
    let maximizing = snap.turn == root_player;
    let mut best_value = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    let mut best_play: Option<ScoredPlacement> = None;
    let mut best_is_pass = true;
    let mut best_action: Option<Action> = None;
    let mut alpha: i32 = -1_000_000_000;
    let mut beta: i32 = 1_000_000_000;
    for (action_index, action) in actions.iter().enumerate() {
        if Instant::now() >= deadline {
            return Ok((
                incomplete_root_result(
                    &fallback,
                    preserve_completed_root_action
                        .then_some(best_action.as_ref())
                        .flatten(),
                    best_value,
                    nodes,
                ),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        }
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie)
            .map_err(|error| format!("exact solver legal action failed to apply: {error}"))?;
        let value = if child.over {
            Some(utility(&child, root_player))
        } else if root_order == 13 && action_index > 0 {
            let (probe_alpha, probe_beta) = if maximizing {
                (alpha, alpha.saturating_add(1))
            } else {
                (beta.saturating_sub(1), beta)
            };
            let probe = alphabeta_until_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut action_memo,
                &mut history,
                probe_alpha,
                probe_beta,
                &mut nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
            )?;
            if let Some(probe_value) = probe {
                let requires_full_window = if maximizing {
                    probe_value > alpha && probe_value < beta
                } else {
                    probe_value < beta && probe_value > alpha
                };
                if requires_full_window {
                    alphabeta_until_mode(
                        &child,
                        root_player,
                        lex_generation,
                        trie,
                        &mut memo,
                        &mut action_memo,
                        &mut history,
                        alpha,
                        beta,
                        &mut nodes,
                        deadline,
                        internal_order,
                        streaming,
                        tt_action_ordering,
                        stats,
                    )?
                } else {
                    Some(probe_value)
                }
            } else {
                None
            }
        } else {
            alphabeta_until_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut action_memo,
                &mut history,
                alpha,
                beta,
                &mut nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
            )?
        };
        let Some(value) = value else {
            return Ok((
                incomplete_root_result(
                    &fallback,
                    preserve_completed_root_action
                        .then_some(best_action.as_ref())
                        .flatten(),
                    best_value,
                    nodes,
                ),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        };
        stats.completed_root_actions += 1;
        if (maximizing && value > best_value) || (!maximizing && value < best_value) {
            best_value = value;
            best_action = Some(action.clone());
            match action {
                Action::Pass => {
                    best_is_pass = true;
                    best_play = None;
                }
                Action::Play(play) => {
                    best_is_pass = false;
                    best_play = Some(play.clone());
                }
            }
        }
        if maximizing {
            alpha = alpha.max(best_value);
        } else {
            beta = beta.min(best_value);
        }
    }
    if Instant::now() >= deadline {
        return Ok((
            incomplete_root_result(
                &fallback,
                preserve_completed_root_action
                    .then_some(best_action.as_ref())
                    .flatten(),
                best_value,
                nodes,
            ),
            false,
            started.elapsed().as_secs_f64() * 1000.0,
        ));
    }
    Ok((
        EndgameSolveResult {
            score_diff: best_value,
            best_play,
            is_pass: best_is_pass,
            nodes,
        },
        true,
        started.elapsed().as_secs_f64() * 1000.0,
    ))
}

fn solve_exact_mtdf_bounded(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    fallback: &Action,
    _budget: Duration,
    started: Instant,
    deadline: Instant,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    stats: &mut ExactSearchWorkStats,
) -> Result<(EndgameSolveResult, bool, f64), String> {
    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut action_memo: HashMap<StateKey, CachedAction> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut nodes = 0u64;
    let mut lower = -1_000_000_000;
    let mut upper = 1_000_000_000;
    let mut guess: i32 = 0;

    while lower < upper {
        if Instant::now() >= deadline {
            return Ok((
                incomplete_root_result(fallback, None, 0, nodes),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        }
        let beta = if guess == lower {
            guess.saturating_add(1)
        } else {
            guess
        };
        if beta <= -1_000_000_000 || beta > 1_000_000_000 {
            return Err("MTD(f) produced a null-window threshold outside score bounds".to_string());
        }
        stats.mtdf_passes += 1;
        let Some(value) = alphabeta_until_mode(
            snap,
            root_player,
            lex_generation,
            trie,
            &mut memo,
            &mut action_memo,
            &mut history,
            beta - 1,
            beta,
            &mut nodes,
            deadline,
            internal_order,
            streaming,
            tt_action_ordering,
            stats,
        )? else {
            return Ok((
                incomplete_root_result(fallback, None, 0, nodes),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        };
        if value < beta {
            upper = upper.min(value);
        } else {
            lower = lower.max(value);
        }
        guess = value;
    }

    let exact_value = lower;
    let maximizing = snap.turn == root_player;
    let (root_actions, root_complete) = legal_actions_until(snap, trie, Some(deadline));
    stats.generated_actions += root_actions.len() as u64;
    if !root_complete {
        stats.deadline_movegen_interruptions += 1;
        return Ok((
            incomplete_root_result(fallback, None, 0, nodes),
            false,
            started.elapsed().as_secs_f64() * 1000.0,
        ));
    }
    for action in root_actions {
        if Instant::now() >= deadline {
            return Ok((
                incomplete_root_result(fallback, None, 0, nodes),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        }
        let mut child = clone_for_search(snap);
        apply_action(&mut child, &action, trie)
            .map_err(|error| format!("exact solver legal action failed to apply: {error}"))?;
        let matches = if child.over {
            Some(utility(&child, root_player) == exact_value)
        } else if maximizing {
            alphabeta_until_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut action_memo,
                &mut history,
                exact_value.saturating_sub(1),
                exact_value,
                &mut nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
            )?
            .map(|value| value >= exact_value)
        } else {
            alphabeta_until_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut action_memo,
                &mut history,
                exact_value,
                exact_value.saturating_add(1),
                &mut nodes,
                deadline,
                internal_order,
                streaming,
                tt_action_ordering,
                stats,
            )?
            .map(|value| value <= exact_value)
        };
        let Some(matches) = matches else {
            return Ok((
                incomplete_root_result(fallback, None, 0, nodes),
                false,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        };
        if matches {
            let (best_play, is_pass) = match action {
                Action::Pass => (None, true),
                Action::Play(play) => (Some(play), false),
            };
            return Ok((
                EndgameSolveResult {
                    score_diff: exact_value,
                    best_play,
                    is_pass,
                    nodes,
                },
                true,
                started.elapsed().as_secs_f64() * 1000.0,
            ));
        }
    }
    Err("MTD(f) converged to a value with no matching legal root action".to_string())
}

pub fn solve_exact(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    root_order: u8,
    internal_order: u8,
) -> Result<EndgameSolveResult, String> {
    solve_exact_with_key(
        snap,
        root_player,
        lex_generation,
        trie,
        max_rack_tiles,
        root_order,
        internal_order,
        state_key,
    )
}

fn solve_exact_with_key<K, KeyFn>(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    root_order: u8,
    internal_order: u8,
    key_fn: KeyFn,
) -> Result<EndgameSolveResult, String>
where
    K: Clone + Eq + Hash,
    KeyFn: Fn(&GameSnapshot, usize, u64) -> K + Copy,
{
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let mut memo: HashMap<K, TranspositionEntry> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut actions = legal_actions(snap, trie);
    order_actions(&mut actions, snap.turn, &history);
    if root_order == 4 {
        order_root_actions_two_ply(&mut actions, snap, root_player, trie)?;
    } else if (5..=7).contains(&root_order) {
        let limit = match root_order {
            5 => 8,
            6 => 16,
            _ => 32,
        };
        order_root_actions_two_ply_prefix(&mut actions, snap, root_player, trie, limit)?;
    } else if root_order == 8 || root_order == 9 {
        let displacement = if root_order == 8 { 2 } else { 4 };
        order_root_actions_two_ply_bounded_displacement(
            &mut actions,
            snap,
            root_player,
            trie,
            32,
            displacement,
        )?;
    } else if root_order == 10 {
        order_root_actions_two_ply_gated_prefix(&mut actions, snap, root_player, trie, 8)?;
    } else if root_order == 11 || root_order == 12 {
        let limit = if root_order == 11 { 8 } else { 32 };
        order_root_actions_two_ply_after_baseline(&mut actions, snap, root_player, trie, limit)?;
    } else if root_order != 13 {
        order_root_actions(
            &mut actions,
            snap.turn == root_player,
            snap.racks[snap.turn].len(),
            root_order,
        );
    }
    let mut nodes = 0u64;
    let maximizing = snap.turn == root_player;
    let mut best_value = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    let mut best_play: Option<ScoredPlacement> = None;
    let mut best_is_pass = true;
    let mut alpha: i32 = -1_000_000_000;
    let mut beta: i32 = 1_000_000_000;
    for (action_index, action) in actions.iter().enumerate() {
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie)
            .map_err(|error| format!("exact solver legal action failed to apply: {error}"))?;
        let value = if root_order == 13 && action_index > 0 {
            let (probe_alpha, probe_beta) = if maximizing {
                (alpha, alpha.saturating_add(1))
            } else {
                (beta.saturating_sub(1), beta)
            };
            let probe = alphabeta_with_key(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut history,
                internal_order,
                probe_alpha,
                probe_beta,
                &mut nodes,
                key_fn,
            )?;
            let requires_full_window = if maximizing {
                probe > alpha && probe < beta
            } else {
                probe < beta && probe > alpha
            };
            if requires_full_window {
                alphabeta_with_key(
                    &child,
                    root_player,
                    lex_generation,
                    trie,
                    &mut memo,
                    &mut history,
                    internal_order,
                    alpha,
                    beta,
                    &mut nodes,
                    key_fn,
                )?
            } else {
                probe
            }
        } else {
            alphabeta_with_key(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut history,
                internal_order,
                alpha,
                beta,
                &mut nodes,
                key_fn,
            )?
        };
        if (maximizing && value > best_value) || (!maximizing && value < best_value) {
            best_value = value;
            match action {
                Action::Pass => {
                    best_is_pass = true;
                    best_play = None;
                }
                Action::Play(play) => {
                    best_is_pass = false;
                    best_play = Some(play.clone());
                }
            }
        }
        if maximizing {
            alpha = alpha.max(best_value);
        } else {
            beta = beta.min(best_value);
        }
    }
    Ok(EndgameSolveResult {
        score_diff: best_value,
        best_play,
        is_pass: best_is_pass,
        nodes,
    })
}

fn order_root_actions_two_ply(
    actions: &mut Vec<Action>,
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
) -> Result<(), String> {
    let maximizing_root = snap.turn == root_player;
    let mut scored = Vec::with_capacity(actions.len());
    for (index, action) in actions.iter().enumerate() {
        let value = two_ply_root_action_value(snap, action, root_player, trie)?;
        scored.push((index, value));
    }
    scored.sort_by(|a, b| {
        let ordering = a.1.cmp(&b.1);
        if maximizing_root {
            ordering.reverse()
        } else {
            ordering
        }
    });
    let original = std::mem::take(actions);
    *actions = scored
        .into_iter()
        .map(|(index, _)| original[index].clone())
        .collect();
    Ok(())
}

fn two_ply_root_action_value(
    snap: &GameSnapshot,
    action: &Action,
    root_player: usize,
    trie: &Trie,
) -> Result<i32, String> {
    let mut child = clone_for_search(snap);
    apply_action(&mut child, action, trie)?;
    if child.over {
        return Ok(utility(&child, root_player));
    }
    let replies = legal_actions(&child, trie);
    let maximizing_reply = child.turn == root_player;
    let mut best = if maximizing_reply { i32::MIN } else { i32::MAX };
    for reply in &replies {
        let mut grandchild = clone_for_search(&child);
        apply_action(&mut grandchild, reply, trie)?;
        let reply_value = utility(&grandchild, root_player);
        if maximizing_reply {
            best = best.max(reply_value);
        } else {
            best = best.min(reply_value);
        }
    }
    Ok(best)
}

fn order_root_actions_two_ply_prefix(
    actions: &mut Vec<Action>,
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    limit: usize,
) -> Result<(), String> {
    let maximizing_root = snap.turn == root_player;
    let mut score_order: Vec<usize> = (0..actions.len()).collect();
    score_order.sort_by(|&a, &b| {
        let cmp = action_score(&actions[a]).cmp(&action_score(&actions[b]));
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let mut evaluated = Vec::with_capacity(limit.min(actions.len()));
    let mut selected = vec![false; actions.len()];
    for index in score_order.into_iter().take(limit) {
        selected[index] = true;
        evaluated.push((
            index,
            two_ply_root_action_value(snap, &actions[index], root_player, trie)?,
        ));
    }
    evaluated.sort_by(|a, b| {
        let cmp = a.1.cmp(&b.1);
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let original = std::mem::take(actions);
    let mut ordered: Vec<Action> = evaluated
        .into_iter()
        .map(|(index, _)| original[index].clone())
        .collect();
    ordered.extend(
        original
            .into_iter()
            .enumerate()
            .filter_map(|(i, action)| (!selected[i]).then_some(action)),
    );
    *actions = ordered;
    Ok(())
}

fn order_root_actions_two_ply_bounded_displacement(
    actions: &mut Vec<Action>,
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    limit: usize,
    max_displacement: usize,
) -> Result<(), String> {
    let maximizing_root = snap.turn == root_player;
    let mut score_order: Vec<usize> = (0..actions.len()).collect();
    score_order.sort_by(|&a, &b| {
        let cmp = action_score(&actions[a]).cmp(&action_score(&actions[b]));
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let selected: Vec<usize> = score_order.into_iter().take(limit).collect();
    let mut evaluated = Vec::with_capacity(selected.len());
    for &index in &selected {
        evaluated.push((
            index,
            two_ply_root_action_value(snap, &actions[index], root_player, trie)?,
        ));
    }
    evaluated.sort_by(|a, b| {
        let cmp = a.1.cmp(&b.1);
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });

    let mut selected_slots = selected;
    selected_slots.sort_unstable();
    let mut current = selected_slots.clone();
    for (desired, _) in evaluated {
        let mut pos = current.iter().position(|&index| index == desired).unwrap();
        while pos > 0 {
            let left_slot = selected_slots[pos - 1];
            let right_slot = selected_slots[pos];
            let left_action = current[pos - 1];
            let right_action = current[pos];
            if left_slot.abs_diff(right_action) > max_displacement
                || right_slot.abs_diff(left_action) > max_displacement
            {
                break;
            }
            current.swap(pos - 1, pos);
            pos -= 1;
        }
    }

    let original = std::mem::take(actions);
    let mut ordered: Vec<Action> = original.iter().cloned().collect();
    for (slot, index) in selected_slots.into_iter().zip(current) {
        ordered[slot] = original[index].clone();
    }
    *actions = ordered;
    Ok(())
}

fn order_root_actions_two_ply_gated_prefix(
    actions: &mut Vec<Action>,
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    limit: usize,
) -> Result<(), String> {
    if actions.is_empty() {
        return Ok(());
    }
    let maximizing_root = snap.turn == root_player;
    let mut score_order: Vec<usize> = (0..actions.len()).collect();
    score_order.sort_by(|&a, &b| {
        let cmp = action_score(&actions[a]).cmp(&action_score(&actions[b]));
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let selected: Vec<usize> = score_order.into_iter().take(limit).collect();
    let baseline_value = two_ply_root_action_value(snap, &actions[0], root_player, trie)?;
    let mut evaluated = Vec::with_capacity(selected.len());
    for &index in &selected {
        let value = if index == 0 {
            baseline_value
        } else {
            two_ply_root_action_value(snap, &actions[index], root_player, trie)?
        };
        evaluated.push((index, value));
    }
    let best_screened = evaluated
        .iter()
        .map(|item| item.1)
        .reduce(|a, b| if maximizing_root { a.max(b) } else { a.min(b) })
        .unwrap_or(baseline_value);
    let improves_baseline = if maximizing_root {
        best_screened > baseline_value
    } else {
        best_screened < baseline_value
    };
    if !improves_baseline {
        return Ok(());
    }
    evaluated.sort_by(|a, b| {
        let cmp = a.1.cmp(&b.1);
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let mut selected_mask = vec![false; actions.len()];
    for &(index, _) in &evaluated {
        selected_mask[index] = true;
    }
    let original = std::mem::take(actions);
    let mut ordered: Vec<Action> = evaluated
        .into_iter()
        .map(|(index, _)| original[index].clone())
        .collect();
    ordered.extend(
        original
            .into_iter()
            .enumerate()
            .filter_map(|(index, action)| (!selected_mask[index]).then_some(action)),
    );
    *actions = ordered;
    Ok(())
}

fn order_root_actions_two_ply_after_baseline(
    actions: &mut Vec<Action>,
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    limit: usize,
) -> Result<(), String> {
    if actions.len() <= 1 {
        return Ok(());
    }
    let maximizing_root = snap.turn == root_player;
    let mut score_order: Vec<usize> = (1..actions.len()).collect();
    score_order.sort_by(|&a, &b| {
        let cmp = action_score(&actions[a]).cmp(&action_score(&actions[b]));
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let selected: Vec<usize> = score_order.into_iter().take(limit).collect();
    let mut evaluated = Vec::with_capacity(selected.len());
    for &index in &selected {
        evaluated.push((
            index,
            two_ply_root_action_value(snap, &actions[index], root_player, trie)?,
        ));
    }
    evaluated.sort_by(|a, b| {
        let cmp = a.1.cmp(&b.1);
        if maximizing_root {
            cmp.reverse()
        } else {
            cmp
        }
    });
    let mut selected_mask = vec![false; actions.len()];
    for &(index, _) in &evaluated {
        selected_mask[index] = true;
    }
    let original = std::mem::take(actions);
    let mut ordered = Vec::with_capacity(original.len());
    ordered.push(original[0].clone());
    ordered.extend(
        evaluated
            .into_iter()
            .map(|(index, _)| original[index].clone()),
    );
    ordered.extend(
        original
            .into_iter()
            .enumerate()
            .skip(1)
            .filter_map(|(index, action)| (!selected_mask[index]).then_some(action)),
    );
    *actions = ordered;
    Ok(())
}

/// Diagnostic-only exact root replay that captures one action's value under
/// the ordinary root alpha and shared transposition table.
pub fn solve_exact_root_action_probe(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    target_placements: &[(usize, usize, u8, bool)],
    target_horizontal: bool,
) -> Result<(EndgameSolveResult, ExactRootActionProbe), String> {
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let mut target = target_placements.to_vec();
    target.sort_unstable();
    let mut probe = ExactRootActionProbe::default();
    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut actions = legal_actions(snap, trie);
    order_actions(&mut actions, snap.turn, &history);
    let mut nodes = 0u64;
    let maximizing = snap.turn == root_player;
    let mut best_value = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    let mut best_play: Option<ScoredPlacement> = None;
    let mut best_is_pass = true;
    let mut alpha = -1_000_000_000;
    let mut beta = 1_000_000_000;
    for (index, action) in actions.iter().enumerate() {
        let is_target = matches!(action, Action::Play(play)
        if play.horizontal == target_horizontal && {
            let mut placements = play.placements.clone();
            placements.sort_unstable();
            placements == target
        });
        let best_before = best_value;
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie).map_err(|error| {
            format!("exact root probe legal action failed to apply: {error}")
        })?;
        let value = if child.over {
            utility(&child, root_player)
        } else if is_target {
            probe.action_found = true;
            probe.action_index = Some(index);
            probe.apply_succeeded = Some(true);
            probe.alpha_in = Some(alpha);
            probe.beta_in = Some(beta);
            let key = state_key(&child, root_player, lex_generation);
            let mut probe_alpha = alpha;
            let mut probe_beta = beta;
            if let Some(entry) = memo.get(&key).copied() {
                probe.memo_value = Some(entry.value);
                probe.memo_bound = Some(
                    match entry.bound {
                        BoundKind::Exact => "exact",
                        BoundKind::Lower => "lower",
                        BoundKind::Upper => "upper",
                    }
                    .to_string(),
                );
                if let Some(cached_value) = probe_entry(entry, &mut probe_alpha, &mut probe_beta) {
                    probe.alpha_after_probe = Some(probe_alpha);
                    probe.beta_after_probe = Some(probe_beta);
                    cached_value
                } else if probe_alpha >= probe_beta {
                    probe.alpha_after_probe = Some(probe_alpha);
                    probe.beta_after_probe = Some(probe_beta);
                    probe_alpha
                } else {
                    probe.alpha_after_probe = Some(probe_alpha);
                    probe.beta_after_probe = Some(probe_beta);
                    alphabeta(
                        &child,
                        root_player,
                        lex_generation,
                        trie,
                        &mut memo,
                        &mut history,
                        0,
                        probe_alpha,
                        probe_beta,
                        &mut nodes,
                    )?
                }
            } else {
                probe.alpha_after_probe = Some(probe_alpha);
                probe.beta_after_probe = Some(probe_beta);
                alphabeta(
                    &child,
                    root_player,
                    lex_generation,
                    trie,
                    &mut memo,
                    &mut history,
                    0,
                    probe_alpha,
                    probe_beta,
                    &mut nodes,
                )?
            }
        } else {
            alphabeta(
                &child,
                root_player,
                lex_generation,
                trie,
                &mut memo,
                &mut history,
                0,
                alpha,
                beta,
                &mut nodes,
            )?
        };
        if is_target {
            probe.returned_value = Some(value);
            probe.root_best_before = Some(best_before);
        }
        if (maximizing && value > best_value) || (!maximizing && value < best_value) {
            best_value = value;
            match action {
                Action::Pass => {
                    best_is_pass = true;
                    best_play = None;
                }
                Action::Play(play) => {
                    best_is_pass = false;
                    best_play = Some(play.clone());
                }
            }
        }
        if is_target {
            probe.root_best_after = Some(best_value);
        }
        if maximizing {
            alpha = alpha.max(best_value);
        } else {
            beta = beta.min(best_value);
        }
    }
    if !probe.action_found {
        return Err("target root action was not generated".to_string());
    }
    Ok((
        EndgameSolveResult {
            score_diff: best_value,
            best_play,
            is_pass: best_is_pass,
            nodes,
        },
        probe,
    ))
}

fn alphabeta_with_diagnostic_counts(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, TranspositionEntry>,
    history: &mut HashMap<HistoryKey, u64>,
    mut alpha: i32,
    mut beta: i32,
    stats: &mut ExactChildWindowStats,
) -> Result<i32, String> {
    stats.nodes += 1;
    stats.tt_probes += 1;
    let key = state_key(snap, root_player, lex_generation);
    let alpha_original = alpha;
    let beta_original = beta;
    if let Some(&cached) = memo.get(&key) {
        stats.tt_hits += 1;
        if let Some(value) = probe_entry(cached, &mut alpha, &mut beta) {
            stats.tt_cutoffs += 1;
            return Ok(value);
        }
        if alpha >= beta {
            stats.tt_cutoffs += 1;
            return Ok(alpha);
        }
    }
    if snap.over {
        let value = utility(snap, root_player);
        memo.insert(
            key,
            TranspositionEntry {
                value,
                bound: BoundKind::Exact,
            },
        );
        return Ok(value);
    }
    let mut actions = legal_actions(snap, trie);
    order_actions(&mut actions, snap.turn, history);
    let remaining_tiles = snap.racks[0].len() + snap.racks[1].len();
    let value = if snap.turn == root_player {
        let mut best = -1_000_000_000;
        let mut a = alpha;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie)
                .map_err(|error| format!("diagnostic exact child failed to apply: {error}"))?;
            let value = alphabeta_with_diagnostic_counts(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                a,
                beta,
                stats,
            )?;
            best = best.max(value);
            a = a.max(best);
            if a >= beta {
                stats.maximizing_cutoffs += 1;
                record_cutoff(action, snap.turn, remaining_tiles, history);
                break;
            }
        }
        best
    } else {
        let mut best = 1_000_000_000;
        let mut b = beta;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie)
                .map_err(|error| format!("diagnostic exact child failed to apply: {error}"))?;
            let value = alphabeta_with_diagnostic_counts(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                alpha,
                b,
                stats,
            )?;
            best = best.min(value);
            b = b.min(best);
            if alpha >= b {
                stats.minimizing_cutoffs += 1;
                record_cutoff(action, snap.turn, remaining_tiles, history);
                break;
            }
        }
        best
    };
    memo.insert(
        key,
        TranspositionEntry {
            value,
            bound: classify_bound(value, alpha_original, beta_original),
        },
    );
    Ok(value)
}

/// Diagnostic fresh-table search for one legal root action under a supplied
/// window. The ordinary exact solver does not call this function.
pub fn solve_exact_child_window_probe(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
    target_placements: &[(usize, usize, u8, bool)],
    target_horizontal: bool,
    alpha: i32,
    beta: i32,
) -> Result<(i32, ExactChildWindowStats), String> {
    validate_perspective(snap, root_player)?;
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let mut target = target_placements.to_vec();
    target.sort_unstable();
    if alpha >= beta {
        return Err("child search requires alpha < beta".to_string());
    }
    let mut selected = None;
    for action in legal_actions(snap, trie) {
        if let Action::Play(play) = &action {
            let mut placements = play.placements.clone();
            placements.sort_unstable();
            if play.horizontal == target_horizontal && placements == target {
                selected = Some(action);
                break;
            }
        }
    }
    let action = selected.ok_or_else(|| "target root action was not generated".to_string())?;
    let mut child = clone_for_search(snap);
    apply_action(&mut child, &action, trie)?;
    let mut stats = ExactChildWindowStats::default();
    let value = if child.over {
        utility(&child, root_player)
    } else {
        alphabeta_with_diagnostic_counts(
            &child,
            root_player,
            lex_generation,
            trie,
            &mut HashMap::new(),
            &mut HashMap::new(),
            alpha,
            beta,
            &mut stats,
        )?
    };
    Ok((value, stats))
}

fn action_score(action: &Action) -> i32 {
    match action {
        Action::Play(play) => play.score,
        Action::Pass => 0,
    }
}

fn m669_fallback_value(action: &Action, snap: &GameSnapshot, player: usize) -> f64 {
    let mut leave = rack_counts(&snap.racks[player]);
    if let Action::Play(play) = action {
        for &(_, _, letter_idx, is_blank) in &play.placements {
            let index = if is_blank { 26 } else { letter_idx as usize };
            leave[index] -= 1;
        }
    }
    let leave_count: i32 = leave.iter().sum();
    let leave_points: i32 = leave
        .iter()
        .take(26)
        .zip(LETTER_VALUES.iter())
        .map(|(count, value)| count * value)
        .sum();
    let normalized_leave_points = leave_points as f64 / 50.0;
    let normalized_leave_count = leave_count as f64 / 7.0;
    let protected_ratio = if normalized_leave_count.abs() > 1e-9 {
        normalized_leave_points / normalized_leave_count
    } else {
        normalized_leave_points
    };
    action_score(action) as f64 / 50.0
        - (protected_ratio + normalized_leave_points + normalized_leave_points)
}

fn select_fallback(actions: &[Action], snap: &GameSnapshot, player: usize, policy: u8) -> Action {
    if policy == 0 {
        return actions
            .iter()
            .max_by_key(|action| action_score(action))
            .cloned()
            .unwrap_or(Action::Pass);
    }
    let mut best: Option<(f64, Action)> = None;
    for action in actions {
        let value = m669_fallback_value(action, snap, player);
        if best
            .as_ref()
            .map_or(true, |(best_value, _)| value > *best_value)
        {
            best = Some((value, action.clone()));
        }
    }
    best.map(|(_, action)| action).unwrap_or(Action::Pass)
}

fn greedy_finish(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    deadline: Instant,
    stats: &mut Peg1ContinuationStats,
) -> Option<i32> {
    let mut state = clone_for_search(snap);
    for _ in 0..64 {
        if state.over {
            stats.terminal_leaves += 1;
            return Some(utility(&state, root_player));
        }
        if Instant::now() >= deadline {
            return None;
        }
        stats.nodes += 1;
        let actions = legal_actions(&state, trie);
        let best_play = actions
            .iter()
            .filter_map(|action| match action {
                Action::Play(play) => Some(play),
                Action::Pass => None,
            })
            .max_by_key(|play| play.score);
        if let Some(play) = best_play {
            let action = Action::Play(play.clone());
            apply_action(&mut state, &action, trie).ok()?;
        } else {
            apply_pass(&mut state).ok()?;
        }
    }
    None
}

fn stuck_fraction(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    cache: &mut HashMap<StateKey, (i32, i32)>,
    fast_scan: bool,
    shared_cross_masks: Option<&[u32]>,
) -> f32 {
    let key = state_key(snap, root_player, 0);
    let (stuck, total) = if let Some(scores) = cache.get(&key) {
        *scores
    } else {
        let opponent = 1 - root_player;
        let rack = &snap.racks[opponent];
        let total: i32 = rack.iter().map(Tile::face_value).sum();
        if total == 0 {
            stuck_scores_cached(key, rack, &[false; 27], cache)
        } else if fast_scan && if let Some(masks) = shared_cross_masks {
            all_scoring_faces_single_playable_with_masks(&snap.board, rack, trie, masks)
        } else {
            all_scoring_faces_single_playable(&snap.board, rack, trie)
        } {
            stuck_scores_cached(key, rack, &[true; 27], cache)
        } else {
            let mut opponent_state = clone_for_search(snap);
            opponent_state.turn = opponent;
            let actions = legal_actions(&opponent_state, trie);
            let mut playable = [false; 27];
            for action in actions {
                if let Action::Play(play) = action {
                    for &(_, _, face, blank) in &play.placements {
                        playable[if blank { 26 } else { face as usize }] = true;
                    }
                }
            }
            stuck_scores_cached(key, rack, &playable, cache)
        }
    };
    if total <= 0 { 0.0 } else { stuck as f32 / total as f32 }
}

fn all_scoring_faces_single_playable(board: &[u8; CELLS], rack: &[Tile], trie: &Trie) -> bool {
    let cross_masks = pack_cross_masks(board, trie);
    all_scoring_faces_single_playable_with_masks(board, rack, trie, &cross_masks)
}

fn all_scoring_faces_single_playable_with_masks(
    board: &[u8; CELLS],
    rack: &[Tile],
    trie: &Trie,
    cross_masks: &[u32],
) -> bool {
    let mut needed = [false; 26];
    for tile in rack {
        if tile.face_value() > 0 { needed[tile.letter_idx as usize] = true; }
    }
    if !needed.iter().any(|face| *face) { return true; }

    if board_empty(board) {
        return needed.iter().enumerate().all(|(letter, needed)| {
            !needed || trie.child(0, letter as u8).is_some_and(|node| trie.is_terminal(node))
        });
    }

    let mut playable = [false; 26];
    for (row, col) in anchors(board) {
        let allowed = cross_masks[cross_mask_index(row, col, true)]
            & cross_masks[cross_mask_index(row, col, false)];
        for letter in 0..26 {
            if needed[letter] && allowed & (1u32 << letter) != 0 { playable[letter] = true; }
        }
        if (0..26).all(|letter| !needed[letter] || playable[letter]) { return true; }
    }
    (0..26).all(|letter| !needed[letter] || playable[letter])
}

fn stuck_scores(rack: &[Tile], playable: &[bool; 27]) -> (i32, i32) {
    let total: i32 = rack.iter().map(Tile::face_value).sum();
    let stuck: i32 = rack.iter().filter(|tile| {
        let face = if tile.rack_blank { 26 } else { tile.letter_idx as usize };
        !playable[face]
    }).map(Tile::face_value).sum();
    (stuck, total)
}

fn stuck_scores_cached(
    key: StateKey,
    rack: &[Tile],
    playable: &[bool; 27],
    cache: &mut HashMap<StateKey, (i32, i32)>,
) -> (i32, i32) {
    if let Some(scores) = cache.get(&key) { return *scores; }
    let scores = stuck_scores(rack, playable);
    if cache.len() < 65_536 { cache.insert(key, scores); }
    scores
}

fn conservation_penalty(tile_count: usize, face_value: i32, fraction: f32) -> i32 {
    ((7 * tile_count as i32 + 2 * face_value) as f32 * fraction) as i32
}

fn conservation_greedy_finish(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    deadline: Instant,
    stats: &mut Peg1ContinuationStats,
    cache: &mut HashMap<StateKey, (i32, i32)>,
    fast_scan: bool,
) -> Option<i32> {
    let mut state = clone_for_search(snap);
    for _ in 0..64 {
        if state.over {
            stats.terminal_leaves += 1;
            return Some(utility(&state, root_player));
        }
        if Instant::now() >= deadline { return None; }
        stats.nodes += 1;
        let shared_cross_masks = fast_scan.then(|| pack_cross_masks(&state.board, trie));
        let actions = if let Some(masks) = shared_cross_masks.as_ref() {
            legal_actions_with_cross_masks(&state, trie, masks)
        } else {
            legal_actions(&state, trie)
        };
        let fraction = if state.turn == root_player {
            stuck_fraction(&state, root_player, trie, cache, fast_scan, shared_cross_masks.as_deref())
        } else { 0.0 };
        let mut best: Option<(i32, Action)> = None;
        for action in actions {
            let value = match &action {
                Action::Play(play) => {
                    let mut value = play.score;
                    if state.turn == root_player && fraction > 0.0 {
                        let played_value: i32 = play.placements.iter().map(|(_, _, face, blank)| {
                            if *blank { 0 } else { LETTER_VALUES[*face as usize] }
                        }).sum();
                        value -= conservation_penalty(play.placements.len(), played_value, fraction);
                    }
                    value
                }
                Action::Pass => {
                    if state.turn == root_player && fraction > 0.0 {
                        -(((state.racks[0].iter().map(Tile::face_value).sum::<i32>()
                            + state.racks[1].iter().map(Tile::face_value).sum::<i32>()) as f32
                            * fraction) as i32)
                    } else { 0 }
                }
            };
            if best.as_ref().map_or(true, |(old, _)| value > *old) { best = Some((value, action)); }
        }
        let action = best.map(|(_, action)| action).unwrap_or(Action::Pass);
        apply_action(&mut state, &action, trie).ok()?;
    }
    None
}

fn bounded_peg_alphabeta(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    depth: u8,
    mut alpha: i32,
    mut beta: i32,
    deadline: Instant,
    stats: &mut Peg1ContinuationStats,
) -> Option<i32> {
    if Instant::now() >= deadline {
        return None;
    }
    stats.nodes += 1;
    if snap.over {
        stats.terminal_leaves += 1;
        return Some(utility(snap, root_player));
    }
    if depth == 0 {
        stats.greedy_leaves += 1;
        return greedy_finish(snap, root_player, trie, deadline, stats);
    }
    let maximizing = snap.turn == root_player;
    let mut actions = legal_actions(snap, trie);
    if maximizing {
        actions.sort_by_key(|action| Reverse(action_score(action)));
        let mut best = i32::MIN / 2;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie).ok()?;
            let value = bounded_peg_alphabeta(
                &child,
                root_player,
                trie,
                depth - 1,
                alpha,
                beta,
                deadline,
                stats,
            )?;
            best = best.max(value);
            alpha = alpha.max(best);
            if alpha >= beta {
                break;
            }
        }
        Some(best)
    } else {
        actions.sort_by_key(action_score);
        let mut best = i32::MAX / 2;
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie).ok()?;
            let value = bounded_peg_alphabeta(
                &child,
                root_player,
                trie,
                depth - 1,
                alpha,
                beta,
                deadline,
                stats,
            )?;
            best = best.min(value);
            beta = beta.min(best);
            if alpha >= beta {
                break;
            }
        }
        Some(best)
    }
}

#[derive(Clone)]
struct PegTtEntry {
    depth: u8,
    value: i32,
    bound: BoundKind,
    best_action: Option<HistoryKey>,
    world_id: u32,
}

#[derive(Default)]
pub struct Peg1TranspositionTable {
    entries: HashMap<StateKey, PegTtEntry>,
    next_world_id: u32,
}

impl Peg1TranspositionTable {
    pub fn clear(&mut self) {
        self.entries.clear();
    }

    fn begin_world(&mut self) -> u32 {
        let world_id = self.next_world_id;
        self.next_world_id = self.next_world_id.wrapping_add(1);
        world_id
    }
}

fn bounded_peg_alphabeta_tt(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    depth: u8,
    alpha: i32,
    beta: i32,
    deadline: Instant,
    table: &mut HashMap<StateKey, PegTtEntry>,
    world_id: u32,
    use_lmr: bool,
    use_pvs: bool,
    stats: &mut Peg1ContinuationStats,
) -> Option<i32> {
    let mut cache = HashMap::new();
    bounded_peg_alphabeta_tt_mode(
        snap, root_player, lex_generation, trie, depth, alpha, beta, deadline,
        table, world_id, use_lmr, use_pvs, stats, false, &mut cache, false,
    )
}

fn bounded_peg_alphabeta_tt_mode(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    depth: u8,
    mut alpha: i32,
    mut beta: i32,
    deadline: Instant,
    table: &mut HashMap<StateKey, PegTtEntry>,
    world_id: u32,
    use_lmr: bool,
    use_pvs: bool,
    stats: &mut Peg1ContinuationStats,
    conservation: bool,
    conservation_cache: &mut HashMap<StateKey, (i32, i32)>,
    fast_scan: bool,
) -> Option<i32> {
    if Instant::now() >= deadline {
        return None;
    }
    stats.nodes += 1;
    if snap.over {
        stats.terminal_leaves += 1;
        return Some(utility(snap, root_player));
    }
    if depth == 0 {
        stats.greedy_leaves += 1;
        return if conservation {
            conservation_greedy_finish(snap, root_player, trie, deadline, stats, conservation_cache, fast_scan)
        } else {
            greedy_finish(snap, root_player, trie, deadline, stats)
        };
    }

    let key = state_key(snap, root_player, lex_generation);
    let alpha_original = alpha;
    let beta_original = beta;
    stats.tt_probes += 1;
    let mut tt_action = None;
    if let Some(entry) = table.get(&key).cloned() {
        if entry.world_id != world_id {
            stats.tt_cross_world_probes += 1;
        }
        tt_action = entry.best_action.clone();
        // This continuation becomes greedy at the requested horizon.
        // A different horizon supplies a move hint, never a value bound.
        if entry.depth == depth {
            if entry.world_id != world_id {
                stats.tt_cross_world_hits += 1;
            }
            let cached = TranspositionEntry {
                value: entry.value,
                bound: entry.bound,
            };
            stats.tt_hits += 1;
            if let Some(value) = probe_entry(cached, &mut alpha, &mut beta) {
                stats.tt_cutoffs += 1;
                return Some(value);
            }
            if alpha >= beta {
                stats.tt_cutoffs += 1;
                return Some(alpha);
            }
        }
    }

    let maximizing = snap.turn == root_player;
    let mut actions = legal_actions(snap, trie);
    actions.sort_by(|left, right| {
        let left_key = history_key(left, snap.turn);
        let right_key = history_key(right, snap.turn);
        let left_is_tt = left_key.as_ref() == tt_action.as_ref();
        let right_is_tt = right_key.as_ref() == tt_action.as_ref();
        right_is_tt.cmp(&left_is_tt).then_with(|| {
            if maximizing {
                action_score(right).cmp(&action_score(left))
            } else {
                action_score(left).cmp(&action_score(right))
            }
        })
    });

    let mut best_value = if maximizing {
        i32::MIN / 2
    } else {
        i32::MAX / 2
    };
    let mut best_action = None;
    for (action_index, action) in actions.iter().enumerate() {
        if Instant::now() >= deadline {
            return None;
        }
        let mut child = clone_for_search(snap);
        apply_action(&mut child, action, trie).ok()?;
        let reduced = use_lmr && depth >= 3 && action_index >= 4;
        let mut value = if reduced {
            stats.lmr_reductions += 1;
            bounded_peg_alphabeta_tt_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                depth - 2,
                alpha,
                beta,
                deadline,
                table,
                world_id,
                use_lmr,
                use_pvs,
                stats,
                conservation,
                conservation_cache,
                fast_scan,
            )?
        } else if use_pvs && action_index > 0 {
            let (scout_alpha, scout_beta) = if maximizing {
                (alpha, beta.min(alpha.saturating_add(1)))
            } else {
                (alpha.max(beta.saturating_sub(1)), beta)
            };
            stats.pvs_scouts += 1;
            let scout = bounded_peg_alphabeta_tt_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                depth - 1,
                scout_alpha,
                scout_beta,
                deadline,
                table,
                world_id,
                use_lmr,
                use_pvs,
                stats,
                conservation,
                conservation_cache,
                fast_scan,
            )?;
            let needs_full_research = if maximizing {
                scout > alpha && scout < beta
            } else {
                scout < beta && scout > alpha
            };
            if needs_full_research {
                stats.pvs_researches += 1;
            bounded_peg_alphabeta_tt_mode(
                    &child,
                    root_player,
                    lex_generation,
                    trie,
                    depth - 1,
                    alpha,
                    beta,
                    deadline,
                    table,
                    world_id,
                    use_lmr,
                    use_pvs,
                    stats,
                    conservation,
                    conservation_cache,
                    fast_scan,
                )?
            } else {
                scout
            }
        } else {
            bounded_peg_alphabeta_tt_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                depth - 1,
                alpha,
                beta,
                deadline,
                table,
                world_id,
                use_lmr,
                use_pvs,
                stats,
                conservation,
                conservation_cache,
                fast_scan,
            )?
        };
        let challenges_bound = if maximizing {
            value > alpha
        } else {
            value < beta
        };
        if reduced && challenges_bound {
            stats.lmr_researches += 1;
            value = bounded_peg_alphabeta_tt_mode(
                &child,
                root_player,
                lex_generation,
                trie,
                depth - 1,
                alpha,
                beta,
                deadline,
                table,
                world_id,
                use_lmr,
                use_pvs,
                stats,
                conservation,
                conservation_cache,
                fast_scan,
            )?;
        }
        let improves = if maximizing {
            value > best_value
        } else {
            value < best_value
        };
        if improves {
            best_value = value;
            best_action = history_key(action, snap.turn);
        }
        if maximizing {
            alpha = alpha.max(best_value);
        } else {
            beta = beta.min(best_value);
        }
        if alpha >= beta {
            break;
        }
    }

    if table.len() >= 32_768 {
        table.clear();
    }
    table.insert(
        key,
        PegTtEntry {
            depth,
            value: best_value,
            bound: classify_bound(best_value, alpha_original, beta_original),
            best_action,
            world_id,
        },
    );
    Some(best_value)
}

fn bounded_peg_iterative_tt(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    max_depth: u8,
    deadline: Instant,
    table: &mut HashMap<StateKey, PegTtEntry>,
    world_id: u32,
    use_lmr: bool,
    use_aspiration: bool,
    use_pvs: bool,
    stats: &mut Peg1ContinuationStats,
) -> Option<i32> {
    let mut final_value = None;
    let mut previous: Option<i32> = None;
    for depth in 1..=max_depth {
        if Instant::now() >= deadline {
            return None;
        }
        let mut half_width = 12i32;
        let mut alpha = if use_aspiration && depth > 1 {
            previous.unwrap_or(0).saturating_sub(half_width)
        } else {
            i32::MIN / 2
        };
        let mut beta = if use_aspiration && depth > 1 {
            previous.unwrap_or(0).saturating_add(half_width)
        } else {
            i32::MAX / 2
        };
        let value = loop {
            let value = bounded_peg_alphabeta_tt(
                snap,
                root_player,
                0,
                trie,
                depth,
                alpha,
                beta,
                deadline,
                table,
                world_id,
                use_lmr,
                use_pvs,
                stats,
            )?;
            if !use_aspiration || depth == 1 || (value > alpha && value < beta) {
                break value;
            }
            stats.aspiration_researches += 1;
            if value <= alpha {
                stats.aspiration_fail_low += 1;
            }
            if value >= beta {
                stats.aspiration_fail_high += 1;
            }
            half_width = half_width.saturating_mul(2);
            alpha = previous
                .unwrap_or(0)
                .saturating_sub(half_width)
                .max(i32::MIN / 2);
            beta = previous
                .unwrap_or(0)
                .saturating_add(half_width)
                .min(i32::MAX / 2);
        };
        final_value = Some(value);
        previous = Some(value);
        stats.completed_depth = depth;
    }
    final_value
}

/// Diagnostic variant that preserves the last fully completed iterative depth.
fn bounded_peg_iterative_tt_salvage(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    max_depth: u8,
    deadline: Instant,
    table: &mut HashMap<StateKey, PegTtEntry>,
    world_id: u32,
    stats: &mut Peg1ContinuationStats,
) -> Option<i32> {
    let mut final_value = None;
    for depth in 1..=max_depth {
        if Instant::now() >= deadline {
            break;
        }
        let value = bounded_peg_alphabeta_tt(
            snap,
            root_player,
            0,
            trie,
            depth,
            i32::MIN / 2,
            i32::MAX / 2,
            deadline,
            table,
            world_id,
            false,
            false,
            stats,
        );
        let Some(value) = value else {
            break;
        };
        final_value = Some(value);
        stats.completed_depth = depth;
    }
    final_value
}

/// Evaluate a fixed set of root actions with PEG1's bounded continuation.
/// This diagnostic seam returns no partial value when an action misses its deadline.
pub fn evaluate_bounded_peg_actions(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    per_action_budget: Duration,
    preserve_last_completed: bool,
    trie: &Trie,
) -> Vec<(
    bool,
    bool,
    Vec<(usize, usize, u8, bool)>,
    Option<i32>,
    u8,
    u64,
    f64,
)> {
    let root_player = snap.turn;
    let actions = legal_actions(snap, trie);
    let mut results = Vec::with_capacity(candidate_keys.len());
    for (horizontal, placements) in candidate_keys {
        let action_started = Instant::now();
        let matched = actions.iter().find_map(|action| match action {
            Action::Play(play)
                if play.horizontal == *horizontal && play.placements == *placements =>
            {
                Some(Action::Play(play.clone()))
            }
            Action::Pass if !*horizontal && placements.is_empty() => Some(Action::Pass),
            _ => None,
        });
        let Some(action) = matched else {
            results.push((false, *horizontal, placements.clone(), None, 0, 0, 0.0));
            continue;
        };
        let mut child = clone_for_search(snap);
        if apply_action(&mut child, &action, trie).is_err() {
            results.push((false, *horizontal, placements.clone(), None, 0, 0, 0.0));
            continue;
        }
        let mut stats = Peg1ContinuationStats::default();
        let value = if child.over {
            stats.terminal_leaves += 1;
            Some(utility(&child, root_player))
        } else if preserve_last_completed {
            bounded_peg_iterative_tt_salvage(
                &child,
                root_player,
                trie,
                3,
                Instant::now() + per_action_budget,
                &mut HashMap::new(),
                0,
                &mut stats,
            )
        } else {
            bounded_peg_iterative_tt(
                &child,
                root_player,
                trie,
                3,
                Instant::now() + per_action_budget,
                &mut HashMap::new(),
                0,
                false,
                false,
                false,
                &mut stats,
            )
        };
        results.push((
            true,
            *horizontal,
            placements.clone(),
            value,
            stats.completed_depth,
            stats.nodes,
            action_started.elapsed().as_secs_f64() * 1000.0,
        ));
    }
    results
}

/// Search a restricted root candidate set under one clock and one shared TT.
/// The previous iteration's best action is searched first in the next iteration.
pub fn evaluate_bounded_peg_root_candidates(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
) {
    let (valid, selected, value, depth, nodes, elapsed, _) =
        evaluate_bounded_peg_root_candidates_impl(
            snap,
            candidate_keys,
            total_budget,
            max_depth,
            None,
            None,
            None,
            false,
            false,
            trie,
        );
    (valid, selected, value, depth, nodes, elapsed)
}

/// Screen every root candidate at depth one, then deepen only the best `deep_width`
/// candidates while retaining the screen's TT and the original decision deadline.
pub fn evaluate_bounded_peg_root_candidates_broad_screen(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
) {
    let (valid, selected, value, depth, nodes, elapsed, _) =
        evaluate_bounded_peg_root_candidates_impl(
            snap,
            candidate_keys,
            total_budget,
            max_depth,
            Some(deep_width.max(1)),
            None,
            None,
            false,
            false,
            trie,
        );
    (valid, selected, value, depth, nodes, elapsed)
}

pub fn evaluate_bounded_peg_root_candidates_conservation_broad_screen(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    fast_scan: bool,
    trie: &Trie,
) -> (
    Vec<bool>, Option<(bool, Vec<(usize, usize, u8, bool)>)>, Option<i32>, u8, u64, f64,
) {
    let (valid, selected, value, depth, nodes, elapsed, _) = evaluate_bounded_peg_root_candidates_impl(
        snap, candidate_keys, total_budget, max_depth, Some(deep_width.max(1)),
        None, None, true, fast_scan, trie,
    );
    (valid, selected, value, depth, nodes, elapsed)
}

/// Parallel principal-variation search for the shortlisted root continuations.
/// Depth one preserves the serial broad screen. At later depths, the previous
/// iteration's best root is searched full-window first; sibling roots run
/// zero-window scouts in parallel and fail-highs are re-searched in root order.
/// A depth is published only after every required scout/re-search completes.
pub fn evaluate_bounded_peg_root_candidates_parallel_broad_screen(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    workers: usize,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
) {
    evaluate_bounded_peg_root_candidates_parallel_broad_screen_impl(
        snap,
        candidate_keys,
        total_budget,
        max_depth,
        deep_width,
        workers,
        None,
        trie,
    )
}

fn evaluate_bounded_peg_root_candidates_parallel_broad_screen_impl(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    workers: usize,
    stop_after_completed_depth: Option<u8>,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
) {
    let started = Instant::now();
    let deadline = started + total_budget;
    let root_player = snap.turn;
    let legal = legal_actions(snap, trie);
    let mut candidates: Vec<Option<Action>> = Vec::with_capacity(candidate_keys.len());
    let mut valid = Vec::with_capacity(candidate_keys.len());
    for (horizontal, placements) in candidate_keys {
        let matched = legal.iter().find_map(|action| match action {
            Action::Play(play)
                if play.horizontal == *horizontal && play.placements == *placements =>
            {
                Some(Action::Play(play.clone()))
            }
            Action::Pass if !*horizontal && placements.is_empty() => Some(Action::Pass),
            _ => None,
        });
        valid.push(matched.is_some());
        candidates.push(matched);
    }
    let mut protected_indices: Vec<usize> = Vec::new();
    for (index, ((horizontal, placements), is_valid)) in
        candidate_keys.iter().zip(valid.iter()).enumerate()
    {
        if !*horizontal && placements.is_empty() && *is_valid {
            protected_indices.push(index);
        }
    }
    let first_valid = valid.iter().position(|x| *x);
    let mut selected = first_valid.map(|i| candidate_keys[i].clone());
    let mut selected_value = None;
    let mut completed_depth = 0;
    let mut stats = Peg1ContinuationStats::default();
    let mut shared_table = HashMap::new();
    let mut worker_tables: Vec<HashMap<StateKey, PegTtEntry>> =
        (0..candidates.len()).map(|_| HashMap::new()).collect();
    let mut order: Vec<usize> = (0..candidates.len()).filter(|i| valid[*i]).collect();
    let worker_count = workers.clamp(1, 4);

    for depth in 1..=max_depth {
        if Instant::now() >= deadline || order.is_empty() {
            break;
        }
        let beta = i32::MAX / 2;
        let mut alpha = i32::MIN / 2;
        let mut best_value = i32::MIN / 2;
        let mut best_index = None;
        let mut iteration_values = Vec::with_capacity(order.len());
        let mut iteration_complete = true;

        if depth == 1 {
            // Match the serial root screen's ordering, shared table, and alpha
            // progression before selecting the deep finalist set.
            for &index in &order {
                if Instant::now() >= deadline {
                    iteration_complete = false;
                    break;
                }
                let Some(action) = candidates[index].as_ref() else {
                    iteration_complete = false;
                    break;
                };
                let mut child = clone_for_search(snap);
                if apply_action(&mut child, action, trie).is_err() {
                    iteration_complete = false;
                    break;
                }
                let value = if child.over {
                    Some(utility(&child, root_player))
                } else {
                    bounded_peg_alphabeta_tt(
                        &child,
                        root_player,
                        0,
                        trie,
                        0,
                        alpha,
                        beta,
                        deadline,
                        &mut shared_table,
                        0,
                        false,
                        false,
                        &mut stats,
                    )
                };
                let Some(value) = value else {
                    iteration_complete = false;
                    break;
                };
                iteration_values.push((index, value));
                if best_index.is_none() || value > best_value {
                    best_value = value;
                    best_index = Some(index);
                }
                alpha = alpha.max(best_value);
            }
            if !iteration_complete {
                break;
            }
            let depth_one_best_value = best_value;
            order = screened_root_indices(
                iteration_values,
                &order,
                deep_width.max(1),
                &protected_indices,
            );
            best_index = order.first().copied();
            // Preserve the value selected by the depth-one screen, including
            // its fail-soft bound, exactly as the serial implementation.
            best_value = depth_one_best_value;
        } else {
            // Principal variation: the first root is the prior iteration's
            // best and receives the full window using the shared transposition
            // table. Sibling scouts use independent tables to avoid lock
            // contention and are re-searched only when they challenge alpha.
            let Some(&pv_index) = order.first() else {
                break;
            };
            let Some(pv_action) = candidates[pv_index].as_ref() else {
                break;
            };
            let mut pv_child = clone_for_search(snap);
            if apply_action(&mut pv_child, pv_action, trie).is_err() {
                break;
            }
            let pv_value = if pv_child.over {
                Some(utility(&pv_child, root_player))
            } else {
                bounded_peg_alphabeta_tt(
                    &pv_child,
                    root_player,
                    0,
                    trie,
                    depth - 1,
                    alpha,
                    beta,
                    deadline,
                    &mut shared_table,
                    0,
                    false,
                    false,
                    &mut stats,
                )
            };
            let Some(pv_value) = pv_value else {
                break;
            };
            best_index = Some(pv_index);
            best_value = pv_value;
            alpha = alpha.max(best_value);

            let sibling_indices = order.iter().copied().skip(1).collect::<Vec<_>>();
            let mut sibling_values = Vec::with_capacity(sibling_indices.len());
            for batch in sibling_indices.chunks(worker_count) {
                if Instant::now() >= deadline {
                    iteration_complete = false;
                    break;
                }
                let scout_alpha = alpha;
                let scout_beta = scout_alpha.saturating_add(1).min(beta);
                let jobs = batch
                    .iter()
                    .filter_map(|&index| {
                        candidates[index].as_ref().map(|action| {
                            (index, action.clone(), std::mem::take(&mut worker_tables[index]))
                        })
                    })
                    .collect::<Vec<_>>();
                if jobs.len() != batch.len() {
                    iteration_complete = false;
                    break;
                }
                let outcomes = std::thread::scope(|scope| {
                    let mut handles = jobs
                        .into_iter()
                        .map(|(index, action, mut table)| {
                            scope.spawn(move || {
                                let mut local_stats = Peg1ContinuationStats::default();
                                let mut child = clone_for_search(snap);
                                let result = if apply_action(&mut child, &action, trie).is_err() {
                                    None
                                } else if child.over {
                                    Some(utility(&child, root_player))
                                } else {
                                    bounded_peg_alphabeta_tt(
                                        &child,
                                        root_player,
                                        0,
                                        trie,
                                        depth - 1,
                                        scout_alpha,
                                        scout_beta,
                                        deadline,
                                        &mut table,
                                        0,
                                        false,
                                        false,
                                        &mut local_stats,
                                    )
                                };
                                (index, result, table, local_stats)
                            })
                        })
                        .collect::<Vec<_>>();
                    handles
                        .drain(..)
                        .map(|handle| handle.join().ok())
                        .collect::<Option<Vec<_>>>()
                });
                let Some(outcomes) = outcomes else {
                    iteration_complete = false;
                    break;
                };
                for (index, value, table, local_stats) in outcomes {
                    worker_tables[index] = table;
                    merge_peg_stats(&mut stats, &local_stats);
                    let Some(value) = value else {
                        iteration_complete = false;
                        break;
                    };
                    sibling_values.push((index, value));
                }
                if !iteration_complete {
                    break;
                }
                // Re-search fail-highs in the original root order. The common
                // alpha is updated only after a complete full-window result.
                for (index, scout_value) in sibling_values
                    .iter()
                    .filter(|(_, value)| *value > scout_alpha)
                    .copied()
                    .filter(|(index, _)| batch.contains(index))
                {
                    let _ = scout_value;
                    if Instant::now() >= deadline {
                        iteration_complete = false;
                        break;
                    }
                    let Some(action) = candidates[index].as_ref() else {
                        iteration_complete = false;
                        break;
                    };
                    let mut child = clone_for_search(snap);
                    if apply_action(&mut child, action, trie).is_err() {
                        iteration_complete = false;
                        break;
                    }
                    let mut local_stats = Peg1ContinuationStats::default();
                    let value = if child.over {
                        Some(utility(&child, root_player))
                    } else {
                        bounded_peg_alphabeta_tt(
                            &child,
                            root_player,
                            0,
                            trie,
                            depth - 1,
                            alpha,
                            beta,
                            deadline,
                            &mut worker_tables[index],
                            0,
                            false,
                            false,
                            &mut local_stats,
                        )
                    };
                    merge_peg_stats(&mut stats, &local_stats);
                    let Some(value) = value else {
                        iteration_complete = false;
                        break;
                    };
                    if value > best_value {
                        best_value = value;
                        best_index = Some(index);
                    }
                    alpha = alpha.max(best_value);
                }
                if !iteration_complete {
                    break;
                }
            }
            if !iteration_complete {
                break;
            }
        }

        let Some(best_index) = best_index else {
            break;
        };
        selected = Some(candidate_keys[best_index].clone());
        selected_value = Some(best_value);
        completed_depth = depth;
        stats.completed_depth = depth;
        if stop_after_completed_depth == Some(depth) {
            break;
        }
        order.retain(|index| *index != best_index);
        order.insert(0, best_index);
    }

    (
        valid,
        selected,
        selected_value,
        completed_depth,
        stats.nodes,
        started.elapsed().as_secs_f64() * 1000.0,
    )
}

fn merge_peg_stats(dst: &mut Peg1ContinuationStats, src: &Peg1ContinuationStats) {
    dst.nodes += src.nodes;
    dst.terminal_leaves += src.terminal_leaves;
    dst.greedy_leaves += src.greedy_leaves;
    dst.tt_probes += src.tt_probes;
    dst.tt_hits += src.tt_hits;
    dst.tt_cutoffs += src.tt_cutoffs;
    dst.tt_cross_world_probes += src.tt_cross_world_probes;
    dst.tt_cross_world_hits += src.tt_cross_world_hits;
    dst.worlds_completed += src.worlds_completed;
    dst.lmr_reductions += src.lmr_reductions;
    dst.lmr_researches += src.lmr_researches;
    dst.aspiration_fail_low += src.aspiration_fail_low;
    dst.aspiration_fail_high += src.aspiration_fail_high;
    dst.aspiration_researches += src.aspiration_researches;
    dst.pvs_scouts += src.pvs_scouts;
    dst.pvs_researches += src.pvs_researches;
}

/// Screen every root candidate at depth one, then deepen the PEG top set plus
/// a set of protected candidates supplied by the caller.
pub fn evaluate_bounded_peg_root_candidates_protected_broad_screen(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    protected_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
    usize,
) {
    evaluate_bounded_peg_root_candidates_impl(
        snap,
        candidate_keys,
        total_budget,
        max_depth,
        Some(deep_width.max(1)),
        Some(protected_keys),
        None,
        false,
        false,
        trie,
    )
}

#[cfg(test)]
fn evaluate_bounded_peg_root_candidates_stop_after_depth(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    deep_width: usize,
    stop_after_depth: u8,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
) {
    let (valid, selected, value, depth, nodes, elapsed, _) =
        evaluate_bounded_peg_root_candidates_impl(
            snap,
            candidate_keys,
            total_budget,
            max_depth,
            Some(deep_width.max(1)),
            None,
            Some(stop_after_depth),
            false,
            false,
            trie,
        );
    (valid, selected, value, depth, nodes, elapsed)
}

fn screened_root_indices(
    mut iteration_values: Vec<(usize, i32)>,
    score_order: &[usize],
    deep_width: usize,
    protected_indices: &[usize],
) -> Vec<usize> {
    iteration_values.sort_by(|(index_a, value_a), (index_b, value_b)| {
        value_b.cmp(value_a).then_with(|| index_a.cmp(index_b))
    });
    let mut selected: Vec<usize> = iteration_values
        .iter()
        .take(deep_width.max(1))
        .map(|(index, _)| *index)
        .collect();
    for index in protected_indices {
        if score_order.contains(index) && !selected.contains(index) {
            selected.push(*index);
        }
    }
    selected
}

fn evaluate_bounded_peg_root_candidates_impl(
    snap: &GameSnapshot,
    candidate_keys: &[(bool, Vec<(usize, usize, u8, bool)>)],
    total_budget: Duration,
    max_depth: u8,
    screen_width: Option<usize>,
    protected_keys: Option<&[(bool, Vec<(usize, usize, u8, bool)>)]>,
    stop_after_completed_depth: Option<u8>,
    conservation: bool,
    fast_scan: bool,
    trie: &Trie,
) -> (
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
    usize,
) {
    let started = Instant::now();
    let deadline = started + total_budget;
    let root_player = snap.turn;
    let legal = legal_actions(snap, trie);
    let mut candidates: Vec<Option<Action>> = Vec::with_capacity(candidate_keys.len());
    let mut valid = Vec::with_capacity(candidate_keys.len());
    for (horizontal, placements) in candidate_keys {
        let matched = legal.iter().find_map(|action| match action {
            Action::Play(play)
                if play.horizontal == *horizontal && play.placements == *placements =>
            {
                Some(Action::Play(play.clone()))
            }
            Action::Pass if !*horizontal && placements.is_empty() => Some(Action::Pass),
            _ => None,
        });
        valid.push(matched.is_some());
        candidates.push(matched);
    }
    let mut protected_indices: Vec<usize> = protected_keys
        .into_iter()
        .flatten()
        .filter_map(|key| candidate_keys.iter().position(|candidate| candidate == key))
        .collect();
    for (index, ((horizontal, placements), is_valid)) in
        candidate_keys.iter().zip(valid.iter()).enumerate()
    {
        if !*horizontal && placements.is_empty() && *is_valid && !protected_indices.contains(&index)
        {
            protected_indices.push(index);
        }
    }
    let first_valid = valid.iter().position(|x| *x);
    let mut selected = first_valid.map(|i| candidate_keys[i].clone());
    let mut selected_value = None;
    let mut completed_depth = 0;
    let mut stats = Peg1ContinuationStats::default();
    let mut table = HashMap::new();
    let mut conservation_cache: HashMap<StateKey, (i32, i32)> = HashMap::new();
    let mut order: Vec<usize> = (0..candidates.len()).filter(|i| valid[*i]).collect();
    let mut shortlist_width = if screen_width.is_some() {
        0
    } else {
        order.len()
    };

    for depth in 1..=max_depth {
        if Instant::now() >= deadline || order.is_empty() {
            break;
        }
        let mut alpha = i32::MIN / 2;
        let beta = i32::MAX / 2;
        let mut best_value = i32::MIN / 2;
        let mut best_index = None;
        let mut iteration_values = Vec::with_capacity(order.len());
        let mut iteration_complete = true;
        for &index in &order {
            if Instant::now() >= deadline {
                iteration_complete = false;
                break;
            }
            let Some(action) = candidates[index].as_ref() else {
                iteration_complete = false;
                break;
            };
            let mut child = clone_for_search(snap);
            if apply_action(&mut child, action, trie).is_err() {
                iteration_complete = false;
                break;
            }
            let value = if child.over {
                Some(utility(&child, root_player))
            } else {
                bounded_peg_alphabeta_tt_mode(
                    &child,
                    root_player,
                    0,
                    trie,
                    depth.saturating_sub(1),
                    alpha,
                    beta,
                    deadline,
                    &mut table,
                    0,
                    false,
                    false,
                    &mut stats,
                    conservation,
                    &mut conservation_cache,
                    fast_scan,
                )
            };
            let Some(value) = value else {
                iteration_complete = false;
                break;
            };
            iteration_values.push((index, value));
            if best_index.is_none() || value > best_value {
                best_value = value;
                best_index = Some(index);
            }
            alpha = alpha.max(best_value);
        }
        if !iteration_complete {
            break;
        }
        let Some(best_index) = best_index else {
            break;
        };
        selected = Some(candidate_keys[best_index].clone());
        selected_value = Some(best_value);
        completed_depth = depth;
        stats.completed_depth = depth;
        if depth == 1 {
            if let Some(width) = screen_width {
                order = screened_root_indices(iteration_values, &order, width, &protected_indices);
                shortlist_width = order.len();
            }
        }
        order.retain(|index| *index != best_index);
        order.insert(0, best_index);
        if stop_after_completed_depth == Some(depth) {
            break;
        }
    }

    (
        valid,
        selected,
        selected_value,
        completed_depth,
        stats.nodes,
        started.elapsed().as_secs_f64() * 1000.0,
        shortlist_width,
    )
}

/// Evaluate one candidate on all physical final-draw worlds using the decision-scoped
/// transposition table. Partial depths/worlds are never returned.
pub fn evaluate_peg1_candidate_iterative_tt(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    play: &ScoredPlacement,
    initial_spread: f64,
    endgame_mode: &str,
    consecutive_zeros: u32,
    trie: &Trie,
    deadline: Instant,
    table: &mut Peg1TranspositionTable,
    share_across_worlds: bool,
    group_duplicate_worlds: bool,
    use_lmr: bool,
    use_aspiration: bool,
    use_pvs: bool,
    stats: &mut Peg1ContinuationStats,
) -> Option<f64> {
    let mut pool = Vec::new();
    for (token, count) in unseen {
        for _ in 0..*count {
            pool.push(Tile::from_token(token)?);
        }
    }
    if pool.len() != opponent_rack_size + 1 || pool.is_empty() {
        return None;
    }
    let mut root_rack = Vec::new();
    for (index, count) in rack_counts.iter().enumerate() {
        let token = if index == 26 {
            "?".to_string()
        } else {
            char::from(b'A' + index as u8).to_string()
        };
        for _ in 0..(*count).max(0) {
            root_rack.push(Tile::from_token(&token)?);
        }
    }

    let mut grouped_pool: Vec<(Tile, usize)> = Vec::new();
    for tile in pool.iter().copied() {
        if group_duplicate_worlds {
            if let Some((_, multiplicity)) = grouped_pool.iter_mut().find(|(face, _)| *face == tile)
            {
                *multiplicity += 1;
            } else {
                grouped_pool.push((tile, 1));
            }
        } else {
            grouped_pool.push((tile, 1));
        }
    }

    let mut total = 0.0f64;
    for (draw_tile, multiplicity) in grouped_pool {
        if Instant::now() >= deadline {
            return None;
        }
        if !share_across_worlds {
            table.clear();
        }
        let world_id = table.begin_world();
        let mut opponent_rack = pool.clone();
        let remove_index = opponent_rack.iter().position(|tile| *tile == draw_tile)?;
        opponent_rack.remove(remove_index);
        let mut state = GameSnapshot {
            endgame_mode: endgame_mode.to_string(),
            turn: 0,
            scores: [initial_spread.round() as i32, 0],
            consecutive_zeros,
            over: false,
            end_reason: None,
            racks: [root_rack.clone(), opponent_rack],
            bag: vec![draw_tile],
            board: *board,
            rng_state: py.None(),
        };
        if apply_play(&mut state, play.placements.clone(), play.horizontal, trie).is_err() {
            return None;
        }
        let value = if state.over {
            stats.terminal_leaves += 1;
            utility(&state, 0)
        } else {
            bounded_peg_iterative_tt(
                &state,
                0,
                trie,
                3,
                deadline,
                &mut table.entries,
                world_id,
                use_lmr,
                use_aspiration,
                use_pvs,
                stats,
            )?
        };
        total += f64::from(value) * multiplicity as f64;
        stats.worlds_completed += multiplicity as u32;
    }
    Some(total / pool.len() as f64 - initial_spread)
}

struct Peg1RoundRobinTask {
    candidate_index: usize,
    multiplicity: usize,
    state: GameSnapshot,
    table: HashMap<StateKey, PegTtEntry>,
    terminal_value: Option<i32>,
    last_common_value: Option<i32>,
    current_round_value: Option<i32>,
}

/// Evaluate every finalist over every physical final-draw world at common horizons.
/// A timed-out deeper round returns the last value vector completed for every pair.
fn evaluate_peg1_candidates_round_robin_until(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    candidates: &[ScoredPlacement],
    initial_spread: f64,
    endgame_mode: &str,
    consecutive_zeros: u32,
    trie: &Trie,
    deadline: Instant,
    max_depth: u8,
    group_duplicate_worlds: bool,
    stop_before_depth: Option<u8>,
    stats: &mut Peg1ContinuationStats,
) -> Option<(Vec<f64>, u8)> {
    let mut pool = Vec::new();
    for (token, count) in unseen {
        for _ in 0..*count {
            pool.push(Tile::from_token(token)?);
        }
    }
    if pool.is_empty() || pool.len() != opponent_rack_size + 1 || candidates.is_empty() {
        return None;
    }
    let mut root_rack = Vec::new();
    for (index, count) in rack_counts.iter().enumerate() {
        let token = if index == 26 {
            "?".to_string()
        } else {
            char::from(b'A' + index as u8).to_string()
        };
        for _ in 0..(*count).max(0) {
            root_rack.push(Tile::from_token(&token)?);
        }
    }

    let mut tasks = Vec::with_capacity(candidates.len() * pool.len());
    for (candidate_index, play) in candidates.iter().enumerate() {
        let mut draw_groups: Vec<(Tile, usize)> = Vec::new();
        for tile in pool.iter().copied() {
            if group_duplicate_worlds {
                if let Some((_, multiplicity)) =
                    draw_groups.iter_mut().find(|(face, _)| *face == tile)
                {
                    *multiplicity += 1;
                } else {
                    draw_groups.push((tile, 1));
                }
            } else {
                draw_groups.push((tile, 1));
            }
        }
        for (draw_tile, multiplicity) in draw_groups {
            let mut opponent_rack = pool.clone();
            let remove_index = opponent_rack.iter().position(|tile| *tile == draw_tile)?;
            opponent_rack.remove(remove_index);
            let mut state = GameSnapshot {
                endgame_mode: endgame_mode.to_string(),
                turn: 0,
                scores: [initial_spread.round() as i32, 0],
                consecutive_zeros,
                over: false,
                end_reason: None,
                racks: [root_rack.clone(), opponent_rack],
                bag: vec![draw_tile],
                board: *board,
                rng_state: py.None(),
            };
            if apply_play(&mut state, play.placements.clone(), play.horizontal, trie).is_err() {
                return None;
            }
            let terminal_value = state.over.then(|| utility(&state, 0));
            tasks.push(Peg1RoundRobinTask {
                candidate_index,
                multiplicity,
                state,
                table: HashMap::new(),
                terminal_value,
                last_common_value: None,
                current_round_value: None,
            });
        }
    }

    let mut completed_depth = 0u8;
    for depth in 1..=max_depth {
        if stop_before_depth == Some(depth) {
            break;
        }
        let mut round_complete = true;
        for task in &mut tasks {
            if Instant::now() >= deadline {
                round_complete = false;
                break;
            }
            let value = if let Some(value) = task.terminal_value {
                Some(value)
            } else {
                bounded_peg_alphabeta_tt(
                    &task.state,
                    0,
                    0,
                    trie,
                    depth,
                    i32::MIN / 2,
                    i32::MAX / 2,
                    deadline,
                    &mut task.table,
                    0,
                    false,
                    false,
                    stats,
                )
            };
            if let Some(value) = value {
                task.current_round_value = Some(value);
            } else {
                round_complete = false;
                break;
            }
        }
        if !round_complete {
            break;
        }
        for task in &mut tasks {
            task.last_common_value = task.current_round_value.take();
        }
        completed_depth = depth;
        stats.completed_depth = depth;
    }
    if completed_depth == 0 {
        return None;
    }
    let mut totals = vec![0i64; candidates.len()];
    let mut completed_world_mass = 0u32;
    for task in &tasks {
        totals[task.candidate_index] +=
            i64::from(task.last_common_value?) * task.multiplicity as i64;
        completed_world_mass += task.multiplicity as u32;
    }
    stats.worlds_completed = completed_world_mass;
    let values = totals
        .into_iter()
        .map(|total| total as f64 / pool.len() as f64 - initial_spread)
        .collect();
    Some((values, completed_depth))
}

pub fn evaluate_peg1_candidates_round_robin(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    candidates: &[ScoredPlacement],
    initial_spread: f64,
    endgame_mode: &str,
    consecutive_zeros: u32,
    trie: &Trie,
    deadline: Instant,
    max_depth: u8,
    group_duplicate_worlds: bool,
    stats: &mut Peg1ContinuationStats,
) -> Option<(Vec<f64>, u8)> {
    evaluate_peg1_candidates_round_robin_until(
        py,
        board,
        rack_counts,
        unseen,
        opponent_rack_size,
        candidates,
        initial_spread,
        endgame_mode,
        consecutive_zeros,
        trie,
        deadline,
        max_depth,
        group_duplicate_worlds,
        None,
        stats,
    )
}

/// Evaluate one root candidate over every physical final-bag-tile world.
/// The caller constructs a fully known opponent rack as unseen minus the draw.
pub fn evaluate_peg1_candidate(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    play: &ScoredPlacement,
    initial_spread: f64,
    endgame_mode: &str,
    consecutive_zeros: u32,
    trie: &Trie,
    deadline: Instant,
) -> Option<(f64, Peg1ContinuationStats)> {
    let mut pool = Vec::new();
    for (token, count) in unseen {
        for _ in 0..*count {
            pool.push(Tile::from_token(token)?);
        }
    }
    if pool.len() != opponent_rack_size + 1 || pool.is_empty() {
        return None;
    }
    let mut root_rack = Vec::new();
    for (index, count) in rack_counts.iter().enumerate() {
        let token = if index == 26 {
            "?".to_string()
        } else {
            char::from(b'A' + index as u8).to_string()
        };
        for _ in 0..(*count).max(0) {
            root_rack.push(Tile::from_token(&token)?);
        }
    }

    let mut total = 0.0f64;
    let mut stats = Peg1ContinuationStats::default();
    for draw_index in 0..pool.len() {
        if Instant::now() >= deadline {
            return None;
        }
        let draw_tile = pool[draw_index];
        let mut opponent_rack = pool.clone();
        opponent_rack.remove(draw_index);
        if opponent_rack.len() != opponent_rack_size {
            return None;
        }
        let mut state = GameSnapshot {
            endgame_mode: endgame_mode.to_string(),
            turn: 0,
            scores: [initial_spread.round() as i32, 0],
            consecutive_zeros,
            over: false,
            end_reason: None,
            racks: [root_rack.clone(), opponent_rack],
            bag: vec![draw_tile],
            board: *board,
            rng_state: py.None(),
        };
        if apply_play(&mut state, play.placements.clone(), play.horizontal, trie).is_err() {
            return None;
        }
        let value = if state.over {
            stats.terminal_leaves += 1;
            utility(&state, 0)
        } else {
            bounded_peg_alphabeta(
                &state,
                0,
                trie,
                3,
                i32::MIN / 2,
                i32::MAX / 2,
                deadline,
                &mut stats,
            )?
        };
        total += f64::from(value);
    }
    Some((total / pool.len() as f64 - initial_spread, stats))
}

#[cfg(test)]
mod tests {
    use super::{
        action_score, alphabeta, alphabeta_until, apply_action, bounded_peg_alphabeta,
        bounded_peg_iterative_tt, classify_bound, clone_for_search, evaluate_bounded_peg_actions,
        evaluate_bounded_peg_root_candidates, evaluate_bounded_peg_root_candidates_broad_screen,
        evaluate_bounded_peg_root_candidates_parallel_broad_screen,
        evaluate_bounded_peg_root_candidates_parallel_broad_screen_impl,
        evaluate_bounded_peg_root_candidates_protected_broad_screen,
        evaluate_bounded_peg_root_candidates_stop_after_depth,
        evaluate_peg1_candidate_iterative_tt, evaluate_peg1_candidates_round_robin,
        evaluate_peg1_candidates_round_robin_until, generate_plays_all,
        generate_plays_all_streaming, history_key, incomplete_root_result, legal_actions,
        legal_actions_for_rack, legal_actions_with_cross_masks, m669_fallback_value, order_actions,
        probe_entry, screened_root_indices, select_fallback,
        solve_exact, solve_exact_bounded, solve_exact_bounded_diagnostic,
        solve_exact_bounded_diagnostic_with_fallback, solve_exact_with_key,
        prove_outcome_value_bounded, solve_outcome_bounded, solve_outcome_dfpn_bounded,
        state_key, utility,
        all_scoring_faces_single_playable, conservation_penalty, stuck_scores, stuck_scores_cached,
        Action, BoundKind, CompactStateKeyPrototype, EndgameSolveResult, HistoryKey,
        Peg1ContinuationStats, Peg1TranspositionTable, StateKey, TranspositionEntry,
    };
    use crate::board::{pack_cross_masks, CELLS};
    use crate::game::apply_pass;
    use crate::game::GameSnapshot;
    use crate::rules::{Tile, ENDGAME_DOUBLE};
    use crate::score::ScoredPlacement;
    use crate::trie::Trie;
    use pyo3::Python;
    use std::cmp::Reverse;
    use std::collections::HashMap;
    use std::time::{Duration, Instant};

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

    fn snapshot() -> GameSnapshot {
        Python::initialize();
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        let mut filler = 0usize;
        for cell in 0..CELLS {
            if cell == 7 * 15 + 7 {
                continue;
            }
            if filler == 95 {
                break;
            }
            let token = if filler < 2 { "z" } else { "Z" };
            board[cell] = Tile::from_token(token).unwrap().to_board_cell();
            filler += 1;
        }
        GameSnapshot {
            endgame_mode: ENDGAME_DOUBLE.to_string(),
            turn: 0,
            scores: [21, 17],
            consecutive_zeros: 0,
            over: false,
            end_reason: None,
            racks: [
                vec![
                    Tile::from_token("T").unwrap(),
                    Tile::from_token("S").unwrap(),
                ],
                vec![
                    Tile::from_token("R").unwrap(),
                    Tile::from_token("E").unwrap(),
                ],
            ],
            bag: Vec::new(),
            board,
            rng_state: Python::attach(|py| py.None()),
        }
    }

    #[test]
    fn m822_stuck_scores_handle_zero_partial_full_duplicates_and_blanks() {
        let rack = vec![
            Tile::from_token("Q").unwrap(),
            Tile::from_token("A").unwrap(),
            Tile::from_token("A").unwrap(),
            Tile::from_token("?").unwrap(),
        ];
        let mut playable = [false; 27];
        assert_eq!(stuck_scores(&rack, &playable), (12, 12));
        playable[0] = true;
        assert_eq!(stuck_scores(&rack, &playable), (10, 12));
        playable[16] = true;
        assert_eq!(stuck_scores(&rack, &playable), (0, 12));
        playable[26] = true;
        assert_eq!(stuck_scores(&rack, &playable), (0, 12));
        assert_eq!(conservation_penalty(3, 11, 0.5), 21);
        assert_eq!(conservation_penalty(3, 11, 0.0), 0);
    }

    #[test]
    fn m822_stuck_fraction_cache_matches_uncached_calculation() {
        let key = StateKey {
            lex_generation: 0,
            root_player: 0,
            board: [0; CELLS],
            rack0: vec![], rack1: vec![], bag: vec![],
            turn: 0, scores: (0, 0), consecutive_zeros: 0,
            over: false, end_reason: None, endgame_mode: ENDGAME_DOUBLE.to_string(),
        };
        let rack = vec![Tile::from_token("Q").unwrap(), Tile::from_token("A").unwrap()];
        let mut playable = [false; 27];
        playable[0] = true;
        let expected = stuck_scores(&rack, &playable);
        let mut cache = HashMap::new();
        let first = stuck_scores_cached(key.clone(), &rack, &playable, &mut cache);
        let second = stuck_scores_cached(key, &rack, &playable, &mut cache);
        assert_eq!(first, expected);
        assert_eq!(second, expected);
        assert_eq!(cache.len(), 1);
    }

    #[test]
    fn m823_cross_set_fast_exit_is_exact_and_falls_back_for_multi_tile_words() {
        let trie = test_trie(&["AT", "TA", "AA", "QUA"]);
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        let masks = pack_cross_masks(&board, &trie);

        let singleton_rack = vec![Tile::from_token("A").unwrap(), Tile::from_token("T").unwrap()];
        assert!(all_scoring_faces_single_playable(&board, &singleton_rack, &trie));
        let mut counts = [0i32; 27];
        for tile in &singleton_rack { counts[tile.letter_idx as usize] += 1; }
        let plays = generate_plays_all(&board, &counts, &masks, &trie).plays;
        let mut playable = [false; 27];
        for play in plays {
            for &(_, _, face, blank) in &play.placements {
                playable[if blank { 26 } else { face as usize }] = true;
            }
        }
        assert_eq!(stuck_scores(&singleton_rack, &playable), (0, 2));

        // Q and U only form the legal word QUA together. Neither face has a
        // one-tile play, so the fast path must defer to exhaustive generation.
        let multi_rack = vec![Tile::from_token("Q").unwrap(), Tile::from_token("U").unwrap()];
        assert!(!all_scoring_faces_single_playable(&board, &multi_rack, &trie));
        counts = [0; 27];
        counts[16] = 1;
        counts[20] = 1;
        let plays = generate_plays_all(&board, &counts, &masks, &trie).plays;
        playable = [false; 27];
        for play in plays {
            for &(_, _, face, blank) in &play.placements {
                playable[if blank { 26 } else { face as usize }] = true;
            }
        }
        assert_eq!(stuck_scores(&multi_rack, &playable), (0, 11));

        let empty = [0u8; CELLS];
        let no_single_word = test_trie(&["AT", "QUA"]);
        assert!(!all_scoring_faces_single_playable(&empty, &multi_rack, &no_single_word));
    }

    #[test]
    fn m825_supplied_cross_masks_preserve_rack_legal_actions() {
        let trie = test_trie(&["AT", "TA", "AA", "CAT", "ACT"]);
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        let rack = vec![Tile::from_token("A").unwrap(), Tile::from_token("T").unwrap()];
        let supplied = pack_cross_masks(&board, &trie);
        let rebuilt = pack_cross_masks(&board, &trie);
        let left = legal_actions_for_rack(&board, &rack, &trie, &supplied);
        let right = legal_actions_for_rack(&board, &rack, &trie, &rebuilt);
        let left_keys: Vec<_> = left.iter().map(|action| history_key(action, 0)).collect();
        let right_keys: Vec<_> = right.iter().map(|action| history_key(action, 0)).collect();
        assert_eq!(left_keys, right_keys);
        assert_eq!(left.len(), right.len());
    }

    #[test]
    fn m825_nested_exhaustive_generation_restores_outer_deadline_guard() {
        let trie = test_trie(&["AT", "TA", "AA", "CAT", "ACT"]);
        let mut state = snapshot();
        state.board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        state.racks[0] = vec![Tile::from_token("A").unwrap(), Tile::from_token("T").unwrap()];
        state.turn = 0;
        let masks = pack_cross_masks(&state.board, &trie);

        for shared in [false, true] {
            let outer = crate::movegen::MovegenDeadlineGuard::new(Some(Instant::now()));

            // Both helper paths temporarily disable movegen interruption so their
            // generated legal-action sets remain exhaustive, then must restore it.
            let nested = if shared {
                legal_actions_with_cross_masks(&state, &trie, &masks)
            } else {
                legal_actions(&state, &trie)
            };
            assert!(!nested.is_empty());
            assert!(!outer.was_interrupted());

            let counts = super::rack_counts(&state.racks[0]);
            let _ = generate_plays_all(&state.board, &counts, &masks, &trie);
            assert!(outer.was_interrupted());
            drop(outer);
        }
    }

    #[test]
    fn m669_fallback_matches_frozen_normalized_expression_and_blank_leave() {
        let mut state = snapshot();
        state.racks[0] = vec![
            Tile::from_token("A").unwrap(),
            Tile::from_token("E").unwrap(),
            Tile::from_token("?").unwrap(),
        ];
        let use_a = Action::Play(ScoredPlacement {
            score: 12,
            main_word: "AT".to_string(),
            words: vec!["AT".to_string()],
            row: 7,
            col: 7,
            horizontal: true,
            placements: vec![(7, 8, 0, false)],
        });
        let use_blank = Action::Play(ScoredPlacement {
            score: 10,
            main_word: "AT".to_string(),
            words: vec!["AT".to_string()],
            row: 7,
            col: 7,
            horizontal: true,
            placements: vec![(7, 8, 0, true)],
        });
        let pass = Action::Pass;
        assert!((m669_fallback_value(&use_a, &state, 0) - 0.13).abs() < 1e-12);
        assert!((m669_fallback_value(&use_blank, &state, 0) + 0.02).abs() < 1e-12);
        assert!((m669_fallback_value(&pass, &state, 0) + 0.17333333333333334).abs() < 1e-12);
    }

    #[test]
    fn m669_fallback_can_select_lower_score_action_with_better_leave() {
        let mut state = snapshot();
        state.racks[0] = vec![
            Tile::from_token("Q").unwrap(),
            Tile::from_token("E").unwrap(),
            Tile::from_token("A").unwrap(),
        ];
        let high_score = Action::Play(ScoredPlacement {
            score: 15,
            main_word: "E".to_string(),
            words: vec!["E".to_string()],
            row: 7,
            col: 7,
            horizontal: true,
            placements: vec![(7, 8, 4, false)],
        });
        let lower_score = Action::Play(ScoredPlacement {
            score: 10,
            main_word: "Q".to_string(),
            words: vec!["Q".to_string()],
            row: 7,
            col: 7,
            horizontal: true,
            placements: vec![(7, 8, 16, false)],
        });
        let actions = [high_score, lower_score];
        assert!(
            matches!(select_fallback(&actions, &state, 0, 0), Action::Play(play) if play.score == 15)
        );
        assert!(
            matches!(select_fallback(&actions, &state, 0, 1), Action::Play(play) if play.score == 10)
        );
    }

    #[test]
    fn diagnostic_fallback_policy_cannot_change_completed_exact_result() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let control = solve_exact_bounded_diagnostic_with_fallback(
            &state,
            state.turn,
            17,
            &trie,
            6,
            Duration::from_secs(30),
            true,
            0,
            0,
            false,
            false,
            0,
        )
        .unwrap();
        let treatment = solve_exact_bounded_diagnostic_with_fallback(
            &state,
            state.turn,
            17,
            &trie,
            6,
            Duration::from_secs(30),
            true,
            0,
            0,
            false,
            false,
            1,
        )
        .unwrap();
        assert!(control.1 && treatment.1);
        assert_eq!(control.0.score_diff, treatment.0.score_diff);
        assert_eq!(control.0.is_pass, treatment.0.is_pass);
        assert_eq!(
            control
                .0
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal)),
            treatment
                .0
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal)),
        );
    }

    fn compact_key_fixture_states() -> Vec<GameSnapshot> {
        let base = snapshot();
        let mut states = Vec::with_capacity(16);
        for index in 0..16 {
            let mut state = clone_for_search(&base);
            match index {
                1 => state.racks[0].reverse(),
                2 => state.racks[1].reverse(),
                3 => state.racks[0][0] = Tile::from_token("?").unwrap(),
                4 => state.racks[0][0] = Tile::from_token("A").unwrap(),
                5 => state.racks[1][0] = Tile::from_token("?").unwrap(),
                6 => state.board[0] = Tile::from_token("Y").unwrap().to_board_cell(),
                7 => state.board[1] = Tile::from_token("X").unwrap().to_board_cell(),
                8 => state.turn = 1,
                9 => state.scores[0] += 1,
                10 => state.scores[1] -= 1,
                11 => state.consecutive_zeros = 1,
                12 => state.over = true,
                13 => state.end_reason = Some("fixture_end".to_string()),
                14 => state.endgame_mode = "fixture_mode".to_string(),
                15 => state.racks[1][0] = Tile::from_token("A").unwrap(),
                _ => {}
            }
            states.push(state);
        }
        states
    }

    fn full_solver_fixture_states() -> Vec<GameSnapshot> {
        let base = snapshot();
        let rack0 = ["T", "S", "A", "R"];
        let rack1 = ["R", "E", "A", "T"];
        let mut states = Vec::with_capacity(16);
        for index in 0..16 {
            let mut state = clone_for_search(&base);
            state.racks = [
                rack0
                    .iter()
                    .map(|token| Tile::from_token(token).unwrap())
                    .collect(),
                rack1
                    .iter()
                    .map(|token| Tile::from_token(token).unwrap())
                    .collect(),
            ];
            match index {
                1 => state.racks[0].reverse(),
                2 => state.racks[1].reverse(),
                3 => state.racks[0][0] = Tile::from_token("?").unwrap(),
                4 => state.racks[0][0] = Tile::from_token("E").unwrap(),
                5 => state.racks[1][0] = Tile::from_token("?").unwrap(),
                6 => state.board[0] = Tile::from_token("Y").unwrap().to_board_cell(),
                7 => state.board[1] = Tile::from_token("X").unwrap().to_board_cell(),
                8 => state.turn = 1,
                9 => state.scores[0] += 1,
                10 => state.scores[1] -= 1,
                11 => state.consecutive_zeros = 1,
                12 => state.board[2] = Tile::from_token("A").unwrap().to_board_cell(),
                13 => state.board[3] = Tile::from_token("T").unwrap().to_board_cell(),
                14 => state.racks[0].swap(2, 3),
                15 => state.racks[1].swap(1, 3),
                _ => {}
            }
            states.push(state);
        }
        states
    }

    #[test]
    fn compact_exact_key_matches_legacy_multiset_identity_and_benchmarks() {
        let states = compact_key_fixture_states();
        assert_eq!(states.len(), 16);
        assert!(states.iter().all(|state| state.bag.is_empty()));
        let legacy_keys: Vec<_> = states.iter().map(|state| state_key(state, 0, 77)).collect();
        let compact_keys: Vec<_> = states
            .iter()
            .map(|state| CompactStateKeyPrototype::from_snapshot(state, 0, 77))
            .collect();

        let mut legacy_map = HashMap::new();
        let mut compact_map = HashMap::new();
        for index in 0..states.len() {
            legacy_map.insert(legacy_keys[index].clone(), index);
            compact_map.insert(compact_keys[index].clone(), index);
        }
        assert_eq!(legacy_map.len(), compact_map.len());
        for index in 0..states.len() {
            assert_eq!(
                legacy_map.get(&legacy_keys[index]),
                compact_map.get(&compact_keys[index])
            );
        }

        let mut permutation = clone_for_search(&states[0]);
        permutation.racks[0].reverse();
        permutation.racks[1].reverse();
        assert_eq!(state_key(&states[0], 0, 77), state_key(&permutation, 0, 77));
        assert_eq!(
            CompactStateKeyPrototype::from_snapshot(&states[0], 0, 77),
            CompactStateKeyPrototype::from_snapshot(&permutation, 0, 77)
        );
        let mut changed_bag = clone_for_search(&states[0]);
        changed_bag.bag.push(Tile::from_token("A").unwrap());
        assert_ne!(
            CompactStateKeyPrototype::from_snapshot(&states[0], 0, 77),
            CompactStateKeyPrototype::from_snapshot(&changed_bag, 0, 77)
        );

        let legacy_map: HashMap<_, _> = legacy_keys
            .iter()
            .cloned()
            .enumerate()
            .map(|(value, key)| (key, value))
            .collect();
        let compact_map: HashMap<_, _> = compact_keys
            .iter()
            .cloned()
            .enumerate()
            .map(|(value, key)| (key, value))
            .collect();
        let mut legacy_ns = Vec::with_capacity(30);
        let mut compact_ns = Vec::with_capacity(30);
        let run = |compact: bool, iterations: usize| -> Duration {
            let started = Instant::now();
            let mut checksum = 0usize;
            for operation in 0..iterations {
                let index = operation % states.len();
                if compact {
                    let key = CompactStateKeyPrototype::from_snapshot(&states[index], 0, 77);
                    checksum ^= *compact_map.get(&key).unwrap();
                } else {
                    let key = state_key(&states[index], 0, 77);
                    checksum ^= *legacy_map.get(&key).unwrap();
                }
            }
            std::hint::black_box(checksum);
            started.elapsed()
        };
        for _ in 0..20 {
            std::hint::black_box(run(false, 10_000));
            std::hint::black_box(run(true, 10_000));
        }
        for repetition in 0..30 {
            let (legacy, compact) = if repetition % 2 == 0 {
                (run(false, 100_000), run(true, 100_000))
            } else {
                let compact = run(true, 100_000);
                let legacy = run(false, 100_000);
                (legacy, compact)
            };
            legacy_ns.push(legacy.as_nanos());
            compact_ns.push(compact.as_nanos());
        }
        let ratios: Vec<f64> = legacy_ns
            .iter()
            .zip(&compact_ns)
            .map(|(legacy, compact)| *legacy as f64 / *compact as f64)
            .collect();
        let mut sorted_ratios = ratios.clone();
        sorted_ratios.sort_by(f64::total_cmp);
        let median_ratio = (sorted_ratios[14] + sorted_ratios[15]) / 2.0;
        let mut sorted_legacy_ns = legacy_ns.clone();
        let mut sorted_compact_ns = compact_ns.clone();
        sorted_legacy_ns.sort_unstable();
        sorted_compact_ns.sort_unstable();
        println!(
            "M668 key benchmark: median baseline/compact={median_ratio:.4}; baseline median={} ns/100k; compact median={} ns/100k; key inline sizes={}/{} bytes",
            (sorted_legacy_ns[14] + sorted_legacy_ns[15]) / 2,
            (sorted_compact_ns[14] + sorted_compact_ns[15]) / 2,
            std::mem::size_of::<StateKey>(),
            std::mem::size_of::<CompactStateKeyPrototype>(),
        );
        assert_eq!(legacy_ns.len(), 30);
        assert_eq!(compact_ns.len(), 30);
    }

    #[test]
    fn full_exact_solver_compact_key_parity_and_timing_probe() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let states = full_solver_fixture_states();
        assert_eq!(states.len(), 16);
        assert!(states.iter().all(|state| {
            state.bag.is_empty() && state.racks[0].len() == 4 && state.racks[1].len() == 4
        }));

        let solve_legacy = |state: &GameSnapshot| {
            solve_exact_with_key(state, 0, 77, &trie, 8, 0, 0, state_key).unwrap()
        };
        let solve_compact = |state: &GameSnapshot| {
            solve_exact_with_key(
                state,
                0,
                77,
                &trie,
                8,
                0,
                0,
                CompactStateKeyPrototype::from_snapshot,
            )
            .unwrap()
        };
        let same_result = |left: &EndgameSolveResult, right: &EndgameSolveResult| {
            left.score_diff == right.score_diff
                && left.is_pass == right.is_pass
                && left.nodes == right.nodes
                && left
                    .best_play
                    .as_ref()
                    .map(|play| (&play.placements, play.horizontal, play.score))
                    == right
                        .best_play
                        .as_ref()
                        .map(|play| (&play.placements, play.horizontal, play.score))
        };

        let mut legacy_map = HashMap::new();
        let mut compact_map = HashMap::new();
        for (index, state) in states.iter().enumerate() {
            legacy_map.insert(state_key(state, 0, 77), index);
            compact_map.insert(CompactStateKeyPrototype::from_snapshot(state, 0, 77), index);
        }
        assert_eq!(legacy_map.len(), compact_map.len());

        let probe_started = Instant::now();
        let mut legacy_samples = vec![Vec::<u128>::new(); states.len()];
        let mut compact_samples = vec![Vec::<u128>::new(); states.len()];
        for (index, state) in states.iter().enumerate() {
            for _ in 0..5 {
                let baseline = solve_legacy(state);
                let candidate = solve_compact(state);
                assert!(
                    same_result(&baseline, &candidate),
                    "exact parity failed for fixture {index}"
                );
            }
        }
        for repetition in 0..5 {
            for (index, state) in states.iter().enumerate() {
                let (legacy, compact) = if repetition % 2 == 0 {
                    let started = Instant::now();
                    let legacy = solve_legacy(state);
                    let legacy_elapsed = started.elapsed().as_nanos();
                    let started = Instant::now();
                    let compact = solve_compact(state);
                    let compact_elapsed = started.elapsed().as_nanos();
                    ((legacy, legacy_elapsed), (compact, compact_elapsed))
                } else {
                    let started = Instant::now();
                    let compact = solve_compact(state);
                    let compact_elapsed = started.elapsed().as_nanos();
                    let started = Instant::now();
                    let legacy = solve_legacy(state);
                    let legacy_elapsed = started.elapsed().as_nanos();
                    ((legacy, legacy_elapsed), (compact, compact_elapsed))
                };
                assert!(
                    same_result(&legacy.0, &compact.0),
                    "exact parity failed for fixture {index}"
                );
                legacy_samples[index].push(legacy.1);
                compact_samples[index].push(compact.1);
            }
        }
        assert!(
            probe_started.elapsed() < Duration::from_secs(600),
            "M668 full-search probe cap exceeded"
        );

        let mut paired_ratios = Vec::with_capacity(80);
        let mut fixture_medians = Vec::with_capacity(states.len());
        for index in 0..states.len() {
            let ratios: Vec<f64> = legacy_samples[index]
                .iter()
                .zip(&compact_samples[index])
                .map(|(legacy, compact)| *legacy as f64 / *compact as f64)
                .collect();
            let mut sorted_ratios = ratios.clone();
            sorted_ratios.sort_by(f64::total_cmp);
            let fixture_median = sorted_ratios[2];
            paired_ratios.extend(ratios);
            fixture_medians.push(fixture_median);
        }
        paired_ratios.sort_by(f64::total_cmp);
        let median_ratio = (paired_ratios[39] + paired_ratios[40]) / 2.0;
        let no_fixture_over_20pct_slowdown =
            fixture_medians.iter().all(|ratio| *ratio >= 1.0 / 1.2);
        let runtime_gate_passed = median_ratio >= 1.10 && no_fixture_over_20pct_slowdown;
        println!(
            "M668 full solver: median paired baseline/compact={median_ratio:.4}; fixtures={}; paired solves=80; elapsed={:.3}s; fixture medians={:?}; median_gate_passed={}; no_fixture_over_20pct_slowdown={}; runtime_gate_passed={}",
            states.len(),
            probe_started.elapsed().as_secs_f64(),
            fixture_medians,
            median_ratio >= 1.10,
            no_fixture_over_20pct_slowdown,
            runtime_gate_passed,
        );
    }

    #[test]
    fn peg_tt_state_key_includes_remaining_bag_tiles() {
        let empty_bag = snapshot();
        let mut one_tile_bag = clone_for_search(&empty_bag);
        one_tile_bag.bag.push(Tile::from_token("A").unwrap());
        assert_ne!(state_key(&empty_bag, 0, 1), state_key(&one_tile_bag, 0, 1));
    }

    fn oracle_value(snap: &GameSnapshot, root: usize, trie: &Trie) -> i32 {
        if snap.over {
            return utility(snap, root);
        }
        let actions = legal_actions(snap, trie);
        let mut best = if snap.turn == root {
            i32::MIN
        } else {
            i32::MAX
        };
        for action in &actions {
            let mut child = clone_for_search(snap);
            match action {
                Action::Pass => {
                    assert!(apply_pass(&mut child).is_ok());
                }
                Action::Play(play) => {
                    assert!(crate::game::apply_play(
                        &mut child,
                        play.placements.clone(),
                        play.horizontal,
                        trie
                    )
                    .is_ok());
                }
            }
            let value = oracle_value(&child, root, trie);
            if snap.turn == root {
                best = best.max(value);
            } else {
                best = best.min(value);
            }
        }
        best
    }

    #[test]
    fn bounded_outcome_solver_proves_win_draw_loss_pass_and_keeps_fallback() {
        let mut winning = snapshot();
        winning.board = [0; CELLS];
        winning.board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        let mut filled = 0usize;
        for cell in 0..CELLS {
            let row = cell / 15;
            let col = cell % 15;
            if (row, col) == (7, 7) || (row, col) == (6, 8)
                || (row, col) == (7, 8) || (row, col) == (8, 8)
            {
                continue;
            }
            if filled == 97 {
                break;
            }
            let token = if filled < 2 { "z" } else { "Z" };
            winning.board[cell] = Tile::from_token(token).unwrap().to_board_cell();
            filled += 1;
        }
        winning.racks = [
            vec![Tile::from_token("A").unwrap()],
            vec![Tile::from_token("E").unwrap()],
        ];
        winning.scores = [0, 0];
        let win_trie = test_trie(&["A", "AA"]);
        let exact = oracle_value(&winning, 0, &win_trie);
        let (proved, complete, _) = solve_outcome_bounded(
            &winning, 0, 77, &win_trie, 10, Duration::from_secs(2),
        ).unwrap();
        assert!(complete);
        assert_eq!(proved.category, Some(1));
        assert!(!proved.is_pass);
        let mut child = clone_for_search(&winning);
        apply_action(&mut child, &Action::Play(proved.best_play.unwrap()), &win_trie).unwrap();
        assert!(child.over);
        assert_eq!(utility(&child, 0), exact);
        assert!(exact > 0);

        let pass_trie = test_trie(&[]);
        for (lead, category) in [(1, 1), (0, 0), (-1, -1)] {
            let mut state = snapshot();
            state.scores = [lead, 0];
            state.consecutive_zeros = 5;
            let (result, complete, _) = solve_outcome_bounded(
                &state, 0, 77, &pass_trie, 10, Duration::from_secs(2),
            ).unwrap();
            assert!(complete);
            assert_eq!(result.category, Some(category));
            assert!(result.is_pass);
            let mut terminal = clone_for_search(&state);
            apply_action(&mut terminal, &Action::Pass, &pass_trie).unwrap();
            assert_eq!(utility(&terminal, 0).signum() as i8, category);
        }

        let (incomplete, complete, _) = solve_outcome_bounded(
            &winning, 0, 77, &win_trie, 10, Duration::ZERO,
        ).unwrap();
        assert!(!complete);
        assert_eq!(incomplete.category, None);
        let fallback = incomplete.best_play.map(Action::Play).unwrap_or(Action::Pass);
        let mut fallback_child = clone_for_search(&winning);
        apply_action(&mut fallback_child, &fallback, &win_trie).unwrap();
    }

    #[test]
    fn bounded_outcome_category_matches_exact_oracle_on_recursive_endgame() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = oracle_value(&state, state.turn, &trie);
        let (result, complete, _) = solve_outcome_bounded(
            &state, state.turn, 91, &trie, 10, Duration::from_secs(2),
        ).unwrap();
        let expected = if exact > 0 { 1 } else if exact == 0 { 0 } else { -1 };
        assert!(complete);
        assert_eq!(result.category, Some(expected));
        let action = match result.best_play {
            Some(play) => Action::Play(play),
            None => Action::Pass,
        };
        let mut child = clone_for_search(&state);
        apply_action(&mut child, &action, &trie).unwrap();

        for root in 0..=1 {
            let exact_value = oracle_value(&state, root, &trie);
            let (category, _, complete, _) = prove_outcome_value_bounded(
                &state, root, 91, &trie, 10, Duration::from_secs(2),
            ).unwrap();
            let expected = if exact_value > 0 { 1 } else if exact_value == 0 { 0 } else { -1 };
            assert!(complete);
            assert_eq!(category, Some(expected));
        }
        let (unknown, _, complete, _) = prove_outcome_value_bounded(
            &state, state.turn, 91, &trie, 10, Duration::ZERO,
        ).unwrap();
        assert!(!complete);
        assert_eq!(unknown, None);
    }

    #[test]
    fn dfpn_outcome_root_matches_exhaustive_and_keeps_timeout_fallback() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = oracle_value(&state, state.turn, &trie);
        let expected = if exact > 0 { 1 } else if exact == 0 { 0 } else { -1 };
        let (result, complete, _, stats) = solve_outcome_dfpn_bounded(
            &state,
            state.turn,
            91,
            &trie,
            10,
            Duration::from_secs(2),
            100_000,
        )
        .unwrap();
        assert!(complete);
        assert_eq!(result.category, Some(expected));
        assert!(stats.nodes > 0);
        let action = result.best_play.map(Action::Play).unwrap_or(Action::Pass);
        let mut child = clone_for_search(&state);
        apply_action(&mut child, &action, &trie).unwrap();

        let (incomplete, complete, _, _) = solve_outcome_dfpn_bounded(
            &state, state.turn, 91, &trie, 10, Duration::ZERO, 100_000,
        )
        .unwrap();
        assert!(!complete);
        assert_eq!(incomplete.category, None);
        let fallback = incomplete.best_play.map(Action::Play).unwrap_or(Action::Pass);
        let mut fallback_child = clone_for_search(&state);
        apply_action(&mut fallback_child, &fallback, &trie).unwrap();
    }

    #[test]
    fn classifies_and_probes_only_proven_bounds() {
        assert_eq!(classify_bound(7, 1, 7), BoundKind::Lower);
        assert_eq!(classify_bound(-2, 1, 7), BoundKind::Upper);
        assert_eq!(classify_bound(4, 1, 7), BoundKind::Exact);

        let mut alpha = 1;
        let mut beta = 7;
        assert_eq!(
            probe_entry(
                TranspositionEntry {
                    value: 7,
                    bound: BoundKind::Lower
                },
                &mut alpha,
                &mut beta
            ),
            Some(7)
        );
        let mut alpha = 1;
        let mut beta = 7;
        assert_eq!(
            probe_entry(
                TranspositionEntry {
                    value: -2,
                    bound: BoundKind::Upper
                },
                &mut alpha,
                &mut beta
            ),
            Some(-2)
        );
        let mut alpha = 1;
        let mut beta = 7;
        assert_eq!(
            probe_entry(
                TranspositionEntry {
                    value: 3,
                    bound: BoundKind::Lower
                },
                &mut alpha,
                &mut beta
            ),
            None
        );
        assert_eq!((alpha, beta), (3, 7));
        let mut alpha = 1;
        let mut beta = 7;
        assert_eq!(
            probe_entry(
                TranspositionEntry {
                    value: 5,
                    bound: BoundKind::Upper
                },
                &mut alpha,
                &mut beta
            ),
            None
        );
        assert_eq!((alpha, beta), (1, 5));
    }

    #[test]
    fn narrow_window_upper_bound_does_not_poison_later_full_window_search() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let lex_generation = 17;
        let mut memo = HashMap::new();
        let mut history = HashMap::new();
        let mut nodes = 0;
        let narrow = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            0,
            1000,
            1001,
            &mut nodes,
        ).unwrap();
        let key = super::state_key(&state, 0, lex_generation);
        assert_eq!(memo[&key].bound, BoundKind::Upper);
        let cached_search = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            0,
            -1_000_000_000,
            1_000_000_000,
            &mut nodes,
        ).unwrap();
        let oracle = oracle_value(&state, 0, &trie);
        assert!(narrow <= 1000);
        assert_eq!(cached_search, oracle);

        let mut memo = HashMap::new();
        let mut history = HashMap::new();
        let mut nodes = 0;
        let narrow = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            0,
            -1001,
            -1000,
            &mut nodes,
        ).unwrap();
        assert_eq!(memo[&key].bound, BoundKind::Lower);
        let cached_search = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            0,
            -1_000_000_000,
            1_000_000_000,
            &mut nodes,
        ).unwrap();
        assert!(narrow >= -1000);
        assert_eq!(cached_search, oracle);

        let result = solve_exact(&state, 0, lex_generation, &trie, 6, 0, 0).unwrap();
        assert_eq!(result.score_diff, oracle);
    }

    #[test]
    fn exact_root_minimizes_when_requested_perspective_is_not_to_move() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        assert_ne!(state.turn, 1);
        let expected = oracle_value(&state, 1, &trie);
        let result = solve_exact(&state, 1, 17, &trie, 6, 0, 0).unwrap();
        assert_eq!(result.score_diff, expected);
        let (bounded, complete, _) =
            solve_exact_bounded(&state, 1, 17, &trie, 6, Duration::from_secs(30), false, 0)
                .unwrap();
        assert!(complete);
        assert_eq!(bounded.score_diff, expected);
        let (pvs_bounded, pvs_complete, _) =
            solve_exact_bounded(&state, 1, 17, &trie, 6, Duration::from_secs(30), true, 13)
                .unwrap();
        assert!(pvs_complete);
        assert_eq!(pvs_bounded.score_diff, expected);

        let (mtdf_bounded, mtdf_complete, _, _) = solve_exact_bounded_diagnostic(
            &state,
            1,
            17,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            14,
            0,
            false,
            false,
        )
        .unwrap();
        assert!(mtdf_complete);
        assert_eq!(mtdf_bounded.score_diff, expected);
        let selected = if mtdf_bounded.is_pass {
            Action::Pass
        } else {
            Action::Play(mtdf_bounded.best_play.clone().unwrap())
        };
        let mut selected_child = clone_for_search(&state);
        apply_action(&mut selected_child, &selected, &trie).unwrap();
        assert_eq!(oracle_value(&selected_child, 1, &trie), expected);
    }

    #[test]
    fn mtdf_matches_oracle_for_maximizing_and_forced_terminal_root() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let expected = oracle_value(&state, 0, &trie);
        let (result, complete, _, stats) = solve_exact_bounded_diagnostic(
            &state,
            0,
            31,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            14,
            0,
            false,
            false,
        )
        .unwrap();
        assert!(complete);
        assert!(stats.mtdf_passes > 0);
        assert_eq!(result.score_diff, expected);
        let selected = if result.is_pass {
            Action::Pass
        } else {
            Action::Play(result.best_play.clone().unwrap())
        };
        let mut selected_child = clone_for_search(&state);
        apply_action(&mut selected_child, &selected, &trie).unwrap();
        assert_eq!(oracle_value(&selected_child, 0, &trie), expected);

        let no_play_trie = test_trie(&["AT"]);
        let mut forced_pass = snapshot();
        forced_pass.racks = [
            vec![
                Tile::from_token("B").unwrap(),
                Tile::from_token("B").unwrap(),
            ],
            vec![
                Tile::from_token("C").unwrap(),
                Tile::from_token("C").unwrap(),
            ],
        ];
        let terminal_expected = oracle_value(&forced_pass, 0, &no_play_trie);
        let (terminal_result, terminal_complete, _, _) = solve_exact_bounded_diagnostic(
            &forced_pass,
            0,
            37,
            &no_play_trie,
            6,
            Duration::from_secs(30),
            false,
            14,
            0,
            false,
            false,
        )
        .unwrap();
        assert!(terminal_complete);
        assert!(terminal_result.is_pass);
        assert_eq!(terminal_result.score_diff, terminal_expected);
    }

    #[test]
    fn streaming_exact_matches_oracle_and_generator_order_controls() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let expected = oracle_value(&state, 0, &trie);

        let baseline = solve_exact_bounded_diagnostic(
            &state,
            0,
            23,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            0,
            0,
            false,
            false,
        )
        .unwrap();
        let materialized_generator_order = solve_exact_bounded_diagnostic(
            &state,
            0,
            23,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            0,
            4,
            false,
            false,
        )
        .unwrap();
        let streaming_generator_order = solve_exact_bounded_diagnostic(
            &state,
            0,
            23,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            0,
            4,
            true,
            false,
        )
        .unwrap();
        let tt_action_ordering = solve_exact_bounded_diagnostic(
            &state,
            0,
            23,
            &trie,
            6,
            Duration::from_secs(30),
            false,
            0,
            0,
            false,
            true,
        )
        .unwrap();

        for (result, complete, _, _) in [
            &baseline,
            &materialized_generator_order,
            &streaming_generator_order,
            &tt_action_ordering,
        ] {
            assert!(complete);
            assert_eq!(result.score_diff, expected);
            let selected = if result.is_pass {
                Action::Pass
            } else {
                Action::Play(
                    result
                        .best_play
                        .clone()
                        .expect("non-pass result has a play"),
                )
            };
            assert!(legal_actions(&state, &trie)
                .iter()
                .any(|action| match (action, &selected) {
                    (Action::Pass, Action::Pass) => true,
                    (Action::Play(a), Action::Play(b)) =>
                        a.placements == b.placements && a.horizontal == b.horizontal,
                    _ => false,
                }));
        }
    }

    #[test]
    fn streaming_movegen_matches_complete_play_identity_and_order() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let rack = super::rack_counts(&state.racks[state.turn]);
        let masks = pack_cross_masks(&state.board, &trie);
        let full = generate_plays_all(&state.board, &rack, &masks, &trie).plays;
        let mut streamed = Vec::new();
        let result =
            generate_plays_all_streaming(&state.board, &rack, &masks, &trie, None, |play| {
                streamed.push((play.placements.clone(), play.horizontal));
                false
            });
        assert!(result.generation_complete);
        assert!(!result.deadline_interrupted);
        assert_eq!(result.generated, full.len());
        assert_eq!(
            streamed,
            full.into_iter()
                .map(|play| (play.placements, play.horizontal))
                .collect::<Vec<_>>(),
        );

        let mut stopped_after_one = 0usize;
        let stopped =
            generate_plays_all_streaming(&state.board, &rack, &masks, &trie, None, |_| {
                stopped_after_one += 1;
                true
            });
        assert_eq!(stopped_after_one, 1);
        assert_eq!(stopped.generated, 1);
        assert!(!stopped.generation_complete);
        assert!(!stopped.deadline_interrupted);
    }

    #[test]
    fn cutoff_history_reorders_actions_without_changing_exact_value() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let mut actions = legal_actions(&state, &trie);
        let initial_keys: Vec<_> = actions
            .iter()
            .map(|action| history_key(action, state.turn))
            .collect();
        order_actions(&mut actions, state.turn, &HashMap::new());
        assert_eq!(
            actions
                .iter()
                .map(|action| history_key(action, state.turn))
                .collect::<Vec<_>>(),
            initial_keys
        );
        let favored = initial_keys.iter().find_map(Clone::clone).unwrap();
        let history: HashMap<HistoryKey, u64> = [(favored.clone(), 100)].into_iter().collect();
        order_actions(&mut actions, state.turn, &history);
        assert_eq!(history_key(&actions[0], state.turn), Some(favored));

        let mut memo = HashMap::new();
        let mut cutoff_history = HashMap::new();
        let mut nodes = 0;
        let _ = alphabeta(
            &state,
            0,
            17,
            &trie,
            &mut memo,
            &mut cutoff_history,
            0,
            1000,
            1001,
            &mut nodes,
        );
        assert!(cutoff_history.values().any(|&score| score > 0));

        let expected = oracle_value(&state, 0, &trie);
        let mut fresh_memo = HashMap::new();
        let mut fresh_history = HashMap::new();
        let mut fresh_nodes = 0;
        let actual = alphabeta(
            &state,
            0,
            17,
            &trie,
            &mut fresh_memo,
            &mut fresh_history,
            0,
            -1_000_000_000,
            1_000_000_000,
            &mut fresh_nodes,
        ).unwrap();
        assert_eq!(actual, expected);
    }

    #[test]
    fn peg_horizon_search_matches_exact_when_horizon_is_beyond_terminal() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = solve_exact(&state, 0, 19, &trie, 6, 0, 0).unwrap();
        let mut stats = Peg1ContinuationStats::default();
        let bounded = bounded_peg_alphabeta(
            &state,
            0,
            &trie,
            64,
            i32::MIN / 2,
            i32::MAX / 2,
            Instant::now() + Duration::from_secs(30),
            &mut stats,
        )
        .unwrap();
        assert_eq!(bounded, exact.score_diff);
        assert!(stats.terminal_leaves > 0);
    }

    #[test]
    fn iterative_tt_matches_fixed_depth_alpha_beta_and_reports_completed_depth() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let mut baseline_stats = Peg1ContinuationStats::default();
        let baseline = bounded_peg_alphabeta(
            &state,
            0,
            &trie,
            3,
            i32::MIN / 2,
            i32::MAX / 2,
            Instant::now() + Duration::from_secs(30),
            &mut baseline_stats,
        )
        .unwrap();
        let original = clone_for_search(&state);
        let mut table = HashMap::new();
        let mut tt_stats = Peg1ContinuationStats::default();
        let actual = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut table,
            0,
            false,
            false,
            false,
            &mut tt_stats,
        )
        .unwrap();
        assert_eq!(actual, baseline);
        assert_eq!(tt_stats.completed_depth, 3);
        assert!(tt_stats.tt_probes > 0);

        let mut shared_table = Peg1TranspositionTable::default();
        let first_world = shared_table.begin_world();
        let mut first_world_stats = Peg1ContinuationStats::default();
        let shared_first = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut shared_table.entries,
            first_world,
            false,
            false,
            false,
            &mut first_world_stats,
        )
        .unwrap();
        let second_world = shared_table.begin_world();
        let mut second_world_stats = Peg1ContinuationStats::default();
        let shared_second = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut shared_table.entries,
            second_world,
            false,
            false,
            false,
            &mut second_world_stats,
        )
        .unwrap();
        assert_eq!(shared_first, baseline);
        assert_eq!(shared_second, baseline);
        assert!(second_world_stats.tt_cross_world_hits > 0);

        let mut lmr_table = HashMap::new();
        let mut lmr_stats = Peg1ContinuationStats::default();
        let _lmr = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut lmr_table,
            0,
            true,
            false,
            false,
            &mut lmr_stats,
        )
        .unwrap();
        assert_eq!(lmr_stats.completed_depth, 3);
        assert!(lmr_stats.lmr_reductions > 0);
        let mut aspiration_table = HashMap::new();
        let mut aspiration_stats = Peg1ContinuationStats::default();
        let aspiration = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut aspiration_table,
            0,
            false,
            true,
            false,
            &mut aspiration_stats,
        )
        .unwrap();
        assert_eq!(aspiration, baseline);
        assert_eq!(aspiration_stats.completed_depth, 3);
        assert_eq!(
            aspiration_stats.aspiration_fail_low + aspiration_stats.aspiration_fail_high,
            aspiration_stats.aspiration_researches,
        );
        let mut pvs_table = HashMap::new();
        let mut pvs_stats = Peg1ContinuationStats::default();
        let pvs_value = bounded_peg_iterative_tt(
            &state,
            0,
            &trie,
            3,
            Instant::now() + Duration::from_secs(30),
            &mut pvs_table,
            0,
            false,
            false,
            true,
            &mut pvs_stats,
        )
        .unwrap();
        assert_eq!(pvs_value, baseline);
        assert!(pvs_stats.pvs_scouts > 0);
        assert!(pvs_stats.pvs_researches <= pvs_stats.pvs_scouts);
        assert_eq!(state.board, original.board);
        assert_eq!(state.racks, original.racks);
        assert_eq!(state.scores, original.scores);
    }

    #[test]
    fn peg1_duplicate_draw_aggregation_preserves_exact_candidate_values() {
        Python::initialize();
        let trie = test_trie(&["AT", "TA", "AS", "SA", "AR", "RA", "RE", "ER", "RS", "SR"]);
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        let mut filler = 0usize;
        for cell in 0..CELLS {
            if cell == 7 * 15 + 7 || filler == 94 {
                continue;
            }
            let token = if filler == 0 { "a" } else { "A" };
            board[cell] = Tile::from_token(token).unwrap().to_board_cell();
            filler += 1;
        }
        assert_eq!(filler, 94);
        let rack = [
            Tile::from_token("T").unwrap(),
            Tile::from_token("S").unwrap(),
        ];
        let mut rack_counts = [0i32; 27];
        for tile in rack {
            rack_counts[tile.letter_idx as usize] += 1;
        }
        let cross_masks = pack_cross_masks(&board, &trie);
        let candidates: Vec<_> = generate_plays_all(&board, &rack_counts, &cross_masks, &trie)
            .plays
            .into_iter()
            .filter(|candidate| candidate.main_word == "AT" || candidate.main_word == "AS")
            .take(2)
            .collect();
        assert_eq!(
            candidates.len(),
            2,
            "fixture must have two legal root candidates"
        );
        for unseen in [
            vec![("R".to_string(), 2), ("?".to_string(), 1)],
            vec![
                ("R".to_string(), 1),
                ("E".to_string(), 1),
                ("?".to_string(), 1),
            ],
        ] {
            let mut physical_values = Vec::new();
            for candidate in &candidates {
                let physical = Python::attach(|py| {
                    evaluate_peg1_candidate_iterative_tt(
                        py,
                        &board,
                        &rack_counts,
                        &unseen,
                        2,
                        candidate,
                        4.0,
                        ENDGAME_DOUBLE,
                        0,
                        &trie,
                        Instant::now() + Duration::from_secs(20),
                        &mut Peg1TranspositionTable::default(),
                        false,
                        false,
                        false,
                        false,
                        false,
                        &mut Peg1ContinuationStats::default(),
                    )
                })
                .expect("physical-instance evaluator should finish the tiny fixture");
                physical_values.push(physical);
                let grouped = Python::attach(|py| {
                    evaluate_peg1_candidate_iterative_tt(
                        py,
                        &board,
                        &rack_counts,
                        &unseen,
                        2,
                        candidate,
                        4.0,
                        ENDGAME_DOUBLE,
                        0,
                        &trie,
                        Instant::now() + Duration::from_secs(20),
                        &mut Peg1TranspositionTable::default(),
                        false,
                        true,
                        false,
                        false,
                        false,
                        &mut Peg1ContinuationStats::default(),
                    )
                })
                .expect("grouped evaluator should finish the tiny fixture");
                assert!((physical - grouped).abs() < 1e-12);
            }
            let mut round_robin_stats = Peg1ContinuationStats::default();
            let (round_robin, completed_depth) = Python::attach(|py| {
                evaluate_peg1_candidates_round_robin(
                    py,
                    &board,
                    &rack_counts,
                    &unseen,
                    2,
                    &candidates,
                    4.0,
                    ENDGAME_DOUBLE,
                    0,
                    &trie,
                    Instant::now() + Duration::from_secs(20),
                    3,
                    false,
                    &mut round_robin_stats,
                )
            })
            .expect("round-robin evaluator should complete all tiny fixture horizons");
            assert_eq!(completed_depth, 3);
            assert_eq!(round_robin_stats.worlds_completed, 6);
            for (expected, actual) in physical_values.iter().zip(round_robin) {
                assert!((expected - actual).abs() < 1e-12);
            }
            let mut grouped_round_robin_stats = Peg1ContinuationStats::default();
            let (grouped_round_robin, grouped_depth) = Python::attach(|py| {
                evaluate_peg1_candidates_round_robin(
                    py,
                    &board,
                    &rack_counts,
                    &unseen,
                    2,
                    &candidates,
                    4.0,
                    ENDGAME_DOUBLE,
                    0,
                    &trie,
                    Instant::now() + Duration::from_secs(20),
                    3,
                    true,
                    &mut grouped_round_robin_stats,
                )
            })
            .expect("grouped round-robin evaluator should complete the tiny fixture");
            assert_eq!(grouped_depth, 3);
            assert_eq!(grouped_round_robin_stats.worlds_completed, 6);
            for (expected, actual) in physical_values.iter().zip(grouped_round_robin) {
                assert!((expected - actual).abs() < 1e-12);
            }
            let mut depth_one_stats = Peg1ContinuationStats::default();
            let (depth_one, depth_one_completed) = Python::attach(|py| {
                evaluate_peg1_candidates_round_robin(
                    py,
                    &board,
                    &rack_counts,
                    &unseen,
                    2,
                    &candidates,
                    4.0,
                    ENDGAME_DOUBLE,
                    0,
                    &trie,
                    Instant::now() + Duration::from_secs(20),
                    1,
                    false,
                    &mut depth_one_stats,
                )
            })
            .expect("common depth-one fixture should complete");
            let mut interrupted_stats = Peg1ContinuationStats::default();
            let (interrupted, interrupted_completed) = Python::attach(|py| {
                evaluate_peg1_candidates_round_robin_until(
                    py,
                    &board,
                    &rack_counts,
                    &unseen,
                    2,
                    &candidates,
                    4.0,
                    ENDGAME_DOUBLE,
                    0,
                    &trie,
                    Instant::now() + Duration::from_secs(20),
                    3,
                    false,
                    Some(2),
                    &mut interrupted_stats,
                )
            })
            .expect("interruption after a common horizon should preserve that vector");
            assert_eq!(depth_one_completed, 1);
            assert_eq!(interrupted_completed, 1);
            assert_eq!(depth_one, interrupted);
        }
    }

    #[test]
    fn bounded_peg_diagnostic_returns_only_a_completed_action_value() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let action = legal_actions(&state, &trie)
            .into_iter()
            .find_map(|action| match action {
                Action::Play(play) => Some(play),
                Action::Pass => None,
            })
            .unwrap();
        let key = (action.horizontal, action.placements.clone());
        let result = evaluate_bounded_peg_actions(
            &state,
            &[key.clone()],
            Duration::from_secs(30),
            false,
            &trie,
        );
        assert_eq!(result.len(), 1);
        assert!(result[0].0);
        assert_eq!(result[0].1, key.0);
        assert_eq!(result[0].2, key.1);
        assert!(result[0].3.is_some());
        assert_eq!(result[0].4, 3);
        assert!(result[0].6 > 0.0);
        let salvage =
            evaluate_bounded_peg_actions(&state, &[key], Duration::from_secs(30), true, &trie);
        assert_eq!(salvage[0].3, result[0].3);
        assert_eq!(salvage[0].4, 3);
    }

    #[test]
    fn shared_root_alpha_beta_matches_independent_candidate_searches() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let mut candidates: Vec<_> = legal_actions(&state, &trie)
            .into_iter()
            .filter_map(|action| match action {
                Action::Play(play) => Some((play.horizontal, play.placements)),
                Action::Pass => None,
            })
            .take(4)
            .collect();
        candidates.push((false, Vec::new()));
        let (valid, selected, root_value, depth, nodes, elapsed_ms) =
            evaluate_bounded_peg_root_candidates(
                &state,
                &candidates,
                Duration::from_secs(30),
                4,
                &trie,
            );
        assert!(valid.iter().all(|x| *x));
        assert_eq!(depth, 4);
        assert!(nodes > 0);
        assert!(elapsed_ms > 0.0);
        let mut independent = Vec::new();
        let all_actions = legal_actions(&state, &trie);
        for (index, (horizontal, placements)) in candidates.iter().enumerate() {
            let mut child = clone_for_search(&state);
            let action = all_actions
                .iter()
                .find(|action| match action {
                    Action::Play(play)
                        if play.horizontal == *horizontal && play.placements == *placements =>
                    {
                        true
                    }
                    Action::Pass if !*horizontal && placements.is_empty() => true,
                    _ => false,
                })
                .unwrap()
                .clone();
            apply_action(&mut child, &action, &trie).unwrap();
            let mut table = HashMap::new();
            let mut stats = Peg1ContinuationStats::default();
            let value = if child.over {
                utility(&child, state.turn)
            } else {
                bounded_peg_iterative_tt(
                    &child,
                    state.turn,
                    &trie,
                    3,
                    Instant::now() + Duration::from_secs(30),
                    &mut table,
                    0,
                    false,
                    false,
                    false,
                    &mut stats,
                )
                .unwrap()
            };
            independent.push((value, index));
        }
        let (expected_value, expected_index) = independent
            .into_iter()
            .max_by_key(|(value, index)| (*value, Reverse(*index)))
            .unwrap();
        assert_eq!(root_value, Some(expected_value));
        assert_eq!(selected, Some(candidates[expected_index].clone()));
        let (fallback_valid, fallback_action, fallback_value, fallback_depth, _, _) =
            evaluate_bounded_peg_root_candidates(&state, &candidates, Duration::ZERO, 4, &trie);
        assert!(fallback_valid.iter().all(|x| *x));
        assert_eq!(fallback_action, Some(candidates[0].clone()));
        assert_eq!(fallback_value, None);
        assert_eq!(fallback_depth, 0);

        for expected_depth in 1..=4 {
            let (screen_valid, screen_action, screen_value, screen_depth, screen_nodes, _) =
                evaluate_bounded_peg_root_candidates_broad_screen(
                    &state,
                    &candidates,
                    Duration::from_secs(30),
                    expected_depth,
                    candidates.len(),
                    &trie,
                );
            assert!(screen_valid.iter().all(|x| *x));
            assert_eq!(screen_depth, expected_depth);
            assert!(screen_nodes > 0);

            let (parallel_valid, parallel_action, parallel_value, parallel_depth, parallel_nodes, _) =
                evaluate_bounded_peg_root_candidates_parallel_broad_screen(
                    &state,
                    &candidates,
                    Duration::from_secs(30),
                    expected_depth,
                    candidates.len(),
                    4,
                    &trie,
                );
            assert!(parallel_valid.iter().all(|x| *x));
            assert_eq!(parallel_depth, screen_depth);
            assert!(parallel_nodes > 0);
            assert_eq!(parallel_action, screen_action);
            assert_eq!(parallel_value, screen_value);
        }

        let (interrupted_valid, interrupted_action, interrupted_value, interrupted_depth, _, _) =
            evaluate_bounded_peg_root_candidates_parallel_broad_screen_impl(
                &state,
                &candidates,
                Duration::from_secs(30),
                4,
                candidates.len(),
                4,
                Some(1),
                &trie,
            );
        assert!(interrupted_valid.iter().all(|x| *x));
        assert_eq!(interrupted_depth, 1);
        assert!(candidates.contains(&interrupted_action.unwrap()));
        assert!(interrupted_value.is_some());

        let (depth_one_valid, depth_one_action, depth_one_value, depth_one_depth, _, _) =
            evaluate_bounded_peg_root_candidates_broad_screen(
                &state,
                &candidates,
                Duration::from_secs(30),
                1,
                2,
                &trie,
            );
        let (interrupted_valid, interrupted_action, interrupted_value, interrupted_depth, _, _) =
            evaluate_bounded_peg_root_candidates_stop_after_depth(
                &state,
                &candidates,
                Duration::from_secs(30),
                4,
                2,
                1,
                &trie,
            );
        assert!(depth_one_valid.iter().all(|x| *x));
        assert!(interrupted_valid.iter().all(|x| *x));
        assert_eq!(depth_one_depth, 1);
        assert_eq!(interrupted_depth, 1);
        assert_eq!(depth_one_action, interrupted_action);
        assert_eq!(depth_one_value, interrupted_value);

        let protected_keys = candidates.iter().take(1).cloned().collect::<Vec<_>>();
        let (protected_valid, _, _, protected_depth, protected_nodes, _, protected_width) =
            evaluate_bounded_peg_root_candidates_protected_broad_screen(
                &state,
                &candidates,
                &protected_keys,
                Duration::from_secs(30),
                4,
                2,
                &trie,
            );
        assert!(protected_valid.iter().all(|x| *x));
        assert_eq!(protected_depth, 4);
        assert!(protected_nodes > 0);
        assert!((2..=4).contains(&protected_width));

        let (narrow_valid, narrow_action, _, narrow_depth, narrow_nodes, _) =
            evaluate_bounded_peg_root_candidates_broad_screen(
                &state,
                &candidates,
                Duration::from_secs(30),
                4,
                2,
                &trie,
            );
        assert!(narrow_valid.iter().all(|x| *x));
        assert!((1..=4).contains(&narrow_depth));
        assert!(narrow_nodes > 0);
        assert!(candidates.contains(&narrow_action.unwrap()));
    }

    #[test]
    fn protected_screen_keeps_prefix_and_deduplicates_union() {
        let selected = screened_root_indices(
            vec![(0, 1), (1, 10), (2, 9), (3, 8), (4, 7)],
            &[0, 1, 2, 3, 4],
            2,
            &[0, 1],
        );
        assert_eq!(selected, vec![1, 2, 0]);
        assert_eq!(selected.iter().filter(|&&index| index == 1).count(), 1);

        let all_overlap =
            screened_root_indices(vec![(0, 10), (1, 9), (2, 8)], &[0, 1, 2], 2, &[0, 1]);
        assert_eq!(all_overlap, vec![0, 1]);
    }

    #[test]
    fn incomplete_result_prefers_completed_incumbent_and_keeps_safe_fallback() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let actions = legal_actions(&state, &trie);
        let fallback_index = actions
            .iter()
            .enumerate()
            .max_by_key(|(_, action)| action_score(action))
            .map(|(index, _)| index)
            .unwrap();
        let fallback = &actions[fallback_index];
        let incumbent = actions
            .iter()
            .enumerate()
            .find(|(index, _)| *index != fallback_index)
            .map(|(_, action)| action)
            .unwrap();

        let retained = incomplete_root_result(fallback, Some(incumbent), 37, 12);
        assert_eq!(retained.score_diff, 37);
        assert_eq!(
            retained.best_play.as_ref().map(|p| &p.placements),
            match incumbent {
                Action::Play(play) => Some(&play.placements),
                Action::Pass => None,
            }
        );
        let safe = incomplete_root_result(fallback, None, 0, 0);
        assert_eq!(safe.score_diff, 0);
        assert_eq!(
            safe.best_play.as_ref().map(|p| &p.placements),
            match fallback {
                Action::Play(play) => Some(&play.placements),
                Action::Pass => None,
            }
        );
    }

    #[test]
    fn bounded_exact_zero_budget_returns_a_legal_inexact_fallback() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let legal = legal_actions(&state, &trie);
        let (result, complete, elapsed_ms) =
            solve_exact_bounded(&state, 0, 1, &trie, 6, Duration::ZERO, false, 0).unwrap();
        assert!(!complete);
        assert!(elapsed_ms >= 0.0);
        assert!(legal
            .iter()
            .any(|action| match (action, &result.best_play) {
                (Action::Pass, None) => result.is_pass,
                (Action::Play(play), Some(chosen)) => {
                    !result.is_pass
                        && play.horizontal == chosen.horizontal
                        && play.placements == chosen.placements
                }
                _ => false,
            }));
        let (repeat, repeat_complete, _) =
            solve_exact_bounded(&state, 0, 1, &trie, 6, Duration::ZERO, false, 0).unwrap();
        assert!(!repeat_complete);
        assert_eq!(
            result
                .best_play
                .as_ref()
                .map(|p| (&p.placements, p.horizontal)),
            repeat
                .best_play
                .as_ref()
                .map(|p| (&p.placements, p.horizontal)),
        );
    }

    #[test]
    fn bounded_exact_timeout_does_not_memoize_an_incomplete_node() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let action = legal_actions(&state, &trie).into_iter().next().unwrap();
        let mut child = clone_for_search(&state);
        apply_action(&mut child, &action, &trie).unwrap();
        let mut memo = HashMap::new();
        let mut nodes = 0;
        let value = alphabeta_until(
            &child,
            0,
            1,
            &trie,
            &mut memo,
            &mut HashMap::new(),
            i32::MIN / 2,
            i32::MAX / 2,
            &mut nodes,
            Instant::now(),
        ).unwrap();
        assert!(value.is_none());
        assert!(memo.is_empty());
    }

    #[test]
    fn bounded_exact_completion_matches_uncapped_solver() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = solve_exact(&state, 0, 1, &trie, 6, 0, 0).unwrap();
        let (bounded, complete, elapsed_ms) =
            solve_exact_bounded(&state, 0, 1, &trie, 6, Duration::from_secs(30), false, 0).unwrap();
        assert!(complete);
        assert!(elapsed_ms > 0.0);
        assert_eq!(bounded.score_diff, exact.score_diff);
        assert_eq!(bounded.is_pass, exact.is_pass);
        assert_eq!(
            bounded
                .best_play
                .as_ref()
                .map(|p| (&p.placements, p.horizontal)),
            exact
                .best_play
                .as_ref()
                .map(|p| (&p.placements, p.horizontal)),
        );
    }

    // M846's candidate is deliberately test-only: production state keys and
    // callers remain unchanged until a separately gated promotion decision.
    fn m846_transpose_board(board: &[u8; CELLS]) -> [u8; CELLS] {
        let mut out = [0u8; CELLS];
        for row in 0..15 {
            for col in 0..15 {
                out[col * 15 + row] = board[row * 15 + col];
            }
        }
        out
    }

    fn m846_canonical_key(
        snap: &GameSnapshot,
        root_player: usize,
        lex_generation: u64,
    ) -> StateKey {
        let mut key = state_key(snap, root_player, lex_generation);
        let transposed = m846_transpose_board(&key.board);
        if transposed < key.board {
            key.board = transposed;
        }
        key
    }

    fn m846_action_signature(action: &Action, transpose: bool) -> String {
        match action {
            Action::Pass => "PASS".to_string(),
            Action::Play(play) => {
                let mut placements: Vec<_> = play
                    .placements
                    .iter()
                    .map(|&(row, col, letter, blank)| {
                        if transpose {
                            (col, row, letter, blank)
                        } else {
                            (row, col, letter, blank)
                        }
                    })
                    .collect();
                placements.sort_unstable();
                let axis = if play.placements.len() == 1 {
                    "single".to_string()
                } else {
                    let horizontal = if transpose { !play.horizontal } else { play.horizontal };
                    horizontal.to_string()
                };
                format!("P:{}:{axis}:{placements:?}", play.score)
            }
        }
    }

    fn m846_fixture_trie() -> Trie {
        let mut words = Vec::new();
        for length in 2..=15 {
            let base = vec![b'A'; length];
            words.push(String::from_utf8(base.clone()).unwrap());
            for index in 0..length {
                let mut one_t = base.clone();
                one_t[index] = b'T';
                words.push(String::from_utf8(one_t).unwrap());
            }
        }
        let refs: Vec<_> = words.iter().map(String::as_str).collect();
        test_trie(&refs)
    }

    fn m846_fixture(asymmetric: bool, rack_blank: bool) -> GameSnapshot {
        Python::initialize();
        let mut board = [0u8; CELLS];
        // A connected 10x10 word region with four diagonal holes. Every
        // existing row/column segment is in the frozen A/T fixture lexicon.
        for row in 0..10 {
            for col in 0..10 {
                if row == col && row < 4 {
                    continue;
                }
                board[row * 15 + col] = Tile::from_token("A").unwrap().to_board_cell();
            }
        }
        if asymmetric {
            board[0 * 15 + 1] = Tile::from_token("T").unwrap().to_board_cell();
        }
        if !rack_blank {
            board[0 * 15 + 2] = Tile::from_token("a").unwrap().to_board_cell();
            board[2 * 15 + 0] = Tile::from_token("a").unwrap().to_board_cell();
        }
        let racks = if rack_blank {
            [
                vec![Tile::from_token("A").unwrap(), Tile::from_token("?").unwrap()],
                vec![Tile::from_token("A").unwrap(), Tile::from_token("?").unwrap()],
            ]
        } else {
            [
                vec![Tile::from_token("A").unwrap(), Tile::from_token("A").unwrap()],
                vec![Tile::from_token("A").unwrap(), Tile::from_token("A").unwrap()],
            ]
        };
        GameSnapshot {
            endgame_mode: ENDGAME_DOUBLE.to_string(),
            turn: 0,
            scores: [17, -9],
            consecutive_zeros: 0,
            over: false,
            end_reason: None,
            racks,
            bag: Vec::new(),
            board,
            rng_state: Python::attach(|py| py.None()),
        }
    }

    #[test]
    fn m846_main_diagonal_transpose_preserves_rules_and_exact_values() {
        Python::initialize();
        let trie = m846_fixture_trie();
        let fixtures = [
            m846_fixture(false, false),
            m846_fixture(true, false),
            m846_fixture(false, true),
        ];
        let mut total_control_nodes = 0u64;
        let mut total_treatment_nodes = 0u64;
        let mut symmetric_control_nodes = 0u64;
        let mut symmetric_treatment_nodes = 0u64;
        let mut rows = Vec::new();

        for (fixture_index, state) in fixtures.iter().enumerate() {
            eprintln!("M846_PROGRESS fixture={fixture_index} phase=start");
            let transposed = {
                let mut copy = clone_for_search(state);
                copy.board = m846_transpose_board(&state.board);
                copy
            };
            assert_eq!(m846_transpose_board(&transposed.board), state.board);
            for row in 0..15 {
                for col in 0..15 {
                    assert_eq!(
                        crate::score::premium_at(row, col),
                        crate::score::premium_at(col, row),
                        "premium mismatch at ({row},{col})"
                    );
                }
            }

            let mut original_actions: Vec<_> = legal_actions(state, &trie)
                .iter()
                .map(|action| m846_action_signature(action, true))
                .collect();
            let mut transposed_actions: Vec<_> = legal_actions(&transposed, &trie)
                .iter()
                .map(|action| m846_action_signature(action, false))
                .collect();
            original_actions.sort();
            transposed_actions.sort();
            assert_eq!(original_actions, transposed_actions, "fixture {fixture_index}");
            assert_eq!(
                m846_canonical_key(state, 0, 846),
                m846_canonical_key(&transposed, 0, 846),
                "fixture {fixture_index} canonical key"
            );

            let control = solve_exact_with_key(state, 0, 846, &trie, 4, 0, 0, state_key)
                .expect("baseline exact solve");
            let treatment = solve_exact_with_key(
                state,
                0,
                846,
                &trie,
                4,
                0,
                0,
                m846_canonical_key,
            )
            .expect("canonical-key exact solve");
            let transposed_control =
                solve_exact_with_key(&transposed, 0, 846, &trie, 4, 0, 0, state_key)
                    .expect("transposed baseline exact solve");
            let transposed_treatment = solve_exact_with_key(
                &transposed,
                0,
                846,
                &trie,
                4,
                0,
                0,
                m846_canonical_key,
            )
            .expect("transposed canonical-key exact solve");

            assert_eq!(control.score_diff, treatment.score_diff, "fixture {fixture_index}");
            assert_eq!(
                control.score_diff, transposed_control.score_diff,
                "fixture {fixture_index} transpose value"
            );
            assert_eq!(
                transposed_control.score_diff, transposed_treatment.score_diff,
                "fixture {fixture_index} transposed key value"
            );

            total_control_nodes += control.nodes + transposed_control.nodes;
            total_treatment_nodes += treatment.nodes + transposed_treatment.nodes;
            if !state.board.iter().enumerate().any(|(index, cell)| {
                *cell != transposed.board[index]
            }) {
                symmetric_control_nodes += control.nodes + transposed_control.nodes;
                symmetric_treatment_nodes += treatment.nodes + transposed_treatment.nodes;
            }
            rows.push(format!(
                "fixture={fixture_index} value={} control_nodes={}/{} treatment_nodes={}/{} legal_actions={} canonical_pair=true",
                control.score_diff,
                control.nodes,
                transposed_control.nodes,
                treatment.nodes,
                transposed_treatment.nodes,
                original_actions.len()
            ));
            eprintln!("M846_PROGRESS {}", rows.last().unwrap());
        }

        // The symmetric fixtures must expose a real value-cache reuse signal.
        assert!(symmetric_control_nodes > 0);
        let reduction = 1.0
            - symmetric_treatment_nodes as f64 / symmetric_control_nodes as f64;
        println!(
            "M846_RESULT rows={rows:?} total_control_nodes={total_control_nodes} total_treatment_nodes={total_treatment_nodes} symmetric_control_nodes={symmetric_control_nodes} symmetric_treatment_nodes={symmetric_treatment_nodes} symmetric_node_reduction={reduction:.6}"
        );
        assert!(
            reduction >= 0.10,
            "canonical key node reduction {reduction:.3}% is below the frozen 10% gate"
        );

        let metadata = m846_fixture(false, false);
        let canonical = m846_canonical_key(&metadata, 0, 846);
        let mut changed = clone_for_search(&metadata);
        changed.turn = 1;
        assert_ne!(canonical, m846_canonical_key(&changed, 0, 846));
        changed = clone_for_search(&metadata);
        changed.scores[0] += 1;
        assert_ne!(canonical, m846_canonical_key(&changed, 0, 846));
        changed = clone_for_search(&metadata);
        changed.consecutive_zeros = 1;
        assert_ne!(canonical, m846_canonical_key(&changed, 0, 846));
        changed = clone_for_search(&metadata);
        changed.endgame_mode = "transfer".to_string();
        assert_ne!(canonical, m846_canonical_key(&changed, 0, 846));
        assert_ne!(canonical, m846_canonical_key(&metadata, 1, 846));
        assert_ne!(canonical, m846_canonical_key(&metadata, 0, 847));
        changed = clone_for_search(&metadata);
        changed.racks[0].push(Tile::from_token("T").unwrap());
        assert_ne!(canonical, m846_canonical_key(&changed, 0, 846));
    }

    #[test]
    fn m847_opt_in_transpose_solver_matches_exact_baseline() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let baseline = solve_exact(&state, 0, 847, &trie, 6, 0, 0).unwrap();
        let treatment =
            super::solve_exact_main_diagonal_key(&state, 0, 847, &trie, 6, 0, 0).unwrap();
        assert_eq!(baseline.score_diff, treatment.score_diff);
        assert_eq!(baseline.is_pass, treatment.is_pass);
        assert_eq!(
            baseline
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
            treatment
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
        );
    }

    fn m849_terminal_value(snap: &GameSnapshot, root_player: usize, win_loss: bool) -> i32 {
        let spread = utility(snap, root_player);
        if win_loss { spread.signum() } else { spread }
    }

    fn m849_exhaustive_value(
        snap: &GameSnapshot,
        root_player: usize,
        trie: &Trie,
        win_loss: bool,
    ) -> i32 {
        if snap.over {
            return m849_terminal_value(snap, root_player, win_loss);
        }
        let actions = legal_actions(snap, trie);
        let maximizing = snap.turn == root_player;
        let mut best = if maximizing { i32::MIN } else { i32::MAX };
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie).expect("oracle legal action applies");
            let value = m849_exhaustive_value(&child, root_player, trie, win_loss);
            if maximizing {
                best = best.max(value);
            } else {
                best = best.min(value);
            }
        }
        best
    }

    fn m849_exhaustive_root_choice(
        snap: &GameSnapshot,
        root_player: usize,
        trie: &Trie,
        win_loss: bool,
    ) -> (i32, String) {
        let actions = legal_actions(snap, trie);
        let mut best_value = i32::MIN;
        let mut best_action = String::new();
        for action in &actions {
            let mut child = clone_for_search(snap);
            apply_action(&mut child, action, trie).expect("oracle legal root action applies");
            let value = m849_exhaustive_value(&child, root_player, trie, win_loss);
            if value > best_value {
                best_value = value;
                best_action = m846_action_signature(action, false);
            }
        }
        (best_value, best_action)
    }

    #[test]
    fn m849_spread_and_win_loss_exact_solvers_match_exhaustive_oracle() {
        Python::initialize();
        let trie = m846_fixture_trie();
        let margins = [(0, 0), (50, 0), (0, 50)];
        let mut saw_disagreement = false;
        for (score0, score1) in margins {
            let mut state = m846_fixture(false, false);
            state.scores = [score0, score1];
            let spread = solve_exact(&state, 0, 849, &trie, 4, 0, 0)
                .expect("exact spread solver completes");
            let spread_oracle = m849_exhaustive_root_choice(&state, 0, &trie, false);
            assert_eq!(spread.score_diff, spread_oracle.0);
            let spread_action = spread.best_play.as_ref().map_or_else(
                || "PASS".to_string(),
                |play| m846_action_signature(&Action::Play(play.clone()), false),
            );
            let selected_is_legal = legal_actions(&state, &trie)
                .iter()
                .any(|action| m846_action_signature(action, false) == spread_action);
            assert!(selected_is_legal, "spread solver returned a non-legal action");
            let win_oracle = m849_exhaustive_root_choice(&state, 0, &trie, true);
            assert!((-1..=1).contains(&win_oracle.0));
            saw_disagreement |= spread_action != win_oracle.1;
        }
        assert!(saw_disagreement, "fixture set must expose objective disagreement");
    }

    #[test]
    fn exact_entry_eligibility_requires_empty_bag_and_rack_limit() {
        let mut state = snapshot();
        assert!(super::bag_empty_exact_eligible(&state, 10));
        state.bag = vec![Tile::from_token("A").unwrap()];
        assert!(!super::bag_empty_exact_eligible(&state, 10));
        state.bag.clear();
        assert!(!super::bag_empty_exact_eligible(&state, 3));
        state.over = true;
        assert!(!super::bag_empty_exact_eligible(&state, 10));
    }

    #[test]
    fn exact_alphabeta_propagates_legal_action_failure_without_caching() {
        Python::initialize();
        let trie = test_trie(&["AT", "TA", "AS", "SA", "AR", "RA"]);
        let mut state = snapshot();
        state.endgame_mode = "invalid-mode".to_string();
        let mut memo = HashMap::new();
        let mut history = HashMap::new();
        let mut nodes = 0u64;
        let result = alphabeta(
            &state,
            0,
            17,
            &trie,
            &mut memo,
            &mut history,
            0,
            -1_000_000_000,
            1_000_000_000,
            &mut nodes,
        );
        let error = result.expect_err("legal action application failure must propagate");
        assert!(error.contains("failed to apply"), "unexpected error: {error}");
        assert!(memo.is_empty(), "failed exact search must not publish TT entries");
    }

    #[test]
    fn public_exact_entry_points_propagate_application_failure() {
        Python::initialize();
        let trie = test_trie(&["AT", "TA", "AS", "SA", "AR", "RA"]);
        let mut state = snapshot();
        state.endgame_mode = "invalid-mode".to_string();
        let budget = Duration::from_secs(1);
        assert!(solve_exact(&state, 0, 17, &trie, 10, 0, 0).is_err());
        assert!(solve_exact_bounded(&state, 0, 17, &trie, 10, budget, false, 0).is_err());
        assert!(solve_outcome_bounded(&state, 0, 17, &trie, 10, budget).is_err());
        assert!(prove_outcome_value_bounded(&state, 0, 17, &trie, 10, budget).is_err());
        assert!(solve_outcome_dfpn_bounded(&state, 0, 17, &trie, 10, budget, 10_000).is_err());
    }

    #[test]
    fn boundary_deterministic_bag_preserves_draw_order() {
        let mut state = snapshot();
        state.bag = vec![Tile::from_token("A").unwrap(), Tile::from_token("Z").unwrap()];
        let mut reversed = clone_for_search(&state);
        reversed.bag.reverse();
        assert_ne!(state_key(&state, 0, 17), state_key(&reversed, 0, 17));
    }

    #[test]
    fn boundary_invalid_perspective_is_an_error_even_without_time() {
        let state = snapshot();
        let trie = test_trie(&["AT", "TA"]);
        assert!(solve_exact_bounded(&state, 2, 17, &trie, 10, Duration::ZERO, false, 0).is_err());
        assert!(solve_exact(&state, 2, 17, &trie, 10, 0, 0).is_err());
    }

    #[test]
    fn boundary_dfpn_invalid_and_interrupted_have_distinct_results() {
        use super::{dfpn_search_until, DfpnWorkStats, DFPN_INFINITY};
        let trie = test_trie(&["AT", "AS", "AR"]);
        let mut state = snapshot();
        let deadline = Instant::now() + Duration::from_secs(5);
        let mut table = HashMap::new();
        for limit in [0, 1, 2] {
            let result = dfpn_search_until(
                &state, 0, 1, 17, &trie, &mut table, DFPN_INFINITY, DFPN_INFINITY,
                deadline, limit, &mut DfpnWorkStats::default(),
            );
            assert_eq!(result, Ok(None));
            assert!(!table.contains_key(&state_key(&state, 0, 17)));
        }
        state.endgame_mode = "invalid".to_owned();
        let error = dfpn_search_until(
            &state, 0, 1, 17, &trie, &mut table, DFPN_INFINITY, DFPN_INFINITY,
            deadline, 1000, &mut DfpnWorkStats::default(),
        ).unwrap_err();
        assert!(error.contains("failed to apply"));
        assert!(!table.contains_key(&state_key(&state, 0, 17)));
        state.endgame_mode = ENDGAME_DOUBLE.to_owned();
        let numbers = dfpn_search_until(
            &state, 0, 1, 17, &trie, &mut table, DFPN_INFINITY, DFPN_INFINITY,
            deadline, 10000, &mut DfpnWorkStats::default(),
        ).unwrap().unwrap();
        let exact = solve_exact(&state, 0, 17, &trie, 10, 0, 0).unwrap();
        assert_eq!(numbers.proof == 0, exact.score_diff >= 1);
        assert_eq!(numbers.disproof == 0, exact.score_diff < 1);
    }

    #[test]
    fn boundary_peg_horizon_reversal_is_not_a_value_hit() {
        // Synthetic search tree. At the same position the two minimax
        // horizons followed by a greedy finish even have opposite signs.
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
            "SAT", "SEA", "SET", "REST", "TARE", "EAR", "ARE", "ORE", "OR", "ON", "NO",
        ]);
        let mut state = snapshot();
        state.racks = ["OS", "ST"].map(|s| {
            s.chars().map(|c| Tile::from_token(&c.to_string()).unwrap()).collect()
        });
        state.board = [0; CELLS];
        state.board[112] = Tile::from_token("A").unwrap().to_board_cell();
        let deadline = Instant::now() + Duration::from_secs(5);
        let mut table = HashMap::new();
        for (depth, expected) in [(2, -1), (1, 1), (1, 1)] {
            let plain = bounded_peg_alphabeta(
                &state, 0, &trie, depth, -10000, 10000, deadline,
                &mut Peg1ContinuationStats::default(),
            ).unwrap();
            let cached = super::bounded_peg_alphabeta_tt_mode(
                &state, 0, 17, &trie, depth, -10000, 10000, deadline, &mut table,
                0, false, false, &mut Peg1ContinuationStats::default(),
                false, &mut HashMap::new(), false,
            ).unwrap();
            assert_eq!(plain, expected);
            assert_eq!(cached, plain);
        }
    }
}
