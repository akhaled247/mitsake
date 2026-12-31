//! Game state and step semantics (R1-3).

use crate::board::{BOARD_SIZE, CELLS};
use crate::rules::{
    rack_value, Tile, ENDGAME_DOUBLE, ENDGAME_TRANSFER, EXCHANGE_MIN_BAG, RACK_SIZE,
    TILE_DISTRIBUTION, ZERO_TURNS_TO_END,
};
use crate::score::placement_scored_play;
use crate::trie::Trie;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::{PyAny, PyList};

#[derive(Debug)]
pub struct GameSnapshot {
    pub endgame_mode: String,
    pub turn: usize,
    pub scores: [i32; 2],
    pub consecutive_zeros: u32,
    pub over: bool,
    pub end_reason: Option<String>,
    pub racks: [Vec<Tile>; 2],
    pub bag: Vec<Tile>,
    pub board: [u8; CELLS],
    pub rng_state: Py<PyAny>,
}

#[derive(Debug)]
pub struct IllegalMove(pub String);

impl IllegalMove {
    pub fn into_pyerr(self) -> PyErr {
        PyValueError::new_err(self.0)
    }
}

fn parse_tiles(tokens: &[String]) -> Result<Vec<Tile>, IllegalMove> {
    let mut out = Vec::with_capacity(tokens.len());
    for t in tokens {
        let tile = Tile::from_token(t).ok_or_else(|| IllegalMove(format!("bad tile token {t}")))?;
        if tile.is_blank && !tile.rack_blank {
            return Err(IllegalMove("designated blank off board".to_string()));
        }
        out.push(tile);
    }
    Ok(out)
}

fn tile_counts(
    board: &[u8; CELLS],
    racks: &[Vec<Tile>; 2],
    bag: &[Tile],
) -> Result<[u16; 27], IllegalMove> {
    let mut counts = [0u16; 27];
    for rack in racks {
        for tile in rack {
            let index = if tile.is_blank {
                26
            } else {
                let idx = tile.letter_idx as usize;
                if idx >= 26 {
                    return Err(IllegalMove(format!("invalid rack tile letter index {idx}")));
                }
                idx
            };
            counts[index] = counts[index].saturating_add(1);
        }
    }
    for tile in bag {
        let index = if tile.is_blank {
            26
        } else {
            let idx = tile.letter_idx as usize;
            if idx >= 26 {
                return Err(IllegalMove(format!("invalid bag tile letter index {idx}")));
            }
            idx
        };
        counts[index] = counts[index].saturating_add(1);
    }
    for &cell in board {
        if cell == 0 {
            continue;
        }
        let idx = (cell & 0x7f) as usize;
        if !(1..=26).contains(&idx) {
            return Err(IllegalMove(format!("invalid board cell {cell}")));
        }
        let index = if (cell & 0x80) != 0 { 26 } else { idx - 1 };
        counts[index] = counts[index].saturating_add(1);
    }
    Ok(counts)
}

fn assert_invariant(
    board: &[u8; CELLS],
    racks: &[Vec<Tile>; 2],
    bag: &[Tile],
) -> Result<(), IllegalMove> {
    let counts = tile_counts(board, racks, bag)?;
    for index in 0..27 {
        if counts[index] != TILE_DISTRIBUTION[index] as u16 {
            return Err(IllegalMove(format!(
                "tile invariant broken at index {index}: got {}, expected {}",
                counts[index], TILE_DISTRIBUTION[index]
            )));
        }
    }
    Ok(())
}

fn assert_transition_invariant(
    before: &[u16; 27],
    board: &[u8; CELLS],
    racks: &[Vec<Tile>; 2],
    bag: &[Tile],
) -> Result<(), IllegalMove> {
    let after = tile_counts(board, racks, bag)?;
    if after != *before {
        return Err(IllegalMove(
            "tile transition changed the physical tile multiset".to_string(),
        ));
    }
    Ok(())
}

pub fn clone_snapshot(py: Python<'_>, snap: &GameSnapshot) -> GameSnapshot {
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
        rng_state: snap.rng_state.clone_ref(py),
    }
}

