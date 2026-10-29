//! Champion depth-1 search (legacy rollout, max_score reply).
//! Depth-2 legacy rollout (EX-017 / S3-D2) mirrors ``agents._depth2_trial_value``.

use std::collections::HashMap;
use std::time::Instant;

use crate::board::CELLS;
use crate::board::{pack_cross_masks, BOARD_SIZE};
use crate::evaluate::{cmp_play_rank, equity, leave_value, remaining_letters};
use crate::movegen::{
    generate_plays_all, generate_plays_best, generate_plays_best_static_equity,
    generate_plays_max_score, generate_plays_topk_score, generate_plays_topk_static_equity,
};
use crate::klv2;
use crate::py_rng::{shuffle_strings, weighted_index};
use crate::rules::{RACK_SIZE, Tile};
use crate::score::{ScoredPlacement, tie_key_gt};
use crate::trie::Trie;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use std::collections::HashSet;

fn rack_counts_from_tokens(tokens: &[String]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for t in tokens {
        if let Some(tile) = Tile::from_token(t) {
            if tile.rack_blank {
                counts[26] += 1;
            } else {
                counts[tile.letter_idx as usize] += 1;
            }
        }
    }
    counts
}

fn expand_unseen_pool(unseen: &[(String, u32)]) -> Vec<String> {
    let mut pool = Vec::new();
    for (letter, count) in unseen {
        for _ in 0..*count {
            pool.push(letter.clone());
        }
    }
    pool
}

fn expand_bag_pool(bag: &BagVec) -> Vec<String> {
    let mut pool = Vec::new();
    for (letter, count) in bag {
        for _ in 0..*count {
            pool.push(letter.clone());
        }
    }
    pool
}

/// Independent opponent rack draw: shuffle full bag pool, take ``size`` tiles (M-132 hoist).
fn sample_opponent_from_pool(
    py: Python<'_>,
    pool_template: &[String],
    size: usize,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    let mut pool = pool_template.to_vec();
    let new_state = shuffle_strings(py, rng_state, &mut pool)?;
    let take = size.min(pool.len());
    Ok((pool.into_iter().take(take).collect(), new_state))
}

fn sample_opponent(
    py: Python<'_>,
    unseen: &[(String, u32)],
    size: usize,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    sample_opponent_from_pool(py, &expand_unseen_pool(unseen), size, rng_state)
}

fn sample_opponent_for_trial(
    py: Python<'_>,
    pool_template: &[String],
    size: usize,
    leave_weight: f64,
    posterior: Option<&[(Vec<String>, f64)]>,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if let Some(particles) = posterior.filter(|items| !items.is_empty()) {
        let weights: Vec<f64> = particles.iter().map(|(_, weight)| *weight).collect();
        let (index, new_rng) = weighted_index(py, rng_state, &weights)?;
        let rack = particles[index].0.clone();
        if rack.len() != size {
            return Err(PyValueError::new_err(format!(
                "posterior rack has {} tiles; expected {size}",
                rack.len()
            )));
        }
        return Ok((rack, new_rng));
    }
    if leave_weight > 0.0 {
        sample_opponent_leave_weighted(py, pool_template, size, leave_weight, rng_state)
    } else {
        sample_opponent_from_pool(py, pool_template, size, rng_state)
    }
}

fn token_to_rack_letter(token: &str) -> Option<(u8, bool)> {
    if token == "?" {
        return Some((0, true));
    }
    if token.len() == 1 {
        let c = token.as_bytes()[0];
        if c.is_ascii_uppercase() {
            return Some((c - b'A', false));
        }
    }
    None
}

fn sample_opponent_leave_weighted(
    py: Python<'_>,
    pool_template: &[String],
    size: usize,
    weight_scale: f64,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if weight_scale <= 0.0 || !klv2::is_loaded() || size == 0 {
        return sample_opponent_from_pool(py, pool_template, size, rng_state);
    }
    let mut remaining = pool_template.to_vec();
    let mut partial_letters: Vec<u8> = Vec::new();
    let mut partial_blanks: Vec<bool> = Vec::new();
    let mut out: Vec<String> = Vec::with_capacity(size);
    let mut rng = rng_state.clone().unbind();
    for _ in 0..size {
        if remaining.is_empty() {
            break;
        }
        let weights: Vec<f64> = remaining
            .iter()
            .map(|token| {
                let (letter_idx, is_blank) = token_to_rack_letter(token).unwrap_or((0, true));
                let mut letters = partial_letters.clone();
                let mut blanks = partial_blanks.clone();
                letters.push(letter_idx);
                blanks.push(is_blank);
                let lv = klv2::leave_value_macondo(&letters, &blanks).unwrap_or(0.0);
                (weight_scale * lv).exp()
            })
            .collect();
        let (idx, new_rng) = weighted_index(py, rng.bind(py), &weights)?;
        rng = new_rng;
        let picked = remaining.remove(idx);
        if let Some((letter_idx, is_blank)) = token_to_rack_letter(&picked) {
            partial_letters.push(letter_idx);
            partial_blanks.push(is_blank);
        }
        out.push(picked);
    }
    Ok((out, rng))
}

fn reorder_pv_first(
    ranked: &mut Vec<ScoredPlacement>,
    pv_key: &[(usize, usize, u8, bool)],
) {
    if pv_key.is_empty() || ranked.len() < 2 {
        return;
    }
    let mut key = pv_key.to_vec();
    key.sort_by(|a, b| a.cmp(b));
    if let Some(pos) = ranked.iter().position(|play| {
        let mut placements = play.placements.clone();
        placements.sort_by(|a, b| a.cmp(b));
        placements == key
    }) {
        if pos > 0 {
            let chosen = ranked.remove(pos);
            ranked.insert(0, chosen);
        }
    }
}

