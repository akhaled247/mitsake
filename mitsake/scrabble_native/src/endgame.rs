//! Exact endgame minimax when the bag is empty and ≤6 tiles remain on both racks.

use std::cmp::Reverse;
use std::collections::HashMap;

use crate::board::{pack_cross_masks, CELLS};
use crate::game::{apply_pass, apply_play, GameSnapshot};
use crate::movegen::generate_plays_all;
use crate::rules::Tile;
use crate::score::ScoredPlacement;
use crate::trie::Trie;
use pyo3::Python;
use std::time::Instant;

pub const EXACT_ENDGAME_TILE_THRESHOLD: usize = 6;

#[derive(Clone)]
pub struct EndgameSolveResult {
    pub score_diff: i32,
    pub best_play: Option<ScoredPlacement>,
    pub is_pass: bool,
    pub nodes: u64,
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
    if snap.over || !snap.bag.is_empty() {
        return false;
    }
    snap.racks[0].len() + snap.racks[1].len() <= max_rack_tiles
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

fn state_key(snap: &GameSnapshot, root_player: usize, lex_generation: u64) -> StateKey {
    StateKey {
        lex_generation,
        root_player,
        board: snap.board,
        rack0: sorted_rack_tokens(&snap.racks[0]),
        rack1: sorted_rack_tokens(&snap.racks[1]),
        bag: sorted_rack_tokens(&snap.bag),
        turn: snap.turn,
        scores: (snap.scores[0], snap.scores[1]),
        consecutive_zeros: snap.consecutive_zeros,
        over: snap.over,
        end_reason: snap.end_reason.clone(),
        endgame_mode: snap.endgame_mode.clone(),
    }
}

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
    let player = snap.turn;
    let masks = pack_cross_masks(&snap.board, trie);
    let counts = rack_counts(&snap.racks[player]);
    let all = generate_plays_all(&snap.board, &counts, &masks, trie);
    let mut out: Vec<Action> = all.plays.into_iter().map(Action::Play).collect();
    out.push(Action::Pass);
    out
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
    mut alpha: i32,
    mut beta: i32,
    nodes: &mut u64,
) -> i32 {
    *nodes += 1;
    let key = state_key(snap, root_player, lex_generation);
    let alpha_original = alpha;
    let beta_original = beta;
    if let Some(&cached) = memo.get(&key) {
        if let Some(value) = probe_entry(cached, &mut alpha, &mut beta) {
            return value;
        }
        if alpha >= beta {
            return alpha;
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
        return value;
    }
    let mut actions = legal_actions(snap, trie);
    order_actions(&mut actions, snap.turn, history);
    let remaining_tiles = snap.racks[0].len() + snap.racks[1].len();
    let value = if snap.turn == root_player {
        let mut best = -1_000_000_000;
        let mut a = alpha;
        for action in &actions {
            let mut child = clone_for_search(snap);
            if apply_action(&mut child, action, trie).is_err() {
                continue;
            }
            let v = alphabeta(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                a,
                beta,
                nodes,
            );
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
            if apply_action(&mut child, action, trie).is_err() {
                continue;
            }
            let v = alphabeta(
                &child,
                root_player,
                lex_generation,
                trie,
                memo,
                history,
                alpha,
                b,
                nodes,
            );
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
    value
}

pub fn solve_exact(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    max_rack_tiles: usize,
) -> Result<EndgameSolveResult, String> {
    if !bag_empty_exact_eligible(snap, max_rack_tiles) {
        return Err("exact solver requires an unfinished position with an empty bag".to_string());
    }
    let mut memo: HashMap<StateKey, TranspositionEntry> = HashMap::new();
    let mut history: HashMap<HistoryKey, u64> = HashMap::new();
    let mut actions = legal_actions(snap, trie);
    order_actions(&mut actions, snap.turn, &history);
    let mut nodes = 0u64;
    let mut best_value = -1_000_000_000;
    let mut best_play: Option<ScoredPlacement> = None;
    let mut best_is_pass = true;
    let mut alpha = -1_000_000_000;
    let beta = 1_000_000_000;
    for action in &actions {
        let mut child = clone_for_search(snap);
        if apply_action(&mut child, action, trie).is_err() {
            continue;
        }
        let value = alphabeta(
            &child,
            root_player,
            lex_generation,
            trie,
            &mut memo,
            &mut history,
            alpha,
            beta,
            &mut nodes,
        );
        if value > best_value {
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
        alpha = alpha.max(best_value);
    }
    Ok(EndgameSolveResult {
        score_diff: best_value,
        best_play,
        is_pass: best_is_pass,
        nodes,
    })
}

fn action_score(action: &Action) -> i32 {
    match action {
        Action::Play(play) => play.score,
        Action::Pass => 0,
    }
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
            if apply_action(&mut child, action, trie).is_err() {
                continue;
            }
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
            if apply_action(&mut child, action, trie).is_err() {
                continue;
            }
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
    mut alpha: i32,
    mut beta: i32,
    deadline: Instant,
    table: &mut HashMap<StateKey, PegTtEntry>,
    world_id: u32,
    use_lmr: bool,
    use_pvs: bool,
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
        if entry.depth >= depth {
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
        if apply_action(&mut child, action, trie).is_err() {
            continue;
        }
        let reduced = use_lmr && depth >= 3 && action_index >= 4;
        let mut value = if reduced {
            stats.lmr_reductions += 1;
            bounded_peg_alphabeta_tt(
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
            )?
        } else if use_pvs && action_index > 0 {
            let (scout_alpha, scout_beta) = if maximizing {
                (alpha, beta.min(alpha.saturating_add(1)))
            } else {
                (alpha.max(beta.saturating_sub(1)), beta)
            };
            stats.pvs_scouts += 1;
            let scout = bounded_peg_alphabeta_tt(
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
            )?;
            let needs_full_research = if maximizing {
                scout > alpha && scout < beta
            } else {
                scout < beta && scout > alpha
            };
            if needs_full_research {
                stats.pvs_researches += 1;
                bounded_peg_alphabeta_tt(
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
                )?
            } else {
                scout
            }
        } else {
            bounded_peg_alphabeta_tt(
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
            )?
        };
        let challenges_bound = if maximizing {
            value > alpha
        } else {
            value < beta
        };
        if reduced && challenges_bound {
            stats.lmr_researches += 1;
            value = bounded_peg_alphabeta_tt(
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

    let mut total = 0.0f64;
    for draw_index in 0..pool.len() {
        if Instant::now() >= deadline {
            return None;
        }
        if !share_across_worlds {
            table.clear();
        }
        let draw_tile = pool[draw_index];
        let world_id = table.begin_world();
        let mut opponent_rack = pool.clone();
        opponent_rack.remove(draw_index);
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
        total += f64::from(value);
        stats.worlds_completed += 1;
    }
    Some(total / pool.len() as f64 - initial_spread)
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
        alphabeta, bounded_peg_alphabeta, bounded_peg_iterative_tt, classify_bound,
        clone_for_search, history_key, legal_actions, order_actions, probe_entry, solve_exact,
        state_key, utility, Action, BoundKind, HistoryKey, Peg1ContinuationStats,
        Peg1TranspositionTable, TranspositionEntry,
    };
    use crate::board::CELLS;
    use crate::game::apply_pass;
    use crate::game::GameSnapshot;
    use crate::rules::{Tile, ENDGAME_DOUBLE};
    use crate::trie::Trie;
    use pyo3::Python;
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
            1000,
            1001,
            &mut nodes,
        );
        let key = super::state_key(&state, 0, lex_generation);
        assert_eq!(memo[&key].bound, BoundKind::Upper);
        let cached_search = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            -1_000_000_000,
            1_000_000_000,
            &mut nodes,
        );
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
            -1001,
            -1000,
            &mut nodes,
        );
        assert_eq!(memo[&key].bound, BoundKind::Lower);
        let cached_search = alphabeta(
            &state,
            0,
            lex_generation,
            &trie,
            &mut memo,
            &mut history,
            -1_000_000_000,
            1_000_000_000,
            &mut nodes,
        );
        assert!(narrow >= -1000);
        assert_eq!(cached_search, oracle);

        let result = solve_exact(&state, 0, lex_generation, &trie, 6).unwrap();
        assert_eq!(result.score_diff, oracle);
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
            -1_000_000_000,
            1_000_000_000,
            &mut fresh_nodes,
        );
        assert_eq!(actual, expected);
    }

    #[test]
    fn peg_horizon_search_matches_exact_when_horizon_is_beyond_terminal() {
        Python::initialize();
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = solve_exact(&state, 0, 19, &trie, 6).unwrap();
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
}
