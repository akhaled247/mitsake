mod bag_empty_id_exact;
mod bai;
mod board;
mod endgame;
mod evaluate;
mod fast_endgame;
mod gaddag;
mod game;
mod heuristic;
mod ismcts;
mod klv2;
mod kwg;
mod mccfr;
mod movegen;
mod parity;
mod py_rng;
mod rules;
mod score;
mod search;
mod trie;

use std::sync::atomic::{AtomicU64, Ordering};

static TRIE_GENERATION: AtomicU64 = AtomicU64::new(0);
static KLV2_GENERATION: AtomicU64 = AtomicU64::new(0);
static KWG_GENERATION: AtomicU64 = AtomicU64::new(0);
static GADDAG_GENERATION: AtomicU64 = AtomicU64::new(0);

/// Let the Python bridge detect intervening direct calls to the initializers.
#[pyfunction]
fn asset_generations() -> (u64, u64, u64, u64) {
    (
        trie_generation(),
        KLV2_GENERATION.load(Ordering::SeqCst),
        KWG_GENERATION.load(Ordering::SeqCst),
        GADDAG_GENERATION.load(Ordering::SeqCst),
    )
}

pub(crate) fn trie_generation() -> u64 {
    TRIE_GENERATION.load(Ordering::SeqCst)
}

use board::{pack_cross_masks, CELLS};
use gaddag::{
    generate_plays_all_kwg, generate_plays_all_wide_gaddag, generate_plays_best_wide_gaddag,
};
use game::{
    apply_exchange, apply_pass, apply_play, snapshot_from_python, snapshot_to_dict, IllegalMove,
};
use kwg::{Kwg, WideKwg};
use movegen::{
    generate_plays_all, generate_plays_best, generate_plays_best_audited,
    generate_plays_best_profiled, generate_plays_best_static_equity, generate_plays_max_score,
    generate_plays_softmax_probability,
    generate_plays_topk_static_equity,
};
#[cfg(feature = "maxscore-profile")]
use movegen::{
    generate_plays_best_profiled_tsc, generate_plays_best_profiled_tsc_lines,
    generate_plays_best_profiled_without_timers, generate_plays_max_score_profiled,
};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::{PyBytes, PyDict};
use score::{beats_incumbent, placement_scored_play, ScoredPlacement};
use std::sync::{Arc, Mutex};
use trie::Trie;

static TRIE: Mutex<Option<Arc<Trie>>> = Mutex::new(None);
static KWG: Mutex<Option<Kwg>> = Mutex::new(None);
static GADDAG: Mutex<Option<WideKwg>> = Mutex::new(None);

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
    if board.iter().any(|&cell| cell != 0 && board::cell_letter(cell).is_none()) {
        return Err(PyValueError::new_err("invalid board cell"));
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
) -> (
    i32,
    String,
    usize,
    usize,
    String,
    Vec<(usize, usize, u8, bool)>,
    Vec<String>,
) {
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
    let mut slot = KWG
        .lock()
        .map_err(|_| PyValueError::new_err("kwg lock poisoned"))?;
    *slot = Some(kwg);
    KWG_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(())
}

#[pyfunction]
fn init_gaddag_from_words(words: Vec<String>) -> PyResult<usize> {
    let gaddag = WideKwg::from_words(&words).map_err(PyValueError::new_err)?;
    let nodes = gaddag.nodes.len();
    let mut slot = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    *slot = Some(gaddag);
    GADDAG_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(nodes)
}

#[pyfunction]
fn init_trie(trie_bytes: &Bound<'_, PyBytes>) -> PyResult<()> {
    let trie = Trie::from_bytes(trie_bytes.as_bytes()).map_err(PyValueError::new_err)?;
    let mut slot = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    *slot = Some(Arc::new(trie));
    search::clear_bingo_access_pattern_cache();
    TRIE_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(())
}

#[pyfunction]
fn init_nwl23_klv2(kwg_nodes: Vec<u32>, leave_values: Vec<f32>) -> PyResult<()> {
    klv2::init_klv2(kwg_nodes, leave_values).map_err(PyValueError::new_err)?;
    KLV2_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(())
}

#[pyfunction]
fn nwl23_klv2_loaded() -> PyResult<bool> {
    Ok(klv2::is_loaded())
}

#[pyfunction]
fn clear_nwl23_klv2() -> PyResult<()> {
    klv2::clear_klv2();
    KLV2_GENERATION.fetch_add(1, Ordering::SeqCst);
    Ok(())
}

#[cfg(feature = "klv2-lookup-profile")]
#[pyfunction]
fn set_nwl23_stack_lookup(enabled: bool) -> PyResult<()> {
    klv2::set_stack_lookup_enabled(enabled);
    Ok(())
}

#[pyfunction]
fn nwl23_macondo_leave(rack: Vec<String>) -> PyResult<Option<f64>> {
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
            return Err(PyValueError::new_err(format!(
                "expected single-letter token, got {s}"
            )));
        }
    }
    machine.sort_unstable();
    Ok(klv2::leave_for_machine_tiles(&machine))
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
fn board_has_legal_bingo_batch(board: &[u8], racks: Vec<Vec<i32>>) -> PyResult<Vec<bool>> {
    let board_arr = parse_board(board)?;
    let mut rack_arrays = Vec::with_capacity(racks.len());
    for counts in &racks {
        rack_arrays.push(parse_rack(counts)?);
    }
    with_trie(|trie| {
        let cross_masks = pack_cross_masks(&board_arr, trie);
        let patterns = movegen::generate_bingo_letter_patterns(&board_arr, &cross_masks, trie);
        rack_arrays
            .iter()
            .map(|rack| {
                patterns
                    .iter()
                    .any(|pattern| search::rack_supports_bingo_pattern(rack, pattern))
            })
            .collect()
    })
}

#[cfg(feature = "maxscore-profile")]
#[pyfunction]
fn max_play_score_profiled(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<Py<PyAny>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let profile = with_trie(|trie| {
        generate_plays_max_score_profiled(&board_arr, &rack, &cross_masks, trie)
    })?;
    let out = PyDict::new(py);
    out.set_item("max_score", profile.result.max_score)?;
    out.set_item("count", profile.result.count)?;
    out.set_item("total_elapsed_ns", profile.total_elapsed_ns)?;
    out.set_item("setup_elapsed_ns", profile.setup_elapsed_ns)?;
    out.set_item("walk_elapsed_ns", profile.walk_elapsed_ns)?;
    out.set_item(
        "nested_dedup_key_construct_lookup_insert_ns",
        profile.nested_dedup_key_construct_lookup_insert_ns,
    )?;
    out.set_item(
        "nested_placement_scored_play_ns",
        profile.nested_placement_scored_play_ns,
    )?;
    out.set_item(
        "nested_remaining_traversal_ns",
        profile.nested_remaining_traversal_ns,
    )?;
    out.set_item("walk_node_visits", profile.walk_node_visits)?;
    out.set_item(
        "movegen_context_cache_enabled",
        profile.movegen_context_cache_enabled,
    )?;
    out.set_item(
        "walk_split_sample_period",
        profile.walk_split_sample_period,
    )?;
    out.set_item(
        "walk_split_scale_method",
        profile.walk_split_scale_method,
    )?;
    out.set_item(
        "occupied_child_lookup_ops",
        profile.occupied_child_lookup_ops,
    )?;
    out.set_item(
        "occupied_child_lookup_sampled_ops",
        profile.occupied_child_lookup_sampled_ops,
    )?;
    out.set_item(
        "occupied_child_lookup_sampled_ns",
        profile.occupied_child_lookup_sampled_ns,
    )?;
    out.set_item(
        "occupied_child_lookup_scaled_ns",
        profile.occupied_child_lookup_scaled_ns,
    )?;
    out.set_item("empty_cell_process_ops", profile.empty_cell_process_ops)?;
    out.set_item(
        "empty_cell_process_sampled_ops",
        profile.empty_cell_process_sampled_ops,
    )?;
    out.set_item(
        "empty_cell_process_sampled_ns",
        profile.empty_cell_process_sampled_ns,
    )?;
    out.set_item(
        "empty_cell_process_scaled_ns",
        profile.empty_cell_process_scaled_ns,
    )?;
    out.set_item(
        "terminal_record_prologue_ops",
        profile.terminal_record_prologue_ops,
    )?;
    out.set_item(
        "terminal_record_prologue_sampled_ops",
        profile.terminal_record_prologue_sampled_ops,
    )?;
    out.set_item(
        "terminal_record_prologue_sampled_ns",
        profile.terminal_record_prologue_sampled_ns,
    )?;
    out.set_item(
        "terminal_record_prologue_scaled_ns",
        profile.terminal_record_prologue_scaled_ns,
    )?;
    out.set_item("walk_split_scaled_sum_ns", profile.walk_split_scaled_sum_ns)?;
    out.set_item("walk_split_residual_ns", profile.walk_split_residual_ns)?;
    out.set_item("walk_split_overshoot_ns", profile.walk_split_overshoot_ns)?;
    out.set_item("walk_split_trustworthy", profile.walk_split_trustworthy)?;
    out.set_item("record_calls", profile.record_calls)?;
    out.set_item("covers_eval_calls", profile.covers_eval_calls)?;
    out.set_item("placement_score_eval_calls", profile.placement_score_eval_calls)?;
    out.set_item(
        "covers_passing_records",
        profile.covers_origin.covers_passing_records,
    )?;
    out.set_item("covers_origin_unique_keys", profile.covers_origin.unique_keys)?;
    let histogram = PyDict::new(py);
    for (multiplicity, keys) in &profile.covers_origin.multiplicity_histogram {
        histogram.set_item(multiplicity.to_string(), *keys)?;
    }
    out.set_item("covers_origin_multiplicity_histogram", histogram)?;
    out.set_item(
        "opposite_orientation_single_tile_records",
        profile.covers_origin.opposite_orientation_single_tile_records,
    )?;
    out.set_item(
        "same_lane_extra_start_records",
        profile.covers_origin.same_lane_extra_start_records,
    )?;
    out.set_item(
        "leftmost_placed_ne_leftmost_covered_anchor_records",
        profile
            .covers_origin
            .leftmost_placed_ne_leftmost_covered_anchor_records,
    )?;
    out.set_item(
        "ambiguous_unclassifiable_records",
        profile.covers_origin.ambiguous_unclassifiable_records,
    )?;
    let reasons = PyDict::new(py);
    reasons.set_item(
        "missing_leftmost_covered_anchor_records",
        profile.covers_origin.missing_leftmost_covered_anchor_records,
    )?;
    reasons.set_item(
        "mixed_orientation_multitile_records",
        profile.covers_origin.mixed_orientation_multitile_records,
    )?;
    reasons.set_item(
        "overlap_orientation_and_extra_start_records",
        profile
            .covers_origin
            .overlap_orientation_and_extra_start_records,
    )?;
    reasons.set_item(
        "same_key_same_orientation_multiple_fixed_records",
        profile
            .covers_origin
            .same_key_same_orientation_multiple_fixed_records,
    )?;
    reasons.set_item(
        "duplicate_same_start_records",
        profile.covers_origin.duplicate_same_start_records,
    )?;
    out.set_item("covers_origin_ambiguous_reasons", reasons)?;
    out.set_item(
        "covers_false_records",
        profile.covers_false.covers_false_records,
    )?;
    out.set_item(
        "covers_false_no_future_anchor_records",
        profile.covers_false.no_future_anchor_records,
    )?;
    out.set_item(
        "covers_false_remaining_insufficient_records",
        profile.covers_false.remaining_insufficient_records,
    )?;
    out.set_item(
        "covers_false_reachable_records",
        profile.covers_false.reachable_records,
    )?;
    let hist_u64 = |py: Python<'_>, pairs: &[(u64, u64)]| -> PyResult<Py<PyAny>> {
        let dict = PyDict::new(py);
        for (key, count) in pairs {
            dict.set_item(key.to_string(), *count)?;
        }
        Ok(dict.into())
    };
    let hist_i64 = |py: Python<'_>, pairs: &[(i64, u64)]| -> PyResult<Py<PyAny>> {
        let dict = PyDict::new(py);
        for (key, count) in pairs {
            dict.set_item(key.to_string(), *count)?;
        }
        Ok(dict.into())
    };
    out.set_item(
        "covers_false_placed_len_histogram",
        hist_u64(py, &profile.covers_false.placed_len_histogram)?,
    )?;
    out.set_item(
        "covers_false_leftmost_histogram",
        hist_i64(py, &profile.covers_false.leftmost_histogram)?,
    )?;
    out.set_item(
        "covers_false_rightmost_histogram",
        hist_i64(py, &profile.covers_false.rightmost_histogram)?,
    )?;
    out.set_item(
        "covers_false_next_anchor_histogram",
        hist_i64(py, &profile.covers_false.next_anchor_histogram)?,
    )?;
    out.set_item(
        "covers_false_empty_span_histogram",
        hist_i64(py, &profile.covers_false.empty_span_histogram)?,
    )?;
    out.set_item(
        "covers_false_remaining_rack_histogram",
        hist_u64(py, &profile.covers_false.remaining_rack_histogram)?,
    )?;
    out.set_item(
        "covers_false_reachable_histogram",
        hist_u64(py, &profile.covers_false.reachable_histogram)?,
    )?;
    out.set_item(
        "covers_false_walk_start_histogram",
        hist_u64(py, &profile.covers_false.walk_start_histogram)?,
    )?;
    out.set_item(
        "covers_false_fixed_histogram",
        hist_u64(py, &profile.covers_false.fixed_histogram)?,
    )?;
    out.set_item(
        "covers_false_horizontal_histogram",
        hist_u64(py, &profile.covers_false.horizontal_histogram)?,
    )?;
    let composite = PyDict::new(py);
    for (key, count) in &profile.covers_false.composite_histogram {
        composite.set_item(key, *count)?;
    }
    out.set_item("covers_false_composite_histogram", composite)?;
    let definitions = PyDict::new(py);
    definitions.set_item(
        "setup_elapsed_ns",
        "Bucket setup: Instant around anchors()+HashSet conversion and each per-lane Vec collect in the scan loop. Exclusive of scan_line_inner.",
    )?;
    definitions.set_item(
        "walk_elapsed_ns",
        "Bucket walk: Instant around scan_line_inner PROFILE specialization only. Exclusive of setup.",
    )?;
    definitions.set_item(
        "nested_dedup_key_construct_lookup_insert_ns",
        "Nested bucket (a) inside walk: Instant around HashSet key construct/lookup/insert only.",
    )?;
    definitions.set_item(
        "nested_placement_scored_play_ns",
        "Nested bucket (b) inside walk: Instant around placement_scored_play / placement_score_total only.",
    )?;
    definitions.set_item(
        "nested_remaining_traversal_ns",
        "Nested bucket (c) inside walk: walk_elapsed_ns minus nested (a) minus nested (b). Parent of sampled walk-split categories; do not sum split into setup/walk.",
    )?;
    definitions.set_item(
        "occupied_child_lookup_scaled_ns",
        "Sampled nested-of-(c) category (1): occupied-cell cell_letter+trie.child, excluding recursive walk. scaled_ns = sampled_ns * ops / sampled_ops. Not a speed claim.",
    )?;
    definitions.set_item(
        "empty_cell_process_scaled_ns",
        "Sampled nested-of-(c) category (2): empty-cell mask/coord/edges/rack/blank work, clocks paused across recursive walk. Scaled the same way. Not a speed claim.",
    )?;
    definitions.set_item(
        "terminal_record_prologue_scaled_ns",
        "Sampled nested-of-(c) category (3): terminal/next_empty/record prologue; nested (a)(b) Instants subtracted from the sampled window. Scaled the same way. Not a speed claim.",
    )?;
    definitions.set_item(
        "walk_split_residual_ns",
        "Sampled nested-of-(c) category (4): nested_remaining_traversal_ns minus scaled (1)(2)(3). Contains recursion/dynamic dispatch/deadline/TLS/node-count and sampling Instant overhead. Subtraction residual, not a measured exclusive bucket.",
    )?;
    definitions.set_item(
        "walk_split_sample_period",
        "Deterministic sample: each category op N is timed iff N % 32 == 0. First sample at op 32.",
    )?;
    definitions.set_item(
        "walk_split_trustworthy",
        "False when scaled (1)+(2)+(3) overshoot nested (c) or a category has zero samples. False means do not treat scaled ns as exclusive shares.",
    )?;
    definitions.set_item(
        "total_elapsed_ns",
        "Wall clock for generate_plays_max_score_profiled. Not a bucket; may exceed setup+walk because of profile bookkeeping.",
    )?;
    definitions.set_item(
        "movegen_context_cache_enabled",
        "TLS flag at call start. This diagnostic never consults MovegenBoardContext or the context cache.",
    )?;
    definitions.set_item(
        "record_calls",
        "Exact count of record callback entries on the diagnostic execution only. Integer, no Instant. Reset per profiled call. Guard-off ordinary max-score and best-play PROFILE paths do not increment.",
    )?;
    definitions.set_item(
        "covers_eval_calls",
        "Exact count of covers() evaluations inside record. Integer, no Instant. Short-circuit skips covers when placed is empty.",
    )?;
    definitions.set_item(
        "placement_score_eval_calls",
        "Exact count of placement_scored_play / placement_score_total evaluations on the diagnostic execution only. Integer, no Instant.",
    )?;
    definitions.set_item(
        "covers_passing_records",
        "Count-only: covers-passing record entries (non-empty placed and covers() true). Captures lane orientation, fixed line, walk start, leftmost placed index/coord, leftmost covered anchor, and compact canonical placement key. No Instant. Guard-off paths do not capture.",
    )?;
    definitions.set_item(
        "covers_origin_multiplicity_histogram",
        "Map multiplicity -> number of canonical keys with that many covers-passing records. Histogram of origin duplicates before HashSet scoring.",
    )?;
    definitions.set_item(
        "opposite_orientation_single_tile_records",
        "Category (a): covers-passing records with placed_len=1 whose canonical key appears in both orientations.",
    )?;
    definitions.set_item(
        "same_lane_extra_start_records",
        "Category (b): covers-passing records that share canonical key, orientation, and fixed line with a strictly smaller walk start (extra starts on the same lane).",
    )?;
    definitions.set_item(
        "leftmost_placed_ne_leftmost_covered_anchor_records",
        "Category (c): covers-passing records whose leftmost placed square differs from the leftmost covered anchor on that lane.",
    )?;
    definitions.set_item(
        "ambiguous_unclassifiable_records",
        "Covers-passing records that are missing a leftmost covered anchor, mixed-orientation multi-tile keys, overlap of (a) and (b), same-orientation multiple fixed lines, or duplicate same start. Categories (a)(b)(c) may overlap; this count is not an exclusive remainder.",
    )?;
    definitions.set_item(
        "covers_false_records",
        "Count-only: nonempty record callbacks where covers() is false. Identity: covers_eval_calls = covers_passing_records + covers_false_records. record_calls also includes empty-record short circuits that skip covers(). No Instant.",
    )?;
    definitions.set_item(
        "covers_false_no_future_anchor_records",
        "Covers-false records with no lane anchor strictly right of the rightmost placed tile.",
    )?;
    definitions.set_item(
        "covers_false_remaining_insufficient_records",
        "Covers-false records with a next rightward anchor whose empty squares after the rightmost placed tile exceed remaining rack tiles (including blanks). Occupied board squares are free.",
    )?;
    definitions.set_item(
        "covers_false_reachable_records",
        "Covers-false records whose next rightward anchor is reachable with remaining rack tiles: remaining >= empty squares in (rightmost placed, next anchor] inclusive.",
    )?;
    definitions.set_item(
        "covers_false_empty_span_histogram",
        "Empty board squares from rightmost placed through next rightward anchor inclusive; occupied cells omitted. Key -1 when no future anchor.",
    )?;
    definitions.set_item(
        "covers_false_composite_histogram",
        "Deterministic compact keys p{placed};l{left};r{right};a{next_or_-1};e{empty_span};rem{remaining};ok{reachable}. Count-only; no Instant.",
    )?;
    out.set_item("timing_definitions", definitions)?;
    Ok(out.into())
}