fn apply_score_sacrifice_guard(
    chosen: &ScoredPlacement,
    equity_top: &ScoredPlacement,
    enabled: bool,
) -> ScoredPlacement {
    if !enabled || chosen.score >= equity_top.score {
        return chosen.clone();
    }
    equity_top.clone()
}

fn cmp_score_rank(a: &ScoredPlacement, b: &ScoredPlacement) -> std::cmp::Ordering {
    match b.score.cmp(&a.score) {
        std::cmp::Ordering::Equal => {}
        ord => return ord,
    }
    if tie_key_gt(a, b) {
        std::cmp::Ordering::Less
    } else if tie_key_gt(b, a) {
        std::cmp::Ordering::Greater
    } else {
        std::cmp::Ordering::Equal
    }
}

fn placement_identity(play: &ScoredPlacement) -> Vec<(usize, usize, u8, bool)> {
    let mut placements = play.placements.clone();
    placements.sort_by(|a, b| a.cmp(b));
    placements
}

/// Stable ordering matching Python ``sorted(..., reverse=True)`` on equal keys.
fn stable_sort_indices<F>(len: usize, mut cmp: F) -> Vec<usize>
where
    F: FnMut(usize, usize) -> std::cmp::Ordering,
{
    let mut order: Vec<usize> = (0..len).collect();
    order.sort_by(|&i, &j| {
        match cmp(i, j) {
            std::cmp::Ordering::Equal => i.cmp(&j),
            ord => ord,
        }
    });
    order
}

fn take_stable_top(
    plays: &[ScoredPlacement],
    cap: usize,
    cmp: impl Fn(&ScoredPlacement, &ScoredPlacement) -> std::cmp::Ordering,
) -> Vec<ScoredPlacement> {
    let order = stable_sort_indices(plays.len(), |i, j| cmp(&plays[i], &plays[j]));
    order
        .into_iter()
        .take(cap)
        .map(|i| plays[i].clone())
        .collect()
}

/// Mirrors Python ``_rank_search_candidates`` (stable sort at cap boundaries).
pub fn rank_search_candidates(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: Vec<ScoredPlacement>,
    candidates: usize,
    candidate_pool: &str,
) -> Result<Vec<ScoredPlacement>, String> {
    if plays.is_empty() {
        return Ok(plays);
    }
    let cap = candidates.min(plays.len());
    if candidate_pool == "equity" {
        let ranked = take_stable_top(&plays, cap, |a, b| cmp_play_rank(board, rack_counts, a, b));
        return Ok(ranked);
    }
    if candidate_pool == "equity_score_union" {
        let by_equity = take_stable_top(&plays, cap, |a, b| cmp_play_rank(board, rack_counts, a, b));
        let by_score = take_stable_top(&plays, cap, cmp_score_rank);
        let mut seen: HashSet<Vec<(usize, usize, u8, bool)>> = HashSet::new();
        let mut merged: Vec<ScoredPlacement> = Vec::new();
        for play in by_equity.iter().chain(by_score.iter()) {
            let id = placement_identity(play);
            if seen.insert(id) {
                merged.push(play.clone());
            }
        }
        let merged = take_stable_top(&merged, merged.len(), |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        return Ok(merged);
    }
    Err(candidate_pool.to_string())
}

pub fn search_choose_legacy(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    seed: u64,
    candidates: usize,
    trials: usize,
    reject_sacrifice: bool,
    candidate_pool: &str,
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>)> {
    let all = generate_plays_all(board, rack_counts, cross_masks, trie);
    if all.plays.is_empty() {
        return Ok((None, rng_state));
    }
    let ranked = rank_search_candidates(
        board,
        rack_counts,
        all.plays,
        candidates,
        candidate_pool,
    )
    .map_err(PyValueError::new_err)?;
    let equity_top = ranked[0].clone();

    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    let mut rng = rng_state;

    for play in &ranked {
        let mut board_after = *board;
        for &(row, col, letter_idx, is_blank) in &play.placements {
            let tile = Tile {
                letter_idx,
                is_blank,
                rack_blank: false,
            };
            board_after[row * BOARD_SIZE + col] = tile.to_board_cell();
        }
        let (leave_letters, leave_blanks) = remaining_letters(rack_counts, &play.placements);
        let leave = crate::evaluate::leave_value(&leave_letters, &leave_blanks);
        let mut total = 0.0;
        for _ in 0..trials {
            let (sampled, new_rng) =
                sample_opponent(py, unseen, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            let reply_counts = rack_counts_from_tokens(&sampled);
            let reply_masks = pack_cross_masks(&board_after, trie);
            let reply = generate_plays_max_score(&board_after, &reply_counts, &reply_masks, trie);
            let value = play.score as f64 - reply.max_score as f64 + leave;
            total += value;
        }
        let mean = total / trials as f64;
        if mean > best_value {
            best_value = mean;
            best = play.clone();
        }
    }
    let chosen = apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice);
    let _ = seed;
    Ok((Some(chosen), rng))
}

fn cap_reached(start: Instant, cap_ms: f64) -> bool {
    start.elapsed().as_secs_f64() * 1000.0 >= cap_ms
}

type BagVec = Vec<(String, u32)>;

fn unseen_to_bag(unseen: &[(String, u32)]) -> BagVec {
    unseen.iter().cloned().collect()
}

fn reset_bag_from_unseen(bag: &mut BagVec, unseen: &[(String, u32)]) {
    bag.clear();
    bag.extend(unseen.iter().cloned());
}

fn bag_total(bag: &BagVec) -> u32 {
    bag.iter().map(|(_, c)| *c).sum()
}

fn subtract_keys_bag(bag: &mut BagVec, keys: &[String]) -> bool {
    for key in keys {
        let mut found = false;
        for (letter, count) in bag.iter_mut() {
            if letter == key {
                if *count == 0 {
                    return false;
                }
                *count -= 1;
                found = true;
                break;
            }
        }
        if !found {
            return false;
        }
    }
    bag.retain(|(_, c)| *c > 0);
    true
}

fn multiset_legal_sample(unseen: &[(String, u32)], sampled: &[String]) -> bool {
    let mut need: HashMap<String, u32> = HashMap::new();
    for key in sampled {
        *need.entry(key.clone()).or_insert(0) += 1;
    }
    let avail = unseen_to_bag(unseen);
    for (letter, count) in need {
        let have = avail
            .iter()
            .find(|(l, _)| l == &letter)
            .map(|(_, c)| *c)
            .unwrap_or(0);
        if have < count {
            return false;
        }
    }
    true
}


fn rack_counts_to_leave(rack_counts: &[i32; 27]) -> f64 {
    let mut letters = Vec::new();
    let mut blanks = Vec::new();
    for idx in 0..27usize {
        for _ in 0..rack_counts[idx] {
            if idx == 26 {
                letters.push(0);
                blanks.push(true);
            } else {
                letters.push(idx as u8);
                blanks.push(false);
            }
        }
    }
    leave_value(&letters, &blanks)
}

fn letters_to_rack_counts(letters: &[u8], blanks: &[bool]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for (i, &letter_idx) in letters.iter().enumerate() {
        if blanks[i] {
            counts[26] += 1;
        } else {
            counts[letter_idx as usize] += 1;
        }
    }
    counts
}

fn apply_placements(board: &[u8; CELLS], placements: &[(usize, usize, u8, bool)]) -> [u8; CELLS] {
    let mut out = *board;
    for &(row, col, letter_idx, is_blank) in placements {
        let tile = Tile {
            letter_idx,
            is_blank,
            rack_blank: false,
        };
        out[row * BOARD_SIZE + col] = tile.to_board_cell();
    }
    out
}

fn draw_tiles(
    py: Python<'_>,
    bag: &mut BagVec,
    count: usize,
    rng: Py<PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if count == 0 {
        return Ok((Vec::new(), rng));
    }
    let total = bag_total(bag);
    if total == 0 {
        return Ok((Vec::new(), rng));
    }
    let mut pool: Vec<String> = Vec::new();
    for (letter, copies) in bag.iter() {
        for _ in 0..*copies {
            pool.push(letter.clone());
        }
    }
    let new_rng = shuffle_strings(py, rng.bind(py), &mut pool)?;
    let take = count.min(pool.len());
    let chosen: Vec<String> = pool.into_iter().take(take).collect();
    if !subtract_keys_bag(bag, &chosen) {
        return Err(pyo3::exceptions::PyValueError::new_err("bag draw underflow"));
    }
    Ok((chosen, new_rng))
}

fn draw_tiles_from_world(
    bag: &mut BagVec,
    world_order: &[String],
    cursor: &mut usize,
    count: usize,
) -> PyResult<Vec<String>> {
    let take = count.min(world_order.len().saturating_sub(*cursor));
    let chosen = world_order[*cursor..*cursor + take].to_vec();
    if !subtract_keys_bag(bag, &chosen) {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "paired world draw underflow",
        ));
    }
    *cursor += take;
    Ok(chosen)
}