fn py_shuffle_bag(
    py: Python<'_>,
    rng_state: &Bound<'_, PyAny>,
    bag: &mut Vec<Tile>,
) -> Result<Py<PyAny>, PyErr> {
    let random = py.import("random")?;
    let rnd = random.getattr("Random")?.call0()?;
    rnd.call_method1("setstate", (rng_state,))?;
    let tokens: Vec<String> = bag.iter().map(|t| t.token()).collect();
    let py_bag = PyList::new(py, &tokens)?;
    rnd.call_method1("shuffle", (py_bag.clone(),))?;
    let mut new_bag = Vec::with_capacity(py_bag.len());
    for item in py_bag.iter() {
        let s: String = item.extract()?;
        new_bag
            .push(Tile::from_token(&s).ok_or_else(|| PyValueError::new_err("bad shuffled token"))?);
    }
    *bag = new_bag;
    let new_state = rnd.call_method0("getstate")?.unbind();
    Ok(new_state)
}

fn take_placements(
    rack: &mut Vec<Tile>,
    placements: &[(usize, usize, u8, bool)],
) -> Result<(), IllegalMove> {
    let mut used = vec![false; rack.len()];
    for &(row, col, letter_idx, is_blank) in placements {
        let _ = (row, col);
        let mut found: Option<usize> = None;
        for (index, tile) in rack.iter().enumerate() {
            if used[index] {
                continue;
            }
            if is_blank && tile.is_blank {
                found = Some(index);
                break;
            }
            if !is_blank && !tile.is_blank && tile.letter_idx == letter_idx {
                found = Some(index);
                break;
            }
        }
        if found.is_none() {
            let need = if is_blank {
                format!("{}", (b'a' + letter_idx) as char)
            } else {
                format!("{}", (b'A' + letter_idx) as char)
            };
            return Err(IllegalMove(format!("rack does not have {need}")));
        }
        used[found.unwrap()] = true;
    }
    let mut remove: Vec<usize> = used
        .iter()
        .enumerate()
        .filter_map(|(i, u)| if *u { Some(i) } else { None })
        .collect();
    remove.sort_by(|a, b| b.cmp(a));
    for idx in remove {
        rack.remove(idx);
    }
    Ok(())
}

fn take_letters(rack: &mut Vec<Tile>, letters: &[String]) -> Result<Vec<Tile>, IllegalMove> {
    let mut selected: Vec<usize> = Vec::with_capacity(letters.len());
    let mut used = vec![false; rack.len()];
    for letter in letters {
        let mut found: Option<usize> = None;
        for (index, tile) in rack.iter().enumerate() {
            if used[index] {
                continue;
            }
            if letter == "?" && tile.rack_blank {
                found = Some(index);
                break;
            }
            if letter != "?" && !tile.is_blank && tile.token() == *letter {
                found = Some(index);
                break;
            }
        }
        let Some(index) = found else {
            return Err(IllegalMove(format!(
                "rack does not have {letter} to exchange"
            )));
        };
        used[index] = true;
        selected.push(index);
    }
    let removed: Vec<Tile> = selected.iter().map(|&index| rack[index]).collect();
    let mut ordered = selected.clone();
    ordered.sort_by(|a, b| b.cmp(a));
    for index in ordered {
        rack.remove(index);
    }
    Ok(removed)
}

fn draw(bag: &mut Vec<Tile>, count: usize) -> Vec<Tile> {
    let mut drawn = Vec::new();
    for _ in 0..count {
        if bag.is_empty() {
            break;
        }
        drawn.push(bag.pop().unwrap());
    }
    drawn
}

fn settle_playout(
    endgame_mode: &str,
    player: usize,
    scores: &mut [i32; 2],
    racks: &[Vec<Tile>; 2],
) -> Result<(), IllegalMove> {
    let opponent = 1 - player;
    let rack_value = rack_value(&racks[opponent]);
    if endgame_mode == ENDGAME_DOUBLE {
        scores[player] += 2 * rack_value;
    } else if endgame_mode == ENDGAME_TRANSFER {
        scores[player] += rack_value;
        scores[opponent] -= rack_value;
    } else {
        return Err(IllegalMove(format!("unknown endgame mode {endgame_mode}")));
    }
    Ok(())
}

fn settle_six_zeros(scores: &mut [i32; 2], racks: &[Vec<Tile>; 2]) {
    for player in 0..2 {
        scores[player] -= rack_value(&racks[player]);
    }
}