#[pyfunction]
fn max_play_score_batch(
    board: &[u8],
    racks_counts: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
) -> PyResult<Vec<(i32, i32)>> {
    if board.len() != CELLS {
        return Err(PyValueError::new_err(format!(
            "board must be {} bytes, got {}",
            CELLS,
            board.len()
        )));
    }
    if cross_masks.len() != CELLS * 2 {
        return Err(PyValueError::new_err(format!(
            "cross_masks must have length {}",
            CELLS * 2
        )));
    }
    if racks_counts.iter().any(|rack| rack.len() != 27) {
        return Err(PyValueError::new_err(
            "every rack_counts entry must have length 27",
        ));
    }
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before max_play_score_batch"))?;
    let mut board_arr = [0u8; CELLS];
    board_arr.copy_from_slice(board);
    let mut results = Vec::with_capacity(racks_counts.len());
    for counts in racks_counts {
        let mut rack = [0i32; 27];
        for (index, count) in counts.into_iter().enumerate() {
            if count < 0 {
                return Err(PyValueError::new_err("rack counts must be non-negative"));
            }
            rack[index] = count;
        }
        let result = generate_plays_max_score(&board_arr, &rack, &cross_masks, trie);
        results.push((result.max_score, result.count));
    }
    Ok(results)
}

#[pyfunction]
fn best_play(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        i32,
    )>,
> {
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
#[pyo3(signature = (board, rack_counts, cross_masks, split_timers=true, split_clock="instant"))]
fn best_play_profiled(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    split_timers: bool,
    split_clock: &str,
) -> PyResult<Py<PyAny>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let want_tsc = match split_clock {
        "instant" | "tsc_lines" => false,
        "tsc" | "rdtscp" => true,
        _ => {
            return Err(PyValueError::new_err(
                "split_clock must be 'instant', 'tsc', 'rdtscp', or 'tsc_lines'",
            ));
        }
    };
    let want_tsc_lines = split_clock == "tsc_lines";
    #[cfg(not(feature = "maxscore-profile"))]
    if want_tsc || want_tsc_lines {
        return Err(PyValueError::new_err(
            "TSC split clocks require --features maxscore-profile",
        ));
    }
    let profile = with_trie(|trie| {
        #[cfg(feature = "maxscore-profile")]
        {
            if !split_timers {
                return generate_plays_best_profiled_without_timers(
                    &board_arr,
                    &rack,
                    &cross_masks,
                    trie,
                );
            }
            if want_tsc_lines {
                return generate_plays_best_profiled_tsc_lines(
                    &board_arr,
                    &rack,
                    &cross_masks,
                    trie,
                );
            }
            if want_tsc {
                return generate_plays_best_profiled_tsc(
                    &board_arr,
                    &rack,
                    &cross_masks,
                    trie,
                );
            }
            generate_plays_best_profiled(&board_arr, &rack, &cross_masks, trie)
        }
        #[cfg(not(feature = "maxscore-profile"))]
        {
            let _ = (split_timers, want_tsc, want_tsc_lines);
            generate_plays_best_profiled(&board_arr, &rack, &cross_masks, trie)
        }
    })?;
    let out = PyDict::new(py);
    out.set_item(
        "best",
        profile.result.best.as_ref().map(|play| {
            let direction = if play.horizontal { "H" } else { "V" };
            (
                play.score,
                play.main_word.clone(),
                play.row,
                play.col,
                direction.to_string(),
                play.placements.clone(),
                profile.result.count,
            )
        }),
    )?;
    out.set_item("count", profile.result.count)?;
    out.set_item("total_elapsed_ns", profile.total_elapsed_ns)?;
    out.set_item("walk_elapsed_ns", profile.walk_elapsed_ns)?;
    out.set_item(
        "dedup_key_construct_lookup_insert_ns",
        profile.dedup_key_construct_lookup_insert_ns,
    )?;
    out.set_item("placement_scored_play_ns", profile.placement_scored_play_ns)?;
    out.set_item("remaining_traversal_ns", profile.remaining_traversal_ns)?;
    out.set_item("walk_node_visits", profile.walk_node_visits)?;
    #[cfg(feature = "maxscore-profile")]
    {
        out.set_item("walk_split_sample_period", profile.walk_split_sample_period)?;
        out.set_item("walk_split_sample_phase", profile.walk_split_sample_phase)?;
        out.set_item(
            "walk_line_profiles",
            profile
                .walk_line_profiles
                .iter()
                .map(|line| {
                    (
                        line.horizontal,
                        line.fixed,
                        line.elapsed_ticks,
                        line.occupied_ops,
                        line.empty_ops,
                        line.terminal_ops,
                    )
                })
                .collect::<Vec<_>>(),
        )?;
        out.set_item("walk_split_timing_enabled", profile.walk_split_timing_enabled)?;
        out.set_item(
            "walk_split_timer_pair_overhead_ns",
            profile.walk_split_timer_pair_overhead_ns,
        )?;
        out.set_item("occupied_child_lookup_ops", profile.occupied_child_lookup_ops)?;
        out.set_item(
            "occupied_child_lookup_sampled_ops",
            profile.occupied_child_lookup_sampled_ops,
        )?;
        out.set_item(
            "occupied_child_lookup_sampled_ns",
            profile.occupied_child_lookup_sampled_ns,
        )?;
        out.set_item(
            "occupied_child_lookup_scaled_ns",
            profile.occupied_child_lookup_scaled_ns,
        )?;
        out.set_item("empty_cell_process_ops", profile.empty_cell_process_ops)?;
        out.set_item(
            "empty_cell_process_sampled_ops",
            profile.empty_cell_process_sampled_ops,
        )?;
        out.set_item(
            "empty_cell_process_sampled_ns",
            profile.empty_cell_process_sampled_ns,
        )?;
        out.set_item(
            "empty_cell_process_sampled_segments",
            profile.empty_cell_process_sampled_segments,
        )?;
        out.set_item(
            "empty_cell_process_scaled_ns",
            profile.empty_cell_process_scaled_ns,
        )?;
        out.set_item("placed_stack_sampled_ops", profile.placed_stack_sampled_ops)?;
        out.set_item(
            "terminal_record_prologue_ops",
            profile.terminal_record_prologue_ops,
        )?;
        out.set_item(
            "terminal_record_prologue_sampled_ops",
            profile.terminal_record_prologue_sampled_ops,
        )?;
        out.set_item(
            "terminal_record_prologue_sampled_ns",
            profile.terminal_record_prologue_sampled_ns,
        )?;
        out.set_item(
            "terminal_callback_scaled_ns",
            profile.terminal_callback_scaled_ns,
        )?;
        out.set_item("walk_split_scaled_sum_ns", profile.walk_split_scaled_sum_ns)?;
        out.set_item(
            "traversal_control_residual_ns",
            profile.traversal_control_residual_ns,
        )?;
        out.set_item("split_overshoot_ns", profile.split_overshoot_ns)?;
        out.set_item("split_trustworthy", profile.split_trustworthy)?;
        out.set_item("walk_split_clock", profile.walk_split_clock)?;
        out.set_item("walk_split_unit", profile.walk_split_unit)?;
        out.set_item("walk_split_tsc_available", profile.walk_split_tsc_available)?;
        out.set_item(
            "walk_split_tsc_unavailable_reason",
            profile.walk_split_tsc_unavailable_reason,
        )?;
        out.set_item("walk_elapsed_ticks", profile.walk_elapsed_ticks)?;
        out.set_item(
            "occupied_child_lookup_sampled_ticks",
            profile.occupied_child_lookup_sampled_ticks,
        )?;
        out.set_item(
            "occupied_child_lookup_scaled_ticks",
            profile.occupied_child_lookup_scaled_ticks,
        )?;
        out.set_item(
            "empty_cell_process_sampled_ticks",
            profile.empty_cell_process_sampled_ticks,
        )?;
        out.set_item(
            "empty_cell_process_scaled_ticks",
            profile.empty_cell_process_scaled_ticks,
        )?;
        out.set_item(
            "terminal_record_prologue_sampled_ticks",
            profile.terminal_record_prologue_sampled_ticks,
        )?;
        out.set_item(
            "terminal_callback_scaled_ticks",
            profile.terminal_callback_scaled_ticks,
        )?;
        out.set_item("walk_split_scaled_sum_ticks", profile.walk_split_scaled_sum_ticks)?;
        out.set_item(
            "traversal_control_residual_ticks",
            profile.traversal_control_residual_ticks,
        )?;
        out.set_item("split_overshoot_ticks", profile.split_overshoot_ticks)?;
        out.set_item(
            "tsc_migration_rejected_intervals",
            profile.tsc_migration_rejected_intervals,
        )?;
        out.set_item("split_trustworthy_ticks", profile.split_trustworthy_ticks)?;
    }
    let definitions = PyDict::new(py);
    definitions.set_item(
        "total_elapsed_ns",
        "Wall clock for generate_plays_best_profiled, including context setup. Not a bucket; may exceed a+b+c.",
    )?;
    definitions.set_item(
        "dedup_key_construct_lookup_insert_ns",
        "Bucket (a): Instant around HashSet key to_vec/sort, contains, and insert only. Excludes covers() and incumbent updates.",
    )?;
    definitions.set_item(
        "placement_scored_play_ns",
        "Bucket (b): Instant around placement_scored_play only. Does not include insert or best-play selection.",
    )?;
    definitions.set_item(
        "remaining_traversal_ns",
        "Bucket (c): walk_elapsed_ns minus (a) minus (b). Trie walk, covers(), scoring-adjacent bookkeeping, and incumbent compare. No per-node clocks.",
    )?;
    definitions.set_item(
        "walk_elapsed_ns",
        "Instant around the two-axis scan_line loops only. Includes (a)+(b)+(c).",
    )?;
    definitions.set_item(
        "walk_node_visits",
        "Existing MOVEGEN_NODE_COUNT TLS, enabled only while this opt-in API's guard is live. Default generate_plays_best leaves it disabled.",
    )?;
    #[cfg(feature = "maxscore-profile")]
    {
        definitions.set_item(
            "walk_split_sample_period",
            "Instant mode samples one of each 32 operations with a rotating phase. Supported TSC mode times every category operation (period 1, phase 0). TSC line mode records all operation counts and one elapsed TSC interval per scan line. TSC values are raw ticks; calls with rejected migration intervals are incomplete.",
        )?;
        definitions.set_item(
            "walk_split_timing_enabled",
            "Whether occupied, empty-cell and terminal timers ran using the selected split_clock. Instant mode is sampled; tsc mode times every operation; tsc_lines mode records coarse scan-line intervals and counters. Pass split_timers=false to best_play_profiled for a counts-only control.",
        )?;
        definitions.set_item(
            "walk_split_timer_pair_overhead_ns",
            "Mean elapsed duration of 512 back-to-back Instant::now/elapsed_ns pairs measured before this call's walk; an overhead diagnostic, not automatically subtracted from category times.",
        )?;
        definitions.set_item(
            "occupied_child_lookup_scaled_ns",
            "Sample-scaled cell_letter plus trie.child work on occupied cells.",
        )?;
        definitions.set_item(
            "empty_cell_process_sampled_segments",
            "Number of timed active intervals accumulated by sampled empty-cell PauseTimer instances, including intervals split around recursive child walks.",
        )?;
        definitions.set_item(
            "placed_stack_sampled_ops",
            "Count of rack count mutations and placed Vec push/pop operations inside sampled empty-cell work; included in the empty-cell timing bucket and not separately timed.",
        )?;
        definitions.set_item(
            "terminal_callback_scaled_ns",
            "Sample-scaled terminal check and record callback, excluding nested dedup-key and placement-scoring timers.",
        )?;
        definitions.set_item(
            "traversal_control_residual_ns",
            "remaining_traversal_ns minus the sampled occupied, empty-cell, and terminal buckets; includes recursion and unclassified lane/anchor control work.",
        )?;
        definitions.set_item(
            "split_trustworthy",
            "True only when each component received samples, the nested placed-stack estimate fits its parent empty-cell estimate, and component sum did not exceed remaining traversal. This is an integrity check, not a confidence bound.",
        )?;
        definitions.set_item(
            "walk_split_clock",
            "instant (default Instant/ns split), tsc (per-operation RDTSCP ticks), tsc_lines (coarse per-scan-line RDTSCP ticks), or tsc_unavailable (requested TSC but CPUID RDTSCP bit 27 was clear or not x86; Instant fallback, RDTSCP not executed).",
        )?;
        definitions.set_item(
            "walk_split_unit",
            "ns, tsc_ticks, or none. tsc_ticks are raw timestamp-counter ticks from ordered RDTSCP samples, not core cycles and not nanoseconds. No Instant-to-ns conversion is applied in tsc mode.",
        )?;
        definitions.set_item(
            "walk_elapsed_ticks",
            "Whole best-play scan_line traversal in TSC ticks when walk_split_clock=tsc or tsc_lines. Same tick unit as sampled occupied/empty/terminal buckets in tsc mode. Zero when Instant fallback or TSC unavailable.",
        )?;
        definitions.set_item(
            "tsc_migration_rejected_intervals",
            "Count of TSC intervals discarded because TSC_AUX differed between the ordered start and end samples (core migration). Rejected intervals contribute no ticks.",
        )?;
        definitions.set_item(
            "walk_line_profiles",
            "For split_clock='tsc_lines': tuples (horizontal, fixed_lane, elapsed_ticks_or_None, occupied_ops, empty_ops, terminal_ops), one per traversed scan line. Empty/non-anchor lanes are omitted; None elapsed ticks indicates a rejected TSC_AUX mismatch.",
        )?;
    }
    out.set_item("timing_definitions", definitions)?;
    Ok(out.into())
}