fn legacy_trial_value(
    board_after: &[u8; CELLS],
    play: &ScoredPlacement,
    rack_counts: &[i32; 27],
    sampled: &[String],
    reply_masks: &[u32],
    trie: &Trie,
) -> f64 {
    let (leave_letters, leave_blanks) = remaining_letters(rack_counts, &play.placements);
    let leave = leave_value(&leave_letters, &leave_blanks);
    let reply_counts = rack_counts_from_tokens(sampled);
    let reply = generate_plays_max_score(board_after, &reply_counts, reply_masks, trie);
    play.score as f64 - reply.max_score as f64 + leave
}

fn depth2_trial_value(
    py: Python<'_>,
    board_after: &[u8; CELLS],
    play: &ScoredPlacement,
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    bag_scratch: &mut BagVec,
    bag_count: usize,
    sampled: &[String],
    common_draw_order: Option<&[String]>,
    inner_select_equity: bool,
    inner_charge_opp: bool,
    depth: usize,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    root_reply_masks: &[u32],
    trie: &Trie,
) -> PyResult<(f64, bool, Py<PyAny>)> {
    if cap_reached(started, cap_ms) {
        return Ok((0.0, false, rng));
    }
    reset_bag_from_unseen(bag_scratch, unseen);
    if !subtract_keys_bag(bag_scratch, sampled) {
        return Ok((0.0, false, rng));
    }
    let (rack1_letters, rack1_blanks) = remaining_letters(rack_counts, &play.placements);
    let mut opp_counts = rack_counts_from_tokens(sampled);
    let mut our_counts = letters_to_rack_counts(&rack1_letters, &rack1_blanks);
    let mut board = *board_after;
    let mut masks: Vec<u32> = root_reply_masks.to_vec();
    let mut value = play.score as f64;
    let mut rng = rng;
    let mut common_draw_cursor = 0usize;
    for ply in 0..depth {
        if cap_reached(started, cap_ms) {
            return Ok((0.0, false, rng));
        }
        if ply % 2 == 0 {
            let chosen_reply: Option<ScoredPlacement> = if reply_topk > 0 {
                // EX-215: softmax over top-K static equity. EX-216: uniform over top-K by score.
                let top = if reply_score_uniform {
                    generate_plays_topk_score(&board, &opp_counts, &masks, trie, reply_topk)
                } else {
                    generate_plays_topk_static_equity(&board, &opp_counts, &masks, trie, reply_topk)
                };
                if top.is_empty() {
                    None
                } else {
                    let weights: Vec<f64> = if reply_score_uniform {
                        vec![1.0; top.len()]
                    } else {
                        top.iter().map(|(eq, _)| (eq / reply_tau).exp()).collect()
                    };
                    let (idx, new_rng) = weighted_index(py, rng.bind(py), &weights)?;
                    rng = new_rng;
                    Some(top[idx].1.clone())
                }
            } else if inner_select_equity {
                generate_plays_best_static_equity(&board, &opp_counts, &masks, trie).best
            } else {
                generate_plays_best(&board, &opp_counts, &masks, trie).best
            };
            if cap_reached(started, cap_ms) {
                return Ok((0.0, false, rng));
            }
            if let Some(mv) = chosen_reply.as_ref() {
                board = apply_placements(&board, &mv.placements);
                value -= mv.score as f64;
                let (rl, rb) = remaining_letters(&opp_counts, &mv.placements);
                opp_counts = letters_to_rack_counts(&rl, &rb);
            }
            let opp_total: usize = opp_counts.iter().map(|&c| c as usize).sum();
            let remaining = bag_total(bag_scratch);
            if opp_total < RACK_SIZE && remaining > 0 {
                let need = (RACK_SIZE - opp_total).min(remaining as usize);
                let drawn = if let Some(world_order) = common_draw_order {
                    draw_tiles_from_world(
                        bag_scratch,
                        world_order,
                        &mut common_draw_cursor,
                        need,
                    )?
                } else {
                    let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
                    rng = new_rng;
                    drawn
                };
                for token in drawn {
                    if let Some(tile) = Tile::from_token(&token) {
                        if tile.rack_blank {
                            opp_counts[26] += 1;
                        } else {
                            opp_counts[tile.letter_idx as usize] += 1;
                        }
                    }
                }
            }
        } else {
            let our_total: usize = our_counts.iter().map(|&c| c as usize).sum();
            let remaining = bag_total(bag_scratch);
            if bag_count > 0 && our_total < RACK_SIZE && remaining > 0 {
                let need = (RACK_SIZE - our_total).min(remaining as usize);
                let drawn = if let Some(world_order) = common_draw_order {
                    draw_tiles_from_world(
                        bag_scratch,
                        world_order,
                        &mut common_draw_cursor,
                        need,
                    )?
                } else {
                    let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
                    rng = new_rng;
                    drawn
                };
                for token in drawn {
                    if let Some(tile) = Tile::from_token(&token) {
                        if tile.rack_blank {
                            our_counts[26] += 1;
                        } else {
                            our_counts[tile.letter_idx as usize] += 1;
                        }
                    }
                }
            }
            let search = if inner_select_equity {
                generate_plays_best_static_equity(&board, &our_counts, &masks, trie)
            } else {
                generate_plays_best(&board, &our_counts, &masks, trie)
            };
            if cap_reached(started, cap_ms) {
                return Ok((0.0, false, rng));
            }
            if let Some(mv) = search.best.as_ref() {
                board = apply_placements(&board, &mv.placements);
                value += mv.score as f64;
                let (cl, cb) = remaining_letters(&our_counts, &mv.placements);
                our_counts = letters_to_rack_counts(&cl, &cb);
            }
        }
        if ply + 1 < depth {
            masks = pack_cross_masks(&board, trie);
        }
    }
    // EX-206: in charge mode subtract the opponent's post-draw rack at the horizon
    // (Macondo-style leave correction); terminal own-leave from our final rack.
    let opp_rack_value = if inner_charge_opp {
        rack_counts_to_leave(&opp_counts)
    } else {
        0.0
    };
    let value = value + rack_counts_to_leave(&our_counts) - opp_rack_value;
    Ok((value, true, rng))
}