#[allow(clippy::too_many_arguments)]
fn finish_turn_fields(
    endgame_mode: &str,
    player: usize,
    score: i32,
    scores: &mut [i32; 2],
    consecutive_zeros: &mut u32,
    over: &mut bool,
    end_reason: &mut Option<String>,
    turn: &mut usize,
    racks: &[Vec<Tile>; 2],
) -> Result<(), IllegalMove> {
    scores[player] += score;
    if score == 0 {
        *consecutive_zeros += 1;
    } else {
        *consecutive_zeros = 0;
    }
    let mut ended: Option<String> = None;
    if racks[player].is_empty() {
        settle_playout(endgame_mode, player, scores, racks)?;
        ended = Some("playout".to_string());
    } else if *consecutive_zeros >= ZERO_TURNS_TO_END {
        settle_six_zeros(scores, racks);
        ended = Some("six_zeros".to_string());
    }
    if let Some(reason) = ended {
        *over = true;
        *end_reason = Some(reason);
        return Ok(());
    }
    *turn = 1 - player;
    Ok(())
}

fn finish_turn(snap: &mut GameSnapshot, score: i32) -> Result<(), IllegalMove> {
    let player = snap.turn;
    finish_turn_fields(
        &snap.endgame_mode,
        player,
        score,
        &mut snap.scores,
        &mut snap.consecutive_zeros,
        &mut snap.over,
        &mut snap.end_reason,
        &mut snap.turn,
        &snap.racks,
    )
}

pub fn apply_pass(snap: &mut GameSnapshot) -> Result<(), IllegalMove> {
    if snap.over {
        return Err(IllegalMove("the game is over".to_string()));
    }
    if snap.endgame_mode != ENDGAME_DOUBLE && snap.endgame_mode != ENDGAME_TRANSFER {
        return Err(IllegalMove(format!(
            "unknown endgame mode {}",
            snap.endgame_mode
        )));
    }
    let before = tile_counts(&snap.board, &snap.racks, &snap.bag)?;
    let player = snap.turn;
    let mut turn = snap.turn;
    let mut scores = snap.scores;
    let mut consecutive_zeros = snap.consecutive_zeros;
    let mut over = snap.over;
    let mut end_reason = snap.end_reason.clone();
    finish_turn_fields(
        &snap.endgame_mode,
        player,
        0,
        &mut scores,
        &mut consecutive_zeros,
        &mut over,
        &mut end_reason,
        &mut turn,
        &snap.racks,
    )?;
    assert_transition_invariant(&before, &snap.board, &snap.racks, &snap.bag)?;
    snap.turn = turn;
    snap.scores = scores;
    snap.consecutive_zeros = consecutive_zeros;
    snap.over = over;
    snap.end_reason = end_reason;
    Ok(())
}

pub fn apply_exchange(
    py: Python<'_>,
    snap: &mut GameSnapshot,
    letters: Vec<String>,
) -> Result<(), IllegalMove> {
    if snap.over {
        return Err(IllegalMove("the game is over".to_string()));
    }
    if snap.endgame_mode != ENDGAME_DOUBLE && snap.endgame_mode != ENDGAME_TRANSFER {
        return Err(IllegalMove(format!(
            "unknown endgame mode {}",
            snap.endgame_mode
        )));
    }
    if snap.bag.len() < EXCHANGE_MIN_BAG {
        return Err(IllegalMove(format!(
            "exchange requires at least {EXCHANGE_MIN_BAG} tiles in the bag, bag has {}",
            snap.bag.len()
        )));
    }
    if letters.is_empty() {
        return Err(IllegalMove("exchange needs at least one tile".to_string()));
    }
    let before = tile_counts(&snap.board, &snap.racks, &snap.bag)?;
    let player = snap.turn;
    let mut next = clone_snapshot(py, snap);
    let removed = take_letters(&mut next.racks[player], &letters)?;
    let drawn = draw(&mut next.bag, removed.len());
    next.racks[player].extend(drawn);
    next.bag.extend(removed);
    let rng_state = next.rng_state.clone_ref(py);
    next.rng_state = py_shuffle_bag(py, rng_state.bind(py), &mut next.bag)
        .map_err(|e| IllegalMove(e.to_string()))?;
    finish_turn(&mut next, 0)?;
    assert_transition_invariant(&before, &next.board, &next.racks, &next.bag)?;
    *snap = next;
    Ok(())
}

