//! Champion depth-1 search (legacy rollout, max_score reply).
//! Depth-2 legacy rollout (EX-017 / S3-D2) mirrors ``agents._depth2_trial_value``.

use std::collections::HashMap;
use std::time::Instant;

use crate::board::CELLS;
use crate::board::{pack_cross_masks, BOARD_SIZE};
use crate::evaluate::{cmp_play_rank, equity, leave_value, remaining_letters};
use crate::movegen::{generate_plays_all, generate_plays_best, generate_plays_max_score};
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
    let mut reply_counts = rack_counts_from_tokens(sampled);
    let reply_search = generate_plays_best(board_after, &reply_counts, root_reply_masks, trie);
    if cap_reached(started, cap_ms) {
        return Ok((0.0, false, rng));
    }
    let mut board = *board_after;
    let reply_score: i32;
    if let Some(reply) = reply_search.best.as_ref() {
        board = apply_placements(&board, &reply.placements);
        reply_score = reply.score;
        let (rl, rb) = remaining_letters(&reply_counts, &reply.placements);
        reply_counts = letters_to_rack_counts(&rl, &rb);
    } else {
        reply_score = 0;
    }
    let rack1_total: usize = rack1_letters.len();
    let reply_total: usize = reply_counts.iter().map(|&c| c as usize).sum();
    let mut rng = rng;
    let mut remaining = bag_total(bag_scratch);
    if reply_total < RACK_SIZE && remaining > 0 {
        let need = (RACK_SIZE - reply_total).min(remaining as usize);
        let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
        rng = new_rng;
        for token in drawn {
            if let Some(tile) = Tile::from_token(&token) {
                if tile.rack_blank {
                    reply_counts[26] += 1;
                } else {
                    reply_counts[tile.letter_idx as usize] += 1;
                }
            }
        }
    }
    if cap_reached(started, cap_ms) {
        return Ok((0.0, false, rng));
    }
    let mut rack2_counts = letters_to_rack_counts(&rack1_letters, &rack1_blanks);
    let rack2_total: usize = rack2_counts.iter().map(|&c| c as usize).sum();
    remaining = bag_total(bag_scratch);
    if bag_count > 0 && rack2_total < RACK_SIZE && remaining > 0 {
        let need = (RACK_SIZE - rack2_total).min(remaining as usize);
        let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
        rng = new_rng;
        for token in drawn {
            if let Some(tile) = Tile::from_token(&token) {
                if tile.rack_blank {
                    rack2_counts[26] += 1;
                } else {
                    rack2_counts[tile.letter_idx as usize] += 1;
                }
            }
        }
    }
    let counter_masks = pack_cross_masks(&board, trie);
    let counter_search = generate_plays_best(&board, &rack2_counts, &counter_masks, trie);
    if cap_reached(started, cap_ms) {
        return Ok((0.0, false, rng));
    }
    let (counter_score, leave2) = if let Some(counter) = counter_search.best.as_ref() {
        let (cl, cb) = remaining_letters(&rack2_counts, &counter.placements);
        (counter.score, leave_value(&cl, &cb))
    } else {
        (0, rack_counts_to_leave(&rack2_counts))
    };
    let _ = rack1_total;
    let value = play.score as f64 - reply_score as f64 + counter_score as f64 + leave2;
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
    opponent_rack_size: usize,
    trie: &Trie,
    margin_bias: f64,
) -> PyResult<()> {
    if *cap_hit {
        *trials_fallback += 1;
        totals[cand_index] += legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
        return Ok(());
    }
    if cap_reached(started, cap_ms) {
        *cap_hit = true;
        *trials_fallback += 1;
        totals[cand_index] += legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
        return Ok(());
    }
    let legal = sampled.len() == opponent_rack_size
        && multiset_legal_sample(unseen, sampled);
    if !legal {
        *trials_fallback += 1;
        totals[cand_index] += legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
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
        started,
        cap_ms,
        rng.clone_ref(py),
        &after_masks[cand_index],
        trie,
    ) {
            Ok((value, completed, new_rng)) => {
                if completed {
                    *rng = new_rng;
                    totals[cand_index] += value + margin_bias;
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
    totals[cand_index] += legacy_trial_value(
        &afters[cand_index],
        play,
        rack_counts,
        sampled,
        &after_masks[cand_index],
        trie,
    ) + margin_bias;
    Ok(())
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
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>, Depth2DecisionStats)> {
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

    let trial_samples: Vec<Vec<String>> = if pair_trial_samples {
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
            samples.push(sampled);
        }
        samples
    } else {
        Vec::new()
    };

    if pair_trial_samples {
        for sampled in &trial_samples {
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
                    sampled,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                )?;
            }
        }
    } else if trial_rebalance_top_k == 0 {
        for _trial in 0..trials {
            for (cand_index, play) in ranked.iter().enumerate() {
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
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                )?;
            }
        }
    } else {
        for (cand_index, play) in ranked.iter().enumerate() {
            for _ in 0..trial_alloc[cand_index] {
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
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                )?;
            }
        }
    }

    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    for (cand_index, play) in ranked.iter().enumerate() {
        let mean = totals[cand_index] / trial_alloc[cand_index] as f64;
        if mean > best_value {
            best_value = mean;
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
