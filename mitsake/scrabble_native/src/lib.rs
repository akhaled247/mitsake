mod board;
mod endgame;
mod evaluate;
mod gaddag;
mod klv2;
mod game;
mod heuristic;
mod kwg;
mod movegen;
mod parity;
mod py_rng;
mod rules;
mod score;
mod search;
mod trie;

use std::sync::atomic::{AtomicU64, Ordering};

static TRIE_GENERATION: AtomicU64 = AtomicU64::new(0);

pub(crate) fn trie_generation() -> u64 {
    TRIE_GENERATION.load(Ordering::SeqCst)
}

use board::CELLS;
use game::{apply_exchange, apply_pass, apply_play, snapshot_from_python, snapshot_to_dict, IllegalMove};
use gaddag::generate_plays_all_kwg;
use movegen::{generate_plays_all, generate_plays_best, generate_plays_best_static_equity, generate_plays_max_score};
use score::{placement_scored_play, ScoredPlacement};
use kwg::Kwg;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use std::sync::Mutex;
use trie::Trie;

static TRIE: Mutex<Option<Trie>> = Mutex::new(None);
static KWG: Mutex<Option<Kwg>> = Mutex::new(None);

fn with_kwg<F, R>(f: F) -> PyResult<R>
where
    F: FnOnce(&Kwg) -> R,
{
    let kwg_guard = KWG
        .lock()
        .map_err(|_| PyValueError::new_err("kwg lock poisoned"))?;
    let kwg = kwg_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_kwg first"))?;
    Ok(f(kwg))
}

fn with_trie<F, R>(f: F) -> PyResult<R>
where
    F: FnOnce(&Trie) -> R,
{
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    Ok(f(trie))
}

fn parse_board(board: &[u8]) -> PyResult<[u8; CELLS]> {
    if board.len() != CELLS {
        return Err(PyValueError::new_err(format!(
            "board must be {} bytes, got {}",
            CELLS,
            board.len()
        )));
    }
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    Ok(board_arr)
}

fn parse_rack(rack_counts: &[i32]) -> PyResult<[i32; 27]> {
    if rack_counts.len() != 27 {
        return Err(PyValueError::new_err("rack_counts must have length 27"));
    }
    let mut rack = [0i32; 27];
    for (i, &c) in rack_counts.iter().enumerate() {
        rack[i] = c;
    }
    Ok(rack)
}

fn parse_cross_masks(cross_masks: &[u32]) -> PyResult<()> {
    if cross_masks.len() != CELLS * 2 {
        return Err(PyValueError::new_err(format!(
            "cross_masks must have length {}",
            CELLS * 2
        )));
    }
    Ok(())
}

fn scored_to_tuple(
    play: &ScoredPlacement,
) -> (i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>) {
    let direction = if play.horizontal {
        "H".to_string()
    } else {
        "V".to_string()
    };
    (
        play.score,
        play.main_word.clone(),
        play.row,
        play.col,
        direction,
        play.placements.clone(),
        play.words.clone(),
    )
}

#[pyfunction]
fn trie_contains(word: &str) -> PyResult<bool> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before trie_contains"))?;
    let upper = word.to_ascii_uppercase();
    if upper.is_empty() || !upper.chars().all(|c| c.is_ascii_uppercase()) {
        return Ok(false);
    }
    Ok(trie.contains_word(upper.as_bytes()))
}

#[pyfunction]
fn init_kwg(kwg_bytes: &Bound<'_, PyBytes>) -> PyResult<()> {
    let kwg = Kwg::from_bytes(kwg_bytes.as_bytes()).map_err(PyValueError::new_err)?;
    let mut slot = KWG.lock().map_err(|_| PyValueError::new_err("kwg lock poisoned"))?;
    *slot = Some(kwg);
    Ok(())
}

#[pyfunction]
fn init_trie(trie_bytes: &Bound<'_, PyBytes>) -> PyResult<()> {
    let trie = Trie::from_bytes(trie_bytes.as_bytes()).map_err(PyValueError::new_err)?;
    let mut slot = TRIE.lock().map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    *slot = Some(trie);
    TRIE_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(())
}