#[pyfunction]
fn best_play_gaddag(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        i32,
    )>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let gaddag_guard = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    let gaddag = gaddag_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_gaddag_from_words before best_play_gaddag")
    })?;
    let all = generate_plays_all_wide_gaddag(&board_arr, &rack, &cross_masks, gaddag, trie);
    let count = all.plays.len() as i32;
    let best = all.plays.into_iter().reduce(|incumbent, candidate| {
        if beats_incumbent(&candidate, &incumbent) {
            candidate
        } else {
            incumbent
        }
    });
    Ok(best.map(|play| {
        let direction = if play.horizontal { "H" } else { "V" }.to_string();
        (
            play.score,
            play.main_word,
            play.row,
            play.col,
            direction,
            play.placements,
            count,
        )
    }))
}

#[pyfunction]
fn best_play_gaddag_best_only(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        i32,
    )>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let gaddag_guard = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    let gaddag = gaddag_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_gaddag_from_words before best_play_gaddag_best_only")
    })?;
    let result = generate_plays_best_wide_gaddag(&board_arr, &rack, &cross_masks, gaddag, trie);
    Ok(result.best.map(|play| {
        let direction = if play.horizontal { "H" } else { "V" }.to_string();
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
) -> PyResult<
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        i32,
    )>,
> {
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
fn softmax_action_probability(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
) -> PyResult<(f64, usize)> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let plays = with_trie(|trie| generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays)?;
    if plays.is_empty() {
        return Ok((0.0, 0));
    }
    let mut observed_value = None;
    let mut values = Vec::with_capacity(plays.len());
    let mut maximum = f64::NEG_INFINITY;
    for play in &plays {
        let mut key = play.placements.clone();
        key.sort_unstable();
        let value = evaluate::equity(&board_arr, &rack, play);
        if key == observed_key {
            observed_value = Some(value);
        }
        maximum = maximum.max(value);
        values.push(value);
    }
    let Some(observed) = observed_value else {
        return Ok((0.0, plays.len()));
    };
    let denominator: f64 = values
        .iter()
        .map(|value| ((value - maximum) / temperature).exp())
        .sum();
    if !denominator.is_finite() || denominator <= 0.0 {
        return Err(PyValueError::new_err("invalid softmax normalization"));
    }
    Ok((
        ((observed - maximum) / temperature).exp() / denominator,
        plays.len(),
    ))
}

#[pyfunction]
fn softmax_action_probabilities(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    with_trie(|trie| {
        let mut output = Vec::with_capacity(rack_batches.len());
        for rack_counts in &rack_batches {
            let rack = parse_rack(rack_counts)?;
            let plays = generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays;
            if plays.is_empty() {
                output.push((0.0, 0));
                continue;
            }
            let mut observed_value = None;
            let mut values = Vec::with_capacity(plays.len());
            let mut maximum = f64::NEG_INFINITY;
            for play in &plays {
                let mut key = play.placements.clone();
                key.sort_unstable();
                let value = evaluate::equity(&board_arr, &rack, play);
                if key == observed_key {
                    observed_value = Some(value);
                }
                maximum = maximum.max(value);
                values.push(value);
            }
            let Some(observed) = observed_value else {
                output.push((0.0, plays.len()));
                continue;
            };
            let denominator: f64 = values
                .iter()
                .map(|value| ((value - maximum) / temperature).exp())
                .sum();
            if !denominator.is_finite() || denominator <= 0.0 {
                return Err(PyValueError::new_err("invalid softmax normalization"));
            }
            output.push((
                ((observed - maximum) / temperature).exp() / denominator,
                plays.len(),
            ));
        }
        Ok(output)
    })?
}

#[pyfunction]
fn softmax_action_probabilities_budgeted(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    budget_seconds: f64,
) -> PyResult<(Vec<(f64, usize)>, bool)> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if !budget_seconds.is_finite() || budget_seconds < 0.0 {
        return Err(PyValueError::new_err(
            "budget_seconds must be finite and nonnegative",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let started = std::time::Instant::now();
    with_trie(|trie| {
        let mut output = Vec::with_capacity(rack_batches.len());
        for rack_counts in &rack_batches {
            if started.elapsed().as_secs_f64() >= budget_seconds {
                return Ok((output, false));
            }
            let rack = parse_rack(rack_counts)?;
            let plays = generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays;
            if plays.is_empty() {
                output.push((0.0, 0));
                continue;
            }
            let mut observed_value = None;
            let mut values = Vec::with_capacity(plays.len());
            let mut maximum = f64::NEG_INFINITY;
            for play in &plays {
                let mut key = play.placements.clone();
                key.sort_unstable();
                let value = evaluate::equity(&board_arr, &rack, play);
                if key == observed_key {
                    observed_value = Some(value);
                }
                maximum = maximum.max(value);
                values.push(value);
            }
            let Some(observed) = observed_value else {
                output.push((0.0, plays.len()));
                continue;
            };
            let denominator: f64 = values
                .iter()
                .map(|value| ((value - maximum) / temperature).exp())
                .sum();
            if !denominator.is_finite() || denominator <= 0.0 {
                return Err(PyValueError::new_err("invalid softmax normalization"));
            }
            output.push((
                ((observed - maximum) / temperature).exp() / denominator,
                plays.len(),
            ));
        }
        Ok((output, true))
    })?
}

fn softmax_leave_weighted_probability(
    board: &[u8; CELLS],
    rack: &[i32; 27],
    plays: &[ScoredPlacement],
    observed_key: &[(usize, usize, u8, bool)],
    temperature: f64,
    leave_coefficient: f64,
) -> PyResult<(f64, usize)> {
    if plays.is_empty() {
        return Ok((0.0, 0));
    }
    let mut observed_value = None;
    let mut values = Vec::with_capacity(plays.len());
    let mut maximum = f64::NEG_INFINITY;
    for play in plays {
        let mut key = play.placements.clone();
        key.sort_unstable();
        let (letters, blanks) = evaluate::remaining_letters(rack, &play.placements);
        let leave = evaluate::leave_value(&letters, &blanks);
        // The correction preserves all existing equity terms at gamma=1.
        // On NWL23 KLv2, equity is exactly score + leave.
        let value = evaluate::equity(board, rack, play) + (leave_coefficient - 1.0) * leave;
        if key == observed_key {
            observed_value = Some(value);
        }
        maximum = maximum.max(value);
        values.push(value);
    }
    let Some(observed) = observed_value else {
        return Ok((0.0, plays.len()));
    };
    let denominator: f64 = values
        .iter()
        .map(|value| ((value - maximum) / temperature).exp())
        .sum();
    if !denominator.is_finite() || denominator <= 0.0 {
        return Err(PyValueError::new_err(
            "invalid leave-weighted softmax normalization",
        ));
    }
    Ok((
        ((observed - maximum) / temperature).exp() / denominator,
        plays.len(),
    ))
}

#[pyfunction]
fn softmax_action_probability_leave_weighted(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    leave_coefficient: f64,
) -> PyResult<(f64, usize)> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if !leave_coefficient.is_finite() || leave_coefficient < 0.0 {
        return Err(PyValueError::new_err(
            "leave_coefficient must be finite and nonnegative",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let plays = with_trie(|trie| generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays)?;
    softmax_leave_weighted_probability(
        &board_arr,
        &rack,
        &plays,
        &observed_key,
        temperature,
        leave_coefficient,
    )
}

#[pyfunction]
fn softmax_action_probabilities_leave_weighted(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    leave_coefficient: f64,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if !leave_coefficient.is_finite() || leave_coefficient < 0.0 {
        return Err(PyValueError::new_err(
            "leave_coefficient must be finite and nonnegative",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    with_trie(|trie| {
        let mut output = Vec::with_capacity(rack_batches.len());
        for rack_counts in &rack_batches {
            let rack = parse_rack(rack_counts)?;
            let plays = generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays;
            output.push(softmax_leave_weighted_probability(
                &board_arr,
                &rack,
                &plays,
                &observed_key,
                temperature,
                leave_coefficient,
            )?);
        }
        Ok(output)
    })?
}

#[pyfunction]
fn softmax_action_probability_leave_weighted_multi(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    leave_coefficients: Vec<f64>,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if leave_coefficients.is_empty()
        || leave_coefficients
            .iter()
            .any(|coefficient| !coefficient.is_finite() || *coefficient < 0.0)
    {
        return Err(PyValueError::new_err(
            "leave coefficients must be a nonempty finite nonnegative list",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let plays = with_trie(|trie| generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays)?;
    leave_coefficients
        .into_iter()
        .map(|coefficient| {
            softmax_leave_weighted_probability(
                &board_arr,
                &rack,
                &plays,
                &observed_key,
                temperature,
                coefficient,
            )
        })
        .collect()
}

#[pyfunction]
fn softmax_action_probabilities_leave_weighted_budgeted(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    leave_coefficient: f64,
    budget_seconds: f64,
) -> PyResult<(Vec<(f64, usize)>, bool)> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if !leave_coefficient.is_finite() || leave_coefficient < 0.0 {
        return Err(PyValueError::new_err(
            "leave_coefficient must be finite and nonnegative",
        ));
    }
    if !budget_seconds.is_finite() || budget_seconds < 0.0 {
        return Err(PyValueError::new_err(
            "budget_seconds must be finite and nonnegative",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let started = std::time::Instant::now();
    with_trie(|trie| {
        let mut output = Vec::with_capacity(rack_batches.len());
        for rack_counts in &rack_batches {
            if started.elapsed().as_secs_f64() >= budget_seconds {
                return Ok((output, false));
            }
            let rack = parse_rack(rack_counts)?;
            let plays = generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays;
            output.push(softmax_leave_weighted_probability(
                &board_arr,
                &rack,
                &plays,
                &observed_key,
                temperature,
                leave_coefficient,
            )?);
        }
        Ok((output, true))
    })?
}

#[pyfunction]
#[pyo3(signature = (board, rack_batches, cross_masks, observed_placements, temperature, compact_dedup=false))]
fn softmax_action_probabilities_streaming(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
    compact_dedup: bool,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    with_trie(|trie| {
        rack_batches
            .iter()
            .map(|rack_counts| {
                let rack = parse_rack(rack_counts)?;
                Ok(generate_plays_softmax_probability(
                    &board_arr,
                    &rack,
                    &cross_masks,
                    trie,
                    &observed_key,
                    temperature,
                    compact_dedup,
                ))
            })
            .collect()
    })?
}

/// Generate the coordinatewise super-rack's plays once, then filter each move
/// through exact rack-support bitsets and accumulate one softmax per rack.
#[pyfunction]
fn softmax_action_probabilities_shared_superrack(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    if rack_batches.is_empty() {
        return Ok(Vec::new());
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();

    let mut racks = Vec::with_capacity(rack_batches.len());
    let mut super_rack = [0i32; 27];
    for raw in &rack_batches {
        let rack = parse_rack(raw)?;
        if rack.iter().any(|&count| count < 0) || rack.iter().sum::<i32>() != 7 {
            return Err(PyValueError::new_err(
                "shared super-rack likelihood requires nonnegative seven-tile racks",
            ));
        }
        for token in 0..27 {
            super_rack[token] = super_rack[token].max(rack[token]);
        }
        racks.push(rack);
    }
    if super_rack.iter().sum::<i32>() > 15 {
        return Err(PyValueError::new_err(
            "coordinatewise super-rack exceeds the 15-tile path bound",
        ));
    }

    let support_count = racks.len();
    let word_count = (support_count + 63) / 64;
    let mut all_mask = vec![u64::MAX; word_count];
    if support_count % 64 != 0 {
        all_mask[word_count - 1] = (1u64 << (support_count % 64)) - 1;
    }
    let mut thresholds: Vec<Vec<Vec<u64>>> = Vec::with_capacity(27);
    for token in 0..27 {
        let max_required = super_rack[token] as usize;
        let mut token_levels = Vec::with_capacity(max_required + 1);
        token_levels.push(all_mask.clone());
        for required in 1..=max_required {
            let mut mask = vec![0u64; word_count];
            for (rack_index, rack) in racks.iter().enumerate() {
                if rack[token] as usize >= required {
                    mask[rack_index / 64] |= 1u64 << (rack_index % 64);
                }
            }
            token_levels.push(mask);
        }
        thresholds.push(token_levels);
    }

    with_trie(|trie| {
        let generated = generate_plays_all(&board_arr, &super_rack, &cross_masks, trie).plays;
        let mut maxima = vec![f64::NEG_INFINITY; support_count];
        let mut sums = vec![0.0f64; support_count];
        let mut observed_values = vec![None; support_count];
        let mut legal_counts = vec![0usize; support_count];

        for play in &generated {
            if play.placements.is_empty() || play.placements.len() > 7 {
                continue;
            }
            let mut requirements = [0usize; 27];
            let mut active = all_mask.clone();
            for &(_, _, letter, is_blank) in &play.placements {
                let token = if is_blank { 26 } else { letter as usize };
                requirements[token] += 1;
                let required = requirements[token];
                if required >= thresholds[token].len() {
                    active.fill(0);
                    break;
                }
                let supported = &thresholds[token][required];
                for word in 0..word_count {
                    active[word] &= supported[word];
                }
                if active.iter().all(|&bits| bits == 0) {
                    break;
                }
            }
            if active.iter().all(|&bits| bits == 0) {
                continue;
            }

            let mut move_key = play.placements.clone();
            move_key.sort_unstable();
            let is_observed = move_key == observed_key;
            for (word_index, &initial_bits) in active.iter().enumerate() {
                let mut bits = initial_bits;
                while bits != 0 {
                    let bit = bits.trailing_zeros() as usize;
                    let rack_index = word_index * 64 + bit;
                    bits &= bits - 1;
                    if rack_index >= support_count {
                        continue;
                    }
                    let value = evaluate::equity(&board_arr, &racks[rack_index], play);
                    legal_counts[rack_index] += 1;
                    if is_observed {
                        observed_values[rack_index] = Some(value);
                    }
                    if sums[rack_index] == 0.0 {
                        maxima[rack_index] = value;
                        sums[rack_index] = 1.0;
                    } else if value > maxima[rack_index] {
                        sums[rack_index] = sums[rack_index]
                            * ((maxima[rack_index] - value) / temperature).exp()
                            + 1.0;
                        maxima[rack_index] = value;
                    } else {
                        sums[rack_index] += ((value - maxima[rack_index]) / temperature).exp();
                    }
                }
            }
        }

        let output = (0..support_count)
            .map(|index| {
                let probability = match observed_values[index] {
                    Some(value) if sums[index] > 0.0 => {
                        ((value - maxima[index]) / temperature).exp() / sums[index]
                    }
                    _ => 0.0,
                };
                (probability, legal_counts[index])
            })
            .collect();
        Ok(output)
    })?
}

/// One shared super-rack traversal accumulates several exact softmax temperatures.
#[pyfunction]
fn softmax_action_probabilities_shared_superrack_multi_temperature(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperatures: Vec<f64>,
) -> PyResult<Vec<(Vec<f64>, usize)>> {
    if temperatures.is_empty()
        || temperatures
            .iter()
            .any(|temperature| !temperature.is_finite() || *temperature <= 0.0)
    {
        return Err(PyValueError::new_err(
            "temperatures must be nonempty, finite, and positive",
        ));
    }
    if rack_batches.is_empty() {
        return Ok(Vec::new());
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();

    let mut racks = Vec::with_capacity(rack_batches.len());
    let mut super_rack = [0i32; 27];
    for raw in &rack_batches {
        let rack = parse_rack(raw)?;
        if rack.iter().any(|&count| count < 0) || rack.iter().sum::<i32>() != 7 {
            return Err(PyValueError::new_err(
                "shared super-rack likelihood requires nonnegative seven-tile racks",
            ));
        }
        for token in 0..27 {
            super_rack[token] = super_rack[token].max(rack[token]);
        }
        racks.push(rack);
    }
    if super_rack.iter().sum::<i32>() > 15 {
        return Err(PyValueError::new_err(
            "coordinatewise super-rack exceeds the 15-tile path bound",
        ));
    }

    let support_count = racks.len();
    let temperature_count = temperatures.len();
    let word_count = (support_count + 63) / 64;
    let mut all_mask = vec![u64::MAX; word_count];
    if support_count % 64 != 0 {
        all_mask[word_count - 1] = (1u64 << (support_count % 64)) - 1;
    }
    let mut thresholds: Vec<Vec<Vec<u64>>> = Vec::with_capacity(27);
    for token in 0..27 {
        let max_required = super_rack[token] as usize;
        let mut token_levels = Vec::with_capacity(max_required + 1);
        token_levels.push(all_mask.clone());
        for required in 1..=max_required {
            let mut mask = vec![0u64; word_count];
            for (rack_index, rack) in racks.iter().enumerate() {
                if rack[token] as usize >= required {
                    mask[rack_index / 64] |= 1u64 << (rack_index % 64);
                }
            }
            token_levels.push(mask);
        }
        thresholds.push(token_levels);
    }

    with_trie(|trie| {
        let generated = generate_plays_all(&board_arr, &super_rack, &cross_masks, trie).plays;
        let mut maxima = vec![f64::NEG_INFINITY; support_count];
        let mut sums = vec![vec![0.0f64; temperature_count]; support_count];
        let mut observed_values = vec![None; support_count];
        let mut legal_counts = vec![0usize; support_count];

        for play in &generated {
            if play.placements.is_empty() || play.placements.len() > 7 {
                continue;
            }
            let mut requirements = [0usize; 27];
            let mut active = all_mask.clone();
            for &(_, _, letter, is_blank) in &play.placements {
                let token = if is_blank { 26 } else { letter as usize };
                requirements[token] += 1;
                let required = requirements[token];
                if required >= thresholds[token].len() {
                    active.fill(0);
                    break;
                }
                let supported = &thresholds[token][required];
                for word in 0..word_count {
                    active[word] &= supported[word];
                }
                if active.iter().all(|&bits| bits == 0) {
                    break;
                }
            }
            if active.iter().all(|&bits| bits == 0) {
                continue;
            }

            let mut move_key = play.placements.clone();
            move_key.sort_unstable();
            let is_observed = move_key == observed_key;
            for (word_index, &initial_bits) in active.iter().enumerate() {
                let mut bits = initial_bits;
                while bits != 0 {
                    let bit = bits.trailing_zeros() as usize;
                    let rack_index = word_index * 64 + bit;
                    bits &= bits - 1;
                    if rack_index >= support_count {
                        continue;
                    }
                    let value = evaluate::equity(&board_arr, &racks[rack_index], play);
                    legal_counts[rack_index] += 1;
                    if is_observed {
                        observed_values[rack_index] = Some(value);
                    }
                    if sums[rack_index][0] == 0.0 {
                        maxima[rack_index] = value;
                        sums[rack_index].fill(1.0);
                    } else if value > maxima[rack_index] {
                        let old_maximum = maxima[rack_index];
                        for (index, temperature) in temperatures.iter().enumerate() {
                            sums[rack_index][index] = sums[rack_index][index]
                                * ((old_maximum - value) / temperature).exp()
                                + 1.0;
                        }
                        maxima[rack_index] = value;
                    } else {
                        for (index, temperature) in temperatures.iter().enumerate() {
                            sums[rack_index][index] +=
                                ((value - maxima[rack_index]) / temperature).exp();
                        }
                    }
                }
            }
        }

        let output = (0..support_count)
            .map(|index| {
                let probabilities = temperatures
                    .iter()
                    .enumerate()
                    .map(
                        |(temperature_index, temperature)| match observed_values[index] {
                            Some(value) if sums[index][temperature_index] > 0.0 => {
                                ((value - maxima[index]) / temperature).exp()
                                    / sums[index][temperature_index]
                            }
                            _ => 0.0,
                        },
                    )
                    .collect();
                (probabilities, legal_counts[index])
            })
            .collect();
        Ok(output)
    })?
}

#[pyfunction]
fn softmax_action_probabilities_gaddag(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    temperature: f64,
) -> PyResult<Vec<(f64, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let mut observed_key = observed_placements;
    observed_key.sort_unstable();
    let gaddag_guard = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    let gaddag = gaddag_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_gaddag_from_words before GADDAG likelihood")
    })?;
    with_trie(|trie| {
        let mut output = Vec::with_capacity(rack_batches.len());
        for rack_counts in &rack_batches {
            let rack = parse_rack(rack_counts)?;
            let plays =
                generate_plays_all_wide_gaddag(&board_arr, &rack, &cross_masks, gaddag, trie).plays;
            if plays.is_empty() {
                output.push((0.0, 0));
                continue;
            }
            let mut observed_value = None;
            let mut maximum = f64::NEG_INFINITY;
            let mut values = Vec::with_capacity(plays.len());
            for play in &plays {
                let mut key = play.placements.clone();
                key.sort_unstable();
                let value = evaluate::equity(&board_arr, &rack, play);
                if key == observed_key {
                    observed_value = Some(value);
                }
                maximum = maximum.max(value);
                values.push(value);
            }
            let Some(observed) = observed_value else {
                output.push((0.0, plays.len()));
                continue;
            };
            let denominator: f64 = values
                .iter()
                .map(|value| ((value - maximum) / temperature).exp())
                .sum();
            if !denominator.is_finite() || denominator <= 0.0 {
                return Err(PyValueError::new_err("invalid softmax normalization"));
            }
            output.push((
                ((observed - maximum) / temperature).exp() / denominator,
                plays.len(),
            ));
        }
        Ok(output)
    })?
}

fn softmax_action_probability_topk_one(
    board: &[u8; CELLS],
    rack_counts: &[i32],
    cross_masks: &[u32],
    observed_placements: &[(usize, usize, u8, bool)],
    observed_horizontal: bool,
    temperature: f64,
    k: usize,
    include_observed_if_outside: bool,
    trie: &Trie,
) -> PyResult<(f64, usize, usize)> {
    let rack = parse_rack(rack_counts)?;
    let top = generate_plays_topk_static_equity(board, &rack, cross_masks, trie, k);
    if top.is_empty() {
        return Ok((0.0, 0, 0));
    }
    if !score::valid_placement(board, observed_placements, observed_horizontal, true) {
        return Ok((0.0, top.len(), top.len()));
    }
    let Some(observed) =
        placement_scored_play(board, observed_placements, observed_horizontal, trie)
    else {
        return Ok((0.0, top.len(), top.len()));
    };
    let observed_value = evaluate::equity(board, &rack, &observed);
    let mut observed_key = observed.placements.clone();
    observed_key.sort_unstable();
    let mut observed_in_top = false;
    let mut maximum = observed_value;
    for (value, play) in &top {
        maximum = maximum.max(*value);
        let mut key = play.placements.clone();
        key.sort_unstable();
        if key == observed_key {
            observed_in_top = true;
        }
    }
    if !observed_in_top && !include_observed_if_outside {
        return Ok((0.0, top.len(), 0));
    }
    let mut denominator: f64 = top
        .iter()
        .map(|(value, _)| ((value - maximum) / temperature).exp())
        .sum();
    if !observed_in_top && include_observed_if_outside {
        denominator += ((observed_value - maximum) / temperature).exp();
    }
    if !denominator.is_finite() || denominator <= 0.0 {
        return Err(PyValueError::new_err("invalid top-k softmax normalization"));
    }
    Ok((
        ((observed_value - maximum) / temperature).exp() / denominator,
        top.len(),
        usize::from(observed_in_top),
    ))
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, cross_masks, observed_placements, observed_horizontal, temperature, k, include_observed_if_outside=false))]
fn softmax_action_probability_topk(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    observed_horizontal: bool,
    temperature: f64,
    k: usize,
    include_observed_if_outside: bool,
) -> PyResult<(f64, usize, usize)> {
    if !temperature.is_finite() || temperature <= 0.0 || k == 0 {
        return Err(PyValueError::new_err(
            "temperature and top-k must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    with_trie(|trie| {
        softmax_action_probability_topk_one(
            &board_arr,
            &rack_counts,
            &cross_masks,
            &observed_placements,
            observed_horizontal,
            temperature,
            k,
            include_observed_if_outside,
            trie,
        )
    })?
}

#[pyfunction]
#[pyo3(signature = (board, rack_batches, cross_masks, observed_placements, observed_horizontal, temperature, k, include_observed_if_outside=false))]
fn softmax_action_probabilities_topk(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
    observed_placements: Vec<(usize, usize, u8, bool)>,
    observed_horizontal: bool,
    temperature: f64,
    k: usize,
    include_observed_if_outside: bool,
) -> PyResult<Vec<(f64, usize, usize)>> {
    if !temperature.is_finite() || temperature <= 0.0 || k == 0 {
        return Err(PyValueError::new_err(
            "temperature and top-k must be finite and positive",
        ));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    with_trie(|trie| {
        rack_batches
            .iter()
            .map(|rack| {
                softmax_action_probability_topk_one(
                    &board_arr,
                    rack,
                    &cross_masks,
                    &observed_placements,
                    observed_horizontal,
                    temperature,
                    k,
                    include_observed_if_outside,
                    trie,
                )
            })
            .collect()
    })?
}

#[pyfunction]
fn topk_plays_static_equity(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    k: usize,
) -> PyResult<
    Vec<(
        f64,
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
    )>,
> {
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
    let result = generate_plays_topk_static_equity(&board_arr, &rack, &cross_masks, trie, k);
    Ok(result
        .into_iter()
        .map(|(value, play)| {
            (
                value,
                play.score,
                play.main_word,
                play.row,
                play.col,
                if play.horizontal {
                    "H".to_string()
                } else {
                    "V".to_string()
                },
                play.placements,
            )
        })
        .collect())
}

#[pyfunction]
fn sample_softmax_play(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    temperature: f64,
    seed: u64,
) -> PyResult<(
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    usize,
)> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    if !temperature.is_finite() || temperature <= 0.0 {
        return Err(PyValueError::new_err(
            "temperature must be finite and positive",
        ));
    }
    with_trie(|trie| {
        let (play, count) = movegen::generate_plays_softmax_sample(
            &board_arr,
            &rack,
            &cross_masks,
            trie,
            temperature,
            seed,
        );
        (play.as_ref().map(scored_to_tuple), count)
    })
}

#[pyfunction]
#[pyo3(signature = (board, placements, horizontal, enforce_connection = true))]
fn score_placements(
    board: &[u8],
    placements: Vec<(usize, usize, u8, bool)>,
    horizontal: bool,
    enforce_connection: bool,
) -> PyResult<Option<(i32, String, Vec<String>, usize, usize, String)>> {
    let board_arr = parse_board(board)?;
    if !score::valid_placement(&board_arr, &placements, horizontal, enforce_connection) {
        return Ok(None);
    }
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before score_placements"))?;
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
    if (move_kind != "play" && !placements.is_empty())
        || (move_kind != "exchange" && !exchange.is_empty())
    {
        return Err(PyValueError::new_err("move payload does not match kind"));
    }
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
    if !score::valid_placement(&board_arr, &placements, horizontal, true) {
        return Ok(None);
    }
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
) -> PyResult<
    Vec<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let plays = with_trie(|trie| generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays)?;
    let ranked =
        search::rank_search_candidates(&board_arr, &rack, plays, candidates, candidate_pool)
            .map_err(PyValueError::new_err)?;
    Ok(ranked.iter().map(scored_to_tuple).collect())
}

#[pyfunction]
fn list_plays(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Vec<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    with_trie(|trie| {
        let all = generate_plays_all(&board_arr, &rack, &cross_masks, trie);
        all.plays.iter().map(scored_to_tuple).collect()
    })
}

#[pyfunction]
fn best_play_movegen_audit(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
    shadow: bool,
) -> PyResult<(
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    u64,
    u32,
    u32,
    u32,
    u32,
    Vec<(usize, usize, bool, i32)>,
    f64,
    f64,
)> {
    parse_cross_masks(&cross_masks)?;
    let board = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    with_trie(|trie| {
        let (result, stats) =
            generate_plays_best_audited(&board, &rack, &cross_masks, trie, shadow);
        (
            result.best.as_ref().map(scored_to_tuple),
            stats.nodes,
            stats.anchor_tasks_total,
            stats.anchor_tasks_visited,
            stats.intervals_screened,
            stats.exact_interval_assignments,
            stats.anchor_bounds,
            stats.bound_ms,
            stats.search_ms,
        )
    })
}

#[pyfunction]
fn list_plays_gaddag(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Vec<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie before list_plays_kwg"))?;
    let gaddag_guard = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    let gaddag = gaddag_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_gaddag_from_words before list_plays_gaddag")
    })?;
    let all = generate_plays_all_wide_gaddag(&board_arr, &rack, &cross_masks, gaddag, trie);
    Ok(all.plays.iter().map(scored_to_tuple).collect())
}

#[pyfunction]
fn list_plays_kwg(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Vec<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
> {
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
fn compare_gaddag_movegen(
    board: &[u8],
    rack_batches: Vec<Vec<i32>>,
    cross_masks: Vec<u32>,
) -> PyResult<Vec<bool>> {
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let gaddag_guard = GADDAG
        .lock()
        .map_err(|_| PyValueError::new_err("GADDAG lock poisoned"))?;
    let gaddag = gaddag_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_gaddag_from_words before comparing GADDAG plays")
    })?;
    with_trie(|trie| {
        rack_batches
            .iter()
            .map(|counts| {
                let rack = parse_rack(counts)?;
                let baseline = generate_plays_all(&board_arr, &rack, &cross_masks, trie).plays;
                let candidate =
                    generate_plays_all_wide_gaddag(&board_arr, &rack, &cross_masks, gaddag, trie)
                        .plays;
                let key = |play: &crate::score::ScoredPlacement| {
                    let mut placements = play.placements.clone();
                    placements.sort_unstable();
                    (
                        placements,
                        play.score,
                        play.main_word.clone(),
                        play.words.clone(),
                        play.horizontal,
                    )
                };
                let mut left: Vec<_> = baseline.iter().map(key).collect();
                let mut right: Vec<_> = candidate.iter().map(key).collect();
                left.sort_unstable();
                right.sort_unstable();
                Ok(left == right)
            })
            .collect()
    })?
}

#[pyfunction]
fn heuristic_choose(
    board: &[u8],
    rack_counts: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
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
    root_order = 0,
    internal_order = 0,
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
    root_order: u8,
    internal_order: u8,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
)> {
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
    let result = endgame::solve_exact(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        root_order,
        internal_order,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((result.score_diff, result.nodes, play_tuple, result.is_pass))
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
    root_order = 0,
    internal_order = 0,
))]
fn solve_exact_endgame_main_diagonal_key(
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
    root_order: u8,
    internal_order: u8,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
)> {
    let trie_guard = TRIE.lock().map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_main_diagonal_key")
    })?;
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
    .map_err(|error| error.into_pyerr())?;
    let root = root_player.unwrap_or(turn);
    let result = endgame::solve_exact_main_diagonal_key(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        root_order,
        internal_order,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((result.score_diff, result.nodes, play_tuple, result.is_pass))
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
    target_placements,
    target_horizontal,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 6,
))]
fn solve_exact_endgame_root_probe(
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
    target_placements: Vec<(usize, usize, u8, bool)>,
    target_horizontal: bool,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    (
        bool,
        Option<usize>,
        Option<bool>,
        Option<i32>,
        Option<i32>,
        Option<i32>,
        Option<i32>,
        Option<i32>,
        Option<String>,
        Option<i32>,
        Option<i32>,
        Option<i32>,
    ),
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_root_probe")
    })?;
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
    let (result, probe) = endgame::solve_exact_root_action_probe(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        &target_placements,
        target_horizontal,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.score_diff,
        result.nodes,
        play_tuple,
        result.is_pass,
        (
            probe.action_found,
            probe.action_index,
            probe.apply_succeeded,
            probe.alpha_in,
            probe.beta_in,
            probe.alpha_after_probe,
            probe.beta_after_probe,
            probe.memo_value,
            probe.memo_bound,
            probe.returned_value,
            probe.root_best_before,
            probe.root_best_after,
        ),
    ))
}

#[pyfunction]
#[pyo3(signature = (
    endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag,
    board, rng_state, target_placements, target_horizontal, alpha, beta,
    end_reason = None, root_player = None, max_rack_tiles = 6,
))]
fn solve_exact_endgame_child_window_probe(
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
    target_placements: Vec<(usize, usize, u8, bool)>,
    target_horizontal: bool,
    alpha: i32,
    beta: i32,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
) -> PyResult<(i32, u64, u64, u64, u64, u64, u64)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_child_window_probe")
    })?;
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
    let (value, stats) = endgame::solve_exact_child_window_probe(
        &snap,
        root_player.unwrap_or(turn),
        trie_generation(),
        trie,
        max_rack_tiles,
        &target_placements,
        target_horizontal,
        alpha,
        beta,
    )
    .map_err(PyValueError::new_err)?;
    Ok((
        value,
        stats.nodes,
        stats.tt_probes,
        stats.tt_hits,
        stats.tt_cutoffs,
        stats.maximizing_cutoffs,
        stats.minimizing_cutoffs,
    ))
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 6,
    preserve_completed_root_action = false,
    root_order = 0,
))]
fn solve_exact_endgame_bounded(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
    preserve_completed_root_action: bool,
    root_order: u8,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_bounded")
    })?;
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
    let (result, complete, elapsed_ms) = endgame::solve_exact_bounded(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        std::time::Duration::from_millis(time_budget_ms),
        preserve_completed_root_action,
        root_order,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.score_diff,
        result.nodes,
        play_tuple,
        result.is_pass,
        complete,
        elapsed_ms,
    ))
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 6,
    preserve_completed_root_action = false,
    root_order = 0,
))]
fn solve_exact_endgame_fast_bounded(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
    preserve_completed_root_action: bool,
    root_order: u8,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_fast_bounded")
    })?;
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
    let (result, complete, elapsed_ms, _stats) = fast_endgame::solve_fast_bounded(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        std::time::Duration::from_millis(time_budget_ms),
        preserve_completed_root_action,
        root_order,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.score_diff,
        result.nodes,
        play_tuple,
        result.is_pass,
        complete,
        elapsed_ms,
    ))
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 10,
))]
fn solve_endgame_outcome_bounded(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
) -> PyResult<(
    Option<i8>,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_endgame_outcome_bounded")
    })?;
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
    let (result, complete, elapsed_ms) = endgame::solve_outcome_bounded(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        std::time::Duration::from_millis(time_budget_ms),
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.category,
        result.nodes,
        play_tuple,
        result.is_pass,
        complete,
        elapsed_ms,
    ))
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 10,
    node_limit = 100_000,
))]
fn solve_endgame_outcome_dfpn_bounded(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
    node_limit: u64,
) -> PyResult<(
    Option<i8>,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    f64,
    u64,
    u64,
    u64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_endgame_outcome_dfpn_bounded")
    })?;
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
    let (result, complete, elapsed_ms, stats) = endgame::solve_outcome_dfpn_bounded(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        std::time::Duration::from_millis(time_budget_ms),
        node_limit,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.category,
        result.nodes,
        play_tuple,
        result.is_pass,
        complete,
        elapsed_ms,
        stats.expanded_states,
        stats.generated_actions,
        stats.tt_entries,
    ))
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 10,
))]
fn prove_endgame_outcome_bounded(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
) -> PyResult<(Option<i8>, u64, bool, f64)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before prove_endgame_outcome_bounded")
    })?;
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
    endgame::prove_outcome_value_bounded(
        &snap,
        root,
        trie_generation(),
        trie,
        max_rack_tiles,
        std::time::Duration::from_millis(time_budget_ms),
    )
    .map_err(PyValueError::new_err)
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
    time_budget_ms,
    end_reason = None,
    root_player = None,
    max_rack_tiles = 6,
    preserve_completed_root_action = false,
    root_order = 0,
    internal_order = 0,
    streaming = false,
    tt_action_ordering = false,
    fallback_policy = 0,
))]
fn solve_exact_endgame_bounded_diagnostic(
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
    time_budget_ms: u64,
    end_reason: Option<String>,
    root_player: Option<usize>,
    max_rack_tiles: usize,
    preserve_completed_root_action: bool,
    root_order: u8,
    internal_order: u8,
    streaming: bool,
    tt_action_ordering: bool,
    fallback_policy: u8,
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    f64,
    (u64, u64, u64, u64, u64, u64, (u64, u64, u64, u64)),
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_exact_endgame_bounded_diagnostic")
    })?;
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
    let (result, complete, elapsed_ms, stats) =
        endgame::solve_exact_bounded_diagnostic_with_fallback(
            &snap,
            root,
            trie_generation(),
            trie,
            max_rack_tiles,
            std::time::Duration::from_millis(time_budget_ms),
            preserve_completed_root_action,
            root_order,
            internal_order,
            streaming,
            tt_action_ordering,
            fallback_policy,
        )
        .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.score_diff,
        result.nodes,
        play_tuple,
        result.is_pass,
        complete,
        elapsed_ms,
        (
            stats.generated_actions,
            stats.completed_root_actions,
            stats.alpha_beta_cutoffs,
            stats.streamed_cutoff_nodes,
            stats.deadline_movegen_interruptions,
            stats.mtdf_passes,
            (
                stats.tt_action_probes,
                stats.tt_action_hits,
                stats.tt_action_promotions,
                stats.tt_action_misses,
            ),
        ),
    ))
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
))]
fn solve_bag_empty_id_exact_endgame(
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
) -> PyResult<(
    i32,
    u64,
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    bool,
    f64,
    u8,
    u64,
    u32,
    String,
    u8,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before solve_bag_empty_id_exact_endgame")
    })?;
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
    let (result, stats) = bag_empty_id_exact::solve_bag_empty_id_exact_with_default_deadline(
        &snap,
        root,
        trie,
    )
    .map_err(PyValueError::new_err)?;
    let play_tuple = result.best_play.as_ref().map(scored_to_tuple);
    Ok((
        result.score_diff,
        result.nodes,
        play_tuple,
        result.is_pass,
        stats.complete,
        stats.fallback,
        stats.elapsed_ms,
        stats.completed_depth,
        stats.greedy_leaves,
        stats.pv_root_matches,
        stats.stop_reason.as_str().to_string(),
        stats.ply_cap,
    ))
}