pub struct Depth2DecisionStats {
    pub depth2_cap_hit: bool,
    pub depth2_trials_full: u32,
    pub depth2_trials_fallback_depth1: u32,
    pub depth2_equity_gated: bool,
}

fn depth2_trial_allocation(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    ranked: &[ScoredPlacement],
    trials: usize,
    rebalance_top_k: usize,
) -> Vec<usize> {
    let n = ranked.len();
    let total = trials * n;
    if rebalance_top_k == 0 || n == 0 {
        return vec![trials; n];
    }
    let k = rebalance_top_k.min(n);
    let leader_eq = equity(board, rack_counts, &ranked[0]);
    let mut weights: Vec<f64> = Vec::with_capacity(n);
    for i in 0..k {
        let eq = equity(board, rack_counts, &ranked[i]);
        let gap = (leader_eq - eq).max(0.0);
        weights.push(1.0 / (gap + 1.0));
    }
    for _ in k..n {
        weights.push(1.0);
    }
    let wsum: f64 = weights.iter().sum();
    let mut alloc: Vec<usize> = weights
        .iter()
        .map(|w| ((total as f64) * (*w) / wsum).round() as usize)
        .map(|c| c.max(1))
        .collect();
    while alloc.iter().sum::<usize>() > total {
        let idx = alloc
            .iter()
            .enumerate()
            .max_by_key(|(i, &c)| (c, usize::MAX - *i))
            .map(|(i, _)| i)
            .unwrap();
        if alloc[idx] <= 1 {
            break;
        }
        alloc[idx] -= 1;
    }
    while alloc.iter().sum::<usize>() < total {
        let idx = weights
            .iter()
            .enumerate()
            .max_by(|a, b| a.1.partial_cmp(b.1).unwrap_or(std::cmp::Ordering::Equal))
            .map(|(i, _)| i)
            .unwrap();
        alloc[idx] += 1;
    }
    alloc
}

const WIN_PROB_TEMPO: f64 = 8.0;
const WIN_PROB_SATURATION: f64 = 0.005;
const WIN_PROB_TIE_EPS: f64 = 1e-9;

fn erf_approx(x: f64) -> f64 {
    // Abramowitz and Stegun 7.1.26. Public numerical approximation, not a copied table.
    let sign = if x < 0.0 { -1.0 } else { 1.0 };
    let x = x.abs();
    let t = 1.0 / (1.0 + 0.3275911 * x);
    let y = 1.0
        - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t
            + 0.254829592)
            * t
            * (-x * x).exp();
    sign * y
}