pub fn apply_play(
    snap: &mut GameSnapshot,
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
    trie: &Trie,
) -> Result<(), IllegalMove> {
    if snap.over {
        return Err(IllegalMove("the game is over".to_string()));
    }
    if snap.endgame_mode != ENDGAME_DOUBLE && snap.endgame_mode != ENDGAME_TRANSFER {
        return Err(IllegalMove(format!(
            "unknown endgame mode {}",
            snap.endgame_mode
        )));
    }
    let before = tile_counts(&snap.board, &snap.racks, &snap.bag)?;
    if !crate::score::valid_placement(&snap.board, &placements, horizontal, true) {
        return Err(IllegalMove("illegal play geometry or connection".to_string()));
    }
    let scored = placement_scored_play(&snap.board, &placements, horizontal, trie)
        .ok_or_else(|| IllegalMove("illegal play".to_string()))?;
    let player = snap.turn;
    let mut racks = [snap.racks[0].clone(), snap.racks[1].clone()];
    take_placements(&mut racks[player], &placements)?;
    let mut board = snap.board;
    for &(row, col, letter_idx, is_blank) in &placements {
        let tile = Tile {
            letter_idx,
            is_blank,
            rack_blank: false,
        };
        board[row * BOARD_SIZE + col] = tile.to_board_cell();
    }
    let mut bag = snap.bag.clone();
    let need = RACK_SIZE.saturating_sub(racks[player].len());
    racks[player].extend(draw(&mut bag, need));
    let mut turn = snap.turn;
    let mut scores = snap.scores;
    let mut consecutive_zeros = snap.consecutive_zeros;
    let mut over = snap.over;
    let mut end_reason = snap.end_reason.clone();
    finish_turn_fields(
        &snap.endgame_mode,
        player,
        scored.score,
        &mut scores,
        &mut consecutive_zeros,
        &mut over,
        &mut end_reason,
        &mut turn,
        &racks,
    )?;
    assert_transition_invariant(&before, &board, &racks, &bag)?;
    snap.turn = turn;
    snap.scores = scores;
    snap.consecutive_zeros = consecutive_zeros;
    snap.over = over;
    snap.end_reason = end_reason;
    snap.racks = racks;
    snap.bag = bag;
    snap.board = board;
    Ok(())
}

pub fn snapshot_from_python(
    _py: Python<'_>,
    endgame_mode: String,
    turn: usize,
    scores: [i32; 2],
    consecutive_zeros: u32,
    over: bool,
    end_reason: Option<String>,
    rack0: Vec<String>,
    rack1: Vec<String>,
    bag: Vec<String>,
    board: &[u8],
    rng_state: Bound<'_, PyAny>,
) -> Result<GameSnapshot, IllegalMove> {
    if board.len() != CELLS {
        return Err(IllegalMove(format!("board must be {CELLS} bytes")));
    }
    if turn > 1 {
        return Err(IllegalMove(format!("turn must be 0 or 1, got {turn}")));
    }
    if endgame_mode != ENDGAME_DOUBLE && endgame_mode != ENDGAME_TRANSFER {
        return Err(IllegalMove(format!("unknown endgame mode {endgame_mode}")));
    }
    if !crate::rules::valid_scores(scores) {
        return Err(IllegalMove("scores outside supported game range".to_string()));
    }
    if !over && (end_reason.is_some() || rack0.is_empty() || rack1.is_empty()) {
        return Err(IllegalMove("inconsistent live game status".to_string()));
    }
    if over {
        let empty = [rack0.is_empty(), rack1.is_empty()];
        let valid = match end_reason.as_deref() {
            Some("playout") => bag.is_empty() && empty[turn] && !empty[1 - turn],
            Some("six_zeros") => !empty.contains(&true) && consecutive_zeros == ZERO_TURNS_TO_END,
            Some("turn_limit") => !empty.contains(&true) && consecutive_zeros < ZERO_TURNS_TO_END,
            _ => false,
        };
        if !valid {
            return Err(IllegalMove("game is over with inconsistent terminal status".to_string()));
        }
    }
    if rack0.len() > RACK_SIZE || rack1.len() > RACK_SIZE {
        return Err(IllegalMove("rack exceeds 7 tiles".to_string()));
    }
    if consecutive_zeros > ZERO_TURNS_TO_END || (!over && consecutive_zeros == ZERO_TURNS_TO_END) {
        return Err(IllegalMove(format!(
            "invalid consecutive_zeros {consecutive_zeros} for over={over}"
        )));
    }
    let rack0_tiles = parse_tiles(&rack0)?;
    let rack1_tiles = parse_tiles(&rack1)?;
    let bag_tiles = parse_tiles(&bag)?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let snap = GameSnapshot {
        endgame_mode,
        turn,
        scores,
        consecutive_zeros,
        over,
        end_reason,
        racks: [rack0_tiles, rack1_tiles],
        bag: bag_tiles,
        board: board_arr,
        rng_state: rng_state.unbind(),
    };
    assert_invariant(&snap.board, &snap.racks, &snap.bag)?;
    Ok(snap)
}