#[pyfunction]
#[pyo3(signature = (endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag, board, rng_state, candidate_keys, per_action_budget_ms, preserve_last_completed=false))]
fn evaluate_bounded_peg_endgame_actions(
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
    candidate_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    per_action_budget_ms: u64,
    preserve_last_completed: bool,
) -> PyResult<
    Vec<(
        bool,
        bool,
        Vec<(usize, usize, u8, bool)>,
        Option<i32>,
        u8,
        u64,
        f64,
    )>,
> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before evaluate_bounded_peg_endgame_actions")
    })?;
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        None,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    Ok(endgame::evaluate_bounded_peg_actions(
        &snap,
        &candidate_keys,
        std::time::Duration::from_millis(per_action_budget_ms),
        preserve_last_completed,
        trie,
    ))
}

#[pyfunction]
#[pyo3(signature = (endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag, board, rng_state, candidate_keys, total_budget_ms, max_depth=4))]
fn evaluate_bounded_peg_endgame_root_candidates(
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
    candidate_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    total_budget_ms: u64,
    max_depth: u8,
) -> PyResult<(
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err("call init_trie before evaluate_bounded_peg_endgame_root_candidates")
    })?;
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        None,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    Ok(endgame::evaluate_bounded_peg_root_candidates(
        &snap,
        &candidate_keys,
        std::time::Duration::from_millis(total_budget_ms),
        max_depth,
        trie,
    ))
}

