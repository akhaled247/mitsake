//! Diagnostic-only bag-empty iterative-deepening exact search.
//!
//! Separate from production `endgame` exact/minimax, PEG, and bagless-horizon
//! solvers. Opt-in only; does not change defaults.

use std::time::{Duration, Instant};

use pyo3::Python;

use crate::board::{pack_cross_masks, CELLS};
use crate::endgame::EndgameSolveResult;
use crate::game::{apply_pass, apply_play, GameSnapshot};
use crate::movegen::{generate_plays_all, MovegenDeadlineGuard};
use crate::rules::{Tile, LETTER_VALUES};
use crate::score::ScoredPlacement;
use crate::trie::Trie;

pub const BAG_EMPTY_ID_EXACT_DEADLINE_MS: u64 = 5000;
const BAG_EMPTY_ID_GREEDY_PLAYOUT_PLIES: u32 = 25;
const BAG_EMPTY_ID_SLOWROLL_MATCH_LIMIT: u32 = 4;
const BAG_EMPTY_ID_CONSERVATION_TILE_WEIGHT: i32 = 7;
const BAG_EMPTY_ID_CONSERVATION_VALUE_WEIGHT: i32 = 2;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Default)]
pub enum BagEmptyIdStopReason {
    #[default]
    None,
    ConsecutivePv,
    SureWinOut,
    Deadline,
}

impl BagEmptyIdStopReason {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::None => "none",
            Self::ConsecutivePv => "consecutive_pv",
            Self::SureWinOut => "sure_win_out",
            Self::Deadline => "deadline",
        }
    }
}

#[derive(Clone, Debug, Default)]
pub struct BagEmptyIdExactStats {
    pub completed_depth: u8,
    pub greedy_leaves: u64,
    pub pv_root_matches: u32,
    pub stop_reason: BagEmptyIdStopReason,
    /// The configured heuristic stopping rule completed. Never a minimax certificate.
    pub complete: bool,
    pub fallback: bool,
    pub elapsed_ms: f64,
    pub ply_cap: u8,
}

#[derive(Clone)]
enum BagEmptyIdAction {
    Play(ScoredPlacement),
    Pass,
}

#[derive(Clone, Debug, PartialEq, Eq)]
struct BagEmptyIdRootKey {
    is_pass: bool,
    horizontal: bool,
    placements: Vec<(usize, usize, u8, bool)>,
}

impl BagEmptyIdRootKey {
    fn from_action(action: &BagEmptyIdAction) -> Self {
        match action {
            BagEmptyIdAction::Pass => Self {
                is_pass: true,
                horizontal: true,
                placements: Vec::new(),
            },
            BagEmptyIdAction::Play(play) => Self {
                is_pass: false,
                horizontal: play.horizontal,
                placements: play.placements.clone(),
            },
        }
    }

    fn tiles_played(&self) -> usize {
        if self.is_pass {
            0
        } else {
            self.placements.len()
        }
    }
}

/// Public-size eligibility: unfinished position, empty bag. Combined rack
/// lengths are used only for the ply cap, never inferred from hidden tiles.
pub fn bag_empty_id_exact_eligible(snap: &GameSnapshot) -> bool {
    !snap.over && snap.bag.is_empty()
}

pub fn bag_empty_id_ply_cap_from_rack_sizes(own: usize, opp: usize) -> u8 {
    2u8.max((own.saturating_add(opp).saturating_sub(1)) as u8)
}

pub fn bag_empty_id_ply_cap(snap: &GameSnapshot) -> u8 {
    bag_empty_id_ply_cap_from_rack_sizes(snap.racks[0].len(), snap.racks[1].len())
}

fn bag_empty_id_slowroll_step(
    previous: Option<&BagEmptyIdRootKey>,
    matches: u32,
    current: &BagEmptyIdRootKey,
    predicted_spread: i32,
    root_rack_tiles: usize,
) -> (u32, Option<BagEmptyIdStopReason>) {
    let Some(previous) = previous else {
        return (0, None);
    };
    if previous != current {
        return (0, None);
    }
    let matches = matches.saturating_add(1);
    if matches > BAG_EMPTY_ID_SLOWROLL_MATCH_LIMIT {
        return (matches, Some(BagEmptyIdStopReason::ConsecutivePv));
    }
    if predicted_spread > 0
        && root_rack_tiles > 0
        && current.tiles_played() == root_rack_tiles
    {
        return (matches, Some(BagEmptyIdStopReason::SureWinOut));
    }
    (matches, None)
}