#[pyfunction]
fn init_nwl23_klv2(kwg_nodes: Vec<u32>, leave_values: Vec<f32>) -> PyResult<()> {
    klv2::init_klv2(kwg_nodes, leave_values).map_err(PyValueError::new_err)?;
    Ok(())
}

#[pyfunction]
fn nwl23_klv2_loaded() -> PyResult<bool> {
    Ok(klv2::is_loaded())
}

#[pyfunction]
fn clear_nwl23_klv2() -> PyResult<()> {
    klv2::clear_klv2();
    Ok(())
}

#[pyfunction]
fn nwl23_macondo_leave(rack: Vec<String>) -> PyResult<f64> {
    let mut machine: Vec<u32> = Vec::new();
    for s in rack {
        if s == "?" {
            machine.push(0);
        } else if s.len() == 1 {
            let c = s.as_bytes()[0];
            if !c.is_ascii_uppercase() {
                return Err(PyValueError::new_err(format!("expected A-Z or ?, got {s}")));
            }
            machine.push((c - b'A' + 1) as u32);
        } else {
            return Err(PyValueError::new_err(format!("expected single-letter token, got {s}")));
        }
    }
    machine.sort_unstable();
    Ok(klv2::leave_for_machine_tiles(&machine).unwrap_or(0.0))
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

#[pyfunction]
fn best_play_static_equity(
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
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let mut rack = [0i32; 27];
    for (i, &c) in rack_counts.iter().enumerate() {
        rack[i] = c;
    }
    let result = generate_plays_best_static_equity(&board_arr, &rack, &cross_masks, trie);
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

#[pyfunction]
fn score_placements(
    board: &[u8],
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
) -> PyResult<Option<(i32, String, Vec<String>, usize, usize, String)>> {
    if board.len() != CELLS {
        return Err(PyValueError::new_err(format!(
            "board must be {} bytes, got {}",
            CELLS,
            board.len()
        )));
    }
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before score_placements"))?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let scored = placement_scored_play(&board_arr, &placements, horizontal, trie);
    Ok(scored.map(|s| {
        let direction = if s.horizontal {
            "H".to_string()
        } else {
            "V".to_string()
        };
        (s.score, s.main_word, s.words, s.row, s.col, direction)
    }))
}

#[pyfunction]
#[pyo3(signature = (
    endgame_mode,
    turn,
    scores,
    consecutive_zeros,
    over,
    rack0,
    rack1,
    bag,
    board,
    rng_state,
    move_kind,
    end_reason = None,
    placements = vec![],
    horizontal = true,
    exchange = vec![],
))]
fn game_apply(
    py: Python<'_>,
    endgame_mode: String,
    turn: usize,
    scores: (i32, i32),
    consecutive_zeros: u32,
    over: bool,
    rack0: Vec<String>,
    rack1: Vec<String>,
    bag: Vec<String>,
    board: &[u8],
    rng_state: Bound<'_, PyAny>,
    move_kind: String,
    end_reason: Option<String>,
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
    exchange: Vec<String>,
) -> PyResult<Py<PyAny>> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before game_apply"))?;
    let mut snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        end_reason,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    let result = match move_kind.as_str() {
        "pass" => apply_pass(&mut snap),
        "exchange" => apply_exchange(py, &mut snap, exchange),
        "play" => apply_play(&mut snap, placements, horizontal, trie),
        other => Err(IllegalMove(format!("unknown move kind {other}"))),
    };
    result.map_err(|e| e.into_pyerr())?;
    snapshot_to_dict(py, &snap)
}

#[pyfunction]
fn play_equity(
    board: &[u8],
    rack_counts: Vec<i32>,
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
) -> PyResult<Option<f64>> {
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let scored = placement_scored_play(&board_arr, &placements, horizontal, trie);
    Ok(scored.map(|s| evaluate::equity(&board_arr, &rack, &s)))
}