#[pyfunction]
#[pyo3(signature = (endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag, board, rng_state, candidate_keys, total_budget_ms, deep_width=8, max_depth=4, conservation=false, fast_stuck_scan=false))]
fn evaluate_bounded_peg_endgame_root_candidates_broad_screen(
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
    candidate_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    total_budget_ms: u64,
    deep_width: usize,
    max_depth: u8,
    conservation: bool,
    fast_stuck_scan: bool,
) -> PyResult<(
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err(
            "call init_trie before evaluate_bounded_peg_endgame_root_candidates_broad_screen",
        )
    })?;
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        None,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    let budget = std::time::Duration::from_millis(total_budget_ms);
    Ok(if conservation {
        endgame::evaluate_bounded_peg_root_candidates_conservation_broad_screen(
            &snap, &candidate_keys, budget, max_depth, deep_width, fast_stuck_scan, trie,
        )
    } else {
        endgame::evaluate_bounded_peg_root_candidates_broad_screen(
            &snap, &candidate_keys, budget, max_depth, deep_width, trie,
        )
    })
}

#[pyfunction]
#[pyo3(signature = (endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag, board, rng_state, candidate_keys, total_budget_ms, deep_width=4, max_depth=6, workers=4))]
fn evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen(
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
    candidate_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    total_budget_ms: u64,
    deep_width: usize,
    max_depth: u8,
    workers: usize,
) -> PyResult<(
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = Arc::clone(trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err(
            "call init_trie before evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen",
        )
    })?);
    drop(trie_guard);
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        None,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    Ok(py.detach(move || {
        endgame::evaluate_bounded_peg_root_candidates_parallel_broad_screen(
            &snap,
            &candidate_keys,
            std::time::Duration::from_millis(total_budget_ms),
            max_depth,
            deep_width,
            workers,
            &trie,
        )
    }))
}

