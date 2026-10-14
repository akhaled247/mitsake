mod board;
mod movegen;
mod score;
mod trie;

use board::CELLS;
use movegen::{generate_plays_best, generate_plays_max_score};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use std::sync::Mutex;
use trie::Trie;

static TRIE: Mutex<Option<Trie>> = Mutex::new(None);

#[pyfunction]
fn init_trie(trie_bytes: &Bound<'_, PyBytes>) -> PyResult<()> {
    let trie = Trie::from_bytes(trie_bytes.as_bytes()).map_err(PyValueError::new_err)?;
    let mut slot = TRIE.lock().map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    *slot = Some(trie);
    Ok(())
}

#[pyfunction]
fn max_play_score(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<(i32, i32)> {
    if board.len() != CELLS {
        return Err(PyValueError::new_err(format!(
            "board must be {} bytes, got {}",
            CELLS,
            board.len()
        )));
    }
    if rack_counts.len() != 27 {
        return Err(PyValueError::new_err("rack_counts must have length 27"));
    }
    if cross_masks.len() != CELLS * 2 {
        return Err(PyValueError::new_err(format!(
            "cross_masks must have length {}",
            CELLS * 2
        )));
    }
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before max_play_score"))?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let mut rack = [0i32; 27];
    for (i, &c) in rack_counts.iter().enumerate() {
        rack[i] = c;
    }
    let result = generate_plays_max_score(&board_arr, &rack, &cross_masks, trie);
    Ok((result.max_score, result.count))
}

#[pyfunction]
fn best_play(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<Option<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, i32)>> {
    if board.len() != CELLS {
        return Err(PyValueError::new_err(format!(
            "board must be {} bytes, got {}",
            CELLS,
            board.len()
        )));
    }
    if rack_counts.len() != 27 {
        return Err(PyValueError::new_err("rack_counts must have length 27"));
    }
    if cross_masks.len() != CELLS * 2 {
        return Err(PyValueError::new_err(format!(
            "cross_masks must have length {}",
            CELLS * 2
        )));
    }
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before best_play"))?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let mut rack = [0i32; 27];
    for (i, &c) in rack_counts.iter().enumerate() {
        rack[i] = c;
    }
    let result = generate_plays_best(&board_arr, &rack, &cross_masks, trie);
    Ok(result.best.map(|play| {
        let direction = if play.horizontal {
            "H".to_string()
        } else {
            "V".to_string()
        };
        (
            play.score,
            play.main_word,
            play.row,
            play.col,
            direction,
            play.placements,
            result.count,
        )
    }))
}

#[pymodule]
fn scrabble_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(init_trie, m)?)?;
    m.add_function(wrap_pyfunction!(max_play_score, m)?)?;
    m.add_function(wrap_pyfunction!(best_play, m)?)?;
    Ok(())
}