pub fn snapshot_to_dict(py: Python<'_>, snap: &GameSnapshot) -> PyResult<Py<PyAny>> {
    use pyo3::types::PyDict;
    let rack0: Vec<String> = snap.racks[0].iter().map(|t| t.token()).collect();
    let rack1: Vec<String> = snap.racks[1].iter().map(|t| t.token()).collect();
    let bag: Vec<String> = snap.bag.iter().map(|t| t.token()).collect();
    let dict = PyDict::new(py);
    dict.set_item("turn", snap.turn)?;
    dict.set_item("scores", [snap.scores[0], snap.scores[1]])?;
    dict.set_item("consecutive_zeros", snap.consecutive_zeros)?;
    dict.set_item("over", snap.over)?;
    dict.set_item("end_reason", snap.end_reason.clone())?;
    dict.set_item("rack0", PyList::new(py, rack0)?)?;
    dict.set_item("rack1", PyList::new(py, rack1)?)?;
    dict.set_item("bag", PyList::new(py, bag)?)?;
    dict.set_item("board", snap.board.to_vec())?;
    dict.set_item("rng_state", snap.rng_state.bind(py))?;
    Ok(dict.into())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn physical_board() -> [u8; CELLS] {
        let mut board = [0u8; CELLS];
        let mut index = 0usize;
        for (letter_idx, &count) in TILE_DISTRIBUTION.iter().enumerate() {
            for _ in 0..count {
                let tile = if letter_idx == 26 {
                    Tile {
                        letter_idx: 0,
                        is_blank: true,
                        rack_blank: false,
                    }
                } else {
                    Tile {
                        letter_idx: letter_idx as u8,
                        is_blank: false,
                        rack_blank: false,
                    }
                };
                board[index] = tile.to_board_cell();
                index += 1;
            }
        }
        board
    }

    #[test]
    fn exact_physical_invariant_rejects_letter_substitution() {
        let board = physical_board();
        let racks: [Vec<Tile>; 2] = [vec![], vec![]];
        let bag: Vec<Tile> = vec![];
        assert_invariant(&board, &racks, &bag).unwrap();
        let mut corrupted = board;
        corrupted[0] = Tile::from_token("Z").unwrap().to_board_cell();
        let error = assert_invariant(&corrupted, &racks, &bag).unwrap_err();
        assert!(error.0.contains("tile invariant broken"));
    }

    #[test]
    fn transition_invariant_rejects_multiset_change() {
        let board = physical_board();
        let racks: [Vec<Tile>; 2] = [vec![], vec![]];
        let bag: Vec<Tile> = vec![];
        let before = tile_counts(&board, &racks, &bag).unwrap();
        assert_transition_invariant(&before, &board, &racks, &bag).unwrap();
        let mut corrupted = board;
        let original_cell = corrupted[0];
        corrupted[0] = if original_cell == Tile::from_token("Z").unwrap().to_board_cell() {
            Tile::from_token("A").unwrap().to_board_cell()
        } else {
            Tile::from_token("Z").unwrap().to_board_cell()
        };
        assert!(assert_transition_invariant(&before, &corrupted, &racks, &bag).is_err());
    }

    #[test]
    fn take_letters_validates_all_letters_before_mutation() {
        let mut rack = vec![
            Tile::from_token("A").unwrap(),
            Tile::from_token("T").unwrap(),
        ];
        let before: Vec<String> = rack.iter().map(Tile::token).collect();
        let error = take_letters(
            &mut rack,
            &["A".to_string(), "Z".to_string()],
        )
        .unwrap_err();
        assert!(error.0.contains("rack does not have Z"));
        assert_eq!(rack.iter().map(Tile::token).collect::<Vec<_>>(), before);

        let error = take_letters(&mut rack, &["A".to_string(), "A".to_string()]).unwrap_err();
        assert!(error.0.contains("rack does not have A"));
        assert_eq!(rack.iter().map(Tile::token).collect::<Vec<_>>(), before);
    }
}