#[pyfunction]
#[pyo3(signature = (endgame_mode, turn, scores, consecutive_zeros, over, rack0, rack1, bag, board, rng_state, candidate_keys, protected_keys, total_budget_ms, deep_width=8, max_depth=4))]
fn evaluate_bounded_peg_endgame_root_candidates_protected_broad_screen(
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
    candidate_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    protected_keys: Vec<(bool, Vec<(usize, usize, u8, bool)>)>,
    total_budget_ms: u64,
    deep_width: usize,
    max_depth: u8,
) -> PyResult<(
    Vec<bool>,
    Option<(bool, Vec<(usize, usize, u8, bool)>)>,
    Option<i32>,
    u8,
    u64,
    f64,
    usize,
)> {
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard.as_ref().ok_or_else(|| {
        PyValueError::new_err(
            "call init_trie before evaluate_bounded_peg_endgame_root_candidates_protected_broad_screen",
        )
    })?;
    let snap = snapshot_from_python(
        py,
        endgame_mode,
        turn,
        [scores.0, scores.1],
        consecutive_zeros,
        over,
        None,
        rack0,
        rack1,
        bag,
        board,
        rng_state,
    )
    .map_err(|e| e.into_pyerr())?;
    Ok(
        endgame::evaluate_bounded_peg_root_candidates_protected_broad_screen(
            &snap,
            &candidate_keys,
            &protected_keys,
            std::time::Duration::from_millis(total_budget_ms),
            max_depth,
            deep_width,
            trie,
        ),
    )
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, cross_masks, unseen, opponent_rack_size, seed, candidates, trials, reject_score_sacrifice, rng_state, candidate_pool="equity", deadline_ms=None, pair_trial_samples=false, pair_trial_extra_roots=0, equity_lead_floor=None, skip_sole_feasible_guard=false, endgame_aware_eval=false, pre_endgame_aware_eval=false, root_score_diff=None, enable_immediate_rackout=false, double_rackout=false, reply_equity=false, reply_equity_legacy_utility=false, reply_counter_exposure=false))]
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
    deadline_ms: Option<f64>,
    pair_trial_samples: bool,
    pair_trial_extra_roots: usize,
    equity_lead_floor: Option<f64>,
    skip_sole_feasible_guard: bool,
    endgame_aware_eval: bool,
    pre_endgame_aware_eval: bool,
    root_score_diff: Option<i32>,
    enable_immediate_rackout: bool,
    double_rackout: bool,
    reply_equity: bool,
    reply_equity_legacy_utility: bool,
    reply_counter_exposure: bool,
) -> PyResult<(
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    Py<PyAny>,
    usize,
    Vec<(i32, f64)>,
    Option<usize>,
    bool,
    (u64, u64, u64, u64, u64, u64, f64, bool),
)> {
    if candidates == 0 {
        return Err(PyValueError::new_err("candidates must be at least 1"));
    }
    if deadline_ms.is_some_and(|limit| !limit.is_finite() || limit < 0.0) {
        return Err(PyValueError::new_err("deadline_ms must be finite and nonnegative"));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut unseen = unseen;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    let (
        play,
        new_rng,
        completed_trials,
        candidate_estimates,
        selected_index,
        immediate_rackout_override,
        counter_stats,
    ) = search::search_choose_legacy(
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
        deadline_ms,
        pair_trial_samples,
        pair_trial_extra_roots,
        equity_lead_floor,
        skip_sole_feasible_guard,
        endgame_aware_eval,
        pre_endgame_aware_eval,
        root_score_diff,
        enable_immediate_rackout,
        double_rackout,
        reply_equity,
        reply_equity_legacy_utility,
        reply_counter_exposure,
    )?;
    Ok((
        play.map(|p| scored_to_tuple(&p)),
        new_rng,
        completed_trials,
        candidate_estimates,
        selected_index,
        immediate_rackout_override,
        (
            counter_stats.active_decisions,
            counter_stats.reply_trials,
            counter_stats.reply_switches,
            counter_stats.root_comparisons,
            counter_stats.root_switches,
            counter_stats.counter_racks_sampled,
            counter_stats.elapsed_ms,
            counter_stats.fallback,
        ),
    ))
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, root_placements, opponent_rack, seed, rng_state=None))]
fn diagnostic_counter_exposure_reply(
    board: &[u8],
    rack_counts: Vec<i32>,
    mut unseen: Vec<(String, u32)>,
    root_placements: Vec<(usize, usize, u8, bool)>,
    opponent_rack: Vec<String>,
    seed: u64,
    rng_state: Option<Bound<'_, PyAny>>,
) -> PyResult<(Option<(i32, Vec<(usize, usize, u8, bool)>)>, i32, bool, u64)> {
    let _ = rng_state;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::diagnostic_counter_exposure_reply(
        &board_arr,
        &rack,
        &unseen,
        &root_placements,
        &opponent_rack,
        seed,
        trie,
    )
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, opponent_rack_size, candidate_placements, seed, time_budget_ms=None))]
fn bingo_access_residuals(
    board: &[u8],
    rack_counts: Vec<i32>,
    mut unseen: Vec<(String, u32)>,
    opponent_rack_size: usize,
    candidate_placements: Vec<Vec<(usize, usize, u8, bool)>>,
    seed: u64,
    time_budget_ms: Option<f64>,
) -> PyResult<(Vec<f64>, bool)> {
    if time_budget_ms.is_some_and(|budget| !budget.is_finite() || budget < 0.0) {
        return Err(PyValueError::new_err(
            "time_budget_ms must be finite and nonnegative",
        ));
    }
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::bingo_access_residuals(
        &board_arr,
        &rack,
        &unseen,
        opponent_rack_size,
        &candidate_placements,
        seed,
        time_budget_ms,
        trie,
    )
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, opponent_rack_size, candidate_placements, candidate_scores, seed, time_budget_ms=None, level1_worlds=8, level2_worlds=2))]
fn mlmc_turn_pair_values(
    board: &[u8],
    rack_counts: Vec<i32>,
    mut unseen: Vec<(String, u32)>,
    opponent_rack_size: usize,
    candidate_placements: Vec<Vec<(usize, usize, u8, bool)>>,
    candidate_scores: Vec<i32>,
    seed: u64,
    time_budget_ms: Option<f64>,
    level1_worlds: usize,
    level2_worlds: usize,
) -> PyResult<(
    Vec<f64>,
    Vec<f64>,
    Vec<f64>,
    Vec<f64>,
    bool,
    f64,
    f64,
    u32,
    u32,
)> {
    if time_budget_ms.is_some_and(|budget| !budget.is_finite() || budget < 0.0) {
        return Err(PyValueError::new_err(
            "time_budget_ms must be finite and nonnegative",
        ));
    }
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::mlmc_turn_pair_values(
        &board_arr,
        &rack,
        &unseen,
        opponent_rack_size,
        &candidate_placements,
        &candidate_scores,
        seed,
        time_budget_ms,
        level1_worlds,
        level2_worlds,
        trie,
    )
}

#[pyfunction]
fn diagnostic_rack_has_legal_bingo_fast(
    board: &[u8],
    rack_counts: Vec<i32>,
) -> PyResult<bool> {
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    with_trie(|trie| {
        let masks = pack_cross_masks(&board_arr, trie);
        movegen::rack_has_legal_bingo_fast(&board_arr, &masks, &rack, trie)
    })
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, opponent_rack_size, base_placements, base_score, seed, time_budget_ms=None))]
fn g01_geometry_alternative(
    board: &[u8],
    rack_counts: Vec<i32>,
    mut unseen: Vec<(String, u32)>,
    opponent_rack_size: usize,
    base_placements: Vec<(usize, usize, u8, bool)>,
    base_score: i32,
    seed: u64,
    time_budget_ms: Option<f64>,
) -> PyResult<(
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    bool,
    bool,
    u32,
    f64,
    f64,
    f64,
    f64,
    u32,
    f64,
)> {
    if time_budget_ms.is_some_and(|budget| !budget.is_finite() || budget < 0.0) {
        return Err(PyValueError::new_err(
            "time_budget_ms must be finite and nonnegative",
        ));
    }
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let (
        selected,
        completed,
        other_available,
        distinct_boards,
        incumbent_mean,
        selected_mean,
        improvement,
        shrunk,
        rack_draws,
        elapsed_ms,
    ) = search::g01_geometry_alternative(
        &board_arr,
        &rack,
        &unseen,
        opponent_rack_size,
        &base_placements,
        base_score,
        seed,
        time_budget_ms,
        trie,
    )?;
    Ok((
        selected.map(|play| scored_to_tuple(&play)),
        completed,
        other_available,
        distinct_boards,
        incumbent_mean,
        selected_mean,
        improvement,
        shrunk,
        rack_draws,
        elapsed_ms,
    ))
}