fn bag_empty_id_clone(snap: &GameSnapshot) -> GameSnapshot {
    GameSnapshot {
        endgame_mode: snap.endgame_mode.clone(),
        turn: snap.turn,
        scores: snap.scores,
        consecutive_zeros: snap.consecutive_zeros,
        over: snap.over,
        end_reason: snap.end_reason.clone(),
        racks: [snap.racks[0].clone(), snap.racks[1].clone()],
        bag: snap.bag.clone(),
        board: snap.board,
        rng_state: Python::attach(|py| snap.rng_state.clone_ref(py)),
    }
}

fn bag_empty_id_utility(snap: &GameSnapshot, root_player: usize) -> i32 {
    snap.scores[root_player] - snap.scores[1 - root_player]
}

fn bag_empty_id_rack_counts(rack: &[Tile]) -> [i32; 27] {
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

fn bag_empty_id_action_score(action: &BagEmptyIdAction) -> i32 {
    match action {
        BagEmptyIdAction::Play(play) => play.score,
        BagEmptyIdAction::Pass => 0,
    }
}

fn bag_empty_id_legal_actions(
    snap: &GameSnapshot,
    trie: &Trie,
    deadline: Option<Instant>,
) -> (Vec<BagEmptyIdAction>, bool) {
    let guard = MovegenDeadlineGuard::new(deadline);
    let masks = pack_cross_masks(&snap.board, trie);
    let counts = bag_empty_id_rack_counts(&snap.racks[snap.turn]);
    let all = generate_plays_all(&snap.board, &counts, &masks, trie);
    let mut out: Vec<BagEmptyIdAction> = all
        .plays
        .into_iter()
        .map(BagEmptyIdAction::Play)
        .collect();
    out.push(BagEmptyIdAction::Pass);
    let complete = !guard.was_interrupted();
    drop(guard);
    (out, complete)
}

fn bag_empty_id_apply(
    snap: &mut GameSnapshot,
    action: &BagEmptyIdAction,
    trie: &Trie,
) -> Result<(), String> {
    match action {
        BagEmptyIdAction::Pass => apply_pass(snap).map_err(|error| error.0),
        BagEmptyIdAction::Play(play) => {
            apply_play(snap, play.placements.clone(), play.horizontal, trie).map_err(|error| error.0)
        }
    }
}

fn bag_empty_id_select_immediate_score_fallback(actions: &[BagEmptyIdAction]) -> BagEmptyIdAction {
    actions
        .iter()
        .max_by_key(|action| bag_empty_id_action_score(action))
        .cloned()
        .unwrap_or(BagEmptyIdAction::Pass)
}

fn bag_empty_id_result_from_action(action: &BagEmptyIdAction, score_diff: i32, nodes: u64) -> EndgameSolveResult {
    match action {
        BagEmptyIdAction::Pass => EndgameSolveResult {
            score_diff,
            best_play: None,
            is_pass: true,
            nodes,
        },
        BagEmptyIdAction::Play(play) => EndgameSolveResult {
            score_diff,
            best_play: Some(play.clone()),
            is_pass: false,
            nodes,
        },
    }
}

fn bag_empty_id_played_face_value(play: &ScoredPlacement) -> i32 {
    play.placements
        .iter()
        .map(|(_, _, letter_idx, is_blank)| {
            if *is_blank {
                0
            } else {
                LETTER_VALUES[*letter_idx as usize]
            }
        })
        .sum()
}

fn bag_empty_id_stuck_fraction(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    deadline: Instant,
) -> Option<f32> {
    let opponent = 1 - root_player;
    let rack = &snap.racks[opponent];
    let total: i32 = rack.iter().map(Tile::face_value).sum();
    if total <= 0 {
        return Some(0.0);
    }
    if Instant::now() >= deadline {
        return None;
    }
    let mut probe = bag_empty_id_clone(snap);
    probe.turn = opponent;
    let (actions, generation_complete) =
        bag_empty_id_legal_actions(&probe, trie, Some(deadline));
    if !generation_complete || Instant::now() >= deadline {
        return None;
    }
    let mut playable = [false; 27];
    for action in actions {
        if let BagEmptyIdAction::Play(play) = action {
            for &(_, _, face, blank) in &play.placements {
                playable[if blank { 26 } else { face as usize }] = true;
            }
        }
    }
    let stuck: i32 = rack
        .iter()
        .filter(|tile| {
            let face = if tile.rack_blank {
                26
            } else {
                tile.letter_idx as usize
            };
            !playable[face]
        })
        .map(Tile::face_value)
        .sum();
    Some(stuck as f32 / total as f32)
}

fn bag_empty_id_outcome_flags(
    stop_reason: BagEmptyIdStopReason,
    incumbent_present: bool,
) -> (bool, bool) {
    if !incumbent_present {
        return (false, true);
    }
    let complete = matches!(
        stop_reason,
        BagEmptyIdStopReason::None
            | BagEmptyIdStopReason::ConsecutivePv
            | BagEmptyIdStopReason::SureWinOut
    );
    (complete, false)
}

// A stopped iteration may retain an older policy. A failed transition invalidates
// the entire call, including any incumbent chosen before that failure.
#[derive(Debug, PartialEq, Eq)]
enum IterationStop {
    Interrupted,
    Invalid(String),
}

fn bag_empty_id_greedy_playout_value(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    deadline: Instant,
    nodes: &mut u64,
    greedy_leaves: &mut u64,
) -> Result<i32, IterationStop> {
    *greedy_leaves += 1;
    if snap.over {
        return Ok(bag_empty_id_utility(snap, root_player));
    }
    if Instant::now() >= deadline {
        return Err(IterationStop::Interrupted);
    }
    let leaf_player = snap.turn;
    let frac = bag_empty_id_stuck_fraction(snap, root_player, trie, deadline)
        .ok_or(IterationStop::Interrupted)?;
    let mut state = bag_empty_id_clone(snap);
    for _ in 0..BAG_EMPTY_ID_GREEDY_PLAYOUT_PLIES {
        if state.over {
            return Ok(bag_empty_id_utility(&state, root_player));
        }
        if Instant::now() >= deadline {
            return Err(IterationStop::Interrupted);
        }
        *nodes += 1;
        let (actions, generation_complete) =
            bag_empty_id_legal_actions(&state, trie, Some(deadline));
        if !generation_complete {
            return Err(IterationStop::Interrupted);
        }
        let conserve = frac > 0.0 && state.turn == root_player;
        let pass_penalty = if conserve {
            let rack_sum: i32 = state.racks[0]
                .iter()
                .chain(state.racks[1].iter())
                .map(Tile::face_value)
                .sum();
            (rack_sum as f32 * frac) as i32
        } else {
            0
        };
        let mut best_adj = i32::MIN;
        let mut best_action = BagEmptyIdAction::Pass;
        for action in actions {
            let mut adj = bag_empty_id_action_score(&action);
            if conserve {
                match &action {
                    BagEmptyIdAction::Pass => adj -= pass_penalty,
                    BagEmptyIdAction::Play(play) => {
                        let n = play.placements.len() as i32;
                        let face = bag_empty_id_played_face_value(play);
                        adj -= ((BAG_EMPTY_ID_CONSERVATION_TILE_WEIGHT * n
                            + BAG_EMPTY_ID_CONSERVATION_VALUE_WEIGHT * face)
                            as f32
                            * frac) as i32;
                    }
                }
            }
            if adj > best_adj {
                best_adj = adj;
                best_action = action;
            }
        }
        bag_empty_id_apply(&mut state, &best_action, trie).map_err(IterationStop::Invalid)?;
    }
    if state.over {
        return Ok(bag_empty_id_utility(&state, root_player));
    }
    let stm = leaf_player;
    let mut stm_spread = state.scores[stm] - state.scores[1 - stm];
    let stm_rack: i32 = state.racks[stm].iter().map(Tile::face_value).sum();
    let opp_rack: i32 = state.racks[1 - stm].iter().map(Tile::face_value).sum();
    stm_spread = stm_spread - 2 * stm_rack + 2 * opp_rack;
    if root_player == stm {
        Ok(stm_spread)
    } else {
        Ok(-stm_spread)
    }
}

fn bag_empty_id_alphabeta(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    remaining_depth: u8,
    mut alpha: i32,
    mut beta: i32,
    deadline: Instant,
    nodes: &mut u64,
    greedy_leaves: &mut u64,
) -> Result<i32, IterationStop> {
    if Instant::now() >= deadline {
        return Err(IterationStop::Interrupted);
    }
    *nodes += 1;
    if snap.over {
        return Ok(bag_empty_id_utility(snap, root_player));
    }
    if remaining_depth == 0 {
        return bag_empty_id_greedy_playout_value(
            snap,
            root_player,
            trie,
            deadline,
            nodes,
            greedy_leaves,
        );
    }
    let (mut actions, generation_complete) =
        bag_empty_id_legal_actions(snap, trie, Some(deadline));
    if !generation_complete {
        return Err(IterationStop::Interrupted);
    }
    actions.sort_by_key(|action| std::cmp::Reverse(bag_empty_id_action_score(action)));
    let maximizing = snap.turn == root_player;
    let mut best = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    for action in &actions {
        if Instant::now() >= deadline {
            return Err(IterationStop::Interrupted);
        }
        let mut child = bag_empty_id_clone(snap);
        bag_empty_id_apply(&mut child, action, trie).map_err(IterationStop::Invalid)?;
        let value = bag_empty_id_alphabeta(
            &child,
            root_player,
            trie,
            remaining_depth - 1,
            alpha,
            beta,
            deadline,
            nodes,
            greedy_leaves,
        )?;
        if maximizing {
            best = best.max(value);
            alpha = alpha.max(best);
            if alpha >= beta {
                break;
            }
        } else {
            best = best.min(value);
            beta = beta.min(best);
            if beta <= alpha {
                break;
            }
        }
    }
    if Instant::now() >= deadline {
        return Err(IterationStop::Interrupted);
    }
    Ok(best)
}

fn bag_empty_id_search_iteration(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    depth: u8,
    actions: &[BagEmptyIdAction],
    deadline: Instant,
    nodes: &mut u64,
    greedy_leaves: &mut u64,
) -> Result<(BagEmptyIdAction, i32), IterationStop> {
    let maximizing = snap.turn == root_player;
    let mut best_value = if maximizing {
        -1_000_000_000
    } else {
        1_000_000_000
    };
    let mut best_action = None;
    let mut alpha = -1_000_000_000;
    let mut beta = 1_000_000_000;
    for action in actions {
        if Instant::now() >= deadline {
            return Err(IterationStop::Interrupted);
        }
        let mut child = bag_empty_id_clone(snap);
        bag_empty_id_apply(&mut child, action, trie).map_err(IterationStop::Invalid)?;
        let value = bag_empty_id_alphabeta(
            &child,
            root_player,
            trie,
            depth.saturating_sub(1),
            alpha,
            beta,
            deadline,
            nodes,
            greedy_leaves,
        )?;
        if best_action.is_none()
            || (maximizing && value > best_value)
            || (!maximizing && value < best_value)
        {
            best_value = value;
            best_action = Some(action.clone());
        }
        if maximizing {
            alpha = alpha.max(best_value);
        } else {
            beta = beta.min(best_value);
        }
    }
    if Instant::now() >= deadline {
        return Err(IterationStop::Interrupted);
    }
    best_action.map(|action| (action, best_value)).ok_or_else(|| {
        IterationStop::Invalid("empty root action set (missing pass)".to_string())
    })
}

pub fn solve_bag_empty_id_exact(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
    budget: Duration,
) -> Result<(EndgameSolveResult, BagEmptyIdExactStats), String> {
    let started = Instant::now();
    let deadline = started + budget;
    let mut stats = BagEmptyIdExactStats {
        ply_cap: bag_empty_id_ply_cap(snap),
        stop_reason: BagEmptyIdStopReason::Deadline,
        ..BagEmptyIdExactStats::default()
    };
    crate::endgame::validate_perspective(snap, root_player)?;
    if !bag_empty_id_exact_eligible(snap) {
        return Err(
            "bag-empty ID exact requires an unfinished position with an empty bag".to_string(),
        );
    }
    let expired = Instant::now() >= deadline;
    let (mut actions, generation_complete) = bag_empty_id_legal_actions(
        snap,
        trie,
        if expired { None } else { Some(deadline) },
    );
    let fallback = bag_empty_id_select_immediate_score_fallback(&actions);
    if expired || !generation_complete || Instant::now() >= deadline {
        stats.fallback = true;
        stats.complete = false;
        stats.stop_reason = BagEmptyIdStopReason::Deadline;
        stats.elapsed_ms = started.elapsed().as_secs_f64() * 1000.0;
        return Ok((
            bag_empty_id_result_from_action(&fallback, 0, 0),
            stats,
        ));
    }
    actions.sort_by_key(|action| std::cmp::Reverse(bag_empty_id_action_score(action)));
    let mut nodes = 0u64;
    let mut greedy_leaves = 0u64;
    let mut incumbent: Option<(BagEmptyIdAction, i32)> = None;
    let mut previous_key: Option<BagEmptyIdRootKey> = None;
    let mut matches = 0u32;
    let root_rack_tiles = snap.racks[snap.turn].len();
    let ply_cap = stats.ply_cap.max(2);

    for depth in 2..=ply_cap {
        if Instant::now() >= deadline {
            stats.stop_reason = BagEmptyIdStopReason::Deadline;
            break;
        }
        let (best_action, best_value) = match bag_empty_id_search_iteration(
            snap,
            root_player,
            trie,
            depth,
            &actions,
            deadline,
            &mut nodes,
            &mut greedy_leaves,
        ) {
            Ok(iteration) => iteration,
            Err(IterationStop::Interrupted) => {
                stats.stop_reason = BagEmptyIdStopReason::Deadline;
                break;
            }
            Err(IterationStop::Invalid(error)) => {
                return Err(format!("bag-empty ID legal action failed to apply: {error}"));
            }
        };
        incumbent = Some((best_action.clone(), best_value));
        stats.completed_depth = depth;
        let key = BagEmptyIdRootKey::from_action(&best_action);
        let (next_matches, stop) = bag_empty_id_slowroll_step(
            previous_key.as_ref(),
            matches,
            &key,
            best_value,
            root_rack_tiles,
        );
        matches = next_matches;
        previous_key = Some(key);
        stats.pv_root_matches = matches;
        if let Some(reason) = stop {
            stats.stop_reason = reason;
            break;
        }
        if depth == ply_cap {
            stats.stop_reason = BagEmptyIdStopReason::None;
        }
    }

    stats.greedy_leaves = greedy_leaves;
    stats.elapsed_ms = started.elapsed().as_secs_f64() * 1000.0;
    let (complete, used_fallback) =
        bag_empty_id_outcome_flags(stats.stop_reason, incumbent.is_some());
    stats.complete = complete;
    stats.fallback = used_fallback;
    match incumbent {
        Some((action, value)) => Ok((
            bag_empty_id_result_from_action(&action, value, nodes),
            stats,
        )),
        None => {
            stats.stop_reason = BagEmptyIdStopReason::Deadline;
            Ok((
                bag_empty_id_result_from_action(&fallback, 0, nodes),
                stats,
            ))
        }
    }
}

pub fn solve_bag_empty_id_exact_with_default_deadline(
    snap: &GameSnapshot,
    root_player: usize,
    trie: &Trie,
) -> Result<(EndgameSolveResult, BagEmptyIdExactStats), String> {
    solve_bag_empty_id_exact(
        snap,
        root_player,
        trie,
        Duration::from_millis(BAG_EMPTY_ID_EXACT_DEADLINE_MS),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::endgame::{bag_empty_exact_eligible, solve_exact};
    use crate::rules::ENDGAME_DOUBLE;
    use std::time::Duration;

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

    fn hook_snapshot() -> GameSnapshot {
        Python::initialize();
        let mut board = [0u8; CELLS];
        board[7 * 15 + 6] = Tile::from_token("C").unwrap().to_board_cell();
        board[7 * 15 + 7] = Tile::from_token("A").unwrap().to_board_cell();
        board[7 * 15 + 8] = Tile::from_token("T").unwrap().to_board_cell();
        let mut filler = 0usize;
        for cell in 0..CELLS {
            let row = cell / 15;
            let col = cell % 15;
            if row == 7 || (col == 9 && (row == 6 || row == 8)) {
                continue;
            }
            if filler == 91 {
                break;
            }
            let token = if filler < 2 { "z" } else { "Z" };
            board[cell] = Tile::from_token(token).unwrap().to_board_cell();
            filler += 1;
        }
        GameSnapshot {
            endgame_mode: ENDGAME_DOUBLE.to_string(),
            turn: 0,
            scores: [10, 5],
            consecutive_zeros: 0,
            over: false,
            end_reason: None,
            racks: [
                vec![Tile::from_token("S").unwrap()],
                vec![
                    Tile::from_token("E").unwrap(),
                    Tile::from_token("E").unwrap(),
                    Tile::from_token("E").unwrap(),
                    Tile::from_token("E").unwrap(),
                    Tile::from_token("E").unwrap(),
                ],
            ],
            bag: Vec::new(),
            board,
            rng_state: Python::attach(|py| py.None()),
        }
    }

    fn action_matches_result(action: &BagEmptyIdAction, result: &EndgameSolveResult) -> bool {
        match (action, &result.best_play) {
            (BagEmptyIdAction::Pass, None) => result.is_pass,
            (BagEmptyIdAction::Play(play), Some(chosen)) => {
                !result.is_pass
                    && play.horizontal == chosen.horizontal
                    && play.placements == chosen.placements
            }
            _ => false,
        }
    }

    #[test]
    fn ply_cap_uses_public_rack_sizes_only() {
        assert_eq!(bag_empty_id_ply_cap_from_rack_sizes(1, 1), 2);
        assert_eq!(bag_empty_id_ply_cap_from_rack_sizes(2, 1), 2);
        assert_eq!(bag_empty_id_ply_cap_from_rack_sizes(7, 7), 13);
        let state = snapshot();
        assert!(bag_empty_id_exact_eligible(&state));
        assert_eq!(bag_empty_id_ply_cap(&state), 3);
        assert!(bag_empty_exact_eligible(&state, 6));
        let mut bagged = snapshot();
        bagged.bag.push(Tile::from_token("A").unwrap());
        assert!(!bag_empty_id_exact_eligible(&bagged));
    }

    #[test]
    fn tiny_deadline_returns_legal_immediate_score_fallback() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let (legal, _) = bag_empty_id_legal_actions(&state, &trie, None);
        let expected = bag_empty_id_select_immediate_score_fallback(&legal);
        let (result, stats) =
            solve_bag_empty_id_exact(&state, 0, &trie, Duration::ZERO).unwrap();
        assert!(!stats.complete);
        assert!(stats.fallback);
        assert_eq!(stats.stop_reason, BagEmptyIdStopReason::Deadline);
        assert_eq!(stats.completed_depth, 0);
        assert!(action_matches_result(&expected, &result));
        assert_eq!(result.score_diff, 0);
    }

    #[test]
    fn completed_shallow_id_matches_existing_exact_on_small_fixtures() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let exact = solve_exact(&state, 0, 1, &trie, 6, 0, 0).unwrap();
        let (id_result, stats) =
            solve_bag_empty_id_exact(&state, 0, &trie, Duration::from_secs(5)).unwrap();
        assert!(stats.complete);
        assert!(!stats.fallback);
        assert!(stats.completed_depth >= 2);
        assert_eq!(id_result.score_diff, exact.score_diff);
        assert_eq!(id_result.is_pass, exact.is_pass);
        assert_eq!(
            id_result
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal)),
            exact
                .best_play
                .as_ref()
                .map(|play| (&play.placements, play.horizontal)),
        );

        let hook_trie = test_trie(&["AT", "TA", "CAT", "CATS", "SAT", "ACT"]);
        let hook = hook_snapshot();
        let exact_hook = solve_exact(&hook, 0, 2, &hook_trie, 6, 0, 0).unwrap();
        let (id_hook, hook_stats) =
            solve_bag_empty_id_exact(&hook, 0, &hook_trie, Duration::from_secs(5)).unwrap();
        assert!(hook_stats.complete);
        assert_eq!(id_hook.score_diff, exact_hook.score_diff);
        assert_eq!(
            id_hook.best_play.as_ref().map(|play| play.main_word.clone()),
            exact_hook
                .best_play
                .as_ref()
                .map(|play| play.main_word.clone()),
        );
    }

    #[test]
    fn greedy_leaf_returns_terminal_utility_when_game_is_over() {
        let trie = test_trie(&["AT", "TA"]);
        let mut state = snapshot();
        state.over = true;
        state.end_reason = Some("playout".to_string());
        let expected = bag_empty_id_utility(&state, 0);
        let mut nodes = 0;
        let mut leaves = 0;
        let value = bag_empty_id_greedy_playout_value(
            &state,
            0,
            &trie,
            Instant::now() + Duration::from_secs(1),
            &mut nodes,
            &mut leaves,
        )
        .unwrap();
        assert_eq!(value, expected);
        assert_eq!(leaves, 1);
        assert_eq!(nodes, 0);
    }

    #[test]
    fn greedy_leaf_finishes_a_living_hook_to_a_real_terminal() {
        let trie = test_trie(&["AT", "TA", "CAT", "CATS", "SAT", "ACT"]);
        let hook = hook_snapshot();
        let mut nodes = 0;
        let mut leaves = 0;
        let value = bag_empty_id_greedy_playout_value(
            &hook,
            0,
            &trie,
            Instant::now() + Duration::from_secs(1),
            &mut nodes,
            &mut leaves,
        )
        .unwrap();
        assert_eq!(leaves, 1);
        assert!(nodes > 0);
        let mut played = bag_empty_id_clone(&hook);
        let (actions, _) = bag_empty_id_legal_actions(&played, &trie, None);
        let cats = actions
            .iter()
            .find(|action| match action {
                BagEmptyIdAction::Play(play) => play.main_word == "CATS",
                BagEmptyIdAction::Pass => false,
            })
            .unwrap();
        bag_empty_id_apply(&mut played, cats, &trie).unwrap();
        assert!(played.over);
        assert_eq!(value, bag_empty_id_utility(&played, 0));
    }

    fn expired_deadline() -> Instant {
        Instant::now()
            .checked_sub(Duration::from_secs(3600))
            .expect("monotonic clock supports a past deadline")
    }

    #[test]
    fn expired_deadline_aborts_stuck_fraction_and_greedy_leaf_movegen() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let deadline = expired_deadline();
        assert_eq!(
            bag_empty_id_stuck_fraction(&state, 0, &trie, deadline),
            None
        );
        let mut nodes = 0;
        let mut leaves = 0;
        assert_eq!(
            bag_empty_id_greedy_playout_value(
                &state,
                0,
                &trie,
                deadline,
                &mut nodes,
                &mut leaves,
            ),
            Err(IterationStop::Interrupted)
        );
        assert_eq!(leaves, 1);
        assert_eq!(nodes, 0);
    }

    #[test]
    fn outcome_flags_keep_incumbent_inexact_on_deadline() {
        assert_eq!(
            bag_empty_id_outcome_flags(BagEmptyIdStopReason::Deadline, true),
            (false, false)
        );
        assert_eq!(
            bag_empty_id_outcome_flags(BagEmptyIdStopReason::Deadline, false),
            (false, true)
        );
        assert_eq!(
            bag_empty_id_outcome_flags(BagEmptyIdStopReason::None, true),
            (true, false)
        );
        assert_eq!(
            bag_empty_id_outcome_flags(BagEmptyIdStopReason::ConsecutivePv, true),
            (true, false)
        );
        assert_eq!(
            bag_empty_id_outcome_flags(BagEmptyIdStopReason::SureWinOut, true),
            (true, false)
        );
    }

    #[test]
    fn slowroll_stops_on_consecutive_pv_and_sure_win_out() {
        let going_out = BagEmptyIdRootKey {
            is_pass: false,
            horizontal: true,
            placements: vec![(7, 9, 18, false)],
        };
        let other = BagEmptyIdRootKey {
            is_pass: true,
            horizontal: true,
            placements: Vec::new(),
        };
        let mut previous = None;
        let mut matches = 0;
        let (next, stop) =
            bag_empty_id_slowroll_step(previous.as_ref(), matches, &going_out, 40, 1);
        assert_eq!(next, 0);
        assert!(stop.is_none());
        previous = Some(going_out.clone());
        matches = next;
        let (next, stop) =
            bag_empty_id_slowroll_step(previous.as_ref(), matches, &going_out, 40, 1);
        assert_eq!(next, 1);
        assert_eq!(stop, Some(BagEmptyIdStopReason::SureWinOut));

        previous = Some(going_out.clone());
        matches = 0;
        for expected in 1..=4 {
            let (next, stop) =
                bag_empty_id_slowroll_step(previous.as_ref(), matches, &going_out, -3, 1);
            assert_eq!(next, expected);
            assert!(stop.is_none());
            matches = next;
        }
        let (next, stop) =
            bag_empty_id_slowroll_step(previous.as_ref(), matches, &going_out, -3, 1);
        assert_eq!(next, 5);
        assert_eq!(stop, Some(BagEmptyIdStopReason::ConsecutivePv));

        let (reset, stop) =
            bag_empty_id_slowroll_step(previous.as_ref(), 3, &other, 40, 1);
        assert_eq!(reset, 0);
        assert!(stop.is_none());

        let hook_trie = test_trie(&["AT", "TA", "CAT", "CATS", "SAT", "ACT"]);
        let hook = hook_snapshot();
        let (result, stats) =
            solve_bag_empty_id_exact(&hook, 0, &hook_trie, Duration::from_secs(5)).unwrap();
        assert!(stats.complete);
        assert!(!stats.fallback);
        assert!(
            stats.stop_reason == BagEmptyIdStopReason::SureWinOut
                || stats.stop_reason == BagEmptyIdStopReason::None
        );
        assert_eq!(
            result.best_play.as_ref().map(|play| play.main_word.as_str()),
            Some("CATS")
        );
        assert!(result.score_diff > 0);
    }

    #[test]
    fn existing_exact_paths_are_unchanged_on_the_small_fixture() {
        let trie = test_trie(&[
            "AT", "TA", "AS", "SA", "AR", "RA", "TEA", "EAT", "ATE", "TAR", "RAT", "ART",
        ]);
        let state = snapshot();
        let first = solve_exact(&state, 0, 3, &trie, 6, 0, 0).unwrap();
        let second = solve_exact(&state, 0, 3, &trie, 6, 0, 0).unwrap();
        assert_eq!(first.score_diff, second.score_diff);
        assert_eq!(first.nodes, second.nodes);
        assert_eq!(first.is_pass, second.is_pass);
        assert!(bag_empty_exact_eligible(&state, 6));
        let mut wide = snapshot();
        wide.racks[0] = vec![Tile::from_token("A").unwrap(); 4];
        wide.racks[1] = vec![Tile::from_token("E").unwrap(); 4];
        assert!(!bag_empty_exact_eligible(&wide, 6));
        assert!(bag_empty_id_exact_eligible(&wide));
        assert_eq!(bag_empty_id_ply_cap(&wide), 7);
        assert!(solve_exact(&wide, 0, 3, &trie, 6, 0, 0).is_err());
    }

    #[test]
    fn boundary_invalid_generated_action_cannot_complete_iteration() {
        let mut state = snapshot();
        state.endgame_mode = "invalid".to_owned();
        let trie = test_trie(&["AT", "TA"]);
        let deadline = Instant::now() + Duration::from_secs(5);
        for depth in [0, 1] {
            let result = bag_empty_id_alphabeta(
                &state, 0, &trie, depth, -100, 100, deadline, &mut 0, &mut 0,
            );
            assert!(matches!(result, Err(IterationStop::Invalid(_))));
        }
        let result = solve_bag_empty_id_exact(&state, 0, &trie, Duration::from_secs(5));
        assert!(result.is_err(), "a failed child must not become a pass or sentinel score");
    }

}
