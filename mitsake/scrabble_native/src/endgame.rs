//! Exact endgame minimax when the bag is empty and ≤6 tiles remain on both racks.

use std::collections::HashMap;

use crate::board::{pack_cross_masks, CELLS};
use crate::game::{apply_pass, apply_play, GameSnapshot};
use crate::movegen::generate_plays_all;
use crate::rules::Tile;
use crate::score::ScoredPlacement;
use crate::trie::Trie;
use pyo3::Python;

pub const EXACT_ENDGAME_TILE_THRESHOLD: usize = 6;

#[derive(Clone)]
pub struct EndgameSolveResult {
    pub score_diff: i32,
    pub best_play: Option<ScoredPlacement>,
    pub is_pass: bool,
    pub nodes: u64,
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

#[derive(Clone, Hash, PartialEq, Eq)]
struct StateKey {
    lex_generation: u64,
    root_player: usize,
    board: [u8; CELLS],
    rack0: Vec<String>,
    rack1: Vec<String>,
    turn: usize,
    scores: (i32, i32),
    consecutive_zeros: u32,
    over: bool,
    end_reason: Option<String>,
}

fn state_key(snap: &GameSnapshot, root_player: usize, lex_generation: u64) -> StateKey {
    StateKey {
        lex_generation,
        root_player,
        board: snap.board,
        rack0: sorted_rack_tokens(&snap.racks[0]),
        rack1: sorted_rack_tokens(&snap.racks[1]),
        turn: snap.turn,
        scores: (snap.scores[0], snap.scores[1]),
        consecutive_zeros: snap.consecutive_zeros,
        over: snap.over,
        end_reason: snap.end_reason.clone(),
    }
}

enum Action {
    Play(ScoredPlacement),
    Pass,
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
        Action::Play(play) => apply_play(snap, play.placements.clone(), play.horizontal, trie)
            .map_err(|e| e.0),
    }
}

fn alphabeta(
    snap: &GameSnapshot,
    root_player: usize,
    lex_generation: u64,
    trie: &Trie,
    memo: &mut HashMap<StateKey, i32>,
    alpha: i32,
    beta: i32,
    nodes: &mut u64,
) -> i32 {
    *nodes += 1;
    let key = state_key(snap, root_player, lex_generation);
    if let Some(cached) = memo.get(&key) {
        return *cached;
    }
    if snap.over {
        let value = utility(snap, root_player);
        memo.insert(key, value);
        return value;
    }
    let actions = legal_actions(snap, trie);
    let value = if snap.turn == root_player {
        let mut best = -1_000_000_000;
        let mut a = alpha;
        for action in &actions {
            let mut child = clone_for_search(snap);
            if apply_action(&mut child, action, trie).is_err() {
                continue;
            }
            let v = alphabeta(&child, root_player, lex_generation, trie, memo, a, beta, nodes);
            best = best.max(v);
            a = a.max(best);
            if a >= beta {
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
            let v = alphabeta(&child, root_player, lex_generation, trie, memo, alpha, b, nodes);
            best = best.min(v);
            b = b.min(best);
            if alpha >= b {
                break;
            }
        }
        best
    };
    memo.insert(key, value);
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
        return Err(
            "exact solver requires an unfinished position with an empty bag".to_string(),
        );
    }
    let mut memo: HashMap<StateKey, i32> = HashMap::new();
    let actions = legal_actions(snap, trie);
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