#[pyfunction]
#[pyo3(signature = (scores, means, lead_floor=None))]
fn constrained_score_guard_index(
    scores: Vec<i32>,
    means: Vec<f64>,
    lead_floor: Option<f64>,
) -> Option<usize> {
    search::constrained_score_guard_index(&scores, &means, lead_floor)
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, cross_masks, unseen, opponent_rack_size, bag_count, candidates, trials, cap_ms, reject_score_sacrifice, rng_state, candidate_pool="equity", pair_trial_samples=false, depth2_equity_gap_max=None, match_margin_bias=0.0, trial_rebalance_top_k=0, leave_weighted_rack_sample=0.0, pv_placement_key=None, pv_candidate_first=false, depth2_inner_eval="score", sequential_halving=false, peg1_worlds=false, rollout_depth=2, stop99=false, reply_topk=0, reply_tau=10.0, reply_score_uniform=false, pure_depth2=false, posterior_racks=None, depth2_objective="spread", initial_spread=0.0, depth2_transition="legacy", endgame_mode="wespa_double", consecutive_zeros=0, bingo_stratified=false, board_bingo_stratified=false, clock_policy="flat", depth2_allocator="uniform", bingo_quiescence_extension=false, incremental_cross_masks=false, rave_rack_leave=false, parallel_rollouts=false, parallel_root_policy="legacy_fixed", parallel_root_movegen=false, rack_point_control_variate=false, antithetic_rack_pairs=false, complete_game_rollouts=false, mccfr_rack_response=false, ismcts_rack_response=false, movegen_context_cache=false, peg1_preendgame=false, peg1_iterative_tt=false, peg1_shared_tt=false, peg1_group_duplicate_draws=false, peg1_round_robin_worlds=false, peg1_lmr=false, peg1_aspiration=false, peg1_pvs=false, bingo_threat_extension=false, lead_flip_extension=false, gumbel_root_policy_improvement=false, include_root_gen_in_cap=false, cooperative_movegen_deadline=false, diagnostic_stage_timing=false, diagnostic_response_cache_probe=false, cached_equity_rank_keys=true, decision_diagnostics=false, partial_opponent_rack_draw=false, symmetric_root_support=false, parallel_inner_movegen=false, fixed_root_keys=None))]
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
    depth2_transition: &str,
    endgame_mode: &str,
    consecutive_zeros: u32,
    bingo_stratified: bool,
    board_bingo_stratified: bool,
    clock_policy: &str,
    depth2_allocator: &str,
    bingo_quiescence_extension: bool,
    incremental_cross_masks: bool,
    rave_rack_leave: bool,
    parallel_rollouts: bool,
    parallel_root_policy: &str,
    parallel_root_movegen: bool,
    rack_point_control_variate: bool,
    antithetic_rack_pairs: bool,
    complete_game_rollouts: bool,
    mccfr_rack_response: bool,
    ismcts_rack_response: bool,
    movegen_context_cache: bool,
    peg1_preendgame: bool,
    peg1_iterative_tt: bool,
    peg1_shared_tt: bool,
    peg1_group_duplicate_draws: bool,
    peg1_round_robin_worlds: bool,
    peg1_lmr: bool,
    peg1_aspiration: bool,
    peg1_pvs: bool,
    bingo_threat_extension: bool,
    lead_flip_extension: bool,
    gumbel_root_policy_improvement: bool,
    include_root_gen_in_cap: bool,
    cooperative_movegen_deadline: bool,
    diagnostic_stage_timing: bool,
    diagnostic_response_cache_probe: bool,
    cached_equity_rank_keys: bool,
    decision_diagnostics: bool,
    partial_opponent_rack_draw: bool,
    symmetric_root_support: bool,
    parallel_inner_movegen: bool,
    fixed_root_keys: Option<Vec<Vec<(usize, usize, u8, bool)>>>,
) -> PyResult<(
    Option<(
        i32,
        String,
        usize,
        usize,
        String,
        Vec<(usize, usize, u8, bool)>,
        Vec<String>,
    )>,
    Py<PyAny>,
    bool,
    u32,
    u32,
    bool,
    f64,
    (
        Vec<u32>,
        Vec<String>,
        f64,
        Vec<Vec<f64>>,
        Vec<Vec<u64>>,
        Vec<Option<f64>>,
        Option<u32>,
    ),
    u32,
    u64,
    (
        (
            Vec<f64>,
            u32,
            u32,
            u32,
            u64,
            f64,
            Vec<u32>,
            u32,
            f64,
            f64,
            ((u32, f64, f64, f64), (Vec<u32>, u32)),
            (u32, u32, u32, u32, u32, u32, Vec<u32>, Vec<u32>, Vec<f64>),
        ),
        (u32, u32, bool, bool, (u32, u32, bool)),
        (
            (u32, u32, u32, u32, f64, f64),
            (
                (u32, Vec<f64>, f64, u64, u32, bool),
                (u32, Vec<u32>, Vec<f64>, f64, u64, u64, u32, u32, bool),
            ),
        ),
    ),
    (
        (u32, u32, u64, u64, u64, bool, f64, Vec<u32>),
        (u32, u32, u64, u64, u64, u64, u64, u8, u32, u32, u32, u32),
        (u64, u64),
        (u64, u64, u64),
        (u64, u64),
        (
            bool,
            u32,
            bool,
            (f64, f64, f64, f64, f64, f64, f64, f64, u64, (u64, u64), f64),
        ),
    ),
)> {
    if candidates == 0 {
        return Err(PyValueError::new_err("candidates must be at least 1"));
    }
    parse_cross_masks(&cross_masks)?;
    let board_arr = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let trie_guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = trie_guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut unseen = unseen;
    unseen.sort_by(|left, right| left.0.cmp(&right.0));
    if let Some(particles) = posterior_racks.as_ref() {
        if particles.is_empty() {
            return Err(PyValueError::new_err(
                "posterior_racks requires non-empty particles",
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
        peg1_preendgame,
        peg1_iterative_tt,
        peg1_shared_tt,
        peg1_group_duplicate_draws,
        peg1_round_robin_worlds,
        peg1_lmr,
        peg1_aspiration,
        peg1_pvs,
        rollout_depth,
        stop99,
        reply_topk,
        reply_tau,
        reply_score_uniform,
        pure_depth2,
        posterior_racks.as_deref(),
        depth2_objective,
        initial_spread,
        depth2_transition,
        endgame_mode,
        consecutive_zeros,
        bingo_stratified,
        board_bingo_stratified,
        clock_policy,
        depth2_allocator,
        bingo_quiescence_extension,
        bingo_threat_extension,
        lead_flip_extension,
        incremental_cross_masks,
        rave_rack_leave,
        parallel_rollouts,
        parallel_root_policy,
        parallel_root_movegen,
        rack_point_control_variate,
        antithetic_rack_pairs,
        complete_game_rollouts,
        mccfr_rack_response,
        ismcts_rack_response,
        movegen_context_cache,
        false,
        parallel_inner_movegen,
        gumbel_root_policy_improvement,
        include_root_gen_in_cap,
        cooperative_movegen_deadline,
        diagnostic_stage_timing,
        diagnostic_response_cache_probe,
        cached_equity_rank_keys,
        decision_diagnostics,
        partial_opponent_rack_draw,
        symmetric_root_support,
        fixed_root_keys.as_deref(),
        rng_state.into(),
        trie,
    )?;
    search::set_last_depth2_cvar_diagnostics(
        diag.cvar_state_band,
        diag.cvar_lower_active,
        diag.cvar_upper_active,
    );
    Ok((
        play.map(|p| scored_to_tuple(&p)),
        new_rng,
        diag.depth2_cap_hit,
        diag.depth2_trials_full,
        diag.depth2_trials_fallback_depth1,
        diag.depth2_equity_gated,
        diag.effective_cap_ms,
        (
            diag.candidate_visits,
            diag.candidate_root_ids,
            diag.cap_meter_elapsed_ms,
            diag.candidate_trial_elapsed_ms,
            diag.candidate_trial_elapsed_ns,
            diag.candidate_mean_values,
            diag.selected_candidate_index,
        ),
        diag.bingo_extension_trials,
        diag.cross_mask_entries_updated,
        (
            (
                diag.board_bingo_probabilities,
                diag.board_bingo_support_fallbacks,
                diag.board_bingo_stratum_trials,
                diag.rave_shared_roots,
                diag.rave_shared_samples,
                diag.rave_mean_abs_adjustment,
                diag.parallel_worker_jobs,
                diag.antithetic_pair_count,
                diag.antithetic_pair_covariance,
                diag.antithetic_pair_correlation,
                (
                    (
                        diag.rack_point_cv_samples,
                        diag.rack_point_cv_raw_variance,
                        diag.rack_point_cv_adjusted_variance,
                        diag.rack_point_cv_covariance,
                    ),
                    (diag.parallel_root_visits, diag.parallel_root_peak_in_flight),
                ),
                (
                    diag.bingo_threat_tests,
                    diag.bingo_threats_found,
                    diag.bingo_threat_extension_trials,
                    diag.bingo_threats_closed,
                    diag.bingo_threat_opponent_bingos,
                    diag.lead_flip_extension_trials,
                    diag.gumbel_pool_ranks,
                    diag.gumbel_selected_roots,
                    diag.gumbel_q_ranks,
                ),
            ),
            (
                diag.movegen_contexts_built,
                diag.movegen_contexts_reused,
                diag.movegen_deadline_interrupted,
                diag.root_movegen_interrupted,
                (
                    diag.move_stability_rounds,
                    diag.move_stability_leader_changes,
                    diag.move_stability_early_stop,
                ),
            ),
            (
                (
                    diag.full_game_rollouts_completed,
                    diag.full_game_rollouts_incomplete,
                    diag.full_game_rollout_decisions,
                    diag.full_game_rollouts_won,
                    diag.full_game_rollout_spread_sum,
                    diag.full_game_rollout_elapsed_ms,
                ),
                (
                    (
                        diag.mccfr_iterations,
                        diag.mccfr_root_strategy,
                        diag.mccfr_root_entropy,
                        diag.mccfr_response_visits,
                        diag.mccfr_information_sets,
                        diag.mccfr_fallback,
                    ),
                    (
                        diag.ismcts_iterations,
                        diag.ismcts_root_visits,
                        diag.ismcts_root_values,
                        diag.ismcts_root_entropy,
                        diag.ismcts_response_visits,
                        diag.ismcts_response_availability,
                        diag.ismcts_information_sets,
                        diag.ismcts_sampled_rack_worlds,
                        diag.ismcts_fallback,
                    ),
                ),
            ),
        ),
        (
            (
                diag.peg1_preendgame_finalists,
                diag.peg1_preendgame_worlds_completed,
                diag.peg1_preendgame_nodes,
                diag.peg1_preendgame_terminal_leaves,
                diag.peg1_preendgame_greedy_leaves,
                diag.peg1_preendgame_fallback,
                diag.peg1_preendgame_elapsed_ms,
                diag.peg1_preendgame_stage0_ranks,
            ),
            (
                diag.peg1_iterative_tt_stage0_candidates,
                diag.peg1_iterative_tt_stage0_worlds_per_candidate,
                diag.peg1_iterative_tt_probes,
                diag.peg1_iterative_tt_hits,
                diag.peg1_iterative_tt_cutoffs,
                diag.peg1_iterative_tt_cross_world_probes,
                diag.peg1_iterative_tt_cross_world_hits,
                diag.peg1_iterative_tt_max_completed_depth,
                diag.peg1_bstar_expansions,
                diag.peg1_bstar_bound_updates,
                diag.peg1_bstar_proof_terminations,
                diag.peg1_bstar_invalid_intervals,
            ),
            (diag.peg1_lmr_reductions, diag.peg1_lmr_researches),
            (
                diag.peg1_aspiration_fail_low,
                diag.peg1_aspiration_fail_high,
                diag.peg1_aspiration_researches,
            ),
            (diag.peg1_pvs_scouts, diag.peg1_pvs_researches),
            (
                diag.cvar_active,
                diag.cvar_eligible_candidates,
                diag.cvar_mean_fallback,
                (
                    diag.diagnostic_movegen_ms,
                    diag.diagnostic_ranking_ms,
                    diag.diagnostic_trial_body_ms,
                    diag.diagnostic_reply_generation_ms,
                    diag.diagnostic_trial_setup_ms,
                    diag.diagnostic_our_response_ms,
                    diag.diagnostic_refill_draw_ms,
                    diag.diagnostic_cross_mask_ms,
                    diag.diagnostic_response_calls,
                    (
                        diag.diagnostic_response_duplicates,
                        diag.diagnostic_response_board_duplicates,
                    ),
                    diag.diagnostic_response_duplicate_ms,
                ),
            ),
        ),
    ))
}

#[pymodule]
fn scrabble_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(diagnostic_depth2_trial_value, m)?)?;
    m.add_function(wrap_pyfunction!(diagnostic_parallel_depth_parity, m)?)?;
    m.add_function(wrap_pyfunction!(m793_force_serial_interrupt_after_ply, m)?)?;
    m.add_function(wrap_pyfunction!(diagnostic_depth2_trial_values, m)?)?;
    m.add_function(wrap_pyfunction!(diagnostic_legacy_depth2_trial_values, m)?)?;
    m.add_function(wrap_pyfunction!(
        diagnostic_legacy_depth2_trial_value_fixed_draw,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(counter_search_reply, m)?)?;
    m.add_function(wrap_pyfunction!(counter_search_expected_reply_values, m)?)?;
    m.add_function(wrap_pyfunction!(
        counter_search_expected_reply_world_values,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(trie_contains, m)?)?;
    m.add_function(wrap_pyfunction!(init_trie, m)?)?;
    m.add_function(wrap_pyfunction!(init_kwg, m)?)?;
    m.add_function(wrap_pyfunction!(init_gaddag_from_words, m)?)?;
    m.add_function(wrap_pyfunction!(asset_generations, m)?)?;
    m.add_function(wrap_pyfunction!(init_nwl23_klv2, m)?)?;
    m.add_function(wrap_pyfunction!(nwl23_klv2_loaded, m)?)?;
    m.add_function(wrap_pyfunction!(clear_nwl23_klv2, m)?)?;
    #[cfg(feature = "klv2-lookup-profile")]
    m.add_function(wrap_pyfunction!(set_nwl23_stack_lookup, m)?)?;
    m.add_function(wrap_pyfunction!(nwl23_macondo_leave, m)?)?;
    m.add_function(wrap_pyfunction!(max_play_score, m)?)?;
    m.add_function(wrap_pyfunction!(board_has_legal_bingo_batch, m)?)?;
    #[cfg(feature = "maxscore-profile")]
    m.add_function(wrap_pyfunction!(max_play_score_profiled, m)?)?;
    m.add_function(wrap_pyfunction!(max_play_score_batch, m)?)?;
    m.add_function(wrap_pyfunction!(best_play, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_profiled, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_gaddag, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_gaddag_best_only, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_static_equity, m)?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probability, m)?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probabilities, m)?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probabilities_budgeted, m)?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probability_leave_weighted,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probability_leave_weighted_multi,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probabilities_leave_weighted,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probabilities_leave_weighted_budgeted,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probabilities_streaming, m)?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probabilities_shared_superrack,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        softmax_action_probabilities_shared_superrack_multi_temperature,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probabilities_gaddag, m)?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probability_topk, m)?)?;
    m.add_function(wrap_pyfunction!(softmax_action_probabilities_topk, m)?)?;
    m.add_function(wrap_pyfunction!(topk_plays_static_equity, m)?)?;
    m.add_function(wrap_pyfunction!(sample_softmax_play, m)?)?;
    m.add_function(wrap_pyfunction!(score_placements, m)?)?;
    m.add_function(wrap_pyfunction!(game_apply, m)?)?;
    m.add_function(wrap_pyfunction!(play_equity, m)?)?;
    m.add_function(wrap_pyfunction!(rank_search_candidates_py, m)?)?;
    m.add_function(wrap_pyfunction!(list_plays, m)?)?;
    m.add_function(wrap_pyfunction!(best_play_movegen_audit, m)?)?;
    m.add_function(wrap_pyfunction!(list_plays_kwg, m)?)?;
    m.add_function(wrap_pyfunction!(list_plays_gaddag, m)?)?;
    m.add_function(wrap_pyfunction!(compare_gaddag_movegen, m)?)?;
    m.add_function(wrap_pyfunction!(heuristic_choose, m)?)?;
    m.add_function(wrap_pyfunction!(search_choose, m)?)?;
    m.add_function(wrap_pyfunction!(diagnostic_counter_exposure_reply, m)?)?;
    m.add_function(wrap_pyfunction!(bingo_access_residuals, m)?)?;
    m.add_function(wrap_pyfunction!(mlmc_turn_pair_values, m)?)?;
    m.add_function(wrap_pyfunction!(diagnostic_rack_has_legal_bingo_fast, m)?)?;
    m.add_function(wrap_pyfunction!(g01_geometry_alternative, m)?)?;
    m.add_function(wrap_pyfunction!(constrained_score_guard_index, m)?)?;
    m.add_function(wrap_pyfunction!(search_choose_depth2, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_root_movegen_ms, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_root_play_count, m)?)?;
    m.add_function(wrap_pyfunction!(last_leave_weighted_rack_draw_count, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_deadline_telemetry, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_partial_root_comparison, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_cvar_diagnostics, m)?)?;
    m.add_function(wrap_pyfunction!(last_depth2_bai_telemetry, m)?)?;
    m.add_function(wrap_pyfunction!(
        arm_depth2_first_reply_best_play_profile,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        last_depth2_first_reply_best_play_profile,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        arm_depth2_first_own_response_best_play_profile,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        last_depth2_first_own_response_best_play_profile,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_main_diagonal_key, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_root_probe, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_child_window_probe, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_bounded, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_fast_bounded, m)?)?;
    m.add_function(wrap_pyfunction!(solve_endgame_outcome_bounded, m)?)?;
    m.add_function(wrap_pyfunction!(solve_endgame_outcome_dfpn_bounded, m)?)?;
    m.add_function(wrap_pyfunction!(prove_endgame_outcome_bounded, m)?)?;
    m.add_function(wrap_pyfunction!(solve_exact_endgame_bounded_diagnostic, m)?)?;
    m.add_function(wrap_pyfunction!(solve_bag_empty_id_exact_endgame, m)?)?;
    m.add_function(wrap_pyfunction!(evaluate_bounded_peg_endgame_actions, m)?)?;
    m.add_function(wrap_pyfunction!(
        evaluate_bounded_peg_endgame_root_candidates,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        evaluate_bounded_peg_endgame_root_candidates_broad_screen,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        evaluate_bounded_peg_endgame_root_candidates_protected_broad_screen,
        m
    )?)?;
    Ok(())
}

#[pyfunction]
fn last_depth2_root_movegen_ms() -> f64 {
    search::last_depth2_root_movegen_ms()
}

#[pyfunction]
fn last_depth2_root_play_count() -> usize {
    search::last_depth2_root_play_count()
}

#[pyfunction]
fn last_leave_weighted_rack_draw_count() -> u32 {
    search::last_leave_weighted_rack_draw_count()
}