fn win_prob_from_margin(margin: f64, tiles_unseen: usize) -> f64 {
    if tiles_unseen == 0 {
        if margin > 0.0 {
            1.0
        } else if margin < 0.0 {
            0.0
        } else {
            0.5
        }
    } else {
        let sigma = (18.0 + 8.0 * (tiles_unseen as f64).sqrt()).max(12.0);
        let z = (margin - WIN_PROB_TEMPO) / sigma;
        0.5 * (1.0 + erf_approx(z / std::f64::consts::SQRT_2))
    }
}

fn win_probs_indistinguishable(left: f64, right: f64) -> bool {
    if (left - right).abs() <= WIN_PROB_TIE_EPS {
        return true;
    }
    let certain = 1.0 - WIN_PROB_SATURATION;
    (left > certain && right > certain) || (left < WIN_PROB_SATURATION && right < WIN_PROB_SATURATION)
}

fn win_prob_beats(win: f64, equity: f64, best_win: f64, best_equity: f64) -> bool {
    if win_probs_indistinguishable(win, best_win) {
        equity > best_equity
    } else {
        win > best_win
    }
}

fn accumulate_trial(
    totals: &mut [f64],
    equity_totals: &mut [f64],
    index: usize,
    legacy_value: f64,
    win_prob: bool,
    initial_spread: f64,
    tiles_unseen: usize,
) {
    equity_totals[index] += legacy_value;
    totals[index] += if win_prob {
        win_prob_from_margin(initial_spread + legacy_value, tiles_unseen)
    } else {
        legacy_value
    };
}

