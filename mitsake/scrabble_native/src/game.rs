//! Game state and step semantics (R1-3).

use crate::board::{BOARD_SIZE, CELLS};
use crate::rules::{
    rack_value, Tile, ENDGAME_DOUBLE, ENDGAME_TRANSFER, EXCHANGE_MIN_BAG, RACK_SIZE, TILE_COUNT,
    ZERO_TURNS_TO_END,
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
        out.push(tile);
    }
    Ok(out)
}

fn tile_total(board: &[u8; CELLS], racks: &[Vec<Tile>; 2], bag: &[Tile]) -> usize {
    let on_board = board.iter().filter(|c| **c != 0).count();
    racks[0].len() + racks[1].len() + bag.len() + on_board
}

fn blank_total(board: &[u8; CELLS], racks: &[Vec<Tile>; 2], bag: &[Tile]) -> usize {
    let mut n = 0usize;
    for rack in racks {
        for t in rack {
            if t.is_blank {
                n += 1;
            }
        }
    }
    for t in bag {
        if t.is_blank {
            n += 1;
        }
    }
    for &cell in board {
        if cell != 0 && (cell & 0x80) != 0 {
            n += 1;
        }
    }
    n
}

fn assert_invariant(
    board: &[u8; CELLS],
    racks: &[Vec<Tile>; 2],
    bag: &[Tile],
) -> Result<(), IllegalMove> {
    let total = tile_total(board, racks, bag);
    let blanks = blank_total(board, racks, bag);
    if total != TILE_COUNT || blanks != 2 {
        return Err(IllegalMove(format!(
            "tile invariant broken: tiles={total} blanks={blanks}"
        )));
    }
    Ok(())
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
    let mut removed = Vec::with_capacity(letters.len());
    for letter in letters {
        let mut found: Option<usize> = None;
        for (index, tile) in rack.iter().enumerate() {
            if letter == "?" && tile.rack_blank {
                found = Some(index);
                break;
            }
            if letter != "?" && !tile.is_blank && tile.token() == *letter {
                found = Some(index);
                break;
            }
        }
        if found.is_none() {
            return Err(IllegalMove(format!(
                "rack does not have {letter} to exchange"
            )));
        }
        removed.push(rack.remove(found.unwrap()));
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

fn finish_turn(snap: &mut GameSnapshot, score: i32) -> Result<(), IllegalMove> {
    let player = snap.turn;
    snap.scores[player] += score;
    if score == 0 {
        snap.consecutive_zeros += 1;
    } else {
        snap.consecutive_zeros = 0;
    }
    let mut ended: Option<String> = None;
    if snap.racks[player].is_empty() {
        settle_playout(&snap.endgame_mode, player, &mut snap.scores, &snap.racks)?;
        ended = Some("playout".to_string());
    } else if snap.consecutive_zeros >= ZERO_TURNS_TO_END {
        settle_six_zeros(&mut snap.scores, &snap.racks);
        ended = Some("six_zeros".to_string());
    }
    if let Some(reason) = ended {
        snap.over = true;
        snap.end_reason = Some(reason);
        return Ok(());
    }
    snap.turn = 1 - player;
    Ok(())
}

pub fn apply_pass(snap: &mut GameSnapshot) -> Result<(), IllegalMove> {
    if snap.over {
        return Err(IllegalMove("the game is over".to_string()));
    }
    finish_turn(snap, 0)?;
    assert_invariant(&snap.board, &snap.racks, &snap.bag)?;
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
    if snap.bag.len() < EXCHANGE_MIN_BAG {
        return Err(IllegalMove(format!(
            "exchange requires at least {EXCHANGE_MIN_BAG} tiles in the bag, bag has {}",
            snap.bag.len()
        )));
    }
    if letters.is_empty() {
        return Err(IllegalMove("exchange needs at least one tile".to_string()));
    }
    let player = snap.turn;
    let removed = take_letters(&mut snap.racks[player], &letters)?;
    let drawn = draw(&mut snap.bag, removed.len());
    snap.racks[player].extend(drawn);
    snap.bag.extend(removed);
    let rng = snap.rng_state.bind(py);
    snap.rng_state =
        py_shuffle_bag(py, rng, &mut snap.bag).map_err(|e| IllegalMove(e.to_string()))?;
    finish_turn(snap, 0)?;
    assert_invariant(&snap.board, &snap.racks, &snap.bag)?;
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
    let scored = placement_scored_play(&snap.board, &placements, horizontal, trie)
        .ok_or_else(|| IllegalMove("illegal play".to_string()))?;
    let player = snap.turn;
    take_placements(&mut snap.racks[player], &placements)?;
    for &(row, col, letter_idx, is_blank) in &placements {
        let tile = Tile {
            letter_idx,
            is_blank,
            rack_blank: false,
        };
        snap.board[row * BOARD_SIZE + col] = tile.to_board_cell();
    }
    let need = RACK_SIZE - snap.racks[player].len();
    snap.racks[player].extend(draw(&mut snap.bag, need));
    finish_turn(snap, scored.score)?;
    assert_invariant(&snap.board, &snap.racks, &snap.bag)?;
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
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let snap = GameSnapshot {
        endgame_mode,
        turn,
        scores,
        consecutive_zeros,
        over,
        end_reason,
        racks: [parse_tiles(&rack0)?, parse_tiles(&rack1)?],
        bag: parse_tiles(&bag)?,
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