#[pyfunction]
fn last_depth2_deadline_telemetry() -> (f64, u32) {
    search::last_depth2_deadline_telemetry()
}

#[pyfunction]
fn last_depth2_partial_root_comparison(
) -> Option<((i32, Vec<(usize, usize, u8, bool)>), (i32, Vec<(usize, usize, u8, bool)>))> {
    search::last_depth2_partial_root_comparison()
}

#[pyfunction]
fn last_depth2_cvar_diagnostics() -> (i8, bool, bool) {
    search::last_depth2_cvar_diagnostics()
}

#[pyfunction]
fn last_depth2_bai_telemetry() -> (u32, u32, u32, u32, u8) {
    search::last_depth2_bai_telemetry()
}

#[pyfunction]
fn arm_depth2_first_reply_best_play_profile() {
    search::arm_depth2_first_reply_best_play_profile()
}

#[pyfunction]
fn last_depth2_first_reply_best_play_profile(py: Python<'_>) -> PyResult<Option<Py<PyAny>>> {
    depth2_best_play_profile_pydict(
        py,
        search::last_depth2_first_reply_best_play_profile(),
        "Wall clock for generate_plays_best_profiled on the first depth-two opponent reply. Not a bucket; may exceed a+b+c. Diagnostic only.",
        "Existing MOVEGEN_NODE_COUNT TLS, enabled only while this one-shot profiled reply runs. Default generate_plays_best leaves it disabled.",
        "depth2_trial_value opponent ply generate_plays_best",
    )
}

#[pyfunction]
fn arm_depth2_first_own_response_best_play_profile() {
    search::arm_depth2_first_own_response_best_play_profile()
}

#[pyfunction]
fn last_depth2_first_own_response_best_play_profile(py: Python<'_>) -> PyResult<Option<Py<PyAny>>> {
    depth2_best_play_profile_pydict(
        py,
        search::last_depth2_first_own_response_best_play_profile(),
        "Wall clock for generate_plays_best_profiled on the first depth-two own-response generate_plays_best after the opponent reply. Not a bucket; may exceed a+b+c. Diagnostic only.",
        "Existing MOVEGEN_NODE_COUNT TLS, enabled only while this one-shot profiled own-response runs. Default generate_plays_best leaves it disabled.",
        "depth2_trial_value ply-1 own-response generate_plays_best",
    )
}

fn depth2_best_play_profile_pydict(
    py: Python<'_>,
    capture: Option<search::Depth2FirstReplyBestPlayProfile>,
    total_elapsed_ns_def: &str,
    walk_node_visits_def: &str,
    capture_site: &str,
) -> PyResult<Option<Py<PyAny>>> {
    let Some(capture) = capture else {
        return Ok(None);
    };
    let out = PyDict::new(py);
    out.set_item("board", capture.board)?;
    out.set_item("rack_counts", capture.rack_counts)?;
    out.set_item("cross_masks", capture.cross_masks)?;
    out.set_item("total_elapsed_ns", capture.total_elapsed_ns)?;
    out.set_item("walk_elapsed_ns", capture.walk_elapsed_ns)?;
    out.set_item(
        "dedup_key_construct_lookup_insert_ns",
        capture.dedup_key_construct_lookup_insert_ns,
    )?;
    out.set_item("placement_scored_play_ns", capture.placement_scored_play_ns)?;
    out.set_item("remaining_traversal_ns", capture.remaining_traversal_ns)?;
    out.set_item("walk_node_visits", capture.walk_node_visits)?;
    out.set_item("count", capture.count)?;
    out.set_item(
        "best",
        capture.best.map(|(score, word, row, col, horizontal, placements)| {
            let direction = if horizontal { "H" } else { "V" };
            (
                score,
                word,
                row,
                col,
                direction.to_string(),
                placements,
                capture.count,
            )
        }),
    )?;
    let definitions = PyDict::new(py);
    definitions.set_item("total_elapsed_ns", total_elapsed_ns_def)?;
    definitions.set_item(
        "dedup_key_construct_lookup_insert_ns",
        "Bucket (a): Instant around HashSet key to_vec/sort, contains, and insert only. Excludes covers() and incumbent updates.",
    )?;
    definitions.set_item(
        "placement_scored_play_ns",
        "Bucket (b): Instant around placement_scored_play only. Does not include insert or best-play selection.",
    )?;
    definitions.set_item(
        "remaining_traversal_ns",
        "Bucket (c): walk_elapsed_ns minus (a) minus (b). Trie walk, covers(), scoring-adjacent bookkeeping, and incumbent compare. No per-node clocks.",
    )?;
    definitions.set_item(
        "walk_elapsed_ns",
        "Instant around the two-axis scan_line loops only. Includes (a)+(b)+(c).",
    )?;
    definitions.set_item("walk_node_visits", walk_node_visits_def)?;
    out.set_item("timing_definitions", definitions)?;
    out.set_item("capture_site", capture_site)?;
    Ok(Some(out.into()))
}

/// Research-only fixed-world native legacy trial value for EX-225 regression.
#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, sampled, root_placements, rng_state, transition="legacy", endgame_mode="wespa_double", consecutive_zeros=0, reply_topk=0, reply_tau=10.0, reply_score_uniform=false))]
fn diagnostic_depth2_trial_value(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    unseen: Vec<(String, u32)>,
    sampled: Vec<String>,
    root_placements: Vec<(usize, usize, u8, bool)>,
    rng_state: Bound<'_, PyAny>,
    transition: &str,
    endgame_mode: &str,
    consecutive_zeros: u32,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
) -> PyResult<f64> {
    let cells = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::diagnostic_depth2_trial_value(
        py,
        &cells,
        &rack,
        &unseen,
        &sampled,
        &root_placements,
        rng_state.into(),
        trie,
        transition,
        endgame_mode,
        consecutive_zeros,
        reply_topk,
        reply_tau,
        reply_score_uniform,
    )
}

/// Research-only M793 serial/parallel fixed-world trial parity diagnostic.
#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, sampled, draw_order, root_placements, rollout_depth, forced_interrupt_after_ply=None))]
fn diagnostic_parallel_depth_parity(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    unseen: Vec<(String, u32)>,
    sampled: Vec<String>,
    draw_order: Vec<String>,
    root_placements: Vec<(usize, usize, u8, bool)>,
    rollout_depth: usize,
    forced_interrupt_after_ply: Option<u8>,
) -> PyResult<(f64, Option<f64>)> {
    let cells = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::diagnostic_parallel_depth_parity(
        py,
        &cells,
        &rack,
        &unseen,
        &sampled,
        &draw_order,
        &root_placements,
        rollout_depth,
        forced_interrupt_after_ply,
        trie,
    )
}

/// Test hook for verifying serial rollout interruption and RNG rollback.
#[pyfunction]
fn m793_force_serial_interrupt_after_ply(ply: Option<usize>) {
    search::set_m793_forced_serial_interrupt_after_ply(ply);
}

/// Experimental M736 common-world action matrix with shared root frontier.
#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, sampled_worlds, root_placements, rng_states, endgame_mode="wespa_double", consecutive_zeros=0))]
fn diagnostic_depth2_trial_values(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    unseen: Vec<(String, u32)>,
    sampled_worlds: Vec<Vec<String>>,
    root_placements: Vec<Vec<(usize, usize, u8, bool)>>,
    rng_states: Vec<Py<PyAny>>,
    endgame_mode: &str,
    consecutive_zeros: u32,
) -> PyResult<Vec<Vec<f64>>> {
    let cells = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::diagnostic_depth2_trial_values(
        py,
        &cells,
        &rack,
        &unseen,
        &sampled_worlds,
        &root_placements,
        &rng_states,
        trie,
        endgame_mode,
        consecutive_zeros,
    )
}

#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, sampled_worlds, root_placements, rng_states, terminal_outplay_exact, rollout_depth=2, inner_select_equity=false))]
fn diagnostic_legacy_depth2_trial_values(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    unseen: Vec<(String, u32)>,
    sampled_worlds: Vec<Vec<String>>,
    root_placements: Vec<Vec<(usize, usize, u8, bool)>>,
    rng_states: Vec<Py<PyAny>>,
    terminal_outplay_exact: bool,
    rollout_depth: usize,
    inner_select_equity: bool,
) -> PyResult<Vec<Vec<f64>>> {
    let cells = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    search::diagnostic_legacy_depth2_trial_values(
        py,
        &cells,
        &rack,
        &unseen,
        &sampled_worlds,
        &root_placements,
        &rng_states,
        terminal_outplay_exact,
        rollout_depth,
        inner_select_equity,
        trie,
    )
}

/// Diagnostic-only serial legacy depth-2 value with an explicit residual draw order.
#[pyfunction]
#[pyo3(signature = (board, rack_counts, unseen, sampled, draw_order, root_placements, rng_state=None))]
fn diagnostic_legacy_depth2_trial_value_fixed_draw(
    py: Python<'_>,
    board: &[u8],
    rack_counts: Vec<i32>,
    unseen: Vec<(String, u32)>,
    sampled: Vec<String>,
    draw_order: Vec<String>,
    root_placements: Vec<(usize, usize, u8, bool)>,
    rng_state: Option<Bound<'_, PyAny>>,
) -> PyResult<(f64, bool)> {
    let cells = parse_board(board)?;
    let rack = parse_rack(&rack_counts)?;
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let rng = match rng_state {
        Some(state) => state.unbind(),
        None => py.None(),
    };
    search::diagnostic_legacy_depth2_trial_value_fixed_draw(
        py,
        &cells,
        &rack,
        &unseen,
        &sampled,
        &draw_order,
        &root_placements,
        rng,
        trie,
    )
}

type CounterSearchPlay = (
    i32,
    String,
    usize,
    usize,
    String,
    Vec<(usize, usize, u8, bool)>,
    Vec<String>,
);

/// Diagnostic entry point: compare bounded replies on a specified sampled rack.
#[pyfunction]
fn counter_search_reply(
    board: &[u8],
    opponent: Vec<i32>,
    own: Vec<i32>,
    cross_masks: Vec<u32>,
) -> PyResult<(Option<CounterSearchPlay>, Option<CounterSearchPlay>)> {
    if board.len() != CELLS
        || opponent.len() != 27
        || own.len() != 27
        || cross_masks.len() != CELLS * 2
    {
        return Err(PyValueError::new_err(
            "invalid board, rack, or cross-mask length",
        ));
    }
    if opponent.iter().chain(own.iter()).any(|&c| c < 0)
        || opponent.iter().sum::<i32>() > 7
        || own.iter().sum::<i32>() > 7
    {
        return Err(PyValueError::new_err("invalid rack counts"));
    }
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut cells = [0; CELLS];
    cells.copy_from_slice(board);
    let mut opp = [0; 27];
    let mut us = [0; 27];
    opp.copy_from_slice(&opponent);
    us.copy_from_slice(&own);
    let (reply, counter, _) = search::counter_search_reply(
        &cells,
        &opp,
        &us,
        &cross_masks,
        trie,
        std::time::Instant::now(),
        f64::INFINITY,
    );
    Ok((
        reply.as_ref().map(scored_to_tuple),
        counter.as_ref().map(scored_to_tuple),
    ))
}

/// Deterministic fixed-world diagnostic for M507 native expected-response parity.
#[pyfunction(signature = (board, opponent, own, residual_bag, cross_masks, world_orders, racing=false))]
fn counter_search_expected_reply_values(
    board: &[u8],
    opponent: Vec<i32>,
    own: Vec<i32>,
    residual_bag: Vec<(String, u32)>,
    cross_masks: Vec<u32>,
    world_orders: Vec<Vec<String>>,
    racing: bool,
) -> PyResult<(Vec<(CounterSearchPlay, f64)>, Option<usize>)> {
    if board.len() != CELLS
        || opponent.len() != 27
        || own.len() != 27
        || cross_masks.len() != CELLS * 2
        || world_orders.is_empty()
    {
        return Err(PyValueError::new_err(
            "invalid board, rack, masks, or empty world set",
        ));
    }
    if opponent.iter().chain(own.iter()).any(|&c| c < 0)
        || opponent.iter().sum::<i32>() > 7
        || own.iter().sum::<i32>() > 7
        || residual_bag.iter().any(|(_, count)| *count == 0)
    {
        return Err(PyValueError::new_err("invalid rack counts or residual bag"));
    }
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut cells = [0; CELLS];
    cells.copy_from_slice(board);
    let mut opp = [0; 27];
    let mut us = [0; 27];
    opp.copy_from_slice(&opponent);
    us.copy_from_slice(&own);
    let (values, selected) = search::diagnostic_counter_search_reply_expected(
        &cells,
        &opp,
        &us,
        &residual_bag,
        &cross_masks,
        &world_orders,
        trie,
        racing,
    )?;
    Ok((
        values
            .iter()
            .map(|(reply, value)| (scored_to_tuple(reply), *value))
            .collect(),
        selected,
    ))
}

/// Diagnostic per-world values/timing for sequential response-candidate racing.
#[pyfunction]
fn counter_search_expected_reply_world_values(
    board: &[u8],
    opponent: Vec<i32>,
    own: Vec<i32>,
    residual_bag: Vec<(String, u32)>,
    cross_masks: Vec<u32>,
    world_orders: Vec<Vec<String>>,
) -> PyResult<Vec<(CounterSearchPlay, Vec<f64>, Vec<f64>)>> {
    if board.len() != CELLS
        || opponent.len() != 27
        || own.len() != 27
        || cross_masks.len() != CELLS * 2
        || world_orders.is_empty()
    {
        return Err(PyValueError::new_err(
            "invalid board, rack, masks, or empty world set",
        ));
    }
    if opponent.iter().chain(own.iter()).any(|&c| c < 0)
        || opponent.iter().sum::<i32>() > 7
        || own.iter().sum::<i32>() > 7
        || residual_bag.iter().any(|(_, count)| *count == 0)
    {
        return Err(PyValueError::new_err("invalid rack counts or residual bag"));
    }
    let guard = TRIE
        .lock()
        .map_err(|_| PyValueError::new_err("trie lock poisoned"))?;
    let trie = guard
        .as_ref()
        .ok_or_else(|| PyValueError::new_err("call init_trie first"))?;
    let mut cells = [0; CELLS];
    cells.copy_from_slice(board);
    let mut opp = [0; 27];
    let mut us = [0; 27];
    opp.copy_from_slice(&opponent);
    us.copy_from_slice(&own);
    let rows = search::diagnostic_counter_search_reply_world_values(
        &cells,
        &opp,
        &us,
        &residual_bag,
        &cross_masks,
        &world_orders,
        trie,
    )?;
    Ok(rows
        .iter()
        .map(|(reply, values, timings)| (scored_to_tuple(reply), values.clone(), timings.clone()))
        .collect())
}