fn evaluate_depth2_candidate_trial_world(
    py: Python<'_>,
    rng: &mut Py<PyAny>,
    cap_hit: &mut bool,
    trials_full: &mut u32,
    trials_fallback: &mut u32,
    totals: &mut [f64],
    started: Instant,
    cap_ms: f64,
    cand_index: usize,
    play: &ScoredPlacement,
    sampled: &[String],
    common_draw_order: Option<&[String]>,
    afters: &[[u8; CELLS]],
    after_masks: &[Vec<u32>],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    bag_scratch: &mut BagVec,
    bag_count: usize,
    inner_select_equity: bool,
    inner_charge_opp: bool,
    depth: usize,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    opponent_rack_size: usize,
    trie: &Trie,
    margin_bias: f64,
    win_prob: bool,
    initial_spread: f64,
    tiles_unseen: usize,
    equity_totals: &mut [f64],
) -> PyResult<()> {
    if *cap_hit {
        *trials_fallback += 1;
        accumulate_trial(
            totals,
            equity_totals,
            cand_index,
            legacy_trial_value(
                &afters[cand_index],
                play,
                rack_counts,
                sampled,
                &after_masks[cand_index],
                trie,
            ) + margin_bias,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(());
    }
    if cap_reached(started, cap_ms) {
        *cap_hit = true;
        *trials_fallback += 1;
        accumulate_trial(
            totals,
            equity_totals,
            cand_index,
            legacy_trial_value(
                &afters[cand_index],
                play,
                rack_counts,
                sampled,
                &after_masks[cand_index],
                trie,
            ) + margin_bias,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(());
    }
    let legal = sampled.len() == opponent_rack_size
        && multiset_legal_sample(unseen, sampled);
    if !legal {
        *trials_fallback += 1;
        accumulate_trial(
            totals,
            equity_totals,
            cand_index,
            legacy_trial_value(
                &afters[cand_index],
                play,
                rack_counts,
                sampled,
                &after_masks[cand_index],
                trie,
            ) + margin_bias,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(());
    }
    let rng_before = rng.clone_ref(py);
    match depth2_trial_value(
        py,
        &afters[cand_index],
        play,
        rack_counts,
        unseen,
        bag_scratch,
        bag_count,
        sampled,
        common_draw_order,
        inner_select_equity,
        inner_charge_opp,
        depth,
        reply_topk,
        reply_tau,
                reply_score_uniform,
        started,
        cap_ms,
        rng.clone_ref(py),
        &after_masks[cand_index],
        trie,
    ) {
            Ok((value, completed, new_rng)) => {
                if completed {
                    *rng = new_rng;
                    accumulate_trial(
                        totals,
                        equity_totals,
                        cand_index,
                        value + margin_bias,
                        win_prob,
                        initial_spread,
                        tiles_unseen,
                    );
                    *trials_full += 1;
                    return Ok(());
                }
                *rng = rng_before;
                *cap_hit = true;
            }
            Err(_) => {
                *rng = rng_before;
                *cap_hit = true;
            }
        }
    *trials_fallback += 1;
    accumulate_trial(
        totals,
        equity_totals,
        cand_index,
        legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias,
        win_prob,
        initial_spread,
        tiles_unseen,
    );
    Ok(())
}

fn evaluate_depth2_candidate_trial(
    py: Python<'_>,
    rng: &mut Py<PyAny>,
    cap_hit: &mut bool,
    trials_full: &mut u32,
    trials_fallback: &mut u32,
    totals: &mut [f64],
    started: Instant,
    cap_ms: f64,
    cand_index: usize,
    play: &ScoredPlacement,
    sampled: &[String],
    afters: &[[u8; CELLS]],
    after_masks: &[Vec<u32>],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    bag_scratch: &mut BagVec,
    bag_count: usize,
    inner_select_equity: bool,
    inner_charge_opp: bool,
    depth: usize,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    opponent_rack_size: usize,
    trie: &Trie,
    margin_bias: f64,
    win_prob: bool,
    initial_spread: f64,
    tiles_unseen: usize,
    equity_totals: &mut [f64],
) -> PyResult<()> {
    evaluate_depth2_candidate_trial_world(
        py,
        rng,
        cap_hit,
        trials_full,
        trials_fallback,
        totals,
        started,
        cap_ms,
        cand_index,
        play,
        sampled,
        None,
        afters,
        after_masks,
        rack_counts,
        unseen,
        bag_scratch,
        bag_count,
        inner_select_equity,
        inner_charge_opp,
        depth,
        reply_topk,
        reply_tau,
        reply_score_uniform,
        opponent_rack_size,
        trie,
        margin_bias,
        win_prob,
        initial_spread,
        tiles_unseen,
        equity_totals,
    )
}

pub fn search_choose_depth2(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    bag_count: usize,
    candidates: usize,
    trials: usize,
    cap_ms: f64,
    reject_sacrifice: bool,
    candidate_pool: &str,
    pair_trial_samples: bool,
    depth2_equity_gap_max: Option<f64>,
    match_margin_bias: f64,
    trial_rebalance_top_k: usize,
    leave_weighted_rack_sample: f64,
    pv_placement_key: &[(usize, usize, u8, bool)],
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
    posterior_racks: Option<&[(Vec<String>, f64)]>,
    depth2_objective: &str,
    initial_spread: f64,
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>, Depth2DecisionStats)> {
    let (inner_select_equity, inner_charge_opp) = match depth2_inner_eval {
        "score" => (false, false),
        "static_equity" => (true, true),
        "equity_select" => (true, false),
        "equity_charge" => (false, true),
        other => {
            return Err(PyValueError::new_err(format!(
                "unknown depth2_inner_eval: {other}"
            )))
        }
    };
    let win_prob = match depth2_objective {
        "spread" => false,
        "win_prob" => true,
        other => {
            return Err(PyValueError::new_err(format!(
                "unknown depth2_objective: {other}"
            )))
        }
    };
    if win_prob && (sequential_halving || stop99 || pure_depth2) {
        return Err(PyValueError::new_err(
            "win_prob objective is incompatible with sequential_halving, stop99, and pure_depth2",
        ));
    }
    let tiles_unseen = bag_count.saturating_add(opponent_rack_size);
    let all = generate_plays_all(board, rack_counts, cross_masks, trie);
    if all.plays.is_empty() {
        return Ok((
            None,
            rng_state,
            Depth2DecisionStats {
                depth2_cap_hit: false,
                depth2_trials_full: 0,
                depth2_trials_fallback_depth1: 0,
                depth2_equity_gated: false,
            },
        ));
    }
    let mut ranked = rank_search_candidates(
        board,
        rack_counts,
        all.plays,
        candidates,
        candidate_pool,
    )
    .map_err(PyValueError::new_err)?;
    if pv_candidate_first {
        reorder_pv_first(&mut ranked, pv_placement_key);
    }
    if let Some(gap_max) = depth2_equity_gap_max {
        if ranked.len() >= 2 {
            let top_eq = crate::evaluate::equity(board, rack_counts, &ranked[0]);
            let second_eq = crate::evaluate::equity(board, rack_counts, &ranked[1]);
            if top_eq - second_eq > gap_max {
                let (play, new_rng) = search_choose_legacy(
                    py,
                    board,
                    rack_counts,
                    cross_masks,
                    unseen,
                    opponent_rack_size,
                    0,
                    candidates,
                    trials,
                    reject_sacrifice,
                    candidate_pool,
                    rng_state,
                    trie,
                )?;
                return Ok((
                    play,
                    new_rng,
                    Depth2DecisionStats {
                        depth2_cap_hit: false,
                        depth2_trials_full: 0,
                        depth2_trials_fallback_depth1: 0,
                        depth2_equity_gated: true,
                    },
                ));
            }
        }
    }
    let equity_top = ranked[0].clone();

    let mut afters: Vec<[u8; CELLS]> = Vec::with_capacity(ranked.len());
    for play in &ranked {
        afters.push(apply_placements(board, &play.placements));
    }
    let after_masks: Vec<Vec<u32>> = afters
        .iter()
        .map(|b| pack_cross_masks(b, trie))
        .collect();

    let started = Instant::now();
    let mut totals = vec![0.0f64; ranked.len()];
    let mut equity_totals = vec![0.0f64; ranked.len()];
    let mut cap_hit = false;
    let mut trials_full = 0u32;
    let mut trials_fallback = 0u32;
    let mut rng = rng_state;
    let mut bag_scratch = unseen_to_bag(unseen);
    let opponent_pool = expand_unseen_pool(unseen);
    let use_leave_weight = leave_weighted_rack_sample > 0.0 && klv2::is_loaded();
    let trial_alloc = if pair_trial_samples {
        vec![trials; ranked.len()]
    } else {
        depth2_trial_allocation(board, rack_counts, &ranked, trials, trial_rebalance_top_k)
    };

    let trial_samples: Vec<(Vec<String>, Vec<String>)> = if pair_trial_samples {
        let mut samples = Vec::with_capacity(trials);
        for _ in 0..trials {
            let (sampled, new_rng) = if use_leave_weight {
                sample_opponent_leave_weighted(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    rng.bind(py),
                )?
            } else {
                sample_opponent_from_pool(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    rng.bind(py),
                )?
            };
            rng = new_rng;
            let mut residual = unseen_to_bag(unseen);
            if !subtract_keys_bag(&mut residual, &sampled) {
                samples.push((sampled, Vec::new()));
                continue;
            }
            let mut draw_order = expand_bag_pool(&residual);
            rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;
            samples.push((sampled, draw_order));
        }
        samples
    } else {
        Vec::new()
    };

    let mut sh_counts: Vec<usize> = Vec::new();
    let mut peg1_counts: Vec<usize> = Vec::new();
    let mut stop99_counts: Vec<usize> = Vec::new();
    let mut pure_counts: Vec<usize> = Vec::new();
    // EX-210: one tile left in the bag → enumerate every unseen-copy world
    // (deterministic opponent rack U−t, our refill t) instead of MC sampling.
    let peg1_active = peg1_worlds
        && bag_count == 1
        && unseen.iter().map(|&(_, c)| c as usize).sum::<usize>() == opponent_rack_size + 1;
    if peg1_active {
        let pool = expand_unseen_pool(unseen);
        for i in 0..pool.len() {
            let mut world = pool.clone();
            world.remove(i);
            for (cand_index, play) in ranked.iter().enumerate() {
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut totals,
                    started,
                    cap_ms,
                    cand_index,
                    play,
                    &world,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                reply_score_uniform,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
            }
        }
        peg1_counts = vec![pool.len(); ranked.len()];
    } else if stop99 {
        // EX-214 Stop99-lite: wide-root screen — every ranked candidate gets
        // one trial; the top confirm_k means then earn the remaining trials-1
        // each. Total budget k + confirm_k×(trials-1) ≈ 160 evals at k=100,
        // trials=6 (preregistered ceiling).
        let confirm_k = 12usize.min(ranked.len());
        let mut counts: Vec<usize> = vec![0usize; ranked.len()];
        for (cand_index, play) in ranked.iter().enumerate() {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break;
            }
            let (sampled, new_rng) = sample_opponent_for_trial(
                py,
                &opponent_pool,
                opponent_rack_size,
                leave_weighted_rack_sample,
                posterior_racks,
                rng.bind(py),
            )?;
            rng = new_rng;
            evaluate_depth2_candidate_trial(
                py,
                &mut rng,
                &mut cap_hit,
                &mut trials_full,
                &mut trials_fallback,
                &mut totals,
                started,
                cap_ms,
                cand_index,
                play,
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                inner_select_equity,
                inner_charge_opp,
                rollout_depth,
                reply_topk,
                reply_tau,
                reply_score_uniform,
                opponent_rack_size,
                trie,
                match_margin_bias,
                win_prob,
                initial_spread,
                tiles_unseen,
                &mut equity_totals,
            )?;
            counts[cand_index] = 1;
        }
        // survivors: top confirm_k by screened mean (stable by candidate order)
        let mut order: Vec<usize> = (0..ranked.len()).filter(|&i| counts[i] > 0).collect();
        order.sort_by(|&a, &b| {
            let ma = totals[a];
            let mb = totals[b];
            mb.partial_cmp(&ma).unwrap_or(std::cmp::Ordering::Equal)
        });
        order.truncate(confirm_k);
        let survivors: std::collections::HashSet<usize> = order.iter().cloned().collect();
        for &cand_index in order.iter() {
            for _ in 1..trials {
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    break;
                }
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    posterior_racks,
                    rng.bind(py),
                )?;
                rng = new_rng;
                let play = ranked[cand_index].clone();
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut totals,
                    started,
                    cap_ms,
                    cand_index,
                    &play,
                    &sampled,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                reply_score_uniform,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
                counts[cand_index] += 1;
            }
        }
        // non-survivors are excluded from the final argmax
        for i in 0..counts.len() {
            if !survivors.contains(&i) {
                counts[i] = 0;
            }
        }
        stop99_counts = counts;
    } else if sequential_halving {
        // EX-209: elimination rounds — same total trial budget as k×trials,
        // concentrated on close candidates (pair-sampled racks per round).
        let round_trials = (trials / 2).max(2);
        let mut survivors: Vec<usize> = (0..ranked.len()).collect();
        let mut counts: Vec<usize> = vec![0usize; ranked.len()];
        loop {
            if survivors.len() <= 1 || cap_reached(started, cap_ms) {
                if survivors.len() > 1 {
                    cap_hit = true;
                }
                break;
            }
            for _ in 0..round_trials {
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    posterior_racks,
                    rng.bind(py),
                )?;
                rng = new_rng;
                for &cand_index in survivors.clone().iter() {
                    let play = ranked[cand_index].clone();
                    evaluate_depth2_candidate_trial(
                        py,
                        &mut rng,
                        &mut cap_hit,
                        &mut trials_full,
                        &mut trials_fallback,
                        &mut totals,
                        started,
                        cap_ms,
                        cand_index,
                        &play,
                        &sampled,
                        &afters,
                        &after_masks,
                        rack_counts,
                        unseen,
                        &mut bag_scratch,
                        bag_count,
                        inner_select_equity,
                        inner_charge_opp,
                        rollout_depth,
                        reply_topk,
                        reply_tau,
                reply_score_uniform,
                        opponent_rack_size,
                        trie,
                        match_margin_bias,
                        win_prob,
                        initial_spread,
                        tiles_unseen,
                        &mut equity_totals,
                    )?;
                    counts[cand_index] += 1;
                }
            }
            // stable descending sort by current mean; ties keep candidate order
            survivors.sort_by(|&a, &b| {
                let ma = if counts[a] > 0 {
                    totals[a] / counts[a] as f64
                } else {
                    f64::NEG_INFINITY
                };
                let mb = if counts[b] > 0 {
                    totals[b] / counts[b] as f64
                } else {
                    f64::NEG_INFINITY
                };
                mb.partial_cmp(&ma).unwrap_or(std::cmp::Ordering::Equal)
            });
            survivors.truncate((survivors.len() + 1) / 2);
        }
        sh_counts = counts;
    } else if pure_depth2 {
        // EX-219: never mix a depth-1 fallback value into a depth-2 mean.
        // Stop at the cap and average only finished depth-2 trials.
        let mut counts = vec![0usize; ranked.len()];
        'rounds: for _ in 0..trials {
            for (cand_index, play) in ranked.iter().enumerate() {
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    break 'rounds;
                }
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    posterior_racks,
                    rng.bind(py),
                )?;
                rng = new_rng;
                let rng_before = rng.clone_ref(py);
                match depth2_trial_value(
                    py,
                    &afters[cand_index],
                    play,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    &sampled,
                    None,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                    reply_score_uniform,
                    started,
                    cap_ms,
                    rng.clone_ref(py),
                    &after_masks[cand_index],
                    trie,
                ) {
                    Ok((value, true, new_rng)) => {
                        rng = new_rng;
                        totals[cand_index] += value + match_margin_bias;
                        counts[cand_index] += 1;
                        trials_full += 1;
                    }
                    Ok((_, false, _)) | Err(_) => {
                        rng = rng_before;
                        cap_hit = true;
                        break 'rounds;
                    }
                }
            }
        }
        pure_counts = counts;
    } else if pair_trial_samples {
        for (sampled, draw_order) in &trial_samples {
            for (cand_index, play) in ranked.iter().enumerate() {
                evaluate_depth2_candidate_trial_world(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut totals,
                    started,
                    cap_ms,
                    cand_index,
                    play,
                    sampled,
                    Some(draw_order),
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                reply_score_uniform,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
            }
        }
    } else if trial_rebalance_top_k == 0 {
        for _trial in 0..trials {
            for (cand_index, play) in ranked.iter().enumerate() {
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    posterior_racks,
                    rng.bind(py),
                )?;
                rng = new_rng;
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut totals,
                    started,
                    cap_ms,
                    cand_index,
                    play,
                    &sampled,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                reply_score_uniform,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
            }
        }
    } else {
        for (cand_index, play) in ranked.iter().enumerate() {
            for _ in 0..trial_alloc[cand_index] {
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    leave_weighted_rack_sample,
                    posterior_racks,
                    rng.bind(py),
                )?;
                rng = new_rng;
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut totals,
                    started,
                    cap_ms,
                    cand_index,
                    play,
                    &sampled,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    inner_select_equity,
                    inner_charge_opp,
                    rollout_depth,
                    reply_topk,
                    reply_tau,
                reply_score_uniform,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
            }
        }
    }

    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    let mut best_equity = -1e18f64;
    for (cand_index, play) in ranked.iter().enumerate() {
        let n_eval = if sequential_halving {
            sh_counts[cand_index]
        } else if !peg1_counts.is_empty() {
            peg1_counts[cand_index]
        } else if !stop99_counts.is_empty() {
            stop99_counts[cand_index]
        } else if !pure_counts.is_empty() {
            pure_counts[cand_index]
        } else {
            trial_alloc[cand_index]
        };
        if n_eval == 0 {
            continue;
        }
        let mean = totals[cand_index] / n_eval as f64;
        let mean_equity = equity_totals[cand_index] / n_eval as f64;
        let replace = if !win_prob {
            mean > best_value
        } else if best_value < -1.0 {
            true
        } else {
            win_prob_beats(mean, mean_equity, best_value, best_equity)
        };
        if replace {
            best_value = mean;
            best_equity = mean_equity;
            best = play.clone();
        }
    }
    let chosen = apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice);
    Ok((
        Some(chosen),
        rng,
        Depth2DecisionStats {
            depth2_cap_hit: cap_hit,
            depth2_trials_full: trials_full,
            depth2_trials_fallback_depth1: trials_fallback,
            depth2_equity_gated: false,
        },
    ))
}