#[pyfunction]
fn rank_search_candidates_py(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    candidates: usize,
    candidate_pool: &str,
) -> PyResult<Vec<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let plays = with_trie(|trie| {
        generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays
    })?;
    let ranked = search::rank_search_candidates(
        &board_arr,
        &rack,
        plays,
        candidates,
        candidate_pool,
    )
    .map_err(PyValueError::new_err)?;
    Ok(ranked.iter().map(scored_to_tuple).collect())
}

#[pyfunction]
fn list_plays(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<Vec<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    with_trie(|trie| {
        let all = generate_plays_all(&board_arr, &rack, &cross_masks, trie);
        all.plays.iter().map(scored_to_tuple).collect()
    })
}

#[pyfunction]
fn list_plays_kwg(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<Vec<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before list_plays_kwg"))?;
    with_kwg(|kwg| {
        let all = generate_plays_all_kwg(&board_arr, &rack, &cross_masks, kwg, trie);
        all.plays.iter().map(scored_to_tuple).collect()
    })
}

#[pyfunction]
fn heuristic_choose(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Option<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    with_trie(|trie| {
        heuristic::heuristic_choose(&board_arr, &rack, &cross_masks, trie)
            .map(|p| scored_to_tuple(&p))
    })
}

#[pyfunction]
#[pyo3(signature = (
    endgame_mode,
    turn,
    scores,
    consecutive_zeros,
    over,
    rack0,
    rack1,
    bag,
    board,
    rng_state,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 6,
))]
fn solve_exact_endgame(
    py: Python<'_>,
    endgame_mode: String,
    turn: usize,
    scores: (i32, i32),
    consecutive_zeros: u32,
    over: bool,
    rack0: Vec<String>,
    rack1: Vec<String>,
    bag: Vec<String>,
    board: &[u8],
    rng_state: Bound<'_, PyAny>,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
) -> PyResult<(i32, u64, Option<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>, bool)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before solve_exact_endgame"))?;
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        end_reason,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    let root = root_player.unwrap_or(turn);
    let result = endgame::solve_exact(&snap, root, trie_generation(), trie, max_rack_tiles)
        .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((result.score_diff, result.nodes, play_tuple, result.is_pass))
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, cross_masks, unseen, opponent_rack_size, seed, candidates, trials, reject_score_sacrifice, rng_state, candidate_pool="equity"))]
fn search_choose(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    unseen: Vec<(String, u32)>,
    opponent_rack_size: usize,
    seed: u64,
    candidates: usize,
    trials: usize,
    reject_score_sacrifice: bool,
    rng_state: Bound<'_, PyAny>,
    candidate_pool: &str,
) -> PyResult<(
    Option<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>,
    Py<PyAny>,
)> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let (play, new_rng) = search::search_choose_legacy(
        py,
        &board_arr,
        &rack,
        &cross_masks,
        &unseen,
        opponent_rack_size,
        seed,
        candidates,
        trials,
        reject_score_sacrifice,
        candidate_pool,
        rng_state.into(),
        trie,
    )?;
    Ok((play.map(|p| scored_to_tuple(&p)), new_rng))
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, cross_masks, unseen, opponent_rack_size, bag_count, candidates, trials, cap_ms, reject_score_sacrifice, rng_state, candidate_pool="equity", pair_trial_samples=false, depth2_equity_gap_max=None, match_margin_bias=0.0, trial_rebalance_top_k=0, leave_weighted_rack_sample=0.0, pv_placement_key=None, pv_candidate_first=false, depth2_inner_eval="score", sequential_halving=false, peg1_worlds=false, rollout_depth=2, stop99=false, reply_topk=0, reply_tau=10.0, reply_score_uniform=false, pure_depth2=false, posterior_racks=None, depth2_objective="spread", initial_spread=0.0))]
fn search_choose_depth2(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    unseen: Vec<(String, u32)>,
    opponent_rack_size: usize,
    bag_count: usize,
    candidates: usize,
    trials: usize,
    cap_ms: f64,
    reject_score_sacrifice: bool,
    rng_state: Bound<'_, PyAny>,
    candidate_pool: &str,
    pair_trial_samples: bool,
    depth2_equity_gap_max: Option<f64>,
    match_margin_bias: f64,
    trial_rebalance_top_k: usize,
    leave_weighted_rack_sample: f64,
    pv_placement_key: Option<Vec<(usize, usize, u8, bool)>>,
    pv_candidate_first: bool,
    depth2_inner_eval: &str,
    sequential_halving: bool,
    peg1_worlds: bool,
    rollout_depth: usize,
    stop99: bool,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    pure_depth2: bool,
    posterior_racks: Option<Vec<(Vec<String>, f64)>>,
    depth2_objective: &str,
    initial_spread: f64,
) -> PyResult<(
    Option<(i32, String, usize, usize, String, Vec<(usize, usize, u8, bool)>, Vec<String>)>,
    Py<PyAny>,
    bool,
    u32,
    u32,
    bool,
)> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    if let Some(particles) = posterior_racks.as_ref() {
        if pair_trial_samples || particles.is_empty() {
            return Err(PyValueError::new_err(
                "posterior_racks requires non-empty particles and pair_trial_samples=false",
            ));
        }
        if particles.iter().any(|(rack, weight)| {
            rack.len() != opponent_rack_size || !weight.is_finite() || *weight < 0.0
        }) || particles.iter().map(|(_, weight)| *weight).sum::<f64>() <= 0.0
        {
            return Err(PyValueError::new_err("invalid posterior_racks"));
        }
    }
    let (play, new_rng, diag) = search::search_choose_depth2(
        py,
        &board_arr,
        &rack,
        &cross_masks,
        &unseen,
        opponent_rack_size,
        bag_count,
        candidates,
        trials,
        cap_ms,
        reject_score_sacrifice,
        candidate_pool,
        pair_trial_samples,
        depth2_equity_gap_max,
        match_margin_bias,
        trial_rebalance_top_k,
        leave_weighted_rack_sample,
        pv_placement_key.as_deref().unwrap_or(&[]),
        pv_candidate_first,
        depth2_inner_eval,
        sequential_halving,
        peg1_worlds,
        rollout_depth,
        stop99,
        reply_topk,
        reply_tau,
        reply_score_uniform,
        pure_depth2,
        posterior_racks.as_deref(),
        depth2_objective,
        initial_spread,
        rng_state.into(),
        trie,
    )?;
    Ok((
        play.map(|p| scored_to_tuple(&p)),
        new_rng,
        diag.depth2_cap_hit,
        diag.depth2_trials_full,
        diag.depth2_trials_fallback_depth1,
        diag.depth2_equity_gated,
    ))
}