#[cfg(test)]
mod paired_world_tests {
    use super::{
        bag_total, draw_tiles_from_world, win_prob_beats, win_prob_from_margin, BagVec,
    };

    #[test]
    fn candidates_consume_the_same_world_draw_order_without_replacement() {
        let order = vec!["A".to_owned(), "?".to_owned(), "E".to_owned()];
        let mut bag_a: BagVec = vec![
            ("A".to_owned(), 1),
            ("?".to_owned(), 1),
            ("E".to_owned(), 1),
        ];
        let mut bag_b = bag_a.clone();
        let (mut cursor_a, mut cursor_b) = (0, 0);

        let a_first = draw_tiles_from_world(&mut bag_a, &order, &mut cursor_a, 2).unwrap();
        let b_first = draw_tiles_from_world(&mut bag_b, &order, &mut cursor_b, 2).unwrap();
        let a_last = draw_tiles_from_world(&mut bag_a, &order, &mut cursor_a, 2).unwrap();
        let b_last = draw_tiles_from_world(&mut bag_b, &order, &mut cursor_b, 2).unwrap();

        assert_eq!(a_first, b_first);
        assert_eq!(a_last, b_last);
        assert_eq!(a_first, vec!["A", "?"]);
        assert_eq!(a_last, vec!["E"]);
        assert_eq!(bag_total(&bag_a), 0);
        assert_eq!(bag_total(&bag_b), 0);
    }

    #[test]
    fn win_prob_margin_is_monotone_and_hard_at_zero_tiles() {
        assert_eq!(win_prob_from_margin(0.0, 0), 0.5);
        assert_eq!(win_prob_from_margin(3.0, 0), 1.0);
        assert_eq!(win_prob_from_margin(-3.0, 0), 0.0);
        let low = win_prob_from_margin(-40.0, 40);
        let mid = win_prob_from_margin(0.0, 40);
        let high = win_prob_from_margin(80.0, 40);
        assert!(low < mid && mid < high);
        assert!(low < 0.5 && high > 0.7);
        assert!(win_prob_from_margin(400.0, 8) > 0.99);
    }

    #[test]
    fn saturated_win_probs_break_ties_by_equity() {
        assert!(!win_prob_beats(0.999, 10.0, 0.997, 40.0));
        assert!(win_prob_beats(0.998, 55.0, 0.997, 40.0));
        assert!(!win_prob_beats(0.2, 50.0, 0.6, 1.0));
        assert!(win_prob_beats(0.61, 1.0, 0.60, 80.0));
    }
}