#[pymodule]
fn scrabble_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(trie_contains, m)?)?;
    m.add_function(wrap_pyfunction!(init_trie, m)?)?;
    m.add_function(wrap_pyfunction!(init_kwg, m)?)?;
    m.add_function(wrap_pyfunction!(init_nwl23_klv2, m)?)?;
    m.add_function(wrap_pyfunction!(nwl23_klv2_loaded, m)?)?;
    m.add_function(wrap_pyfunction!(clear_nwl23_klv2, m)?)?;
    m.add_function(wrap_pyfunction!(nwl23_macondo_leave, m)?)?;
    m.add_function(wrap_pyfunction!(max_play_score, m)?)?;
    m.add_function(wrap_pyfunction!(best_play, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_static_equity, m)?)?;
    m.add_function(wrap_pyfunction!(score_placements, m)?)?;
    m.add_function(wrap_pyfunction!(game_apply, m)?)?;
    m.add_function(wrap_pyfunction!(play_equity, m)?)?;
    m.add_function(wrap_pyfunction!(rank_search_candidates_py, m)?)?;
    m.add_function(wrap_pyfunction!(list_plays, m)?)?;
    m.add_function(wrap_pyfunction!(list_plays_kwg, m)?)?;
    m.add_function(wrap_pyfunction!(heuristic_choose, m)?)?;
    m.add_function(wrap_pyfunction!(search_choose, m)?)?;
    m.add_function(wrap_pyfunction!(search_choose_depth2, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame, m)?)?;
    Ok(())
}
