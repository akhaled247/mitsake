//! Champion depth-1 search (legacy rollout, max_score reply).
//! Depth-2 legacy rollout (EX-017 / S3-D2) mirrors ``agents._depth2_trial_value``.

use std::cell::{Cell, RefCell};
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::sync::{mpsc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

#[derive(Clone)]
pub struct Depth2FirstReplyBestPlayProfile {
    pub board: Vec<u8>,
    pub rack_counts: Vec<i32>,
    pub cross_masks: Vec<u32>,
    pub total_elapsed_ns: u64,
    pub walk_elapsed_ns: u64,
    pub dedup_key_construct_lookup_insert_ns: u64,
    pub placement_scored_play_ns: u64,
    pub remaining_traversal_ns: u64,
    pub walk_node_visits: u64,
    pub count: i32,
    pub best: Option<(i32, String, usize, usize, bool, Vec<(usize, usize, u8, bool)>)>,
}

thread_local! {
    static LAST_DEPTH2_ROOT_MOVEGEN_MS: Cell<f64> = const { Cell::new(0.0) };
    static LAST_DEPTH2_ROOT_PLAY_COUNT: Cell<usize> = const { Cell::new(0) };
    static LAST_DEPTH2_CVAR_DIAGNOSTICS: Cell<(i8, bool, bool)> = const { Cell::new((0, false, false)) };
    static LAST_DEPTH2_BAI_TELEMETRY: Cell<(u32, u32, u32, u32, u8)> =
        const { Cell::new((0, 0, 0, 0, 0)) };
    static BINGO_QUIESCENCE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static BINGO_QUIESCENCE_EXTENSIONS: Cell<u32> = const { Cell::new(0) };
    static BINGO_THREAT_ENABLED: Cell<bool> = const { Cell::new(false) };
    static BINGO_THREAT_TESTS: Cell<u32> = const { Cell::new(0) };
    static BINGO_THREATS_FOUND: Cell<u32> = const { Cell::new(0) };
    static BINGO_THREAT_EXTENSIONS: Cell<u32> = const { Cell::new(0) };
    static BINGO_THREATS_CLOSED: Cell<u32> = const { Cell::new(0) };
    static BINGO_THREAT_BINGOS: Cell<u32> = const { Cell::new(0) };
    static LEAD_FLIP_EXTENSION_ENABLED: Cell<bool> = const { Cell::new(false) };
    static LEAD_FLIP_EXTENSION_ROOT_SPREAD: Cell<f64> = const { Cell::new(0.0) };
    static LEAD_FLIP_EXTENSION_TRIALS: Cell<u32> = const { Cell::new(0) };
    static INCREMENTAL_CROSS_MASKS_ENABLED: Cell<bool> = const { Cell::new(false) };
    static PARTIAL_OPPONENT_RACK_DRAW_ENABLED: Cell<bool> = const { Cell::new(false) };
    static CROSS_MASK_ENTRIES_UPDATED: Cell<u64> = const { Cell::new(0) };
    static DEPTH2_STAGE_PROFILE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static DEPTH2_TRIAL_BODY_MS: Cell<f64> = const { Cell::new(0.0) };
    static DEPTH2_REPLY_GENERATION_MS: Cell<f64> = const { Cell::new(0.0) };
    static DEPTH2_TRIAL_SETUP_MS: Cell<f64> = const { Cell::new(0.0) };
    static DEPTH2_OUR_RESPONSE_MS: Cell<f64> = const { Cell::new(0.0) };
    static DEPTH2_REFILL_DRAW_MS: Cell<f64> = const { Cell::new(0.0) };
    static DEPTH2_CROSS_MASK_MS: Cell<f64> = const { Cell::new(0.0) };
    static LAST_SYMMETRIC_ROOT_SUPPORT_BOARD: Cell<bool> = const { Cell::new(false) };
    static LAST_SYMMETRIC_ROOT_SUPPORT_ORBITS_REMOVED: Cell<u32> = const { Cell::new(0) };
    static DEPTH2_RESPONSE_PROBE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static DEPTH2_RESPONSE_KEYS: RefCell<HashSet<Vec<u8>>> = RefCell::new(HashSet::new());
    static DEPTH2_RESPONSE_BOARD_KEYS: RefCell<HashSet<Vec<u8>>> = RefCell::new(HashSet::new());
    static DEPTH2_RESPONSE_CALLS: Cell<u64> = const { Cell::new(0) };
    static DEPTH2_RESPONSE_DUPLICATES: Cell<u64> = const { Cell::new(0) };
    static DEPTH2_RESPONSE_BOARD_DUPLICATES: Cell<u64> = const { Cell::new(0) };
    static DEPTH2_RESPONSE_DUPLICATE_MS: Cell<f64> = const { Cell::new(0.0) };
    static LAST_DEPTH2_CAP_CROSSING_MS: Cell<f64> = const { Cell::new(-1.0) };
    static LAST_DEPTH2_POST_CAP_FALLBACK_CALLS: Cell<u32> = const { Cell::new(0) };
    static LAST_DEPTH2_PARTIAL_ROOT_COMPARISON: RefCell<Option<(crate::score::ScoredPlacement, crate::score::ScoredPlacement)>> = const { RefCell::new(None) };
    static M793_FORCED_SERIAL_INTERRUPT_AFTER_PLY: Cell<Option<usize>> = const { Cell::new(None) };
    static DEPTH2_FIRST_REPLY_PROFILE_ARMED: Cell<bool> = const { Cell::new(false) };
    static LAST_DEPTH2_FIRST_REPLY_PROFILE: RefCell<Option<Depth2FirstReplyBestPlayProfile>> =
        const { RefCell::new(None) };
    static DEPTH2_FIRST_OWN_RESPONSE_PROFILE_ARMED: Cell<bool> = const { Cell::new(false) };
    static LAST_DEPTH2_FIRST_OWN_RESPONSE_PROFILE:
        RefCell<Option<Depth2FirstReplyBestPlayProfile>> = const { RefCell::new(None) };
    static INNER_EXCHANGES_ENABLED: Cell<bool> = const { Cell::new(false) };
    static LEAVE_WEIGHTED_RACK_DRAWS: Cell<u32> = const { Cell::new(0) };
}

struct Depth2ConfigGuard {
    depth2_stage_profile_enabled: bool,
    depth2_response_probe_enabled: bool,
    bingo_quiescence_enabled: bool,
    inner_exchanges_enabled: bool,
    bingo_threat_enabled: bool,
    lead_flip_extension_enabled: bool,
    lead_flip_extension_root_spread: f64,
    incremental_cross_masks_enabled: bool,
    parallel_inner_best_movegen: bool,
    partial_opponent_rack_draw_enabled: bool,
}

impl Depth2ConfigGuard {
    #[allow(clippy::too_many_arguments)]
    fn install(
        diagnostic_stage_timing: bool,
        diagnostic_response_cache_probe: bool,
        bingo_quiescence_extension: bool,
        inner_exchanges: bool,
        bingo_threat_extension: bool,
        lead_flip_extension: bool,
        initial_spread: f64,
        incremental_cross_masks: bool,
        parallel_inner_movegen: bool,
        partial_opponent_rack_draw: bool,
    ) -> Self {
        let previous = Self {
            depth2_stage_profile_enabled: DEPTH2_STAGE_PROFILE_ENABLED.with(Cell::get),
            depth2_response_probe_enabled: DEPTH2_RESPONSE_PROBE_ENABLED.with(Cell::get),
            bingo_quiescence_enabled: BINGO_QUIESCENCE_ENABLED.with(Cell::get),
            inner_exchanges_enabled: INNER_EXCHANGES_ENABLED.with(Cell::get),
            bingo_threat_enabled: BINGO_THREAT_ENABLED.with(Cell::get),
            lead_flip_extension_enabled: LEAD_FLIP_EXTENSION_ENABLED.with(Cell::get),
            lead_flip_extension_root_spread: LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(Cell::get),
            incremental_cross_masks_enabled: INCREMENTAL_CROSS_MASKS_ENABLED.with(Cell::get),
            parallel_inner_best_movegen:
                crate::movegen::parallel_inner_best_movegen_enabled(),
            partial_opponent_rack_draw_enabled: PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(Cell::get),
        };
        DEPTH2_STAGE_PROFILE_ENABLED.with(|value| value.set(diagnostic_stage_timing));
        DEPTH2_RESPONSE_PROBE_ENABLED
            .with(|value| value.set(diagnostic_response_cache_probe));
        BINGO_QUIESCENCE_ENABLED.with(|value| value.set(bingo_quiescence_extension));
        INNER_EXCHANGES_ENABLED.with(|value| value.set(inner_exchanges));
        BINGO_THREAT_ENABLED.with(|value| value.set(bingo_threat_extension));
        LEAD_FLIP_EXTENSION_ENABLED.with(|value| value.set(lead_flip_extension));
        LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(|value| value.set(initial_spread));
        INCREMENTAL_CROSS_MASKS_ENABLED.with(|value| value.set(incremental_cross_masks));
        crate::movegen::set_parallel_inner_best_movegen(parallel_inner_movegen);
        PARTIAL_OPPONENT_RACK_DRAW_ENABLED
            .with(|value| value.set(partial_opponent_rack_draw));
        previous
    }
}

impl Drop for Depth2ConfigGuard {
    fn drop(&mut self) {
        DEPTH2_STAGE_PROFILE_ENABLED
            .with(|value| value.set(self.depth2_stage_profile_enabled));
        DEPTH2_RESPONSE_PROBE_ENABLED
            .with(|value| value.set(self.depth2_response_probe_enabled));
        BINGO_QUIESCENCE_ENABLED.with(|value| value.set(self.bingo_quiescence_enabled));
        INNER_EXCHANGES_ENABLED.with(|value| value.set(self.inner_exchanges_enabled));
        BINGO_THREAT_ENABLED.with(|value| value.set(self.bingo_threat_enabled));
        LEAD_FLIP_EXTENSION_ENABLED.with(|value| value.set(self.lead_flip_extension_enabled));
        LEAD_FLIP_EXTENSION_ROOT_SPREAD
            .with(|value| value.set(self.lead_flip_extension_root_spread));
        INCREMENTAL_CROSS_MASKS_ENABLED
            .with(|value| value.set(self.incremental_cross_masks_enabled));
        crate::movegen::set_parallel_inner_best_movegen(self.parallel_inner_best_movegen);
        PARTIAL_OPPONENT_RACK_DRAW_ENABLED
            .with(|value| value.set(self.partial_opponent_rack_draw_enabled));
    }
}

pub fn set_m793_forced_serial_interrupt_after_ply(ply: Option<usize>) {
    M793_FORCED_SERIAL_INTERRUPT_AFTER_PLY.with(|value| value.set(ply));
}

pub fn last_depth2_root_movegen_ms() -> f64 {
    LAST_DEPTH2_ROOT_MOVEGEN_MS.with(Cell::get)
}

pub fn last_depth2_root_play_count() -> usize {
    LAST_DEPTH2_ROOT_PLAY_COUNT.with(Cell::get)
}

pub fn last_depth2_deadline_telemetry() -> (f64, u32) {
    (
        LAST_DEPTH2_CAP_CROSSING_MS.with(Cell::get),
        LAST_DEPTH2_POST_CAP_FALLBACK_CALLS.with(Cell::get),
    )
}

pub fn last_depth2_partial_root_comparison(
) -> Option<((i32, Vec<(usize, usize, u8, bool)>), (i32, Vec<(usize, usize, u8, bool)>))> {
    LAST_DEPTH2_PARTIAL_ROOT_COMPARISON.with(|comparison| {
        comparison.borrow().as_ref().map(|(score_only, equity_ranked)| {
            (
                (score_only.score, score_only.placements.clone()),
                (equity_ranked.score, equity_ranked.placements.clone()),
            )
        })
    })
}

fn record_depth2_cap_crossing(started: Instant) {
    LAST_DEPTH2_CAP_CROSSING_MS.with(|elapsed| {
        if elapsed.get() < 0.0 {
            elapsed.set(started.elapsed().as_secs_f64() * 1000.0);
        }
    });
}

pub fn set_last_depth2_cvar_diagnostics(state_band: i8, lower_active: bool, upper_active: bool) {
    LAST_DEPTH2_CVAR_DIAGNOSTICS.with(|value| value.set((state_band, lower_active, upper_active)));
}

pub fn last_depth2_cvar_diagnostics() -> (i8, bool, bool) {
    LAST_DEPTH2_CVAR_DIAGNOSTICS.with(Cell::get)
}

pub fn last_depth2_bai_telemetry() -> (u32, u32, u32, u32, u8) {
    LAST_DEPTH2_BAI_TELEMETRY.with(Cell::get)
}

pub fn last_symmetric_root_support_board() -> bool {
    LAST_SYMMETRIC_ROOT_SUPPORT_BOARD.with(Cell::get)
}

pub fn last_symmetric_root_support_orbits_removed() -> u32 {
    LAST_SYMMETRIC_ROOT_SUPPORT_ORBITS_REMOVED.with(Cell::get)
}

pub fn last_leave_weighted_rack_draw_count() -> u32 {
    LEAVE_WEIGHTED_RACK_DRAWS.with(Cell::get)
}

fn set_last_depth2_bai_telemetry(
    scheduled: u32,
    folded: u32,
    full: u32,
    fallback: u32,
    stop_code: u8,
) {
    LAST_DEPTH2_BAI_TELEMETRY.with(|value| {
        value.set((scheduled, folded, full, fallback, stop_code))
    });
}

/// Opt-in one-shot capture of the first `generate_plays_best` opponent reply
/// inside `depth2_trial_value`. Ordinary search never arms this.
pub fn arm_depth2_first_reply_best_play_profile() {
    LAST_DEPTH2_FIRST_REPLY_PROFILE.with(|slot| *slot.borrow_mut() = None);
    DEPTH2_FIRST_REPLY_PROFILE_ARMED.with(|armed| armed.set(true));
}

pub fn last_depth2_first_reply_best_play_profile() -> Option<Depth2FirstReplyBestPlayProfile> {
    LAST_DEPTH2_FIRST_REPLY_PROFILE.with(|slot| slot.borrow().clone())
}

/// Opt-in one-shot capture of the first ply-1 own-response `generate_plays_best`
/// inside `depth2_trial_value`. Separate arm from the opponent-reply capture.
/// Ordinary search never arms this.
pub fn arm_depth2_first_own_response_best_play_profile() {
    LAST_DEPTH2_FIRST_OWN_RESPONSE_PROFILE.with(|slot| *slot.borrow_mut() = None);
    DEPTH2_FIRST_OWN_RESPONSE_PROFILE_ARMED.with(|armed| armed.set(true));
}

pub fn last_depth2_first_own_response_best_play_profile() -> Option<Depth2FirstReplyBestPlayProfile>
{
    LAST_DEPTH2_FIRST_OWN_RESPONSE_PROFILE.with(|slot| slot.borrow().clone())
}

fn snapshot_generate_plays_best_profile(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> (
    crate::movegen::BestPlayResult,
    Depth2FirstReplyBestPlayProfile,
) {
    let profile = generate_plays_best_profiled(board, rack_counts, cross_masks, trie);
    let best = profile.result.best.as_ref().map(|play| {
        (
            play.score,
            play.main_word.clone(),
            play.row,
            play.col,
            play.horizontal,
            play.placements.clone(),
        )
    });
    let capture = Depth2FirstReplyBestPlayProfile {
        board: board.to_vec(),
        rack_counts: rack_counts.to_vec(),
        cross_masks: cross_masks.to_vec(),
        total_elapsed_ns: profile.total_elapsed_ns,
        walk_elapsed_ns: profile.walk_elapsed_ns,
        dedup_key_construct_lookup_insert_ns: profile.dedup_key_construct_lookup_insert_ns,
        placement_scored_play_ns: profile.placement_scored_play_ns,
        remaining_traversal_ns: profile.remaining_traversal_ns,
        walk_node_visits: profile.walk_node_visits,
        count: profile.result.count,
        best,
    };
    (profile.result, capture)
}

fn generate_plays_best_first_reply_maybe_profiled(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> crate::movegen::BestPlayResult {
    if !DEPTH2_FIRST_REPLY_PROFILE_ARMED.with(Cell::get) {
        return generate_plays_best(board, rack_counts, cross_masks, trie);
    }
    DEPTH2_FIRST_REPLY_PROFILE_ARMED.with(|armed| armed.set(false));
    let (result, capture) =
        snapshot_generate_plays_best_profile(board, rack_counts, cross_masks, trie);
    LAST_DEPTH2_FIRST_REPLY_PROFILE.with(|slot| {
        *slot.borrow_mut() = Some(capture);
    });
    result
}

fn generate_plays_best_first_own_response_maybe_profiled(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> crate::movegen::BestPlayResult {
    if !DEPTH2_FIRST_OWN_RESPONSE_PROFILE_ARMED.with(Cell::get) {
        return generate_plays_best(board, rack_counts, cross_masks, trie);
    }
    DEPTH2_FIRST_OWN_RESPONSE_PROFILE_ARMED.with(|armed| armed.set(false));
    let (result, capture) =
        snapshot_generate_plays_best_profile(board, rack_counts, cross_masks, trie);
    LAST_DEPTH2_FIRST_OWN_RESPONSE_PROFILE.with(|slot| {
        *slot.borrow_mut() = Some(capture);
    });
    result
}

struct Depth2TrialProfileGuard(Option<Instant>);

impl Drop for Depth2TrialProfileGuard {
    fn drop(&mut self) {
        if let Some(started) = self.0 {
            DEPTH2_TRIAL_BODY_MS.with(|elapsed| {
                elapsed.set(elapsed.get() + started.elapsed().as_secs_f64() * 1000.0)
            });
        }
    }
}

fn should_extend_bingo_line(
    enabled: bool,
    depth: usize,
    ply: usize,
    rack_tiles: usize,
    played_tiles: usize,
    bag_remaining: usize,
) -> bool {
    enabled && depth == 2 && ply == 0 && rack_tiles == 7 && played_tiles == 7 && bag_remaining > 0
}

fn should_extend_lead_flip_line(
    enabled: bool,
    depth: usize,
    ply: usize,
    spread_before_reply: f64,
    spread_after_reply: f64,
) -> bool {
    enabled
        && depth == 2
        && ply == 0
        && spread_before_reply.is_finite()
        && spread_after_reply.is_finite()
        && (spread_before_reply >= 0.0) != (spread_after_reply >= 0.0)
}

pub(crate) fn rack_supports_bingo_pattern(rack: &[i32; 27], pattern: &[u8; 27]) -> bool {
    let rack_tiles = rack.iter().map(|&n| n.max(0) as usize).sum::<usize>();
    if rack_tiles != RACK_SIZE {
        return false;
    }
    let missing = (0..26)
        .map(|i| (pattern[i] as i32 - rack[i].max(0)).max(0) as usize)
        .sum::<usize>();
    missing <= rack[26].max(0) as usize
}

fn rack_has_legal_bingo(
    board: &[u8; CELLS],
    cross_masks: &[u32],
    rack: &[i32; 27],
    trie: &Trie,
) -> bool {
    generate_bingo_letter_patterns(board, cross_masks, trie)
        .iter()
        .any(|pattern| rack_supports_bingo_pattern(rack, pattern))
}

use crate::bai;
use crate::board::CELLS;
use crate::board::{cell_letter, pack_cross_masks, update_cross_masks, BOARD_SIZE};
use crate::endgame::{
    evaluate_peg1_candidate, evaluate_peg1_candidate_iterative_tt,
    evaluate_peg1_candidates_round_robin,
};
use crate::evaluate::{cmp_play_rank, equity, exposure_penalty, leave_value, remaining_letters};
use crate::game::{apply_exchange, apply_pass, apply_play, GameSnapshot};
use crate::ismcts::{mark_available, ucb_score, ActionStats};
use crate::klv2;
use crate::mccfr::MccfrPlus;
use crate::movegen::{
    generate_bingo_letter_patterns, generate_plays_all, generate_plays_all_parallel,
    generate_plays_best, generate_plays_best_profiled, generate_plays_best_static_equity,
    generate_plays_max_score,
    generate_plays_softmax_sample, generate_plays_topk_score, generate_plays_topk_static_equity,
    rack_has_legal_bingo_fast, set_parallel_inner_best_movegen, MovegenContextCacheGuard,
    MovegenDeadlineGuard, WorkerMovegenCacheScope,
};
use crate::py_rng::{
    random_u64, sample_strings_subset, shuffle_strings, standard_gumbels, weighted_index,
};
use crate::rules::{Tile, EXCHANGE_MIN_BAG, LETTER_VALUES, RACK_SIZE};
use crate::score::{tie_key_gt, ScoredPlacement};
use crate::trie::Trie;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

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

fn rack_points_and_expectation(
    sampled: &[String],
    unseen: &[(String, u32)],
    rack_size: usize,
) -> (f64, f64) {
    let points = |token: &str| -> f64 {
        Tile::from_token(token)
            .filter(|tile| !tile.is_blank)
            .map(|tile| LETTER_VALUES[tile.letter_idx as usize] as f64)
            .unwrap_or(0.0)
    };
    let unseen_count: u32 = unseen.iter().map(|(_, count)| *count).sum();
    let unseen_points: f64 = unseen
        .iter()
        .map(|(token, count)| points(token) * *count as f64)
        .sum();
    let sampled_points: f64 = sampled.iter().map(|token| points(token)).sum();
    let expected = if unseen_count == 0 {
        0.0
    } else {
        rack_size as f64 * unseen_points / unseen_count as f64
    };
    (sampled_points, expected)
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

/// Independent opponent rack draw: shuffle full bag pool or partial sample (M-1005).
fn sample_opponent_from_pool(
    py: Python<'_>,
    pool_template: &[String],
    size: usize,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(Cell::get) {
        return sample_strings_subset(py, rng_state, pool_template, size);
    }
    let mut pool = pool_template.to_vec();
    let new_state = shuffle_strings(py, rng_state, &mut pool)?;
    let take = size.min(pool.len());
    Ok((pool.into_iter().take(take).collect(), new_state))
}

fn pool_without_rack(pool_template: &[String], rack: &[String]) -> Option<Vec<String>> {
    let mut pool = pool_template.to_vec();
    for tile in rack {
        let index = pool.iter().position(|candidate| candidate == tile)?;
        pool.remove(index);
    }
    Some(pool)
}

/// Draw a rack pair without replacement. Each rack has the uniform marginal
/// over `size`-subsets of the original pool; when the pool supports two
/// disjoint racks, their physical-tile indicators are negatively associated.
fn sample_antithetic_opponent_pair(
    py: Python<'_>,
    pool_template: &[String],
    size: usize,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Vec<String>, bool, Py<PyAny>)> {
    let (first, next_rng) = sample_opponent_from_pool(py, pool_template, size, rng_state)?;
    if pool_template.len() < size.saturating_mul(2) {
        let (second, final_rng) =
            sample_opponent_from_pool(py, pool_template, size, next_rng.bind(py))?;
        return Ok((first, second, false, final_rng));
    }
    let second_pool = pool_without_rack(pool_template, &first).ok_or_else(|| {
        PyValueError::new_err("antithetic rack sample exceeded unseen tile multiplicity")
    })?;
    let (second, final_rng) = sample_opponent_from_pool(py, &second_pool, size, next_rng.bind(py))?;
    Ok((first, second, true, final_rng))
}

fn choose_u128(n: u32, k: u32) -> u128 {
    if k > n {
        return 0;
    }
    let k = k.min(n - k);
    (0..k).fold(1u128, |acc, i| acc * (n - i) as u128 / (i + 1) as u128)
}

fn bingo_pattern_weights(
    unseen: &[(String, u32)],
    patterns: &BTreeSet<[u8; 27]>,
) -> (Vec<([u8; 27], u128)>, u128, u128) {
    let mut available = [0u32; 27];
    for (token, count) in unseen {
        let idx = if token == "?" {
            26
        } else if token.len() == 1 && token.as_bytes()[0].is_ascii_uppercase() {
            (token.as_bytes()[0] - b'A') as usize
        } else {
            continue;
        };
        available[idx] += *count;
    }
    let total = available.iter().sum::<u32>();
    let denominator = choose_u128(total, 7);
    let mut weighted = Vec::new();
    let mut mass = 0u128;
    for pattern in patterns {
        let mut ways = 1u128;
        let mut size = 0u32;
        for i in 0..27 {
            let count = pattern[i] as u32;
            if count > available[i] {
                ways = 0;
                break;
            }
            ways *= choose_u128(available[i], count);
            size += count;
        }
        if size == 7 && ways > 0 {
            mass += ways;
            weighted.push((*pattern, ways));
        }
    }
    (weighted, mass, denominator)
}

fn non_bingo_pattern_weights(
    unseen: &[(String, u32)],
    bingo_patterns: &BTreeSet<[u8; 27]>,
) -> Vec<([u8; 27], u128)> {
    fn visit(
        i: usize,
        left: u32,
        ways: u128,
        current: &mut [u8; 27],
        available: &[u32; 27],
        bingo: &BTreeSet<[u8; 27]>,
        out: &mut Vec<([u8; 27], u128)>,
    ) {
        if left == 0 {
            if !bingo.contains(current) {
                out.push((*current, ways));
            }
            return;
        }
        if i == 27 {
            return;
        }
        let max_count = available[i].min(left);
        for count in 0..=max_count {
            current[i] = count as u8;
            visit(
                i + 1,
                left - count,
                ways * choose_u128(available[i], count),
                current,
                available,
                bingo,
                out,
            );
        }
        current[i] = 0;
    }
    let mut available = [0u32; 27];
    for (token, count) in unseen {
        let idx = if token == "?" {
            Some(26)
        } else if token.len() == 1 && token.as_bytes()[0].is_ascii_uppercase() {
            Some((token.as_bytes()[0] - b'A') as usize)
        } else {
            None
        };
        if let Some(i) = idx {
            available[i] += *count;
        }
    }
    let mut out = Vec::new();
    visit(0, 7, 1, &mut [0; 27], &available, bingo_patterns, &mut out);
    out
}

fn pattern_tokens(pattern: &[u8; 27]) -> Vec<String> {
    let mut out = Vec::with_capacity(7);
    for i in 0..27 {
        let token = if i == 26 {
            "?".to_string()
        } else {
            ((b'A' + i as u8) as char).to_string()
        };
        out.extend(std::iter::repeat_n(token, pattern[i] as usize));
    }
    out
}

fn rack_pattern(tokens: &[String]) -> [u8; 27] {
    let counts = rack_counts_from_tokens(tokens);
    let mut out = [0u8; 27];
    for i in 0..27 {
        out[i] = counts[i].clamp(0, 255) as u8;
    }
    out
}

/// Return every physical seven-tile rack multiset that can make at least one
/// legal bingo on this exact board. Generate legal bingo placements with a
/// seven-blank rack, then expand each played-letter multiset into every
/// letter/blank substitution. BTreeSet deduplicates racks that support several
/// words or placements.
fn board_bingo_rack_patterns(
    board: &[u8; CELLS],
    cross_masks: &[u32],
    trie: &Trie,
) -> BTreeSet<[u8; 27]> {
    let mut patterns = BTreeSet::new();
    for letters in generate_bingo_letter_patterns(board, cross_masks, trie) {
        for blank_mask in 0u16..(1u16 << 7) {
            let mut pattern = [0u8; 27];
            let mut slot = 0usize;
            for (letter, &count) in letters.iter().enumerate() {
                for _ in 0..count {
                    if blank_mask & (1u16 << slot) != 0 {
                        pattern[26] += 1;
                    } else {
                        pattern[letter] += 1;
                    }
                    slot += 1;
                }
            }
            patterns.insert(pattern);
        }
    }
    patterns
}

fn sample_bingo_stratum(
    py: Python<'_>,
    pool: &[String],
    size: usize,
    weighted: &[([u8; 27], u128)],
    weights: &[f64],
    complement_weighted: &[([u8; 27], u128)],
    complement_weights: &[f64],
    patterns: &BTreeSet<[u8; 27]>,
    bingo: bool,
    rng_state: &Bound<'_, PyAny>,
) -> PyResult<(Vec<String>, Py<PyAny>)> {
    if bingo || !complement_weighted.is_empty() {
        let (choices, choice_weights) = if bingo {
            (weighted, weights)
        } else {
            (complement_weighted, complement_weights)
        };
        let (index, next_rng) = weighted_index(py, rng_state, choice_weights)?;
        return Ok((pattern_tokens(&choices[index].0), next_rng));
    }
    let mut rng = rng_state.clone().unbind();
    for _ in 0..100_000 {
        let (rack, next_rng) = sample_opponent_from_pool(py, pool, size, rng.bind(py))?;
        rng = next_rng;
        if !patterns.contains(&rack_pattern(&rack)) {
            return Ok((rack, rng));
        }
    }
    Err(PyValueError::new_err(
        "bingo-stratum complement rejection limit exceeded",
    ))
}

fn board_bingo_trial_is_bingo(trial_index: usize, bingo_mass: u128, total_mass: u128) -> bool {
    if total_mass == 0 || bingo_mass == 0 {
        false
    } else if bingo_mass >= total_mass {
        true
    } else {
        trial_index % 2 == 0
    }
}

fn stable_parallel_job_results(
    mut results: Vec<(usize, Option<f64>)>,
) -> Vec<(usize, Option<f64>)> {
    results.sort_by_key(|(job_index, _)| *job_index);
    results
}

fn parallel_value_or_fallback<F: FnOnce() -> f64>(value: Option<f64>, fallback: F) -> (f64, bool) {
    value.map_or_else(|| (fallback(), true), |value| (value, false))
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
    LEAVE_WEIGHTED_RACK_DRAWS.with(|count| count.set(count.get().saturating_add(1)));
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
                let lv = leave_value(&letters, &blanks);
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

fn reorder_pv_first(ranked: &mut Vec<ScoredPlacement>, pv_key: &[(usize, usize, u8, bool)]) {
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

fn rack_face_value(rack_counts: &[i32; 27]) -> f64 {
    rack_counts[..26]
        .iter()
        .enumerate()
        .map(|(index, &count)| count.max(0) as f64 * LETTER_VALUES[index] as f64)
        .sum()
}

fn leave_face_value(letters: &[u8], blanks: &[bool]) -> f64 {
    letters
        .iter()
        .zip(blanks.iter())
        .map(|(&letter_idx, &is_blank)| {
            if is_blank || letter_idx as usize >= LETTER_VALUES.len() {
                0.0
            } else {
                LETTER_VALUES[letter_idx as usize] as f64
            }
        })
        .sum()
}

fn endgame_leave_adjustment(leave_face: f64) -> f64 {
    -2.0 * leave_face - 10.0
}

fn endgame_static_value(
    rack_counts: &[i32; 27],
    play: &ScoredPlacement,
    opp_face: f64,
) -> f64 {
    let rack_size: usize = rack_counts.iter().map(|&count| count.max(0) as usize).sum();
    let leave_size = rack_size.saturating_sub(play.placements.len());
    if leave_size == 0 {
        return play.score as f64 + 2.0 * opp_face;
    }
    let played_face: f64 = play
        .placements
        .iter()
        .map(|&(_, _, letter_idx, is_blank)| {
            if is_blank || letter_idx as usize >= LETTER_VALUES.len() {
                0.0
            } else {
                LETTER_VALUES[letter_idx as usize] as f64
            }
        })
        .sum();
    let leave_face = (rack_face_value(rack_counts) - played_face).max(0.0);
    play.score as f64 + endgame_leave_adjustment(leave_face)
}

fn cmp_endgame_rank(
    rack_counts: &[i32; 27],
    a: &ScoredPlacement,
    b: &ScoredPlacement,
    opp_face: f64,
) -> std::cmp::Ordering {
    let va = endgame_static_value(rack_counts, a, opp_face);
    let vb = endgame_static_value(rack_counts, b, opp_face);
    match vb.partial_cmp(&va).unwrap_or(std::cmp::Ordering::Equal) {
        std::cmp::Ordering::Equal => {}
        order => return order,
    }
    match b.score.cmp(&a.score) {
        std::cmp::Ordering::Equal => {}
        order => return order,
    }
    if crate::score::tie_key_gt(a, b) {
        std::cmp::Ordering::Less
    } else if crate::score::tie_key_gt(b, a) {
        std::cmp::Ordering::Greater
    } else {
        std::cmp::Ordering::Equal
    }
}

fn opponent_face_value_from_unseen(unseen: &[(String, u32)]) -> f64 {
    unseen
        .iter()
        .map(|(token, count)| {
            let bytes = token.as_bytes();
            if bytes.len() != 1 || !bytes[0].is_ascii_uppercase() {
                0.0
            } else {
                *count as f64 * LETTER_VALUES[(bytes[0] - b'A') as usize] as f64
            }
        })
        .sum()
}

// Independently fitted from M1373 local self-play (ridge residual model). The
// index is tiles_in_bag_before_play - tiles_played + 7 (0..12).
const PRE_ENDGAME_TABLE: [f64; 13] = [
    0.0, 7.8, 3.9, 0.5, -2.7, -5.7, -4.7, 2.3, 5.8, 1.9, 0.1, -1.6, 0.0,
];

fn pre_endgame_adjustment(bag_before: usize, placements: usize) -> f64 {
    let index = bag_before as isize - placements as isize + 7;
    if (0..PRE_ENDGAME_TABLE.len() as isize).contains(&index) {
        PRE_ENDGAME_TABLE[index as usize]
    } else {
        0.0
    }
}

fn cmp_pre_endgame_rank(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    a: &ScoredPlacement,
    b: &ScoredPlacement,
    bag_before: usize,
) -> std::cmp::Ordering {
    let va = equity(board, rack_counts, a)
        + pre_endgame_adjustment(bag_before, a.placements.len());
    let vb = equity(board, rack_counts, b)
        + pre_endgame_adjustment(bag_before, b.placements.len());
    match vb.partial_cmp(&va).unwrap_or(std::cmp::Ordering::Equal) {
        std::cmp::Ordering::Equal => {}
        order => return order,
    }
    match b.score.cmp(&a.score) {
        std::cmp::Ordering::Equal => {}
        order => return order,
    }
    if crate::score::tie_key_gt(a, b) {
        std::cmp::Ordering::Less
    } else if crate::score::tie_key_gt(b, a) {
        std::cmp::Ordering::Greater
    } else {
        std::cmp::Ordering::Equal
    }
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

fn transpose_symmetric_board(board: &[u8; CELLS]) -> bool {
    (0..BOARD_SIZE).all(|row| {
        (0..BOARD_SIZE).all(|col| {
            board[row * BOARD_SIZE + col] == board[col * BOARD_SIZE + row]
        })
    })
}

fn transpose_placement_identity(
    play: &ScoredPlacement,
) -> Vec<(usize, usize, u8, bool)> {
    let mut placements = play
        .placements
        .iter()
        .map(|&(row, col, tile, blank)| (col, row, tile, blank))
        .collect::<Vec<_>>();
    placements.sort();
    placements
}

fn deduplicate_transpose_orbits(plays: Vec<ScoredPlacement>) -> Vec<ScoredPlacement> {
    let mut seen = HashSet::with_capacity(plays.len());
    plays
        .into_iter()
        .filter(|play| {
            let direct = placement_identity(play);
            let transposed = transpose_placement_identity(play);
            let orbit_key = if direct <= transposed {
                direct
            } else {
                transposed
            };
            seen.insert(orbit_key)
        })
        .collect()
}

fn deduplicate_symmetric_root_support(
    board: &[u8; CELLS],
    plays: Vec<ScoredPlacement>,
) -> Vec<ScoredPlacement> {
    if transpose_symmetric_board(board) {
        deduplicate_transpose_orbits(plays)
    } else {
        plays
    }
}

/// Stable ordering matching Python ``sorted(..., reverse=True)`` on equal keys.
fn stable_sort_indices<F>(len: usize, mut cmp: F) -> Vec<usize>
where
    F: FnMut(usize, usize) -> std::cmp::Ordering,
{
    let mut order: Vec<usize> = (0..len).collect();
    order.sort_by(|&i, &j| match cmp(i, j) {
        std::cmp::Ordering::Equal => i.cmp(&j),
        ord => ord,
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

fn take_stable_top_until(
    plays: &[ScoredPlacement],
    cap: usize,
    cmp: impl Fn(&ScoredPlacement, &ScoredPlacement) -> std::cmp::Ordering,
    deadline: Instant,
) -> (Vec<ScoredPlacement>, bool) {
    let mut top_indices: Vec<usize> = Vec::with_capacity(cap.min(plays.len()));
    for index in 0..plays.len() {
        if Instant::now() >= deadline {
            return (
                top_indices.into_iter().map(|i| plays[i].clone()).collect(),
                true,
            );
        }
        let position = top_indices
            .iter()
            .position(|&current| cmp(&plays[index], &plays[current]).is_lt())
            .unwrap_or(top_indices.len());
        if position < cap {
            top_indices.insert(position, index);
            if top_indices.len() > cap {
                top_indices.pop();
            }
        }
    }
    (
        top_indices.into_iter().map(|i| plays[i].clone()).collect(),
        false,
    )
}

fn take_stable_equity_top_until(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: &[ScoredPlacement],
    cap: usize,
    deadline: Instant,
) -> (Vec<ScoredPlacement>, bool) {
    let mut top: Vec<(usize, f64)> = Vec::with_capacity(cap.min(plays.len()));
    for index in 0..plays.len() {
        if Instant::now() >= deadline {
            return (top.into_iter().map(|(i, _)| plays[i].clone()).collect(), true);
        }
        let equity_value = equity(board, rack_counts, &plays[index]);
        let position = top
            .iter()
            .position(|&(current, current_equity)| {
                equity_rank_precedes(plays, index, equity_value, current, current_equity)
            })
            .unwrap_or(top.len());
        if position < cap {
            top.insert(position, (index, equity_value));
            if top.len() > cap {
                top.pop();
            }
        }
    }
    (
        top.into_iter().map(|(index, _)| plays[index].clone()).collect(),
        false,
    )
}

fn equity_rank_precedes(
    plays: &[ScoredPlacement],
    candidate: usize,
    candidate_equity: f64,
    current: usize,
    current_equity: f64,
) -> bool {
    match candidate_equity
        .partial_cmp(&current_equity)
        .unwrap_or(std::cmp::Ordering::Equal)
    {
        std::cmp::Ordering::Greater => true,
        std::cmp::Ordering::Less => false,
        std::cmp::Ordering::Equal => match plays[candidate].score.cmp(&plays[current].score) {
            std::cmp::Ordering::Greater => true,
            std::cmp::Ordering::Less => false,
            std::cmp::Ordering::Equal => crate::score::tie_key_gt(&plays[candidate], &plays[current]),
        },
    }
}

fn rank_equity_score_union_cached_until(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: &[ScoredPlacement],
    candidates: usize,
    deadline: Instant,
) -> (Vec<ScoredPlacement>, bool) {
    let cap = candidates.min(plays.len());
    if cap == 0 {
        return (Vec::new(), Instant::now() >= deadline);
    }
    let mut equity_top: Vec<(usize, f64)> = Vec::with_capacity(cap);
    let mut score_top: Vec<(usize, f64)> = Vec::with_capacity(cap);
    let mut interrupted = false;

    for index in 0..plays.len() {
        if Instant::now() >= deadline {
            interrupted = true;
            break;
        }
        let equity_value = equity(board, rack_counts, &plays[index]);

        let equity_position = equity_top
            .iter()
            .position(|&(current, current_equity)| {
                equity_rank_precedes(plays, index, equity_value, current, current_equity)
            })
            .unwrap_or(equity_top.len());
        if equity_position < cap {
            equity_top.insert(equity_position, (index, equity_value));
            if equity_top.len() > cap {
                equity_top.pop();
            }
        }

        let score_position = score_top
            .iter()
            .position(|&(current, _)| cmp_score_rank(&plays[index], &plays[current]).is_lt())
            .unwrap_or(score_top.len());
        if score_position < cap {
            score_top.insert(score_position, (index, equity_value));
            if score_top.len() > cap {
                score_top.pop();
            }
        }
    }

    let mut seen = HashSet::with_capacity(cap.saturating_mul(2));
    let mut merged_indices = Vec::with_capacity(cap.saturating_mul(2));
    for &(index, equity_value) in equity_top.iter().chain(score_top.iter()) {
        let identity = placement_identity(&plays[index]);
        if seen.insert(identity) {
            merged_indices.push((index, equity_value));
        }
    }
    let order = stable_sort_indices(merged_indices.len(), |left, right| {
        let (left_index, left_equity) = merged_indices[left];
        let (right_index, right_equity) = merged_indices[right];
        match right_equity
            .partial_cmp(&left_equity)
            .unwrap_or(std::cmp::Ordering::Equal)
        {
            std::cmp::Ordering::Equal => match plays[right_index].score.cmp(&plays[left_index].score) {
                std::cmp::Ordering::Equal => {
                    if crate::score::tie_key_gt(&plays[left_index], &plays[right_index]) {
                        std::cmp::Ordering::Less
                    } else if crate::score::tie_key_gt(&plays[right_index], &plays[left_index]) {
                        std::cmp::Ordering::Greater
                    } else {
                        left.cmp(&right)
                    }
                }
                order => order,
            },
            order => order,
        }
    });
    (
        order
            .into_iter()
            .map(|index| plays[merged_indices[index].0].clone())
            .collect(),
        interrupted,
    )
}

fn rank_equity_pool_until(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: &[ScoredPlacement],
    candidates: usize,
    candidate_pool: &str,
    deadline: Instant,
    cached_equity_keys: bool,
) -> (Vec<ScoredPlacement>, bool) {
    let cap = candidates.min(plays.len());
    if candidate_pool == "equity_score_union" && cached_equity_keys {
        return rank_equity_score_union_cached_until(board, rack_counts, plays, cap, deadline);
    }
    let (by_equity, equity_interrupted) = if cached_equity_keys {
        take_stable_equity_top_until(board, rack_counts, plays, cap, deadline)
    } else {
        take_stable_top_until(
            plays,
            cap,
            |a, b| cmp_play_rank(board, rack_counts, a, b),
            deadline,
        )
    };
    if candidate_pool == "equity" || equity_interrupted {
        return (by_equity, equity_interrupted);
    }
    let (by_score, score_interrupted) =
        take_stable_top_until(plays, cap, cmp_score_rank, deadline);
    let mut seen: HashSet<Vec<(usize, usize, u8, bool)>> = HashSet::new();
    let mut merged = Vec::new();
    for play in by_equity.iter().chain(by_score.iter()) {
        if seen.insert(placement_identity(play)) {
            merged.push(play.clone());
        }
    }
    let merged = take_stable_top(&merged, merged.len(), |a, b| {
        cmp_play_rank(board, rack_counts, a, b)
    });
    (merged, score_interrupted)
}

#[derive(Clone, Copy)]
struct ParetoMoveMetrics {
    score: i32,
    leave: f64,
    exposure: f64,
}

fn pareto_dominates(a: ParetoMoveMetrics, b: ParetoMoveMetrics) -> bool {
    a.score >= b.score
        && a.leave >= b.leave
        && a.exposure <= b.exposure
        && (a.score > b.score || a.leave > b.leave || a.exposure < b.exposure)
}

fn pareto_score_leave_exposure_support(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: Vec<ScoredPlacement>,
    candidates: usize,
    deadline: Option<Instant>,
) -> Result<Vec<ScoredPlacement>, String> {
    let mut seen = HashSet::new();
    let plays = plays
        .into_iter()
        .filter(|play| seen.insert(placement_identity(play)))
        .collect::<Vec<_>>();
    if plays.is_empty() || candidates == 0 {
        return Ok(Vec::new());
    }

    // Match the current pool's exact support cardinality.
    let by_equity = take_stable_top(&plays, candidates, |a, b| {
        cmp_play_rank(board, rack_counts, a, b)
    });
    let by_score = take_stable_top(&plays, candidates, cmp_score_rank);
    let mut control_seen = HashSet::new();
    let mut control = Vec::new();
    for play in by_equity.iter().chain(by_score.iter()) {
        if control_seen.insert(placement_identity(play)) {
            control.push(play.clone());
        }
    }
    let target = control.len();
    if target == 0 {
        return Ok(control);
    }

    if deadline.is_some_and(|limit| Instant::now() >= limit) {
        return Ok(control);
    }
    let mut metrics = Vec::with_capacity(plays.len());
    for (metric_index, play) in plays.iter().enumerate() {
        if metric_index % 128 == 0 && deadline.is_some_and(|limit| Instant::now() >= limit) {
            return Ok(control);
        }
        let (letters, blanks) = remaining_letters(rack_counts, &play.placements);
        let leave = leave_value(&letters, &blanks);
        if !leave.is_finite() {
            return Err("M744 non-finite rack leave".to_string());
        }
        metrics.push(ParetoMoveMetrics {
            score: play.score,
            leave,
            exposure: exposure_penalty(board, &play.placements) / 3.0,
        });
    }

    // Peel nondominated fronts directly from the remaining points. This is
    // exactly the support produced by the full dominance graph/front peel,
    // without materializing all O(n^2) domination edges. Once a front holds
    // enough candidates, lower fronts cannot affect the selected support.
    let mut remaining: Vec<usize> = (0..plays.len()).collect();
    let mut selected = Vec::with_capacity(target);
    let mut removed = vec![false; plays.len()];
    while !remaining.is_empty() && selected.len() < target {
        if deadline.is_some_and(|limit| Instant::now() >= limit) {
            return Ok(control);
        }
        let mut front: Vec<usize> = Vec::new();
        for (scan_index, &index) in remaining.iter().enumerate() {
            if scan_index % 256 == 0 && deadline.is_some_and(|limit| Instant::now() >= limit) {
                return Ok(control);
            }
            let candidate = metrics[index];
            if front
                .iter()
                .any(|&chosen| pareto_dominates(metrics[chosen], candidate))
            {
                continue;
            }
            front.retain(|&chosen| !pareto_dominates(candidate, metrics[chosen]));
            front.push(index);
        }
        front.sort_by(|&a, &b| cmp_play_rank(board, rack_counts, &plays[a], &plays[b]));
        let needed = target - selected.len();
        let take = needed.min(front.len());
        selected.extend_from_slice(&front[..take]);
        if selected.len() == target {
            break;
        }
        for index in front {
            removed[index] = true;
        }
        remaining.retain(|&index| !removed[index]);
    }
    Ok(selected
        .into_iter()
        .map(|index| plays[index].clone())
        .collect())
}

/// Mirrors Python ``_rank_search_candidates`` (stable sort at cap boundaries).
pub fn rank_search_candidates(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: Vec<ScoredPlacement>,
    candidates: usize,
    candidate_pool: &str,
) -> Result<Vec<ScoredPlacement>, String> {
    rank_search_candidates_until(
        board,
        rack_counts,
        plays,
        candidates,
        candidate_pool,
        None,
    )
}

fn rank_search_candidates_until(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    plays: Vec<ScoredPlacement>,
    candidates: usize,
    candidate_pool: &str,
    deadline: Option<Instant>,
) -> Result<Vec<ScoredPlacement>, String> {
    if plays.is_empty() {
        return Ok(plays);
    }
    let cap = candidates.min(plays.len());
    if candidate_pool == "equity" {
        let ranked = take_stable_top(&plays, cap, |a, b| cmp_play_rank(board, rack_counts, a, b));
        return Ok(ranked);
    }
    if candidate_pool == "equity_score_union" || candidate_pool == "equity_score_union_capfill" {
        let by_equity =
            take_stable_top(&plays, cap, |a, b| cmp_play_rank(board, rack_counts, a, b));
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
    if candidate_pool == "pareto_score_leave_exposure" {
        return pareto_score_leave_exposure_support(
            board,
            rack_counts,
            plays,
            candidates,
            deadline,
        );
    }
    if candidate_pool == "equity4_score4_fill8"
        || candidate_pool == "equity4_score8"
        || candidate_pool == "equity4_score8_budget96"
        || candidate_pool == "equity4_score8_capfill"
        || candidate_pool == "equity4_score8_fill12"
        || candidate_pool == "equity_score_union_capfill"
    {
        let by_equity = take_stable_top(plays.as_slice(), 4, |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        let score_width = if candidate_pool == "equity4_score4_fill8" {
            4
        } else {
            8
        };
        let by_score = take_stable_top(plays.as_slice(), score_width, cmp_score_rank);
        let mut seen: HashSet<Vec<(usize, usize, u8, bool)>> = HashSet::new();
        let mut merged: Vec<ScoredPlacement> = Vec::new();
        for play in by_equity.iter().chain(by_score.iter()) {
            let id = placement_identity(play);
            if seen.insert(id) {
                merged.push(play.clone());
            }
        }
        let mut merged = merged;
        if candidate_pool == "equity4_score8_fill12" || candidate_pool == "equity4_score4_fill8" {
            let target_width = if candidate_pool == "equity4_score4_fill8" {
                8
            } else {
                12
            };
            let target = target_width.min(plays.len());
            if merged.len() < target {
                let fill = take_stable_top(&plays, plays.len(), |a, b| {
                    cmp_play_rank(board, rack_counts, a, b)
                });
                for play in fill {
                    if merged.len() >= target {
                        break;
                    }
                    if seen.insert(placement_identity(&play)) {
                        merged.push(play);
                    }
                }
            }
        }
        let merged = take_stable_top(&merged, merged.len(), |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        return Ok(merged);
    }
    if candidate_pool == "strategic_action_abstraction" {
        let discovery_cap = candidates.saturating_mul(4).min(plays.len());
        let by_equity = take_stable_top(&plays, discovery_cap, |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        let by_score = take_stable_top(&plays, discovery_cap, cmp_score_rank);
        let mut seen: HashSet<Vec<(usize, usize, u8, bool)>> = HashSet::new();
        let mut pool: Vec<ScoredPlacement> = Vec::new();
        for play in by_equity.iter().chain(by_score.iter()) {
            if seen.insert(placement_identity(play)) {
                pool.push(play.clone());
            }
        }
        pool = take_stable_top(&pool, pool.len(), |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        if pool.len() <= candidates.saturating_mul(2) {
            return Ok(pool);
        }

        let target = candidates.saturating_mul(2).min(pool.len());
        let features: Vec<[f64; 34]> = pool
            .iter()
            .map(|play| strategic_action_features(board, rack_counts, play))
            .collect();
        let mut selected = Vec::with_capacity(target);
        selected.push(0); // Preserve the top-equity action.
        let top_score_play = take_stable_top(&pool, 1, cmp_score_rank);
        let top_score_identity = top_score_play.first().map(placement_identity);
        let top_score = top_score_identity
            .and_then(|identity| {
                pool.iter()
                    .position(|play| placement_identity(play) == identity)
            })
            .unwrap_or(0);
        if top_score != selected[0] {
            selected.push(top_score);
        }

        while selected.len() < target {
            let mut best: Option<(usize, f64)> = None;
            for candidate in 0..pool.len() {
                if selected.contains(&candidate) {
                    continue;
                }
                let min_distance = selected
                    .iter()
                    .map(|&chosen| {
                        squared_feature_distance(&features[candidate], &features[chosen])
                    })
                    .fold(f64::INFINITY, f64::min);
                if best.map_or(true, |(_, distance)| min_distance > distance) {
                    best = Some((candidate, min_distance));
                }
                // Pool order is equity rank, then stable placement order, so
                // strict comparison implements the registered tie break.
            }
            let Some((candidate, _)) = best else { break };
            selected.push(candidate);
        }
        selected.sort_unstable();
        return Ok(selected
            .into_iter()
            .map(|index| pool[index].clone())
            .collect());
    }
    Err(candidate_pool.to_string())
}

fn strategic_action_features(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    play: &ScoredPlacement,
) -> [f64; 34] {
    let (leave_letters, leave_blanks) = remaining_letters(rack_counts, &play.placements);
    let mut counts = [0i32; 27];
    for (index, &letter) in leave_letters.iter().enumerate() {
        let tile = if leave_blanks[index] {
            26
        } else {
            letter as usize
        };
        counts[tile] += 1;
    }
    let equity_value = equity(board, rack_counts, play);
    let mut features = [0.0; 34];
    features[0] = play.score as f64 / 20.0;
    features[1] = equity_value / 20.0;
    features[2] = play.placements.len() as f64 / 3.5;
    features[3] = play.main_word.len() as f64 / 7.0;
    features[4] = if play.horizontal { 1.0 } else { 0.0 };
    features[5] = play.row as f64 / 7.0;
    features[6] = play.col as f64 / 7.0;
    for (index, count) in counts.iter().enumerate() {
        features[7 + index] = *count as f64 / 2.0;
    }
    features
}

fn squared_feature_distance(a: &[f64; 34], b: &[f64; 34]) -> f64 {
    a.iter()
        .zip(b.iter())
        .map(|(left, right)| (left - right) * (left - right))
        .sum()
}

fn gumbel_rank_prior(pool_len: usize) -> Vec<f64> {
    let normalizer = (1..=pool_len).map(|rank| 1.0 / rank as f64).sum::<f64>();
    (1..=pool_len)
        .map(|rank| (1.0 / rank as f64 / normalizer).ln())
        .collect()
}

fn gumbel_select_roots(logits: &[f64], count: usize) -> Vec<usize> {
    let mut indices = (0..logits.len()).collect::<Vec<_>>();
    indices.sort_by(|&left, &right| {
        logits[right]
            .total_cmp(&logits[left])
            .then_with(|| left.cmp(&right))
    });
    indices.truncate(count.min(indices.len()));
    indices.sort_unstable();
    indices
}

fn normalized_mean_ranks(means: &[Option<f64>]) -> Vec<f64> {
    let mut order = means
        .iter()
        .enumerate()
        .filter_map(|(index, value)| value.map(|value| (index, value)))
        .collect::<Vec<_>>();
    if order.is_empty() {
        return vec![0.5; means.len()];
    }
    order.sort_by(|(ia, a), (ib, b)| a.total_cmp(b).then_with(|| ia.cmp(ib)));
    let mut ranks = vec![0.5; means.len()];
    if order.len() == 1 {
        ranks[order[0].0] = 0.5;
        return ranks;
    }
    let mut start = 0;
    while start < order.len() {
        let mut end = start + 1;
        while end < order.len() && order[end].1 == order[start].1 {
            end += 1;
        }
        let average_rank = (start + end - 1) as f64 / 2.0;
        let normalized = average_rank / (order.len() - 1) as f64;
        for &(index, _) in &order[start..end] {
            ranks[index] = normalized;
        }
        start = end;
    }
    ranks
}

fn gumbel_final_scores(logits: &[f64], q_ranks: &[f64]) -> Vec<f64> {
    logits
        .iter()
        .zip(q_ranks)
        .map(|(logit, q)| logit + q)
        .collect()
}

/// Fixed opt-in O02 nested opponent reply policy constants (predeclared).
const COUNTER_EXPOSURE_REPLY_TOPK: usize = 4;
const COUNTER_EXPOSURE_COMMON_RACKS: usize = 2;
const COUNTER_EXPOSURE_COUNTER_RACK_SIZE: usize = 7;
const COUNTER_EXPOSURE_MIN_BAG: usize = 20;
const COUNTER_EXPOSURE_WEIGHT: f64 = 1.0;

pub const BINGO_ACCESS_WORLDS: usize = 4;
pub const BINGO_ACCESS_DRAWS_PER_WORLD: usize = 8;

static SEVEN_LETTER_WORD_PATTERNS: Mutex<Option<HashSet<[u8; 27]>>> = Mutex::new(None);

pub fn clear_bingo_access_pattern_cache() {
    if let Ok(mut slot) = SEVEN_LETTER_WORD_PATTERNS.lock() {
        *slot = None;
    }
}

fn unseen_letter_counts(unseen: &[(String, u32)]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for (token, count) in unseen {
        let idx = if token == "?" {
            26
        } else if token.len() == 1 && token.as_bytes()[0].is_ascii_uppercase() {
            (token.as_bytes()[0] - b'A') as usize
        } else {
            continue;
        };
        counts[idx] += *count as i32;
    }
    counts
}

fn subtract_counts(base: &[i32; 27], remove: &[i32; 27]) -> [i32; 27] {
    let mut out = [0i32; 27];
    for i in 0..27 {
        out[i] = base[i] - remove[i];
    }
    out
}

fn apply_placements_to_board(
    board: &[u8; CELLS],
    placements: &[(usize, usize, u8, bool)],
) -> [u8; CELLS] {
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

fn hash_counts_pair(seed: u64, a: u64, b: u64) -> u64 {
    let mut state = seed
        ^ a.wrapping_mul(0x9e3779b97f4a7c15)
        ^ b.wrapping_mul(0xbf58476d1ce4e5b9);
    splitmix64(&mut state)
}

fn sample_rack_from_counts(
    pool: &[i32; 27],
    size: usize,
    state: &mut u64,
) -> [i32; 27] {
    let mut remaining = [0u64; 27];
    for i in 0..27 {
        remaining[i] = pool[i].max(0) as u64;
    }
    let mut rack = [0i32; 27];
    for _ in 0..size {
        let total: u64 = remaining.iter().sum();
        if total == 0 {
            break;
        }
        let mut draw = splitmix64(state) % total;
        for i in 0..27 {
            if draw < remaining[i] {
                rack[i] += 1;
                remaining[i] -= 1;
                break;
            }
            draw -= remaining[i];
        }
    }
    rack
}

fn sample_rack_prefix_tokens(
    pool: &[i32; 27],
    max_len: usize,
    state: &mut u64,
) -> Vec<usize> {
    let mut remaining = [0u64; 27];
    for i in 0..27 {
        remaining[i] = pool[i].max(0) as u64;
    }
    let mut tokens = Vec::with_capacity(max_len);
    for _ in 0..max_len {
        let total: u64 = remaining.iter().sum();
        if total == 0 {
            break;
        }
        let mut draw = splitmix64(state) % total;
        for i in 0..27 {
            if draw < remaining[i] {
                tokens.push(i);
                remaining[i] -= 1;
                break;
            }
            draw -= remaining[i];
        }
    }
    tokens
}

fn rack_supports_seven_letter_word(rack: &[i32; 27], patterns: &HashSet<[u8; 27]>) -> bool {
    let blanks = rack[26].clamp(0, 2) as usize;
    let mut base = [0u8; 27];
    for i in 0..26 {
        base[i] = rack[i].clamp(0, 255) as u8;
    }
    match blanks {
        0 => patterns.contains(&base),
        1 => {
            for letter in 0..26 {
                let mut candidate = base;
                candidate[letter] += 1;
                if patterns.contains(&candidate) {
                    return true;
                }
            }
            false
        }
        2 => {
            for first in 0..26 {
                let mut candidate = base;
                candidate[first] += 1;
                for second in first..26 {
                    candidate[second] += 1;
                    if patterns.contains(&candidate) {
                        return true;
                    }
                    candidate[second] -= 1;
                }
            }
            false
        }
        _ => false,
    }
}

/// Compute per-candidate incremental bingo-access probability beyond a
/// rack-only prior, using sampled opponent replies and refill draws.
#[allow(clippy::too_many_arguments)]
pub fn bingo_access_residuals(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    candidate_placements: &[Vec<(usize, usize, u8, bool)>],
    seed: u64,
    time_budget_ms: Option<f64>,
    trie: &Trie,
) -> PyResult<(Vec<f64>, bool)> {
    let started = Instant::now();
    let budget_expired = |started: &Instant| {
        time_budget_ms.is_some_and(|budget| distance_ms(*started) >= budget)
    };
    let available = unseen_letter_counts(unseen);
    let total_unseen: i32 = available.iter().sum();
    if total_unseen < opponent_rack_size as i32 {
        return Err(PyValueError::new_err(
            "bingo access residual: unseen smaller than opponent rack",
        ));
    }
    let mut pattern_guard = SEVEN_LETTER_WORD_PATTERNS
        .lock()
        .map_err(|_| PyValueError::new_err("bingo access pattern cache poisoned"))?;
    if pattern_guard.is_none() {
        let mut set = HashSet::new();
        for pattern in trie.bingo_rack_patterns() {
            if pattern[26] == 0 {
                set.insert(pattern);
            }
        }
        *pattern_guard = Some(set);
    }
    let prior_patterns = pattern_guard.as_ref().expect("pattern cache initialized");
    // Opponent racks are common across candidates for each sampled world.
    let mut opponent_worlds: Vec<[i32; 27]> = Vec::with_capacity(BINGO_ACCESS_WORLDS);
    for world in 0..BINGO_ACCESS_WORLDS {
        let mut rng = hash_counts_pair(seed, world as u64, 0xB16B00B5);
        opponent_worlds.push(sample_rack_from_counts(
            &available,
            opponent_rack_size,
            &mut rng,
        ));
    }
    // Common refill-draw token sequences per sampled opponent world. The
    // first `draw_count` tokens are a uniform draw of that size; candidates
    // with different play lengths share the same underlying draw order.
    let mut world_draw_tokens: Vec<Vec<Vec<usize>>> =
        Vec::with_capacity(BINGO_ACCESS_WORLDS);
    for (world_index, opponent_rack) in opponent_worlds.iter().enumerate() {
        let residual_pool = subtract_counts(&available, opponent_rack);
        let mut draws = Vec::with_capacity(BINGO_ACCESS_DRAWS_PER_WORLD);
        for draw_index in 0..BINGO_ACCESS_DRAWS_PER_WORLD {
            let mut draw_rng = hash_counts_pair(
                seed,
                ((world_index as u64) << 16) | draw_index as u64,
                0x0D1B0A6E,
            );
            draws.push(sample_rack_prefix_tokens(&residual_pool, 7, &mut draw_rng));
        }
        world_draw_tokens.push(draws);
    }
    let mut residuals = Vec::with_capacity(candidate_placements.len());
    let mut completed = true;
    for (candidate_index, placements) in candidate_placements.iter().enumerate() {
        if budget_expired(&started) {
            completed = false;
            break;
        }
        let draw_count = placements.len();
        if draw_count == 0 || draw_count > 7 {
            residuals.push(0.0);
            continue;
        }
        let mut placed_counts = [0i32; 27];
        for &(_, _, letter_idx, is_blank) in placements {
            placed_counts[if is_blank { 26 } else { letter_idx as usize }] += 1;
        }
        let leave_counts = subtract_counts(rack_counts, &placed_counts);
        if leave_counts.iter().any(|&value| value < 0) {
            residuals.push(0.0);
            continue;
        }
        let board_after = apply_placements_to_board(board, placements);
        let masks_after = pack_cross_masks(&board_after, trie);
        if budget_expired(&started) {
            completed = false;
            break;
        }
        let mut diff_sum = 0.0f64;
        let mut sample_count = 0usize;
        for (world_index, opponent_rack) in opponent_worlds.iter().enumerate() {
            if budget_expired(&started) {
                completed = false;
                break;
            }
            let reply = generate_plays_best(&board_after, opponent_rack, &masks_after, trie).best;
            let (board_after_reply, masks_after_reply) = match reply {
                Some(reply_move) if !reply_move.placements.is_empty() => {
                    let next = apply_placements_to_board(&board_after, &reply_move.placements);
                    let masks = pack_cross_masks(&next, trie);
                    (next, masks)
                }
                _ => (board_after, masks_after.clone()),
            };
            if budget_expired(&started) {
                completed = false;
                break;
            }
            for tokens in world_draw_tokens[world_index].iter() {
                if budget_expired(&started) {
                    completed = false;
                    break;
                }
                let mut next_rack = leave_counts;
                for &letter_idx in tokens.iter().take(draw_count) {
                    next_rack[letter_idx] += 1;
                }
                let access = rack_has_legal_bingo_fast(
                    &board_after_reply,
                    &masks_after_reply,
                    &next_rack,
                    trie,
                );
                let prior = rack_supports_seven_letter_word(&next_rack, prior_patterns);
                diff_sum += f64::from(access as u8) - f64::from(prior as u8);
                sample_count += 1;
            }
            if !completed {
                break;
            }
        }
        if !completed {
            break;
        }
        residuals.push(diff_sum / sample_count.max(1) as f64);
    }
    if residuals.len() != candidate_placements.len() {
        residuals.resize(candidate_placements.len(), 0.0);
    }
    Ok((residuals, completed))
}

fn distance_ms(started: Instant) -> f64 {
    started.elapsed().as_secs_f64() * 1000.0
}

pub const MLMC_LEVEL1_WORLDS: usize = 8;
pub const MLMC_LEVEL2_WORLDS: usize = 2;
const MLMC_BAG_PREFIX_TOKENS: usize = 16;

fn subtract_placements_counts(
    base: &[i32; 27],
    placements: &[(usize, usize, u8, bool)],
) -> [i32; 27] {
    let mut out = *base;
    for &(_, _, letter_idx, is_blank) in placements {
        let idx = if is_blank { 26 } else { letter_idx as usize };
        out[idx] -= 1;
    }
    out
}

fn add_index_tokens(base: &[i32; 27], tokens: &[usize]) -> [i32; 27] {
    let mut out = *base;
    for &idx in tokens {
        if idx < 27 {
            out[idx] += 1;
        }
    }
    out
}

struct MlMcWorld {
    opponent_rack: [i32; 27],
    bag_prefix: Vec<usize>,
}

/// Multilevel Monte Carlo continuation over complete turn pairs.
/// Level 1: cheap value after the first opponent reply (net spread + leave
/// differential at that horizon) over `level1_worlds` coherent public deals.
/// Level 2: correction `V2 - V1` over the first `level2_worlds` matched paths
/// after simulating one more complete turn pair with actor-local policies.
#[allow(clippy::too_many_arguments)]
pub fn mlmc_turn_pair_values(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    candidate_placements: &[Vec<(usize, usize, u8, bool)>],
    candidate_scores: &[i32],
    seed: u64,
    time_budget_ms: Option<f64>,
    level1_worlds: usize,
    level2_worlds: usize,
    trie: &Trie,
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
    if level1_worlds == 0 || level2_worlds == 0 || level2_worlds > level1_worlds {
        return Err(PyValueError::new_err(
            "mlmc requires 1 <= level2_worlds <= level1_worlds",
        ));
    }
    let started = Instant::now();
    let expired = |started: &Instant| {
        time_budget_ms.is_some_and(|budget| distance_ms(*started) >= budget)
    };
    let available = unseen_letter_counts(unseen);
    let total_unseen: i32 = available.iter().sum();
    if total_unseen < opponent_rack_size as i32 {
        return Err(PyValueError::new_err(
            "mlmc: unseen smaller than opponent rack",
        ));
    }
    let mut worlds = Vec::with_capacity(level1_worlds);
    for world_index in 0..level1_worlds {
        if expired(&started) {
            return Ok((
                vec![0.0; candidate_placements.len()],
                vec![0.0; candidate_placements.len()],
                vec![0.0; candidate_placements.len()],
                vec![0.0; candidate_placements.len()],
                false,
                0.0,
                0.0,
                0,
                0,
            ));
        }
        let mut rng = hash_counts_pair(seed, world_index as u64, 0x5A17_0A11);
        let opponent_rack = sample_rack_from_counts(&available, opponent_rack_size, &mut rng);
        let residual_pool = subtract_counts(&available, &opponent_rack);
        let bag_prefix = sample_rack_prefix_tokens(
            &residual_pool,
            MLMC_BAG_PREFIX_TOKENS,
            &mut rng,
        );
        worlds.push(MlMcWorld {
            opponent_rack,
            bag_prefix,
        });
    }
    let candidate_count = candidate_placements.len();
    let mut values = vec![0.0f64; candidate_count];
    let mut v1_means = vec![0.0f64; candidate_count];
    let mut paired_v1_means = vec![0.0f64; candidate_count];
    let mut paired_v2_means = vec![0.0f64; candidate_count];
    let mut level1_ms = 0.0f64;
    let mut level2_ms = 0.0f64;
    let mut completed = true;
    let mut completed_worlds1 = 0u32;
    let mut completed_worlds2 = 0u32;
    for (candidate_index, placements) in candidate_placements.iter().enumerate() {
        if expired(&started) {
            completed = false;
            break;
        }
        let draw_count = placements.len();
        if draw_count == 0 || draw_count > 7 {
            completed = false;
            break;
        }
        let l1_started = Instant::now();
        let leave_counts = subtract_placements_counts(rack_counts, placements);
        if leave_counts.iter().any(|&value| value < 0) {
            completed = false;
            break;
        }
        let board_after = apply_placements_to_board(board, placements);
        let masks_after = pack_cross_masks(&board_after, trie);
        let root_score = *candidate_scores
            .get(candidate_index)
            .ok_or_else(|| PyValueError::new_err("mlmc: missing candidate score"))?
            as f64;
        let leave_a = rack_counts_to_leave(&leave_counts);
        level1_ms += l1_started.elapsed().as_secs_f64() * 1000.0;
        let mut v1_sum = 0.0f64;
        let mut paired_v1_sum = 0.0f64;
        let mut paired_v2_sum = 0.0f64;
        for (world_index, world) in worlds.iter().enumerate() {
            if expired(&started) {
                completed = false;
                break;
            }
            let l1_world_started = Instant::now();
            let reply =
                generate_plays_best(&board_after, &world.opponent_rack, &masks_after, trie)
                    .best;
            let reply_score = reply.as_ref().map(|play| play.score).unwrap_or(0);
            let opp_leave_counts = match &reply {
                Some(reply_play) => {
                    subtract_placements_counts(&world.opponent_rack, &reply_play.placements)
                }
                None => world.opponent_rack,
            };
            let opp_leave_b1 = rack_counts_to_leave(&opp_leave_counts);
            let v1 = root_score - reply_score as f64 + leave_a - opp_leave_b1;
            level1_ms += l1_world_started.elapsed().as_secs_f64() * 1000.0;
            v1_sum += v1;
            if world_index < level2_worlds {
                let l2_world_started = Instant::now();
                let (board_b1, masks_b1) = match &reply {
                    Some(reply_play) if !reply_play.placements.is_empty() => {
                        let next = apply_placements_to_board(
                            &board_after,
                            &reply_play.placements,
                        );
                        let masks = pack_cross_masks(&next, trie);
                        (next, masks)
                    }
                    _ => (board_after, masks_after.clone()),
                };
                if world.bag_prefix.len() < draw_count {
                    completed = false;
                    break;
                }
                let our_draw_tokens = &world.bag_prefix[..draw_count];
                let rack1 = add_index_tokens(&leave_counts, our_draw_tokens);
                let opp_draw_count = reply
                    .as_ref()
                    .map(|play| play.placements.len())
                    .unwrap_or(0);
                if world.bag_prefix.len() < draw_count + opp_draw_count {
                    completed = false;
                    break;
                }
                let opponent_draw_tokens =
                    &world.bag_prefix[draw_count..draw_count + opp_draw_count];
                let opp_rack1 = add_index_tokens(&opp_leave_counts, opponent_draw_tokens);
                let our_counter =
                    generate_plays_best_static_equity(&board_b1, &rack1, &masks_b1, trie)
                        .best;
                let (counter_score, counter_leave, board_c, masks_c) = match &our_counter {
                    Some(counter_play) if !counter_play.placements.is_empty() => {
                        let leave_letters = subtract_placements_counts(
                            &rack1,
                            &counter_play.placements,
                        );
                        let next = apply_placements_to_board(
                            &board_b1,
                            &counter_play.placements,
                        );
                        let masks = pack_cross_masks(&next, trie);
                        (
                            counter_play.score,
                            rack_counts_to_leave(&leave_letters),
                            next,
                            masks,
                        )
                    }
                    _ => (0, rack_counts_to_leave(&rack1), board_b1, masks_b1),
                };
                let reply2 =
                    generate_plays_best(&board_c, &opp_rack1, &masks_c, trie).best;
                let reply2_score = reply2.as_ref().map(|play| play.score).unwrap_or(0);
                let opp_leave_d2 = match &reply2 {
                    Some(play) => rack_counts_to_leave(&subtract_placements_counts(
                        &opp_rack1,
                        &play.placements,
                    )),
                    None => rack_counts_to_leave(&opp_rack1),
                };
                let v2 = root_score - reply_score as f64 + counter_score as f64
                    - reply2_score as f64 + counter_leave - opp_leave_d2;
                level2_ms += l2_world_started.elapsed().as_secs_f64() * 1000.0;
                paired_v1_sum += v1;
                paired_v2_sum += v2;
            }
        }
        if !completed {
            break;
        }
        let v1_mean = v1_sum / level1_worlds as f64;
        let paired_v1_mean = paired_v1_sum / level2_worlds as f64;
        let paired_v2_mean = paired_v2_sum / level2_worlds as f64;
        let correction_mean = paired_v2_mean - paired_v1_mean;
        values[candidate_index] = v1_mean + correction_mean;
        v1_means[candidate_index] = v1_mean;
        paired_v1_means[candidate_index] = paired_v1_mean;
        paired_v2_means[candidate_index] = paired_v2_mean;
    }
    if !completed {
        values.fill(0.0);
    } else {
        completed_worlds1 = level1_worlds as u32;
        completed_worlds2 = level2_worlds as u32;
    }
    Ok((
        values,
        v1_means,
        paired_v1_means,
        paired_v2_means,
        completed,
        level1_ms,
        level2_ms,
        completed_worlds1,
        completed_worlds2,
    ))
}



pub const G01_RACK_DRAWS: usize = 32;
pub const G01_SHRINK_Z: f64 = 0.25;

fn canonical_board_d4(board: &[u8; CELLS]) -> [u8; CELLS] {
    let mut best = [0u8; CELLS];
    for transform in 0..8usize {
        let mut out = [0u8; CELLS];
        for row in 0..BOARD_SIZE {
            for col in 0..BOARD_SIZE {
                let (nr, nc) = match transform {
                    0 => (row, col),
                    1 => (col, BOARD_SIZE - 1 - row),
                    2 => (BOARD_SIZE - 1 - row, BOARD_SIZE - 1 - col),
                    3 => (BOARD_SIZE - 1 - col, row),
                    4 => (row, BOARD_SIZE - 1 - col),
                    5 => (BOARD_SIZE - 1 - row, col),
                    6 => (col, row),
                    _ => (BOARD_SIZE - 1 - col, BOARD_SIZE - 1 - row),
                };
                out[nr * BOARD_SIZE + nc] = board[row * BOARD_SIZE + col];
            }
        }
        if transform == 0 || out < best {
            best = out;
        }
    }
    best
}

fn placement_lex_key(placements: &[(usize, usize, u8, bool)]) -> Vec<(usize, usize, u8, bool)> {
    let mut key = placements.to_vec();
    key.sort_unstable();
    key
}

fn mean_and_se(values: &[f64]) -> (f64, f64) {
    if values.is_empty() {
        return (0.0, 0.0);
    }
    let mean = values.iter().sum::<f64>() / values.len() as f64;
    if values.len() < 2 {
        return (mean, 0.0);
    }
    let variance = values
        .iter()
        .map(|value| (value - mean) * (value - mean))
        .sum::<f64>()
        / (values.len() - 1) as f64;
    (mean, (variance / values.len() as f64).sqrt())
}

/// G01: after the guarded base choice, reopen all legal placements with the
/// identical raw score and physical tile multiset (including blanks), dedupe
/// boards modulo true D4 board symmetries, and select an alternative only if
/// its paired reduction in expected opponent max-score exposure survives a
/// one-standard-error shrink toward the incumbent.
#[allow(clippy::too_many_arguments)]
pub fn g01_geometry_alternative(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    base_placements: &[(usize, usize, u8, bool)],
    base_score: i32,
    seed: u64,
    time_budget_ms: Option<f64>,
    trie: &Trie,
) -> PyResult<(
    Option<ScoredPlacement>,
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
    let started = Instant::now();
    let expired = |started: &Instant| {
        time_budget_ms.is_some_and(|budget| distance_ms(*started) >= budget)
    };
    if base_placements.is_empty() || base_placements.len() > 7 {
        return Ok((None, true, false, 0, 0.0, 0.0, 0.0, 0.0, 0, 0.0));
    }
    let mut spent_counts = [0i32; 27];
    for &(_, _, letter_idx, is_blank) in base_placements {
        spent_counts[if is_blank { 26 } else { letter_idx as usize }] += 1;
    }
    let leave_counts = subtract_placements_counts(rack_counts, base_placements);
    if leave_counts.iter().any(|&value| value < 0) {
        return Err(PyValueError::new_err("g01 base placements exceed rack"));
    }
    let masks_before = pack_cross_masks(board, trie);
    let base_board = apply_placements_to_board(board, base_placements);
    let incumbent_key = canonical_board_d4(&base_board);
    let spent_total = base_placements.len();
    let all = generate_plays_all(board, &spent_counts, &masks_before, trie);
    let mut alternatives: BTreeMap<[u8; CELLS], ScoredPlacement> = BTreeMap::new();
    for play in all.plays {
        if play.placements.len() != spent_total || play.score != base_score {
            continue;
        }
        let board_after = apply_placements_to_board(board, &play.placements);
        let key = canonical_board_d4(&board_after);
        if key == incumbent_key {
            continue;
        }
        match alternatives.get(&key) {
            Some(existing)
                if placement_lex_key(&existing.placements)
                    <= placement_lex_key(&play.placements) => {}
            _ => {
                alternatives.insert(key, play);
            }
        }
    }
    let distinct_other_boards = alternatives.len() as u32;
    if alternatives.is_empty() {
        return Ok((
            None,
            true,
            false,
            0,
            0.0,
            0.0,
            0.0,
            0.0,
            0,
            distance_ms(started),
        ));
    }
    let available = unseen_letter_counts(unseen);
    let mut rack_draws: Vec<[i32; 27]> = Vec::with_capacity(G01_RACK_DRAWS);
    for draw_index in 0..G01_RACK_DRAWS {
        let mut rng = hash_counts_pair(seed, draw_index as u64, 0x6017_0E0A);
        rack_draws.push(sample_rack_from_counts(
            &available,
            opponent_rack_size,
            &mut rng,
        ));
    }
    let masks_base = pack_cross_masks(&base_board, trie);
    let mut incumbent_scores = Vec::with_capacity(G01_RACK_DRAWS);
    for rack in rack_draws.iter() {
        if expired(&started) {
            return Ok((
                None,
                false,
                true,
                distinct_other_boards,
                0.0,
                0.0,
                0.0,
                0.0,
                0,
                distance_ms(started),
            ));
        }
        incumbent_scores.push(
            generate_plays_max_score(&base_board, rack, &masks_base, trie).max_score as f64,
        );
    }
    let (incumbent_mean, _) = mean_and_se(&incumbent_scores);
    let mut best_shrunk = f64::NEG_INFINITY;
    let mut best_improvement = 0.0;
    let mut best_alt_mean = incumbent_mean;
    let mut best_placement: Option<ScoredPlacement> = None;
    for play in alternatives.values() {
        if expired(&started) {
            return Ok((
                None,
                false,
                true,
                distinct_other_boards,
                0.0,
                0.0,
                0.0,
                0.0,
                0,
                distance_ms(started),
            ));
        }
        let board_alt = apply_placements_to_board(board, &play.placements);
        let masks_alt = pack_cross_masks(&board_alt, trie);
        let mut diffs = Vec::with_capacity(G01_RACK_DRAWS);
        let mut alt_scores = Vec::with_capacity(G01_RACK_DRAWS);
        for (draw_index, rack) in rack_draws.iter().enumerate() {
            if expired(&started) {
                return Ok((
                    None,
                    false,
                    true,
                    distinct_other_boards,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    0,
                    distance_ms(started),
                ));
            }
            let score =
                generate_plays_max_score(&board_alt, rack, &masks_alt, trie).max_score as f64;
            alt_scores.push(score);
            diffs.push(incumbent_scores[draw_index] - score);
        }
        let (mean_improvement, se) = mean_and_se(&diffs);
        let shrunk_improvement = mean_improvement - G01_SHRINK_Z * se;
        if shrunk_improvement > best_shrunk {
            best_shrunk = shrunk_improvement;
            best_improvement = mean_improvement;
            best_alt_mean = alt_scores.iter().sum::<f64>() / alt_scores.len() as f64;
            best_placement = Some(play.clone());
        }
    }
    let selected = if best_shrunk > 0.0 {
        best_placement
    } else {
        None
    };
    let (selected_mean, improvement, shrunk) = if selected.is_some() {
        (best_alt_mean, best_improvement, best_shrunk)
    } else {
        (incumbent_mean, 0.0, best_shrunk)
    };
    Ok((
        selected,
        true,
        true,
        distinct_other_boards,
        incumbent_mean,
        selected_mean,
        improvement,
        shrunk,
        G01_RACK_DRAWS as u32,
        distance_ms(started),
    ))
}

#[derive(Clone, Copy, Default)]
pub struct CounterExposureStats {
    pub active_decisions: u64,
    pub reply_trials: u64,
    pub reply_switches: u64,
    pub root_comparisons: u64,
    pub root_switches: u64,
    pub counter_racks_sampled: u64,
    pub elapsed_ms: f64,
    pub fallback: bool,
}

struct CounterExposureReplyResult {
    reply: Option<ScoredPlacement>,
    reply_score: i32,
    baseline_reply: Option<ScoredPlacement>,
    baseline_score: i32,
    reply_switched: bool,
    counter_racks_sampled: u64,
    interrupted: bool,
}

fn splitmix64(state: &mut u64) -> u64 {
    *state = state.wrapping_add(0x9e3779b97f4a7c15);
    let mut value = *state;
    value = (value ^ (value >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    value = (value ^ (value >> 27)).wrapping_mul(0x94d049bb133111eb);
    value ^ (value >> 31)
}

fn counter_exposure_seed(
    game_seed: u64,
    board_after: &[u8; CELLS],
    total_counts: &[i32; 27],
    reply_counts: &[i32; 27],
) -> u64 {
    let mut hash = 0xcbf29ce484222325u64;
    let mix_bytes = |hash: &mut u64, bytes: &[u8]| {
        for &byte in bytes {
            *hash ^= u64::from(byte);
            *hash = hash.wrapping_mul(0x100000001b3);
        }
    };
    mix_bytes(&mut hash, &game_seed.to_le_bytes());
    mix_bytes(&mut hash, board_after);
    for &count in total_counts.iter() {
        mix_bytes(&mut hash, &count.to_le_bytes());
    }
    for &count in reply_counts.iter() {
        mix_bytes(&mut hash, &count.to_le_bytes());
    }
    hash
}

fn sample_counter_rack_counts(pool_counts: &[i32; 27], seed: u64, draw: u64) -> [i32; 27] {
    let mut state = seed ^ draw.wrapping_mul(0xd1b54a32d192ed03);
    let mut remaining: [u64; 27] = [0; 27];
    for index in 0..27 {
        remaining[index] = pool_counts[index].max(0) as u64;
    }
    let mut rack = [0i32; 27];
    for _ in 0..COUNTER_EXPOSURE_COUNTER_RACK_SIZE {
        let total: u64 = remaining.iter().sum();
        if total == 0 {
            break;
        }
        let mut draw_value = splitmix64(&mut state) % total;
        for index in 0..27 {
            if draw_value < remaining[index] {
                rack[index] += 1;
                remaining[index] -= 1;
                break;
            }
            draw_value -= remaining[index];
        }
    }
    rack
}

fn board_tile_counts(board: &[u8; CELLS]) -> [i32; 27] {
    let mut counts = [0i32; 27];
    for &cell in board.iter() {
        if let Some((letter_idx, is_blank)) = cell_letter(cell) {
            if is_blank {
                counts[26] += 1;
            } else {
                counts[letter_idx as usize] += 1;
            }
        }
    }
    counts
}

fn total_inventory_counts(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
) -> [i32; 27] {
    let mut counts = board_tile_counts(board);
    for index in 0..27 {
        counts[index] += rack_counts[index];
    }
    for (token, count) in unseen {
        if let Some(tile) = Tile::from_token(token) {
            let index = if tile.rack_blank || tile.is_blank {
                26
            } else {
                tile.letter_idx as usize
            };
            counts[index] += *count as i32;
        }
    }
    counts
}

fn counts_to_tokens(counts: &[i32; 27]) -> Vec<String> {
    let mut tokens = Vec::new();
    for index in 0..26 {
        let token = ((b'A' + index as u8) as char).to_string();
        for _ in 0..counts[index].max(0) {
            tokens.push(token.clone());
        }
    }
    for _ in 0..counts[26].max(0) {
        tokens.push("?".to_string());
    }
    tokens
}

fn past_native_deadline(started: Instant, deadline_ms: Option<f64>) -> bool {
    deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit)
}

#[allow(clippy::too_many_arguments)]
fn counter_exposure_reply(
    board_after: &[u8; CELLS],
    board_after_counts: &[i32; 27],
    reply_counts: &[i32; 27],
    reply_masks: &[u32],
    trie: &Trie,
    total_counts: &[i32; 27],
    game_seed: u64,
    started: Instant,
    deadline_ms: Option<f64>,
) -> PyResult<CounterExposureReplyResult> {
    if past_native_deadline(started, deadline_ms) {
        return Ok(CounterExposureReplyResult {
            reply: None,
            reply_score: 0,
            baseline_reply: None,
            baseline_score: 0,
            reply_switched: false,
            counter_racks_sampled: 0,
            interrupted: true,
        });
    }
    // Common counter racks come only from the opponent's information set:
    // total inventory - visible board after our move - opponent's own rack.
    // They use an internal deterministic public-info stream, never the root
    // opponent-rack RNG and never our private leave/refill partition.
    let mut pool_counts = [0i32; 27];
    for index in 0..27 {
        let remaining = total_counts[index]
            - board_after_counts[index]
            - reply_counts[index];
        if remaining < 0 {
            return Err(PyValueError::new_err(
                "counter exposure pool invariant violated",
            ));
        }
        pool_counts[index] = remaining;
    }
    let pool_size: i32 = pool_counts.iter().sum();
    if pool_size < COUNTER_EXPOSURE_COUNTER_RACK_SIZE as i32 {
        return Err(PyValueError::new_err(
            "counter exposure pool smaller than counter rack",
        ));
    }
    let nested_seed = counter_exposure_seed(
        game_seed,
        board_after,
        total_counts,
        reply_counts,
    );
    let mut counter_racks: Vec<[i32; 27]> =
        Vec::with_capacity(COUNTER_EXPOSURE_COMMON_RACKS);
    let mut counter_racks_sampled = 0u64;
    for draw in 0..COUNTER_EXPOSURE_COMMON_RACKS as u64 {
        if past_native_deadline(started, deadline_ms) {
            return Ok(CounterExposureReplyResult {
                reply: None,
                reply_score: 0,
                baseline_reply: None,
                baseline_score: 0,
                reply_switched: false,
                counter_racks_sampled,
                interrupted: true,
            });
        }
        counter_racks.push(sample_counter_rack_counts(&pool_counts, nested_seed, draw));
        counter_racks_sampled += 1;
    }
    if past_native_deadline(started, deadline_ms) {
        return Ok(CounterExposureReplyResult {
            reply: None,
            reply_score: 0,
            baseline_reply: None,
            baseline_score: 0,
            reply_switched: false,
            counter_racks_sampled,
            interrupted: true,
        });
    }
    let baseline_reply = generate_plays_best(board_after, reply_counts, reply_masks, trie).best;
    let baseline_score = baseline_reply
        .as_ref()
        .map(|reply| reply.score)
        .unwrap_or(0);
    if past_native_deadline(started, deadline_ms) {
        return Ok(CounterExposureReplyResult {
            reply: None,
            reply_score: 0,
            baseline_reply: None,
            baseline_score: 0,
            reply_switched: false,
            counter_racks_sampled,
            interrupted: true,
        });
    }
    let topk = generate_plays_topk_static_equity(
        board_after,
        reply_counts,
        reply_masks,
        trie,
        COUNTER_EXPOSURE_REPLY_TOPK,
    );
    if past_native_deadline(started, deadline_ms) {
        return Ok(CounterExposureReplyResult {
            reply: None,
            reply_score: 0,
            baseline_reply: None,
            baseline_score: 0,
            reply_switched: false,
            counter_racks_sampled,
            interrupted: true,
        });
    }
    let mut best_reply: Option<ScoredPlacement> = None;
    let mut best_value = f64::NEG_INFINITY;
    for (static_equity, reply) in topk {
        if past_native_deadline(started, deadline_ms) {
            return Ok(CounterExposureReplyResult {
                reply: None,
                reply_score: 0,
                baseline_reply: None,
                baseline_score: 0,
                reply_switched: false,
                counter_racks_sampled,
                interrupted: true,
            });
        }
        let mut board_after_reply = *board_after;
        for &(row, col, letter_idx, is_blank) in &reply.placements {
            let tile = Tile {
                letter_idx,
                is_blank,
                rack_blank: false,
            };
            board_after_reply[row * BOARD_SIZE + col] = tile.to_board_cell();
        }
        let reply_masks_after = pack_cross_masks(&board_after_reply, trie);
        let mut exposure_sum = 0.0f64;
        for counter_rack in counter_racks.iter() {
            if past_native_deadline(started, deadline_ms) {
                return Ok(CounterExposureReplyResult {
                    reply: None,
                    reply_score: 0,
                    baseline_reply: None,
                    baseline_score: 0,
                    reply_switched: false,
                    counter_racks_sampled,
                    interrupted: true,
                });
            }
            exposure_sum += generate_plays_max_score(
                &board_after_reply,
                counter_rack,
                &reply_masks_after,
                trie,
            )
            .max_score as f64;
        }
        let expected_counter_score = exposure_sum / counter_racks.len() as f64;
        let rerank_value =
            static_equity - COUNTER_EXPOSURE_WEIGHT * expected_counter_score;
        if best_reply.is_none() || rerank_value > best_value {
            best_value = rerank_value;
            best_reply = Some(reply);
        }
    }
    let reply_switched = match (&best_reply, &baseline_reply) {
        (Some(chosen), Some(base)) => {
            chosen.score != base.score || chosen.placements != base.placements
        }
        (None, None) => false,
        _ => true,
    };
    let reply_score = best_reply.as_ref().map(|reply| reply.score).unwrap_or(0);
    Ok(CounterExposureReplyResult {
        reply: best_reply,
        reply_score,
        baseline_reply,
        baseline_score,
        reply_switched,
        counter_racks_sampled,
        interrupted: false,
    })
}

pub fn diagnostic_counter_exposure_reply(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    root_placements: &[(usize, usize, u8, bool)],
    opponent_rack_tokens: &[String],
    seed: u64,
    trie: &Trie,
) -> PyResult<(Option<(i32, Vec<(usize, usize, u8, bool)>)>, i32, bool, u64)> {
    let total_counts = total_inventory_counts(board, rack_counts, unseen);
    let mut board_after = *board;
    for &(row, col, letter_idx, is_blank) in root_placements {
        let tile = Tile {
            letter_idx,
            is_blank,
            rack_blank: false,
        };
        board_after[row * BOARD_SIZE + col] = tile.to_board_cell();
    }
    let board_after_counts = board_tile_counts(&board_after);
    let reply_counts = rack_counts_from_tokens(opponent_rack_tokens);
    let reply_masks = pack_cross_masks(&board_after, trie);
    let started = Instant::now();
    let result = counter_exposure_reply(
        &board_after,
        &board_after_counts,
        &reply_counts,
        &reply_masks,
        trie,
        &total_counts,
        seed,
        started,
        None,
    )?;
    Ok((
        result
            .reply
            .map(|reply| (reply.score, reply.placements)),
        result.baseline_score,
        result.reply_switched,
        result.counter_racks_sampled,
    ))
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
    Option<ScoredPlacement>,
    Py<PyAny>,
    usize,
    Vec<(i32, f64)>,
    Option<usize>,
    bool,
    CounterExposureStats,
)> {
    let started = Instant::now();
    let mut counter_stats = CounterExposureStats::default();
    if reply_equity_legacy_utility && !reply_equity {
        return Err(PyValueError::new_err(
            "reply_equity_legacy_utility requires reply_equity",
        ));
    }
    if reply_counter_exposure
        && (reply_equity
            || reply_equity_legacy_utility
            || pair_trial_samples
            || pair_trial_extra_roots > 0
            || endgame_aware_eval
            || pre_endgame_aware_eval
            || candidate_pool != "equity")
    {
        return Err(PyValueError::new_err(
            "reply_counter_exposure requires single-arm depth-1 max_score equity court without late-game overrides",
        ));
    }
    if reply_equity
        && (pair_trial_samples
            || pair_trial_extra_roots > 0
            || endgame_aware_eval
            || pre_endgame_aware_eval)
    {
        return Err(PyValueError::new_err(
            "reply_equity requires single-arm legacy equity search without late-game overrides",
        ));
    }
    let all = generate_plays_all(board, rack_counts, cross_masks, trie);
    if all.plays.is_empty() {
        return Ok((None, rng_state, 0, Vec::new(), None, false, counter_stats));
    }
    let unseen_total: usize = unseen.iter().map(|(_, count)| *count as usize).sum();
    let immediate_rackout = immediate_winning_rackout(
        &all.plays,
        rack_counts,
        unseen_total,
        opponent_rack_size,
        root_score_diff,
        enable_immediate_rackout,
        double_rackout,
        unseen,
    );
    let bag_before = unseen_total.saturating_sub(opponent_rack_size);
    let endgame_active =
        endgame_aware_eval && opponent_rack_size > 0 && unseen_total == opponent_rack_size;
    let pre_endgame_active = pre_endgame_aware_eval && bag_before > 0;
    if (endgame_active || pre_endgame_active)
        && (pair_trial_samples || pair_trial_extra_roots > 0 || candidate_pool != "equity")
    {
        return Err(PyValueError::new_err(
            "late-game aware evaluation requires single-arm equity-pool sampling",
        ));
    }
    let opp_face = if endgame_active {
        opponent_face_value_from_unseen(unseen)
    } else {
        0.0
    };
    let ranked = if endgame_active {
        take_stable_top(
            &all.plays,
            candidates.min(all.plays.len()),
            |a, b| cmp_endgame_rank(rack_counts, a, b, opp_face),
        )
    } else if pre_endgame_active {
        take_stable_top(
            &all.plays,
            candidates.min(all.plays.len()),
            |a, b| cmp_pre_endgame_rank(board, rack_counts, a, b, bag_before),
        )
    } else {
        let ranking_deadline = deadline_ms
            .map(|limit| started + Duration::from_secs_f64(limit.max(0.0) / 1000.0));
        rank_search_candidates_until(
            board,
            rack_counts,
            all.plays,
            candidates,
            candidate_pool,
            ranking_deadline,
        )
        .map_err(PyValueError::new_err)?
    };
    let equity_top = ranked[0].clone();
    if pair_trial_extra_roots > 0 && (!pair_trial_samples || trials == 0) {
        return Err(PyValueError::new_err(
            "pair_trial_extra_roots requires common trial sampling and at least one base trial",
        ));
    }
    if pair_trial_extra_roots > ranked.len() {
        return Err(PyValueError::new_err(
            "pair_trial_extra_roots cannot exceed the ranked candidate count",
        ));
    }

    if let Some(play) = immediate_rackout {
        return Ok((Some(play), rng_state, 0, Vec::new(), None, true, counter_stats));
    }

    if skip_sole_feasible_guard
        && !endgame_active
        && !pre_endgame_active
        && reject_sacrifice
        && trials > 0
        && !pair_trial_samples
        && pair_trial_extra_roots == 0
        && ranked
            .iter()
            .skip(1)
            .all(|play| play.score < equity_top.score)
    {
        let mut rng = rng_state;
        for _ in 0..ranked.len().saturating_mul(trials) {
            let (_, next_rng) = sample_opponent(py, unseen, opponent_rack_size, rng.bind(py))?;
            rng = next_rng;
        }
        return Ok((Some(equity_top), rng, 0, Vec::new(), Some(0), false, counter_stats));
    }

    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    let mut rng = rng_state;
    let mut completed_trials = 0usize;
    let mut interrupted = false;
    let common_sample_count = trials + if pair_trial_extra_roots > 0 { 1 } else { 0 };
    let mut common_reply_racks =
        Vec::with_capacity(if pair_trial_samples { common_sample_count } else { 0 });
    if pair_trial_samples {
        for _ in 0..common_sample_count {
            if deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit) {
                interrupted = true;
                break;
            }
            let (sampled, new_rng) = sample_opponent(py, unseen, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            common_reply_racks.push(rack_counts_from_tokens(&sampled));
        }
    }

    if pair_trial_extra_roots > 0 {
        let mut root_rows: Vec<(ScoredPlacement, [u8; CELLS], f64, f64)> =
            Vec::with_capacity(ranked.len());
        for play in &ranked {
            if interrupted {
                break;
            }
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
            for trial_index in 0..trials {
                if deadline_ms
                    .is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit)
                {
                    interrupted = true;
                    break;
                }
                let reply_masks = pack_cross_masks(&board_after, trie);
                let reply = generate_plays_max_score(
                    &board_after,
                    &common_reply_racks[trial_index],
                    &reply_masks,
                    trie,
                );
                total += play.score as f64 - reply.max_score as f64 + leave;
                completed_trials += 1;
                if deadline_ms
                    .is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit)
                {
                    interrupted = true;
                    break;
                }
            }
            if !interrupted {
                root_rows.push((play.clone(), board_after, leave, total));
            }
        }

        if interrupted || root_rows.len() != ranked.len() {
            return Ok((Some(equity_top), rng, completed_trials, Vec::new(), Some(0), false, counter_stats));
        }

        let mut order: Vec<usize> = (0..root_rows.len()).collect();
        order.sort_by(|&left, &right| {
            let left_mean = root_rows[left].3 / trials as f64;
            let right_mean = root_rows[right].3 / trials as f64;
            right_mean.total_cmp(&left_mean).then_with(|| left.cmp(&right))
        });
        let mut refined = vec![false; root_rows.len()];
        let extra_reply = &common_reply_racks[trials];
        for &index in order.iter().take(pair_trial_extra_roots) {
            if deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit) {
                interrupted = true;
                break;
            }
            let (play, board_after, leave, total) = &mut root_rows[index];
            let reply_masks = pack_cross_masks(board_after, trie);
            let reply = generate_plays_max_score(board_after, extra_reply, &reply_masks, trie);
            *total += play.score as f64 - reply.max_score as f64 + *leave;
            refined[index] = true;
            completed_trials += 1;
            if deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit) {
                interrupted = true;
                break;
            }
        }
        if interrupted {
            return Ok((Some(equity_top), rng, completed_trials, Vec::new(), Some(0), false, counter_stats));
        }

        let candidate_estimates: Vec<(i32, f64)> = root_rows
            .iter()
            .enumerate()
            .map(|(index, (play, _, _, total))| {
                let sample_count = trials + if refined[index] { 1 } else { 0 };
                (play.score, total / sample_count as f64)
            })
            .collect();
        let mut best = equity_top.clone();
        let mut best_value = f64::NEG_INFINITY;
        let mut equity_value = f64::NEG_INFINITY;
        for (index, (play, _, _, total)) in root_rows.iter().enumerate() {
            let sample_count = trials + if refined[index] { 1 } else { 0 };
            let mean = total / sample_count as f64;
            if index == 0 {
                equity_value = mean;
            }
            if mean > best_value {
                best_value = mean;
                best = play.clone();
            }
        }
        let chosen = if equity_lead_floor
            .is_some_and(|floor| best_value - equity_value < floor)
        {
            equity_top
        } else {
            apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice)
        };
        let selected_index = ranked
            .iter()
            .position(|play| play.placements == chosen.placements);
        let _ = seed;
        return Ok((
            Some(chosen),
            rng,
            completed_trials,
            candidate_estimates,
            selected_index,
            false,
            counter_stats,
        ));
    }

    let counter_exposure_active = reply_counter_exposure
        && opponent_rack_size > 0
        && bag_before >= COUNTER_EXPOSURE_MIN_BAG;
    let total_counts = if counter_exposure_active {
        total_inventory_counts(board, rack_counts, unseen)
    } else {
        [0i32; 27]
    };
    let mut equity_value = f64::NEG_INFINITY;
    let mut candidate_estimates = Vec::with_capacity(ranked.len());
    let mut baseline_means: Vec<f64> = Vec::with_capacity(ranked.len());
    if counter_exposure_active {
        counter_stats.active_decisions += 1;
    }
    for (index, play) in ranked.iter().enumerate() {
        if interrupted {
            break;
        }
        let mut board_after = *board;
        for &(row, col, letter_idx, is_blank) in &play.placements {
            let tile = Tile {
                letter_idx,
                is_blank,
                rack_blank: false,
            };
            board_after[row * BOARD_SIZE + col] = tile.to_board_cell();
        }
        let board_after_counts = if counter_exposure_active {
            board_tile_counts(&board_after)
        } else {
            [0i32; 27]
        };
        let (leave_letters, leave_blanks) = remaining_letters(rack_counts, &play.placements);
        let leave = crate::evaluate::leave_value(&leave_letters, &leave_blanks);
        let pre_endgame_adj = if pre_endgame_active {
            pre_endgame_adjustment(bag_before, play.placements.len())
        } else {
            0.0
        };
        let endgame_leave = if endgame_active {
            Some(endgame_leave_adjustment(leave_face_value(
                &leave_letters,
                &leave_blanks,
            )))
        } else {
            None
        };
        let our_equity = reply_equity.then(|| equity(board, rack_counts, play));
        if endgame_active && leave_letters.is_empty() {
            let mean = play.score as f64 + 2.0 * opp_face;
            candidate_estimates.push((play.score, mean));
            baseline_means.push(mean);
            if index == 0 {
                equity_value = mean;
            }
            if mean > best_value {
                best_value = mean;
                best = play.clone();
            }
            completed_trials += trials;
            continue;
        }
        let mut total = 0.0;
        let mut baseline_total = 0.0;
        for trial_index in 0..trials {
            if deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit) {
                interrupted = true;
                break;
            }
            let reply_counts = if pair_trial_samples {
                common_reply_racks[trial_index]
            } else {
                let (sampled, new_rng) =
                    sample_opponent(py, unseen, opponent_rack_size, rng.bind(py))?;
                rng = new_rng;
                rack_counts_from_tokens(&sampled)
            };
            let reply_masks = pack_cross_masks(&board_after, trie);
            let mut trial_value = 0.0;
            let mut baseline_trial_value = 0.0;
            if counter_exposure_active {
                let nested_started = Instant::now();
                let result = counter_exposure_reply(
                    &board_after,
                    &board_after_counts,
                    &reply_counts,
                    &reply_masks,
                    trie,
                    &total_counts,
                    seed,
                    started,
                    deadline_ms,
                )?;
                counter_stats.elapsed_ms += nested_started.elapsed().as_secs_f64() * 1000.0;
                counter_stats.reply_trials += 1;
                counter_stats.counter_racks_sampled += result.counter_racks_sampled;
                if result.reply_switched {
                    counter_stats.reply_switches += 1;
                }
                if result.interrupted {
                    counter_stats.fallback = true;
                    interrupted = true;
                    break;
                }
                let leave_term = endgame_leave.unwrap_or(leave);
                trial_value = play.score as f64 - result.reply_score as f64
                    + leave_term + pre_endgame_adj;
                baseline_trial_value = play.score as f64 - result.baseline_score as f64
                    + leave_term + pre_endgame_adj;
            } else if reply_equity {
                let best_reply = generate_plays_best_static_equity(
                    &board_after,
                    &reply_counts,
                    &reply_masks,
                    trie,
                )
                .best;
                trial_value = if reply_equity_legacy_utility {
                    let reply_score = best_reply
                        .as_ref()
                        .map(|reply| reply.score as f64)
                        .unwrap_or(0.0);
                    let leave_term = endgame_leave.unwrap_or(leave);
                    play.score as f64 - reply_score + leave_term + pre_endgame_adj
                } else {
                    let reply_equity_value = best_reply
                        .map(|reply| equity(&board_after, &reply_counts, &reply))
                        .unwrap_or(0.0);
                    our_equity.unwrap_or(0.0) - reply_equity_value
                };
                baseline_trial_value = trial_value;
            } else {
                let reply = generate_plays_max_score(
                    &board_after,
                    &reply_counts,
                    &reply_masks,
                    trie,
                );
                let leave_term = endgame_leave.unwrap_or(leave);
                trial_value = play.score as f64 - reply.max_score as f64
                    + leave_term + pre_endgame_adj;
                baseline_trial_value = trial_value;
            }
            total += trial_value;
            baseline_total += baseline_trial_value;
            completed_trials += 1;
            if deadline_ms.is_some_and(|limit| started.elapsed().as_secs_f64() * 1000.0 >= limit) {
                interrupted = true;
                break;
            }
        }
        if interrupted {
            break;
        }
        let mean = total / trials as f64;
        candidate_estimates.push((play.score, mean));
        baseline_means.push(baseline_total / trials as f64);
        if index == 0 {
            equity_value = mean;
        }
        if mean > best_value {
            best_value = mean;
            best = play.clone();
        }
    }
    if interrupted && counter_exposure_active {
        counter_stats.fallback = true;
    }
    let chosen = if interrupted {
        // The incumbent is only meaningful after every root received its full
        // configured sample count. Keep the legal static-equity fallback.
        equity_top.clone()
    } else if equity_lead_floor.is_some_and(|floor| best_value - equity_value < floor) {
        equity_top.clone()
    } else {
        apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice)
    };
    if counter_exposure_active && !interrupted && !baseline_means.is_empty() {
        let mut baseline_best = equity_top.clone();
        let mut baseline_best_value = f64::NEG_INFINITY;
        let mut baseline_equity_value = f64::NEG_INFINITY;
        for (index, (play, value)) in ranked
            .iter()
            .zip(baseline_means.iter())
            .enumerate()
        {
            if index == 0 {
                baseline_equity_value = *value;
            }
            if *value > baseline_best_value {
                baseline_best_value = *value;
                baseline_best = play.clone();
            }
        }
        let baseline_chosen = if equity_lead_floor
            .is_some_and(|floor| baseline_best_value - baseline_equity_value < floor)
        {
            equity_top
        } else {
            apply_score_sacrifice_guard(&baseline_best, &equity_top, reject_sacrifice)
        };
        counter_stats.root_comparisons += 1;
        if chosen.placements != baseline_chosen.placements || chosen.score != baseline_chosen.score {
            counter_stats.root_switches += 1;
        }
    }
    let _ = seed;
    if interrupted {
        candidate_estimates.clear();
    }
    let selected_index = ranked
        .iter()
        .position(|play| play.placements == chosen.placements);
    Ok((
        Some(chosen),
        rng,
        completed_trials,
        candidate_estimates,
        selected_index,
        false,
        counter_stats,
    ))
}

fn immediate_winning_rackout(
    plays: &[ScoredPlacement],
    rack_counts: &[i32; 27],
    unseen_total: usize,
    opponent_rack_size: usize,
    root_score_diff: Option<i32>,
    enable_immediate_rackout: bool,
    double_rackout: bool,
    unseen: &[(String, u32)],
) -> Option<ScoredPlacement> {
    if !enable_immediate_rackout || !double_rackout || opponent_rack_size == 0 || unseen_total != opponent_rack_size {
        return None;
    }
    let root_score_diff = root_score_diff?;
    let rack_size: usize = rack_counts.iter().map(|count| (*count).max(0) as usize).sum();
    best_winning_rackout(
        plays,
        rack_size,
        root_score_diff,
        opponent_face_value_from_unseen(unseen),
    )
}

fn best_winning_rackout(
    plays: &[ScoredPlacement],
    rack_size: usize,
    root_score_diff: i32,
    opponent_face: f64,
) -> Option<ScoredPlacement> {
    if rack_size == 0 {
        return None;
    }
    let mut best: Option<&ScoredPlacement> = None;
    for play in plays {
        if play.placements.len() != rack_size
            || root_score_diff as f64 + play.score as f64 + 2.0 * opponent_face <= 0.0
        {
            continue;
        }
        if best.map_or(true, |incumbent| play.score > incumbent.score) {
            best = Some(play);
        }
    }
    best.cloned()
}

#[cfg(test)]
mod immediate_rackout_tests {
    use super::*;

    fn play(score: i32, placements: usize) -> ScoredPlacement {
        ScoredPlacement {
            score,
            main_word: String::new(),
            words: Vec::new(),
            row: 0,
            col: 0,
            horizontal: true,
            placements: (0..placements).map(|i| (0, i, 0, false)).collect(),
        }
    }

    #[test]
    fn selects_highest_scoring_strict_winning_full_rack_play() {
        let plays = vec![play(19, 2), play(15, 1), play(21, 2), play(18, 2)];
        let chosen = best_winning_rackout(&plays, 2, -30, 6.0).expect("winning rackout");
        assert_eq!(chosen.score, 21);
    }

    #[test]
    fn rejects_losing_rackouts_and_non_rackouts() {
        let plays = vec![play(15, 1), play(17, 2), play(18, 2)];
        assert!(best_winning_rackout(&plays, 2, -31, 6.0).is_none());
    }

    #[test]
    fn rejects_exact_draw_when_no_winning_rackout_exists() {
        let plays = vec![play(18, 2), play(17, 2), play(18, 1)];
        assert!(best_winning_rackout(&plays, 2, -30, 6.0).is_none());
    }

    #[test]
    fn override_requires_bag_empty_known_margin_and_double_mode() {
        let plays = vec![play(20, 2)];
        let mut rack_counts = [0; 27];
        rack_counts[0] = 2;
        let unseen = vec![("A".to_string(), 2)];
        assert!(immediate_winning_rackout(
            &plays, &rack_counts, 3, 2, Some(-30), true, true, &unseen
        )
        .is_none());
        assert!(immediate_winning_rackout(
            &plays, &rack_counts, 2, 2, Some(-30), true, false, &unseen
        )
        .is_none());
        assert!(immediate_winning_rackout(
            &plays, &rack_counts, 2, 2, Some(-30), false, true, &unseen
        )
        .is_none());
        assert!(immediate_winning_rackout(
            &plays, &rack_counts, 2, 2, None, true, true, &unseen
        )
        .is_none());
        assert!(immediate_winning_rackout(
            &plays, &rack_counts, 2, 2, Some(-20), true, true, &unseen
        )
        .is_some());
    }

    #[test]
    fn opponent_face_value_counts_letters_but_not_blanks() {
        let unseen = vec![("Q".to_string(), 1), ("?".to_string(), 1)];
        assert_eq!(opponent_face_value_from_unseen(&unseen), 10.0);
    }

    #[test]
    fn empty_own_rack_cannot_trigger_override() {
        let plays = vec![play(50, 0)];
        assert!(best_winning_rackout(&plays, 0, -1, 10.0).is_none());
    }
}

/// Select the highest-estimate root that meets static rank one's score floor.
/// Ties preserve candidate order; an unmet equity lead floor returns rank one.
pub fn constrained_score_guard_index(
    scores: &[i32],
    means: &[f64],
    lead_floor: Option<f64>,
) -> Option<usize> {
    if scores.is_empty() || scores.len() != means.len() || !means[0].is_finite() {
        return None;
    }
    let mut best = 0usize;
    for index in 1..scores.len() {
        if scores[index] >= scores[0]
            && means[index].is_finite()
            && means[index] > means[best]
        {
            best = index;
        }
    }
    if lead_floor.is_some_and(|floor| means[best] - means[0] < floor) {
        Some(0)
    } else {
        Some(best)
    }
}

fn cap_reached(start: Instant, cap_ms: f64) -> bool {
    start.elapsed().as_secs_f64() * 1000.0 >= cap_ms
}

fn uniform_union_selection_counts(actual: &[usize], selection_valid: bool) -> Vec<usize> {
    if selection_valid {
        actual.to_vec()
    } else {
        vec![0; actual.len()]
    }
}

type BagVec = Vec<(String, u32)>;

fn full_game_rollout_value(
    py: Python<'_>,
    board: &[u8; CELLS],
    own_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled_opponent: &[String],
    root_play: &ScoredPlacement,
    initial_spread: f64,
    endgame_mode: &str,
    consecutive_zeros: u32,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<f64>, Py<PyAny>)> {
    let mut remaining = unseen_to_bag(unseen);
    if !subtract_keys_bag(&mut remaining, sampled_opponent) {
        return Err(PyValueError::new_err(
            "sampled opponent rack exceeds unseen tiles",
        ));
    }
    let mut bag_tokens = expand_bag_pool(&remaining);
    let mut rng = shuffle_strings(py, rng.bind(py), &mut bag_tokens)?;
    let bag = bag_tokens
        .iter()
        .map(|token| {
            Tile::from_token(token).ok_or_else(|| PyValueError::new_err("invalid rollout tile"))
        })
        .collect::<PyResult<Vec<_>>>()?;
    let mut own = Vec::new();
    for (index, &count) in own_counts.iter().enumerate() {
        let token = if index == 26 {
            "?".to_string()
        } else {
            ((b'A' + index as u8) as char).to_string()
        };
        let tile = Tile::from_token(&token)
            .ok_or_else(|| PyValueError::new_err("invalid own rack tile"))?;
        own.extend(std::iter::repeat_n(tile, count.max(0) as usize));
    }
    let opponent = sampled_opponent
        .iter()
        .map(|token| {
            Tile::from_token(token)
                .ok_or_else(|| PyValueError::new_err("invalid sampled rack tile"))
        })
        .collect::<PyResult<Vec<_>>>()?;
    let mut snap = GameSnapshot {
        endgame_mode: endgame_mode.to_string(),
        turn: 0,
        scores: [initial_spread.round() as i32, 0],
        consecutive_zeros,
        over: false,
        end_reason: None,
        racks: [own, opponent],
        bag,
        board: *board,
        rng_state: rng.clone_ref(py),
    };
    apply_play(
        &mut snap,
        root_play.placements.clone(),
        root_play.horizontal,
        trie,
    )
    .map_err(|error| error.into_pyerr())?;

    // An unfinished or clock-truncated playout has no terminal value and is
    // deliberately excluded from candidate means.
    let mut plies = 0usize;
    while !snap.over && plies < 256 {
        if cap_reached(started, cap_ms) {
            return Ok((None, rng));
        }
        let masks = pack_cross_masks(&snap.board, trie);
        let player = snap.turn;
        let rack_tokens: Vec<String> = snap.racks[player].iter().map(Tile::token).collect();
        let rack_counts = rack_counts_from_tokens(&rack_tokens);
        let best = generate_plays_best_static_equity(&snap.board, &rack_counts, &masks, trie).best;
        if cap_reached(started, cap_ms) {
            return Ok((None, rng));
        }
        if let Some(play) = best {
            apply_play(&mut snap, play.placements, play.horizontal, trie)
                .map_err(|error| error.into_pyerr())?;
        } else if snap.bag.len() >= 7 {
            let exchange: Vec<String> = snap.racks[player].iter().map(Tile::token).collect();
            snap.rng_state = rng.clone_ref(py);
            apply_exchange(py, &mut snap, exchange).map_err(|error| error.into_pyerr())?;
            rng = snap.rng_state.clone_ref(py);
        } else {
            apply_pass(&mut snap).map_err(|error| error.into_pyerr())?;
        }
        plies += 1;
    }
    if snap.over {
        Ok((Some((snap.scores[0] - snap.scores[1]) as f64), rng))
    } else {
        Ok((None, rng))
    }
}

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

fn add_keys_bag(bag: &mut BagVec, keys: &[String]) {
    for key in keys {
        if let Some((_, count)) = bag.iter_mut().find(|(letter, _)| letter == key) {
            *count += 1;
        } else {
            bag.push((key.clone(), 1));
        }
    }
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

fn rack_idx_token(idx: usize) -> String {
    if idx == 26 {
        "?".to_string()
    } else {
        ((b'A' + idx as u8) as char).to_string()
    }
}

/// Macondo `GenBestStaticTurn` includes exchanges when the bag has at least
/// `EXCHANGE_MIN_BAG` tiles. Static exchange equity is the leave of kept tiles.
fn best_exchange_keep_leave(
    rack: &[i32; 27],
    bag_remaining: usize,
) -> Option<(f64, Vec<usize>)> {
    if bag_remaining < EXCHANGE_MIN_BAG {
        return None;
    }
    let mut tiles = Vec::with_capacity(RACK_SIZE);
    for idx in 0..27 {
        for _ in 0..rack[idx].max(0) {
            tiles.push(idx);
        }
    }
    if tiles.is_empty() || tiles.len() > 16 {
        return None;
    }
    let max_exch = tiles.len().min(bag_remaining);
    let n = tiles.len();
    let mut best_leave = f64::NEG_INFINITY;
    let mut best_mask = 0u32;
    for mask in 1u32..(1u32 << n) {
        let exch = mask.count_ones() as usize;
        if exch > max_exch {
            continue;
        }
        let mut keep = *rack;
        for (i, &idx) in tiles.iter().enumerate() {
            if (mask & (1 << i)) != 0 {
                keep[idx] -= 1;
            }
        }
        let leave = rack_counts_to_leave(&keep);
        if leave > best_leave {
            best_leave = leave;
            best_mask = mask;
        }
    }
    if !best_leave.is_finite() {
        return None;
    }
    let exchanged = (0..n)
        .filter(|i| (best_mask & (1 << i)) != 0)
        .map(|i| tiles[i])
        .collect();
    Some((best_leave, exchanged))
}

fn prefer_inner_exchange(
    board: &[u8; CELLS],
    rack: &[i32; 27],
    bag_remaining: usize,
    play: Option<&ScoredPlacement>,
) -> Option<Vec<usize>> {
    if !INNER_EXCHANGES_ENABLED.with(Cell::get) {
        return None;
    }
    let (leave, tiles) = best_exchange_keep_leave(rack, bag_remaining)?;
    let play_eq = play
        .map(|mv| equity(board, rack, mv))
        .unwrap_or(f64::NEG_INFINITY);
    if leave > play_eq {
        Some(tiles)
    } else {
        None
    }
}

fn take_exchange_from_rack(
    rack: &mut [i32; 27],
    exchanged: &[usize],
) -> Result<Vec<String>, &'static str> {
    let keys: Vec<String> = exchanged.iter().copied().map(rack_idx_token).collect();
    for &idx in exchanged {
        if rack[idx] <= 0 {
            return Err("exchange tile missing from rack");
        }
        rack[idx] -= 1;
    }
    Ok(keys)
}

fn complete_exchange_refill(
    rack: &mut [i32; 27],
    bag: &mut BagVec,
    returned: &[String],
    drawn: &[String],
) {
    add_tokens_to_rack(rack, drawn);
    add_keys_bag(bag, returned);
}

/// Apply an exchange using the rules order: draw replacements from the old
/// bag first, then return the exchanged tiles. This prevents a tile from
/// being redrawn in the same exchange.
fn exchange_and_refill(
    py: Python<'_>,
    rack: &mut [i32; 27],
    bag: &mut BagVec,
    exchanged: &[usize],
    rng: Py<PyAny>,
) -> PyResult<Py<PyAny>> {
    let returned = take_exchange_from_rack(rack, exchanged).map_err(PyValueError::new_err)?;
    let (drawn, rng) = draw_tiles(py, bag, exchanged.len(), rng)?;
    complete_exchange_refill(rack, bag, &returned, &drawn);
    Ok(rng)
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

#[cfg(test)]
mod inner_exchange_tests {
    use super::*;

    #[test]
    fn exchange_ineligible_when_bag_below_minimum() {
        let mut rack = [0i32; 27];
        rack[0] = 7;
        assert!(best_exchange_keep_leave(&rack, EXCHANGE_MIN_BAG - 1).is_none());
    }

    #[test]
    fn exchange_returns_nonempty_subset_and_matching_keep_leave() {
        let mut rack = [0i32; 27];
        rack[0] = 7;
        let (leave, exchanged) = best_exchange_keep_leave(&rack, 100).expect("eligible");
        assert!(!exchanged.is_empty());
        assert!(exchanged.len() <= 7);
        assert!(exchanged.iter().all(|&idx| idx == 0));
        let mut keep = rack;
        for &idx in &exchanged {
            keep[idx] -= 1;
        }
        assert_eq!(leave, rack_counts_to_leave(&keep));
    }

    #[test]
    fn exchange_draw_precedes_returned_tiles_reentering_bag() {
        let mut rack = [0i32; 27];
        rack[0] = 1;
        let returned = take_exchange_from_rack(&mut rack, &[0]).expect("rack contains A");
        let mut bag: BagVec = vec![("B".to_string(), 1)];
        let drawn = vec!["B".to_string()];
        assert!(subtract_keys_bag(&mut bag, &drawn));
        complete_exchange_refill(&mut rack, &mut bag, &returned, &drawn);
        assert_eq!(rack[0], 0);
        assert_eq!(rack[1], 1);
        assert_eq!(bag, vec![("A".to_string(), 1)]);
    }
}

fn rack_counts_face_value(rack_counts: &[i32; 27]) -> i32 {
    rack_counts[..26]
        .iter()
        .enumerate()
        .map(|(letter_idx, count)| LETTER_VALUES[letter_idx] * (*count).max(0))
        .sum()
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

fn prepare_depth2_root_masks(
    board: &[u8; CELLS],
    afters: &[[u8; CELLS]],
    plays: &[ScoredPlacement],
    trie: &Trie,
    incremental: bool,
) -> Vec<Vec<u32>> {
    debug_assert_eq!(afters.len(), plays.len());
    if !incremental {
        return afters
            .iter()
            .map(|after| pack_cross_masks(after, trie))
            .collect();
    }

    let parent_masks = pack_cross_masks(board, trie);
    afters
        .iter()
        .zip(plays)
        .map(|(after, play)| {
            let mut masks = parent_masks.clone();
            let updated = update_cross_masks(after, &mut masks, &play.placements, trie);
            CROSS_MASK_ENTRIES_UPDATED.with(|count| {
                count.set(count.get().saturating_add(updated as u64));
            });
            masks
        })
        .collect()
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
        return Err(pyo3::exceptions::PyValueError::new_err(
            "bag draw underflow",
        ));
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

fn add_tokens_to_rack(rack_counts: &mut [i32; 27], drawn: &[String]) {
    for token in drawn {
        if let Some(tile) = Tile::from_token(token) {
            if tile.rack_blank {
                rack_counts[26] += 1;
            } else {
                rack_counts[tile.letter_idx as usize] += 1;
            }
        }
    }
}

#[cfg(test)]
fn refill_rack_from_world(
    bag: &mut BagVec,
    draw_order: &[String],
    cursor: &mut usize,
    rack_counts: &mut [i32; 27],
) -> PyResult<()> {
    let rack_size = rack_counts.iter().map(|&count| count.max(0) as usize).sum::<usize>();
    let need = RACK_SIZE.saturating_sub(rack_size).min(bag_total(bag) as usize);
    let drawn = draw_tiles_from_world(bag, draw_order, cursor, need)?;
    add_tokens_to_rack(rack_counts, &drawn);
    Ok(())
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

/// EX-238 pure, fixed-world worker for the frozen legacy depth-2 court.
/// All random tiles are prepared before dispatch, so worker threads never touch
/// Python objects and each trial can run concurrently without shared mutation.
fn trial_tile_histogram(
    board: &[u8; CELLS],
    rack_a: &[i32; 27],
    rack_b: &[i32; 27],
    bag: &BagVec,
) -> Option<[u16; 27]> {
    let mut counts = [0u16; 27];
    for &cell in board {
        if cell == 0 {
            continue;
        }
        let index = if cell & 0x80 != 0 {
            26
        } else {
            (cell & 0x7f).checked_sub(1)? as usize
        };
        *counts.get_mut(index)? += 1;
    }
    for rack in [rack_a, rack_b] {
        for (index, &count) in rack.iter().enumerate() {
            if count < 0 {
                return None;
            }
            counts[index] = counts[index].checked_add(count as u16)?;
        }
    }
    for (token, count) in bag {
        let tile = Tile::from_token(token)?;
        let index = if tile.rack_blank {
            26
        } else {
            tile.letter_idx as usize
        };
        counts[index] = counts[index].checked_add(*count as u16)?;
    }
    Some(counts)
}

fn parallel_legacy_trial_value(
    board_after: &[u8; CELLS],
    play: &ScoredPlacement,
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled: &[String],
    draw_order: &[String],
    bag_count: usize,
    rollout_depth: usize,
    forced_interrupt_after_ply: Option<u8>,
    root_reply_masks: &[u32],
    trie: &Trie,
    started: Instant,
    cap_ms: f64,
) -> Option<f64> {
    if rollout_depth != 2 && rollout_depth != 4 && rollout_depth != 6 {
        return None;
    }
    if cap_reached(started, cap_ms) {
        return None;
    }
    let mut bag = unseen_to_bag(unseen);
    if !subtract_keys_bag(&mut bag, sampled) {
        return None;
    }
    let (our_letters, our_blanks) = remaining_letters(rack_counts, &play.placements);
    let mut our_counts = letters_to_rack_counts(&our_letters, &our_blanks);
    let mut opp_counts = rack_counts_from_tokens(sampled);
    let expected_tiles = if rollout_depth >= 4 {
        Some(trial_tile_histogram(
            board_after,
            &our_counts,
            &opp_counts,
            &bag,
        )?)
    } else {
        None
    };
    let mut board = *board_after;
    let mut masks = root_reply_masks.to_vec();
    let mut cursor = 0usize;
    let mut value = play.score as f64;

    // Opponent's best immediate score reply. Mode 0 / EX-017 C.5 draws the
    // opponent refill from the residual world first; the root refill is the
    // ply-1 draw below, matching serial `depth2_trial_value`.
    if cap_reached(started, cap_ms) {
        return None;
    }
    let opp_move = generate_plays_best(&board, &opp_counts, &masks, trie).best;
    if cap_reached(started, cap_ms) {
        return None;
    }
    let mut changed = Vec::new();
    if let Some(mv) = opp_move {
        value -= mv.score as f64;
        board = apply_placements(&board, &mv.placements);
        changed = mv.placements.clone();
        let (letters, blanks) = remaining_letters(&opp_counts, &mv.placements);
        opp_counts = letters_to_rack_counts(&letters, &blanks);
    }
    let opp_total = opp_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
    let remaining = bag_total(&bag) as usize;
    if opp_total < RACK_SIZE && remaining > 0 {
        let need = (RACK_SIZE - opp_total).min(remaining);
        let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
    if !changed.is_empty() {
        masks = pack_cross_masks(&board, trie);
    }
    if let Some(expected) = expected_tiles {
        if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
            return None;
        }
    }
    if forced_interrupt_after_ply == Some(1) {
        return None;
    }

    // Our best immediate counter after the opponent refill.
    let our_total = our_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
    let remaining = bag_total(&bag) as usize;
    if bag_count > 0 && our_total < RACK_SIZE && remaining > 0 {
        let need = (RACK_SIZE - our_total).min(remaining);
        let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
    if cap_reached(started, cap_ms) {
        return None;
    }
    let our_move = generate_plays_best(&board, &our_counts, &masks, trie).best;
    if cap_reached(started, cap_ms) {
        return None;
    }
    if let Some(mv) = our_move {
        value += mv.score as f64;
        let (letters, blanks) = remaining_letters(&our_counts, &mv.placements);
        our_counts = letters_to_rack_counts(&letters, &blanks);
        if rollout_depth >= 4 {
            board = apply_placements(&board, &mv.placements);
            masks = pack_cross_masks(&board, trie);
        }
    }
    if let Some(expected) = expected_tiles {
        if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
            return None;
        }
    }
    if forced_interrupt_after_ply == Some(2) {
        return None;
    }
    if rollout_depth >= 4 {
        if cap_reached(started, cap_ms) {
            return None;
        }
        let opp_move = generate_plays_best(&board, &opp_counts, &masks, trie).best;
        if cap_reached(started, cap_ms) {
            return None;
        }
        if let Some(mv) = opp_move {
            value -= mv.score as f64;
            board = apply_placements(&board, &mv.placements);
            masks = pack_cross_masks(&board, trie);
            let (letters, blanks) = remaining_letters(&opp_counts, &mv.placements);
            opp_counts = letters_to_rack_counts(&letters, &blanks);
        }
        let opp_total = opp_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
        let remaining = bag_total(&bag) as usize;
        if opp_total < RACK_SIZE && remaining > 0 {
            let need = (RACK_SIZE - opp_total).min(remaining);
            let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
        if let Some(expected) = expected_tiles {
            if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
                return None;
            }
        }
        if forced_interrupt_after_ply == Some(3) {
            return None;
        }
        let our_total = our_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
        let remaining = bag_total(&bag) as usize;
        if our_total < RACK_SIZE && remaining > 0 {
            let need = (RACK_SIZE - our_total).min(remaining);
            let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
        if cap_reached(started, cap_ms) {
            return None;
        }
        let our_move = generate_plays_best(&board, &our_counts, &masks, trie).best;
        if cap_reached(started, cap_ms) {
            return None;
        }
        if let Some(mv) = our_move {
            value += mv.score as f64;
            board = apply_placements(&board, &mv.placements);
            let (letters, blanks) = remaining_letters(&our_counts, &mv.placements);
            our_counts = letters_to_rack_counts(&letters, &blanks);
        }
        if let Some(expected) = expected_tiles {
            if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
                return None;
            }
        }
        if forced_interrupt_after_ply == Some(4) {
            return None;
        }
    }
    if rollout_depth == 6 {
        // Fifth ply: opponent's reply and refill.
        if cap_reached(started, cap_ms) {
            return None;
        }
        let opp_move = generate_plays_best(&board, &opp_counts, &masks, trie).best;
        if cap_reached(started, cap_ms) {
            return None;
        }
        if let Some(mv) = opp_move {
            value -= mv.score as f64;
            board = apply_placements(&board, &mv.placements);
            masks = pack_cross_masks(&board, trie);
            let (letters, blanks) = remaining_letters(&opp_counts, &mv.placements);
            opp_counts = letters_to_rack_counts(&letters, &blanks);
        }
        let opp_total = opp_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
        let remaining = bag_total(&bag) as usize;
        if opp_total < RACK_SIZE && remaining > 0 {
            let need = (RACK_SIZE - opp_total).min(remaining);
            let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
        if let Some(expected) = expected_tiles {
            if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
                return None;
            }
        }
        if forced_interrupt_after_ply == Some(5) {
            return None;
        }

        // Sixth ply: our final counter. Apply it before checking conservation;
        // the final board and rack leave are part of the returned value.
        let our_total = our_counts.iter().map(|&n| n.max(0) as usize).sum::<usize>();
        let remaining = bag_total(&bag) as usize;
        if our_total < RACK_SIZE && remaining > 0 {
            let need = (RACK_SIZE - our_total).min(remaining);
            let drawn = draw_tiles_from_world(&mut bag, draw_order, &mut cursor, need).ok()?;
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
        if cap_reached(started, cap_ms) {
            return None;
        }
        let our_move = generate_plays_best(&board, &our_counts, &masks, trie).best;
        if cap_reached(started, cap_ms) {
            return None;
        }
        if let Some(mv) = our_move {
            value += mv.score as f64;
            board = apply_placements(&board, &mv.placements);
            let (letters, blanks) = remaining_letters(&our_counts, &mv.placements);
            our_counts = letters_to_rack_counts(&letters, &blanks);
        }
        if let Some(expected) = expected_tiles {
            if trial_tile_histogram(&board, &our_counts, &opp_counts, &bag)? != expected {
                return None;
            }
        }
        if forced_interrupt_after_ply == Some(6) {
            return None;
        }
    }
    Some(value + rack_counts_to_leave(&our_counts))
}

fn run_parallel_legacy_jobs(
    jobs: &[ParallelTrialJob],
    ranked: &[ScoredPlacement],
    afters: &[[u8; CELLS]],
    after_masks: &[Vec<u32>],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    bag_count: usize,
    rollout_depth: usize,
    trie: &Trie,
    started: Instant,
    cap_ms: f64,
    worker_count: usize,
    collect_elapsed_ns: bool,
    trial_movegen_context_cache: bool,
) -> (Vec<(usize, Option<f64>)>, Vec<u32>, Vec<u64>) {
    let worker_count = worker_count.max(1).min(jobs.len().max(1));
    let mut results = Vec::with_capacity(jobs.len());
    let mut worker_jobs = vec![0u32; worker_count];
    thread::scope(|scope| {
        let mut handles = Vec::with_capacity(worker_count);
        for worker in 0..worker_count {
            let jobs_ref = jobs;
            let ranked_ref = ranked;
            let afters_ref = afters;
            let masks_ref = after_masks;
            handles.push(scope.spawn(move || {
                let _worker_movegen_cache = trial_movegen_context_cache
                    .then(WorkerMovegenCacheScope::enable);
                let mut local = Vec::new();
                for job_index in (worker..jobs_ref.len()).step_by(worker_count) {
                    let job = &jobs_ref[job_index];
                    let task_started = collect_elapsed_ns.then(Instant::now);
                    let value = parallel_legacy_trial_value(
                        &afters_ref[job.candidate_index],
                        &ranked_ref[job.candidate_index],
                        rack_counts,
                        unseen,
                        &job.sampled,
                        &job.draw_order,
                        bag_count,
                        rollout_depth,
                        None,
                        &masks_ref[job.candidate_index],
                        trie,
                        started,
                        cap_ms,
                    );
                    let elapsed_ns = task_started
                        .map(|instant| instant.elapsed().as_nanos().min(u64::MAX as u128) as u64)
                        .unwrap_or(0);
                    local.push((job_index, value, elapsed_ns));
                }
                local
            }));
        }
        for handle in handles {
            if let Ok(mut local) = handle.join() {
                results.append(&mut local);
            }
        }
    });
    let mut elapsed_by_job = vec![0u64; jobs.len()];
    let mut values = Vec::with_capacity(results.len());
    for (job_index, value, elapsed_ns) in results {
        if value.is_some() {
            elapsed_by_job[job_index] = elapsed_ns;
        }
        values.push((job_index, value));
    }
    let results = stable_parallel_job_results(values);
    for (job_index, value) in &results {
        if value.is_some() {
            worker_jobs[*job_index % worker_count] += 1;
        }
    }
    (results, worker_jobs, elapsed_by_job)
}

/// EX-224: bounded opponent minimax against our sampled immediate counter.
/// The boolean is false when the clock prevents a complete comparison.
pub fn counter_search_reply(
    board: &[u8; CELLS],
    opponent: &[i32; 27],
    own: &[i32; 27],
    masks: &[u32],
    trie: &Trie,
    started: Instant,
    cap_ms: f64,
) -> (Option<ScoredPlacement>, Option<ScoredPlacement>, bool) {
    let replies = generate_plays_topk_score(board, opponent, masks, trie, 3);
    if cap_reached(started, cap_ms) {
        return (None, None, false);
    }
    if replies.is_empty() {
        let counter = generate_plays_best(board, own, masks, trie).best;
        return (None, counter, !cap_reached(started, cap_ms));
    }
    let mut selected = None;
    let mut selected_counter = None;
    let mut lowest = i32::MAX;
    for (_, reply) in replies {
        if cap_reached(started, cap_ms) {
            return (None, None, false);
        }
        let after = apply_placements(board, &reply.placements);
        let after_masks = pack_cross_masks(&after, trie);
        let counter = generate_plays_best(&after, own, &after_masks, trie).best;
        if cap_reached(started, cap_ms) {
            return (None, None, false);
        }
        let value = counter.as_ref().map_or(0, |mv| mv.score) - reply.score;
        if value < lowest {
            lowest = value;
            selected = Some(reply);
            selected_counter = counter;
        }
    }
    (selected, selected_counter, true)
}

fn counter_search_reply_expected_on_worlds(
    board: &[u8; CELLS],
    opponent: &[i32; 27],
    own: &[i32; 27],
    residual_bag: &BagVec,
    masks: &[u32],
    trie: &Trie,
    worlds: &[Vec<String>],
    started: Instant,
    cap_ms: f64,
    racing: bool,
) -> PyResult<(Vec<(ScoredPlacement, f64)>, bool)> {
    if worlds.is_empty() {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "expected counter search requires at least one refill world",
        ));
    }
    let replies = generate_plays_topk_score(board, opponent, masks, trie, 3);
    if replies.is_empty() {
        return Ok((Vec::new(), !cap_reached(started, cap_ms)));
    }
    let own_total: usize = own.iter().map(|&count| count.max(0) as usize).sum();
    let own_need = RACK_SIZE
        .saturating_sub(own_total)
        .min(bag_total(residual_bag) as usize);
    let mut root_racks = Vec::with_capacity(worlds.len());
    for order in worlds {
        if cap_reached(started, cap_ms) {
            return Ok((Vec::new(), false));
        }
        let mut world_bag = residual_bag.clone();
        let mut cursor = 0usize;
        let mut world_own = *own;
        for token in draw_tiles_from_world(&mut world_bag, order, &mut cursor, own_need)? {
            if let Some(tile) = Tile::from_token(&token) {
                if tile.rack_blank {
                    world_own[26] += 1;
                } else {
                    world_own[tile.letter_idx as usize] += 1;
                }
            }
        }
        root_racks.push(world_own);
    }
    let reply_plays: Vec<ScoredPlacement> = replies.into_iter().map(|(_, reply)| reply).collect();
    let mut values_by_candidate = vec![Vec::<f64>::new(); reply_plays.len()];
    let world_limit = if racing {
        worlds.len().min(8)
    } else {
        worlds.len()
    };
    let mut active: Vec<usize> = (0..reply_plays.len()).collect();
    for world_index in 0..world_limit {
        for &candidate in &active {
            if cap_reached(started, cap_ms) {
                return Ok((Vec::new(), false));
            }
            let reply = &reply_plays[candidate];
            let after = apply_placements(board, &reply.placements);
            let after_masks = pack_cross_masks(&after, trie);
            let counter_score =
                generate_plays_best(&after, &root_racks[world_index], &after_masks, trie)
                    .best
                    .map_or(0.0, |counter| counter.score as f64);
            values_by_candidate[candidate].push(counter_score - reply.score as f64);
        }
        if racing && world_index + 1 >= 2 && active.len() > 1 {
            let means: Vec<(usize, f64)> = active
                .iter()
                .map(|&candidate| {
                    (
                        candidate,
                        values_by_candidate[candidate].iter().sum::<f64>()
                            / values_by_candidate[candidate].len() as f64,
                    )
                })
                .collect();
            let leader = means.iter().min_by(|a, b| a.1.total_cmp(&b.1)).unwrap().0;
            let leader_values = &values_by_candidate[leader];
            let mut survivors = Vec::with_capacity(active.len());
            for &candidate in &active {
                if candidate == leader {
                    survivors.push(candidate);
                    continue;
                }
                let diffs: Vec<f64> = values_by_candidate[candidate]
                    .iter()
                    .zip(leader_values)
                    .map(|(value, leader_value)| value - leader_value)
                    .collect();
                let mean = diffs.iter().sum::<f64>() / diffs.len() as f64;
                let se = if diffs.len() > 1 {
                    let variance = diffs.iter().map(|d| (d - mean).powi(2)).sum::<f64>()
                        / (diffs.len() - 1) as f64;
                    (variance / diffs.len() as f64).sqrt()
                } else {
                    f64::INFINITY
                };
                if mean <= 2.0 * se {
                    survivors.push(candidate);
                }
            }
            active = survivors;
            if active.len() == 1 {
                break;
            }
        }
    }
    let mut values = Vec::with_capacity(active.len());
    for candidate in active {
        let candidate_values = &values_by_candidate[candidate];
        let mean = candidate_values.iter().sum::<f64>() / candidate_values.len() as f64;
        values.push((reply_plays[candidate].clone(), mean));
    }
    Ok((values, true))
}

fn counter_search_reply_expected(
    py: Python<'_>,
    board: &[u8; CELLS],
    opponent: &[i32; 27],
    own: &[i32; 27],
    residual_bag: &BagVec,
    masks: &[u32],
    trie: &Trie,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    world_count: usize,
    racing: bool,
) -> PyResult<(Option<ScoredPlacement>, bool, Py<PyAny>)> {
    let mut rng = rng;
    let mut worlds = Vec::with_capacity(world_count);
    for _ in 0..world_count {
        if cap_reached(started, cap_ms) {
            return Ok((None, false, rng));
        }
        let mut order = expand_bag_pool(residual_bag);
        rng = shuffle_strings(py, rng.bind(py), &mut order)?;
        worlds.push(order);
    }
    let (values, complete) = counter_search_reply_expected_on_worlds(
        board,
        opponent,
        own,
        residual_bag,
        masks,
        trie,
        &worlds,
        started,
        cap_ms,
        racing,
    )?;
    if !complete {
        return Ok((None, false, rng));
    }
    let selected = select_expected_reply_index(&values).map(|index| values[index].0.clone());
    Ok((selected, true, rng))
}

fn select_expected_reply_index(values: &[(ScoredPlacement, f64)]) -> Option<usize> {
    values
        .iter()
        .enumerate()
        .min_by(|left, right| left.1 .1.total_cmp(&right.1 .1))
        .map(|(index, _)| index)
}

/// Diagnostic entry point for deterministic expected-response parity tests.
pub fn diagnostic_counter_search_reply_expected(
    board: &[u8; CELLS],
    opponent: &[i32; 27],
    own: &[i32; 27],
    residual_bag: &BagVec,
    masks: &[u32],
    worlds: &[Vec<String>],
    trie: &Trie,
    racing: bool,
) -> PyResult<(Vec<(ScoredPlacement, f64)>, Option<usize>)> {
    let (values, complete) = counter_search_reply_expected_on_worlds(
        board,
        opponent,
        own,
        residual_bag,
        masks,
        trie,
        worlds,
        Instant::now(),
        f64::INFINITY,
        racing,
    )?;
    if !complete {
        return Err(pyo3::exceptions::PyRuntimeError::new_err(
            "deterministic expected-response diagnostic incomplete",
        ));
    }
    let selected = select_expected_reply_index(&values);
    Ok((values, selected))
}

/// Return per-world reply values and native evaluation time for paired-world
/// racing diagnostics. Candidate order is shared across every world.
pub fn diagnostic_counter_search_reply_world_values(
    board: &[u8; CELLS],
    opponent: &[i32; 27],
    own: &[i32; 27],
    residual_bag: &BagVec,
    masks: &[u32],
    worlds: &[Vec<String>],
    trie: &Trie,
) -> PyResult<Vec<(ScoredPlacement, Vec<f64>, Vec<f64>)>> {
    if worlds.is_empty() {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "expected response racing requires at least one refill world",
        ));
    }
    let replies = generate_plays_topk_score(board, opponent, masks, trie, 3);
    if replies.is_empty() {
        return Ok(Vec::new());
    }
    let own_total: usize = own.iter().map(|&count| count.max(0) as usize).sum();
    let own_need = RACK_SIZE
        .saturating_sub(own_total)
        .min(bag_total(residual_bag) as usize);
    let mut root_racks = Vec::with_capacity(worlds.len());
    for order in worlds {
        let mut world_bag = residual_bag.clone();
        let mut cursor = 0usize;
        let mut world_own = *own;
        for token in draw_tiles_from_world(&mut world_bag, order, &mut cursor, own_need)? {
            if let Some(tile) = Tile::from_token(&token) {
                if tile.rack_blank {
                    world_own[26] += 1;
                } else {
                    world_own[tile.letter_idx as usize] += 1;
                }
            }
        }
        root_racks.push(world_own);
    }
    let mut result = Vec::with_capacity(replies.len());
    for (_, reply) in replies {
        let after = apply_placements(board, &reply.placements);
        let after_masks = pack_cross_masks(&after, trie);
        let mut world_values = Vec::with_capacity(worlds.len());
        let mut elapsed_ms = Vec::with_capacity(worlds.len());
        for world_own in &root_racks {
            let started = Instant::now();
            let counter_score = generate_plays_best(&after, world_own, &after_masks, trie)
                .best
                .map_or(0.0, |counter| counter.score as f64);
            world_values.push(counter_score - reply.score as f64);
            elapsed_ms.push(started.elapsed().as_secs_f64() * 1000.0);
        }
        result.push((reply, world_values, elapsed_ms));
    }
    Ok(result)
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
    counter_search_mode: u8,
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
    depth2_trial_value_with_terminal_mode(
        py, board_after, play, rack_counts, unseen, bag_scratch, bag_count, sampled,
        common_draw_order, inner_select_equity, inner_charge_opp, counter_search_mode,
        depth, true, reply_topk, reply_tau, reply_score_uniform, started, cap_ms,
        rng, root_reply_masks, trie,
    )
}

fn depth2_trial_value_with_terminal_mode(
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
    counter_search_mode: u8,
    depth: usize,
    terminal_outplay_exact: bool,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    root_reply_masks: &[u32],
    trie: &Trie,
) -> PyResult<(f64, bool, Py<PyAny>)> {
    let _profile_guard = Depth2TrialProfileGuard(
        DEPTH2_STAGE_PROFILE_ENABLED
            .with(Cell::get)
            .then(Instant::now),
    );
    if cap_reached(started, cap_ms) || MovegenDeadlineGuard::deadline_expired_current() {
        return Ok((0.0, false, rng));
    }
    let setup_started = DEPTH2_STAGE_PROFILE_ENABLED
        .with(Cell::get)
        .then(Instant::now);
    let mut opp_counts = rack_counts_from_tokens(sampled);
    reset_bag_from_unseen(bag_scratch, unseen);
    if !subtract_keys_bag(bag_scratch, sampled) {
        return Ok((0.0, false, rng));
    }
    let (rack1_letters, rack1_blanks) = remaining_letters(rack_counts, &play.placements);
    let mut our_counts = letters_to_rack_counts(&rack1_letters, &rack1_blanks);
    let mut value = play.score as f64;
    let mut board = *board_after;
    let mut masks: Vec<u32> = root_reply_masks.to_vec();
    let mut rng = rng;
    let mut common_draw_cursor = 0usize;
    let mut cached_counter = None;
    if counter_search_mode == 1 {
        // Reserve our root refill once, before comparing replies. All branches
        // see the same hypothetical rack, never the actual hidden rack.
        let own_total: usize = our_counts.iter().map(|&c| c as usize).sum();
        let need = RACK_SIZE
            .saturating_sub(own_total)
            .min(bag_total(bag_scratch) as usize);
        if need > 0 {
            let drawn = if let Some(order) = common_draw_order {
                draw_tiles_from_world(bag_scratch, order, &mut common_draw_cursor, need)?
            } else {
                let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
                rng = new_rng;
                drawn
            };
            let drawn_counts = rack_counts_from_tokens(&drawn);
            for i in 0..27 {
                our_counts[i] += drawn_counts[i];
            }
        }
    }
    // If the root empties its rack after the bag is exhausted, the play ends
    // the game before the opponent can reply. Both supported playout scoring
    // rules add twice the opponent's remaining face value to the root's spread.
    let own_tiles = our_counts
        .iter()
        .map(|&count| count.max(0) as usize)
        .sum::<usize>();
    if terminal_outplay_exact && own_tiles == 0 && bag_total(bag_scratch) == 0 {
        let playout_adjustment = 2.0 * rack_counts_face_value(&opp_counts) as f64;
        return Ok((value + playout_adjustment, true, rng));
    }
    if let Some(setup_started) = setup_started {
        DEPTH2_TRIAL_SETUP_MS.with(|elapsed| {
            elapsed.set(elapsed.get() + setup_started.elapsed().as_secs_f64() * 1000.0)
        });
    }
    let mut opponent_retained_leave = 0.0;
    let mut effective_depth = depth;
    let mut ply = 0;
    while ply < effective_depth {
        if M793_FORCED_SERIAL_INTERRUPT_AFTER_PLY.with(Cell::get) == Some(ply) {
            return Ok((0.0, false, rng));
        }
        if cap_reached(started, cap_ms) {
            return Ok((0.0, false, rng));
        }
        let mut placements_since_masks = Vec::new();
        if ply % 2 == 0 {
            let reply_started = DEPTH2_STAGE_PROFILE_ENABLED
                .with(Cell::get)
                .then(Instant::now);
            let reply_deadline = MovegenDeadlineGuard::current_deadline();
            let reply_guard = reply_deadline.map(|deadline| {
                MovegenDeadlineGuard::new(Some(deadline))
            });
            let chosen_reply: Option<ScoredPlacement> = if counter_search_mode == 1 && ply == 0 {
                let (reply, counter, complete) = counter_search_reply(
                    &board,
                    &opp_counts,
                    &our_counts,
                    &masks,
                    trie,
                    started,
                    cap_ms,
                );
                if !complete {
                    return Ok((0.0, false, rng));
                }
                cached_counter = counter;
                reply
            } else if (counter_search_mode == 2
                || counter_search_mode == 3
                || counter_search_mode == 4)
                && ply == 0
            {
                let (reply, complete, new_rng) = counter_search_reply_expected(
                    py,
                    &board,
                    &opp_counts,
                    &our_counts,
                    bag_scratch,
                    &masks,
                    trie,
                    started,
                    cap_ms,
                    rng,
                    if counter_search_mode == 3 { 4 } else { 8 },
                    counter_search_mode == 4,
                )?;
                rng = new_rng;
                if !complete {
                    return Ok((0.0, false, rng));
                }
                reply
            } else if reply_topk == usize::MAX / 2 {
                let (seed, new_rng) = random_u64(py, rng.bind(py))?;
                rng = new_rng;
                let temperature =
                    streamed_reply_temperature(reply_tau, bag_count, play.placements.len());
                generate_plays_softmax_sample(&board, &opp_counts, &masks, trie, temperature, seed)
                    .0
            } else if reply_topk > 0 {
                // EX-215: softmax over top-K static equity. EX-216: uniform over top-K by score.
                // `usize::MAX` is the opt-in full-support mode; legal play count is
                // bounded by the finite board/rack state space, so this cannot truncate.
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
                        let max_equity = top
                            .iter()
                            .map(|(equity, _)| *equity)
                            .fold(f64::NEG_INFINITY, f64::max);
                        top.iter()
                            .map(|(equity, _)| ((equity - max_equity) / reply_tau).exp())
                            .collect()
                    };
                    let (idx, new_rng) = weighted_index(py, rng.bind(py), &weights)?;
                    rng = new_rng;
                    Some(top[idx].1.clone())
                }
            } else if inner_select_equity {
                generate_plays_best_static_equity(&board, &opp_counts, &masks, trie).best
            } else {
                generate_plays_best_first_reply_maybe_profiled(
                    &board,
                    &opp_counts,
                    &masks,
                    trie,
                )
                .best
            };
            let reply_interrupted = reply_guard
                .as_ref()
                .is_some_and(MovegenDeadlineGuard::was_interrupted);
            drop(reply_guard);
            if reply_interrupted {
                MovegenDeadlineGuard::mark_current_interrupted();
                return Ok((0.0, false, rng));
            }
            // Modes 2-4 reserve the root refill after the opponent reply is
            // chosen, so shared hidden-rack worlds do not leak those tiles
            // into reply selection. Legacy mode 0 does not draw here: ply 1
            // already refills the root after the opponent draw (Python
            // `_depth2_trial_value` / EX-017 C.5). Mode 1 reserved the refill
            // before comparing replies.
            if (counter_search_mode == 2 || counter_search_mode == 3 || counter_search_mode == 4)
                && ply == 0
            {
                let our_total: usize = our_counts.iter().map(|&count| count.max(0) as usize).sum();
                let need = RACK_SIZE
                    .saturating_sub(our_total)
                    .min(bag_total(bag_scratch) as usize);
                if need > 0 {
                    let drawn = if let Some(order) = common_draw_order {
                        draw_tiles_from_world(bag_scratch, order, &mut common_draw_cursor, need)?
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
            }
            if let Some(started) = reply_started {
                DEPTH2_REPLY_GENERATION_MS.with(|elapsed| {
                    elapsed.set(elapsed.get() + started.elapsed().as_secs_f64() * 1000.0)
                });
            }
            if cap_reached(started, cap_ms) {
                return Ok((0.0, false, rng));
            }
            let inner_exchange = if common_draw_order.is_none() {
                prefer_inner_exchange(
                    &board,
                    &opp_counts,
                    bag_total(bag_scratch) as usize,
                    chosen_reply.as_ref(),
                )
            } else {
                None
            };
            if let Some(exchanged) = inner_exchange.as_ref() {
                rng = exchange_and_refill(py, &mut opp_counts, bag_scratch, exchanged, rng)?;
                placements_since_masks.clear();
                if inner_charge_opp {
                    opponent_retained_leave = rack_counts_to_leave(&opp_counts);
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
            } else if let Some(mv) = chosen_reply.as_ref() {
                if ply == 2 && BINGO_THREAT_ENABLED.with(Cell::get) && mv.placements.len() == 7 {
                    BINGO_THREAT_BINGOS.with(|count| count.set(count.get() + 1));
                }
                let opponent_rack_tiles = opp_counts
                    .iter()
                    .map(|&count| count.max(0) as usize)
                    .sum::<usize>();
                let spread_before_reply = LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(Cell::get) + value;
                board = apply_placements(&board, &mv.placements);
                placements_since_masks.clone_from(&mv.placements);
                value -= mv.score as f64;
                let spread_after_reply = LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(Cell::get) + value;
                if should_extend_lead_flip_line(
                    LEAD_FLIP_EXTENSION_ENABLED.with(Cell::get),
                    depth,
                    ply,
                    spread_before_reply,
                    spread_after_reply,
                ) {
                    effective_depth = 4;
                    LEAD_FLIP_EXTENSION_TRIALS.with(|count| count.set(count.get() + 1));
                }
                let (rl, rb) = remaining_letters(&opp_counts, &mv.placements);
                opp_counts = letters_to_rack_counts(&rl, &rb);
                // Bagless opponent rack-out settles before leave or own-response.
                // Mode 1 shares this apply path; reply selection stays in
                // counter_search_reply. `false` keeps the pre-repair continuation.
                if terminal_outplay_exact && rl.is_empty() && bag_total(bag_scratch) == 0 {
                    let playout_adjustment = 2.0 * rack_counts_face_value(&our_counts) as f64;
                    return Ok((value - playout_adjustment, true, rng));
                }
                if should_extend_bingo_line(
                    BINGO_QUIESCENCE_ENABLED.with(Cell::get),
                    depth,
                    ply,
                    opponent_rack_tiles,
                    mv.placements.len(),
                    bag_total(bag_scratch) as usize,
                ) {
                    effective_depth = 4;
                    BINGO_QUIESCENCE_EXTENSIONS.with(|count| count.set(count.get() + 1));
                }
            }
            // Leave tables value retained tiles, not the newly refilled rack.
            // Save the latest opponent leave before its draw, matching our
            // own pre-refill leave at the end of the continuation horizon.
            if inner_charge_opp {
                opponent_retained_leave = rack_counts_to_leave(&opp_counts);
            }
            let opp_total: usize = opp_counts.iter().map(|&c| c as usize).sum();
            let remaining = bag_total(bag_scratch);
            if opp_total < RACK_SIZE && remaining > 0 {
                let need = (RACK_SIZE - opp_total).min(remaining as usize);
                let drawn = if let Some(world_order) = common_draw_order {
                    draw_tiles_from_world(bag_scratch, world_order, &mut common_draw_cursor, need)?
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
                let draw_started = DEPTH2_STAGE_PROFILE_ENABLED
                    .with(Cell::get)
                    .then(Instant::now);
                let drawn = if let Some(world_order) = common_draw_order {
                    draw_tiles_from_world(bag_scratch, world_order, &mut common_draw_cursor, need)?
                } else {
                    let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
                    rng = new_rng;
                    drawn
                };
                if let Some(started) = draw_started {
                    DEPTH2_REFILL_DRAW_MS.with(|elapsed| {
                        elapsed.set(elapsed.get() + started.elapsed().as_secs_f64() * 1000.0)
                    });
                }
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
            let probe_response = DEPTH2_RESPONSE_PROBE_ENABLED.with(Cell::get);
            let is_duplicate = if probe_response {
                let mut key = Vec::with_capacity(CELLS + 27 * 4 + masks.len() * 4);
                key.extend_from_slice(&board);
                for count in our_counts {
                    key.extend_from_slice(&count.to_le_bytes());
                }
                for mask in &masks {
                    key.extend_from_slice(&mask.to_le_bytes());
                }
                DEPTH2_RESPONSE_CALLS.with(|n| n.set(n.get() + 1));
                let board_duplicate = DEPTH2_RESPONSE_BOARD_KEYS
                    .with(|keys| !keys.borrow_mut().insert(board.to_vec()));
                if board_duplicate {
                    DEPTH2_RESPONSE_BOARD_DUPLICATES.with(|n| n.set(n.get() + 1));
                }
                DEPTH2_RESPONSE_KEYS.with(|keys| !keys.borrow_mut().insert(key))
            } else {
                false
            };
            let response_started = DEPTH2_STAGE_PROFILE_ENABLED
                .with(Cell::get)
                .then(Instant::now);
            let response_deadline = MovegenDeadlineGuard::current_deadline();
            let response_guard = response_deadline.map(|deadline| {
                MovegenDeadlineGuard::new(Some(deadline))
            });
            let counter = if counter_search_mode == 1 && ply == 1 {
                cached_counter.take()
            } else if inner_select_equity {
                generate_plays_best_static_equity(&board, &our_counts, &masks, trie).best
            } else {
                generate_plays_best_first_own_response_maybe_profiled(
                    &board,
                    &our_counts,
                    &masks,
                    trie,
                )
                .best
            };
            let response_interrupted = response_guard
                .as_ref()
                .is_some_and(MovegenDeadlineGuard::was_interrupted);
            drop(response_guard);
            if response_interrupted {
                MovegenDeadlineGuard::mark_current_interrupted();
                return Ok((0.0, false, rng));
            }
            if let Some(started) = response_started {
                let ms = started.elapsed().as_secs_f64() * 1000.0;
                DEPTH2_OUR_RESPONSE_MS.with(|elapsed| elapsed.set(elapsed.get() + ms));
                if is_duplicate {
                    DEPTH2_RESPONSE_DUPLICATE_MS.with(|elapsed| elapsed.set(elapsed.get() + ms));
                }
            }
            if is_duplicate {
                DEPTH2_RESPONSE_DUPLICATES.with(|n| n.set(n.get() + 1));
            }
            if cap_reached(started, cap_ms) {
                return Ok((0.0, false, rng));
            }
            let inner_exchange = if common_draw_order.is_none() {
                prefer_inner_exchange(
                    &board,
                    &our_counts,
                    bag_total(bag_scratch) as usize,
                    counter.as_ref(),
                )
            } else {
                None
            };
            if let Some(exchanged) = inner_exchange.as_ref() {
                rng = exchange_and_refill(py, &mut our_counts, bag_scratch, exchanged, rng)?;
                placements_since_masks.clear();
            } else if let Some(mv) = counter.as_ref() {
                board = apply_placements(&board, &mv.placements);
                placements_since_masks.clone_from(&mv.placements);
                value += mv.score as f64;
                let (cl, cb) = remaining_letters(&our_counts, &mv.placements);
                our_counts = letters_to_rack_counts(&cl, &cb);
            }
        }
        if ply + 1 < effective_depth && !placements_since_masks.is_empty() {
            let mask_started = DEPTH2_STAGE_PROFILE_ENABLED
                .with(Cell::get)
                .then(Instant::now);
            if INCREMENTAL_CROSS_MASKS_ENABLED.with(Cell::get) {
                let updated = update_cross_masks(&board, &mut masks, &placements_since_masks, trie);
                CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(count.get() + updated as u64));
            } else {
                masks = pack_cross_masks(&board, trie);
            }
            if let Some(started) = mask_started {
                DEPTH2_CROSS_MASK_MS.with(|elapsed| {
                    elapsed.set(elapsed.get() + started.elapsed().as_secs_f64() * 1000.0)
                });
            }
        }
        if BINGO_THREAT_ENABLED.with(Cell::get) {
            if ply == 0 {
                BINGO_THREAT_TESTS.with(|count| count.set(count.get() + 1));
                if rack_has_legal_bingo(&board, &masks, &opp_counts, trie) {
                    effective_depth = 4;
                    BINGO_THREATS_FOUND.with(|count| count.set(count.get() + 1));
                    BINGO_THREAT_EXTENSIONS.with(|count| count.set(count.get() + 1));
                }
                if cap_reached(started, cap_ms) {
                    return Ok((0.0, false, rng));
                }
            } else if ply == 1 && effective_depth == 4 {
                BINGO_THREAT_TESTS.with(|count| count.set(count.get() + 1));
                if !rack_has_legal_bingo(&board, &masks, &opp_counts, trie) {
                    BINGO_THREATS_CLOSED.with(|count| count.set(count.get() + 1));
                }
                if cap_reached(started, cap_ms) {
                    return Ok((0.0, false, rng));
                }
            }
        }
        ply += 1;
        if M793_FORCED_SERIAL_INTERRUPT_AFTER_PLY.with(Cell::get) == Some(ply) {
            return Ok((0.0, false, rng));
        }
    }
    // Charge only the opponent's last retained leave. A post-draw seven-tile
    // rack is outside the KLV leave table's supported domain.
    let value = value + rack_counts_to_leave(&our_counts) - opponent_retained_leave;
    Ok((value, true, rng))
}

/// Resolve the private -1.0 phase sentinel using only public bag state.
pub(crate) fn streamed_reply_temperature(
    reply_tau: f64,
    pre_root_bag: usize,
    root_tiles_placed: usize,
) -> f64 {
    if reply_tau == -1.0 {
        let projected_reply_bag = pre_root_bag.saturating_sub(root_tiles_placed.min(pre_root_bag));
        if projected_reply_bag >= 10 {
            6.0
        } else {
            4.0
        }
    } else if reply_tau == -2.0 {
        // M706 frozen Macondo-HASTY profile map: T2 in both phases.
        2.0
    } else if reply_tau == -3.0 {
        // M706 frozen Macondo-SIMMING profile map: T6 in both phases.
        6.0
    } else {
        reply_tau
    }
}

/// EX-225 research diagnostic: evaluate one fixed opponent world with the
/// pre-existing depth-2 trial. This does not participate in move selection.
pub fn diagnostic_depth2_trial_value(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled: &[String],
    root_key: &[(usize, usize, u8, bool)],
    rng: Py<PyAny>,
    trie: &Trie,
    transition: &str,
    endgame_mode: &str,
    consecutive_zeros: u32,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
) -> PyResult<f64> {
    let masks = pack_cross_masks(board, trie);
    let play = generate_plays_all(board, rack_counts, &masks, trie)
        .plays
        .into_iter()
        .find(|p| p.placements.as_slice() == root_key)
        .ok_or_else(|| PyValueError::new_err("root placement not legal"))?;
    if transition == "legal_state" {
        return legal_state_trial_value(
            py,
            board,
            rack_counts,
            unseen,
            sampled,
            &play,
            endgame_mode,
            consecutive_zeros,
            true,
            rng,
            trie,
        )
        .map(|(v, _)| v);
    }
    if transition != "legacy" {
        return Err(PyValueError::new_err("unknown transition"));
    }
    let after = apply_placements(board, &play.placements);
    let after_masks = pack_cross_masks(&after, trie);
    let mut bag = Vec::new();
    let bag_count = unseen
        .iter()
        .map(|(_, n)| *n as usize)
        .sum::<usize>()
        .saturating_sub(sampled.len());
    let (value, complete, _) = depth2_trial_value(
        py,
        &after,
        &play,
        rack_counts,
        unseen,
        &mut bag,
        bag_count,
        sampled,
        None,
        false,
        false,
        0,
        2,
        reply_topk,
        reply_tau,
        reply_score_uniform,
        Instant::now(),
        f64::INFINITY,
        rng,
        &after_masks,
        trie,
    )?;
    if !complete {
        return Err(PyValueError::new_err("diagnostic trial incomplete"));
    }
    Ok(value)
}

/// M793 fixed-world parity diagnostic for the serial and pure-Rust parallel
/// legacy evaluators. The residual draw order is supplied explicitly to both.
pub fn diagnostic_parallel_depth_parity(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled: &[String],
    draw_order: &[String],
    root_key: &[(usize, usize, u8, bool)],
    rollout_depth: usize,
    forced_interrupt_after_ply: Option<u8>,
    trie: &Trie,
) -> PyResult<(f64, Option<f64>)> {
    if rollout_depth != 2 && rollout_depth != 4 && rollout_depth != 6 {
        return Err(PyValueError::new_err(
            "M795 depth must be two, four, or six",
        ));
    }
    let masks = pack_cross_masks(board, trie);
    let play = generate_plays_all(board, rack_counts, &masks, trie)
        .plays
        .into_iter()
        .find(|p| p.placements.as_slice() == root_key)
        .ok_or_else(|| PyValueError::new_err("M793 root placement not legal"))?;
    let after = apply_placements(board, &play.placements);
    let after_masks = pack_cross_masks(&after, trie);
    let bag_count = unseen
        .iter()
        .map(|(_, n)| *n as usize)
        .sum::<usize>()
        .saturating_sub(sampled.len());
    let mut bag = Vec::new();
    let (serial, complete, _) = depth2_trial_value(
        py,
        &after,
        &play,
        rack_counts,
        unseen,
        &mut bag,
        bag_count,
        sampled,
        Some(draw_order),
        false,
        false,
        0,
        rollout_depth,
        0,
        10.0,
        false,
        Instant::now(),
        f64::INFINITY,
        py.None(),
        &after_masks,
        trie,
    )?;
    if !complete {
        return Err(PyValueError::new_err("M793 serial reference incomplete"));
    }
    let parallel = parallel_legacy_trial_value(
        &after,
        &play,
        rack_counts,
        unseen,
        sampled,
        draw_order,
        bag_count,
        rollout_depth,
        forced_interrupt_after_ply,
        &after_masks,
        trie,
        Instant::now(),
        f64::INFINITY,
    );
    Ok((serial, parallel))
}

/// M736 experimental batch path. Share root parsing, cross masks, and legal
/// root-play generation across the supplied candidate x common-world matrix.
pub fn diagnostic_depth2_trial_values(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled_worlds: &[Vec<String>],
    root_keys: &[Vec<(usize, usize, u8, bool)>],
    rng_states: &[Py<PyAny>],
    trie: &Trie,
    endgame_mode: &str,
    consecutive_zeros: u32,
) -> PyResult<Vec<Vec<f64>>> {
    if sampled_worlds.is_empty() || root_keys.is_empty() || sampled_worlds.len() != rng_states.len()
    {
        return Err(PyValueError::new_err(
            "M736 batch inputs must have nonempty matching worlds/RNG states",
        ));
    }
    let masks = pack_cross_masks(board, trie);
    let legal_plays = generate_plays_all(board, rack_counts, &masks, trie).plays;
    let mut candidates = Vec::with_capacity(root_keys.len());
    for key in root_keys {
        let play = legal_plays
            .iter()
            .find(|play| play.placements.as_slice() == key.as_slice())
            .cloned()
            .ok_or_else(|| {
                PyValueError::new_err("M736 batch contains an illegal root placement")
            })?;
        candidates.push(play);
    }
    let mut matrix = vec![vec![0.0; sampled_worlds.len()]; candidates.len()];
    for (world_index, (sampled, rng_state)) in sampled_worlds.iter().zip(rng_states).enumerate() {
        for (candidate_index, play) in candidates.iter().enumerate() {
            let (value, _) = legal_state_trial_value(
                py,
                board,
                rack_counts,
                unseen,
                sampled,
                play,
                endgame_mode,
                consecutive_zeros,
                true,
                rng_state.clone_ref(py),
                trie,
            )?;
            matrix[candidate_index][world_index] = value;
        }
    }
    Ok(matrix)
}

/// Fixed-world batch through the production legacy continuation path at depth 2, 4, or 6.
/// `terminal_outplay_exact=false` reproduces the pre-repair continuation after
/// a bagless root or opponent outplay; true uses the exact terminal return.
pub fn diagnostic_legacy_depth2_trial_values(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled_worlds: &[Vec<String>],
    root_keys: &[Vec<(usize, usize, u8, bool)>],
    rng_states: &[Py<PyAny>],
    terminal_outplay_exact: bool,
    rollout_depth: usize,
    inner_select_equity: bool,
    trie: &Trie,
) -> PyResult<Vec<Vec<f64>>> {
    if sampled_worlds.is_empty() || root_keys.is_empty() || sampled_worlds.len() != rng_states.len() {
        return Err(PyValueError::new_err(
            "legacy depth-2 batch needs nonempty matching worlds/RNG states",
        ));
    }
    if rollout_depth != 2 && rollout_depth != 4 && rollout_depth != 6 {
        return Err(PyValueError::new_err(
            "legacy batch rollout depth must be two, four, or six",
        ));
    }
    let masks = pack_cross_masks(board, trie);
    let legal_plays = generate_plays_all(board, rack_counts, &masks, trie).plays;
    let mut candidates = Vec::with_capacity(root_keys.len());
    for key in root_keys {
        let play = legal_plays
            .iter()
            .find(|play| play.placements.as_slice() == key.as_slice())
            .cloned()
            .ok_or_else(|| PyValueError::new_err("legacy batch contains an illegal root play"))?;
        candidates.push(play);
    }
    let bag_count = unseen
        .iter()
        .map(|(_, count)| *count as usize)
        .sum::<usize>();
    let mut matrix = vec![vec![0.0; sampled_worlds.len()]; candidates.len()];
    for (world_index, (sampled, rng_state)) in sampled_worlds.iter().zip(rng_states).enumerate() {
        let trial_bag_count = bag_count.saturating_sub(sampled.len());
        for (candidate_index, play) in candidates.iter().enumerate() {
            let after = apply_placements(board, &play.placements);
            let after_masks = pack_cross_masks(&after, trie);
            let mut bag = Vec::new();
            let (value, complete, _) = depth2_trial_value_with_terminal_mode(
                py,
                &after,
                play,
                rack_counts,
                unseen,
                &mut bag,
                trial_bag_count,
                sampled,
                None,
                inner_select_equity,
                false,
                0,
                rollout_depth,
                terminal_outplay_exact,
                0,
                10.0,
                false,
                Instant::now(),
                f64::INFINITY,
                rng_state.clone_ref(py),
                &after_masks,
                trie,
            )?;
            if !complete {
                return Err(PyValueError::new_err("legacy depth-2 batch trial incomplete"));
            }
            matrix[candidate_index][world_index] = value;
        }
    }
    Ok(matrix)
}

fn physical_tile_token_legal(token: &str) -> bool {
    Tile::from_token(token).is_some()
}

fn count_physical_tokens(tokens: &[String]) -> PyResult<HashMap<String, u32>> {
    let mut counts = HashMap::new();
    for token in tokens {
        if !physical_tile_token_legal(token) {
            return Err(PyValueError::new_err(
                "fixed-draw diagnostic contains an illegal tile token",
            ));
        }
        *counts.entry(token.clone()).or_insert(0) += 1;
    }
    Ok(counts)
}

/// Validate sampled rack and residual `draw_order` against unseen, then return
/// the residual bag count. Rejects inconsistent inputs instead of saturating.
fn validate_fixed_draw_world(
    unseen: &[(String, u32)],
    sampled: &[String],
    draw_order: &[String],
) -> PyResult<usize> {
    if sampled.len() != RACK_SIZE {
        return Err(PyValueError::new_err(
            "fixed-draw sampled rack must contain exactly 7 legal tile tokens",
        ));
    }
    let mut unseen_counts: HashMap<String, u32> = HashMap::new();
    let mut unseen_total = 0usize;
    for (token, count) in unseen {
        if !physical_tile_token_legal(token) {
            return Err(PyValueError::new_err(
                "fixed-draw diagnostic contains an illegal tile token",
            ));
        }
        if *count == 0 {
            return Err(PyValueError::new_err(
                "fixed-draw unseen counts must be positive",
            ));
        }
        if unseen_counts.contains_key(token) {
            return Err(PyValueError::new_err(
                "fixed-draw unseen contains duplicate token keys",
            ));
        }
        unseen_counts.insert(token.clone(), *count);
        unseen_total = unseen_total
            .checked_add(*count as usize)
            .ok_or_else(|| PyValueError::new_err("fixed-draw unseen count overflow"))?;
    }
    let sampled_counts = count_physical_tokens(sampled)?;
    for (token, need) in &sampled_counts {
        let have = unseen_counts.get(token).copied().unwrap_or(0);
        if *need > have {
            return Err(PyValueError::new_err(
                "fixed-draw sampled rack is not a physical submultiset of unseen",
            ));
        }
    }
    let mut remaining = unseen_counts;
    for (token, need) in sampled_counts {
        let left = remaining.get(&token).copied().unwrap_or(0) - need;
        if left == 0 {
            remaining.remove(&token);
        } else {
            remaining.insert(token, left);
        }
    }
    let draw_counts = count_physical_tokens(draw_order)?;
    if draw_counts != remaining {
        return Err(PyValueError::new_err(
            "fixed-draw draw_order must be the remaining unseen physical multiset",
        ));
    }
    if unseen_total < RACK_SIZE {
        return Err(PyValueError::new_err(
            "fixed-draw sampled rack is not a physical submultiset of unseen",
        ));
    }
    Ok(unseen_total - RACK_SIZE)
}

/// Diagnostic-only serial legacy depth-2 value for one opponent rack and an
/// explicit residual `draw_order`. Does not run the parallel path, SearchAgent
/// dispatch, or IID residual shuffle (`draw_order=None`).
pub fn diagnostic_legacy_depth2_trial_value_fixed_draw(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled: &[String],
    draw_order: &[String],
    root_key: &[(usize, usize, u8, bool)],
    rng: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(f64, bool)> {
    let bag_count = validate_fixed_draw_world(unseen, sampled, draw_order)?;
    let masks = pack_cross_masks(board, trie);
    let play = generate_plays_all(board, rack_counts, &masks, trie)
        .plays
        .into_iter()
        .find(|play| play.placements.as_slice() == root_key)
        .ok_or_else(|| PyValueError::new_err("fixed-draw diagnostic contains an illegal root play"))?;
    let after = apply_placements(board, &play.placements);
    let after_masks = pack_cross_masks(&after, trie);
    let mut bag = Vec::new();
    let (value, complete, _) = depth2_trial_value_with_terminal_mode(
        py,
        &after,
        &play,
        rack_counts,
        unseen,
        &mut bag,
        bag_count,
        sampled,
        Some(draw_order),
        false,
        false,
        0,
        2,
        true,
        0,
        10.0,
        false,
        Instant::now(),
        f64::INFINITY,
        rng,
        &after_masks,
        trie,
    )?;
    Ok((value, complete))
}

fn resolve_diagnostic_fixed_roots(
    plays: &[ScoredPlacement],
    keys: &[Vec<(usize, usize, u8, bool)>],
) -> Result<Vec<ScoredPlacement>, String> {
    if keys.is_empty() {
        return Err("diagnostic_fixed_root_keys must be non-empty".to_string());
    }
    let mut seen: HashSet<&[(usize, usize, u8, bool)]> = HashSet::with_capacity(keys.len());
    let mut resolved = Vec::with_capacity(keys.len());
    for key in keys {
        if !seen.insert(key.as_slice()) {
            return Err("diagnostic_fixed_root_keys contains a duplicate root play".to_string());
        }
        let play = plays
            .iter()
            .find(|play| play.placements.as_slice() == key.as_slice())
            .ok_or_else(|| {
                "diagnostic_fixed_root_keys contains an illegal root play".to_string()
            })?;
        resolved.push(play.clone());
    }
    Ok(resolved)
}

#[cfg(test)]
mod diagnostic_fixed_root_tests {
    use super::{resolve_diagnostic_fixed_roots, ScoredPlacement};

    fn play(placements: Vec<(usize, usize, u8, bool)>) -> ScoredPlacement {
        ScoredPlacement {
            score: 10,
            main_word: "AB".into(),
            words: vec!["AB".into()],
            row: placements[0].0,
            col: placements[0].1,
            horizontal: true,
            placements,
        }
    }

    #[test]
    fn empty_explicit_root_list_is_invalid() {
        let plays = vec![play(vec![(7, 7, 0, false), (7, 8, 19, false)])];
        let err = match resolve_diagnostic_fixed_roots(&plays, &[]) {
            Err(message) => message,
            Ok(_) => panic!("empty explicit root list must fail closed"),
        };
        assert!(err.contains("must be non-empty"), "{err}");
    }

    #[test]
    fn explicit_ordered_roots_resolve_to_requested_placements() {
        let first = play(vec![(7, 7, 0, false), (7, 8, 19, false)]);
        let second = play(vec![(7, 6, 19, false), (7, 7, 0, false)]);
        let third = play(vec![(6, 7, 0, false), (7, 7, 19, false)]);
        let plays = vec![first.clone(), second.clone(), third.clone()];
        let keys = vec![
            third.placements.clone(),
            first.placements.clone(),
            second.placements.clone(),
        ];
        let resolved = resolve_diagnostic_fixed_roots(&plays, &keys).unwrap();
        assert_eq!(resolved.len(), 3);
        assert_eq!(resolved[0].placements, third.placements);
        assert_eq!(resolved[1].placements, first.placements);
        assert_eq!(resolved[2].placements, second.placements);
        assert_eq!(resolved[0].row, third.row);
        assert_eq!(resolved[1].row, first.row);
        assert_eq!(resolved[2].row, second.row);
    }

    #[test]
    fn duplicate_explicit_roots_are_rejected() {
        let first = play(vec![(7, 7, 0, false), (7, 8, 19, false)]);
        let second = play(vec![(7, 6, 19, false), (7, 7, 0, false)]);
        let plays = vec![first.clone(), second.clone()];
        let keys = vec![
            second.placements.clone(),
            first.placements.clone(),
            second.placements.clone(),
        ];
        let err = match resolve_diagnostic_fixed_roots(&plays, &keys) {
            Err(message) => message,
            Ok(_) => panic!("duplicate explicit roots must fail closed"),
        };
        assert!(err.contains("duplicate"), "{err}");
    }
}

fn legal_state_trial_value(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    sampled: &[String],
    play: &ScoredPlacement,
    endgame_mode: &str,
    consecutive_zeros: u32,
    with_counter: bool,
    rng: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(f64, Py<PyAny>)> {
    let mut residual = unseen_to_bag(unseen);
    if !subtract_keys_bag(&mut residual, sampled) {
        return Err(PyValueError::new_err("illegal sampled rack"));
    }
    let mut bag_tokens = expand_bag_pool(&residual);
    let rng = shuffle_strings(py, rng.bind(py), &mut bag_tokens)?;
    let bag: Vec<Tile> = bag_tokens
        .iter()
        .map(|t| Tile::from_token(t).unwrap())
        .collect();
    let mut own = Vec::new();
    for (letter, &count) in rack_counts.iter().enumerate() {
        let token = if letter == 26 {
            "?".to_string()
        } else {
            ((b'A' + letter as u8) as char).to_string()
        };
        let tile = Tile::from_token(&token).unwrap();
        own.extend(std::iter::repeat_n(tile, count.max(0) as usize));
    }
    let opponent: Vec<Tile> = sampled
        .iter()
        .map(|t| Tile::from_token(t).unwrap())
        .collect();
    let mut snap = GameSnapshot {
        endgame_mode: endgame_mode.to_string(),
        turn: 0,
        scores: [0, 0],
        consecutive_zeros,
        over: false,
        end_reason: None,
        racks: [own, opponent],
        bag,
        board: *board,
        rng_state: rng.clone_ref(py),
    };
    apply_play(&mut snap, play.placements.clone(), play.horizontal, trie)
        .map_err(|e| e.into_pyerr())?;
    if snap.over {
        return Ok(((snap.scores[0] - snap.scores[1]) as f64, rng));
    }
    let masks = pack_cross_masks(&snap.board, trie);
    let reply_counts =
        rack_counts_from_tokens(&snap.racks[1].iter().map(Tile::token).collect::<Vec<_>>());
    let reply = generate_plays_best(&snap.board, &reply_counts, &masks, trie).best;
    if let Some(mv) = reply {
        apply_play(&mut snap, mv.placements, mv.horizontal, trie).map_err(|e| e.into_pyerr())?;
    } else {
        apply_pass(&mut snap).map_err(|e| e.into_pyerr())?;
    }
    if snap.over {
        return Ok(((snap.scores[0] - snap.scores[1]) as f64, rng));
    }
    let mut leave = rack_counts_to_leave(&rack_counts_from_tokens(
        &snap.racks[0].iter().map(Tile::token).collect::<Vec<_>>(),
    ));
    if with_counter {
        let masks = pack_cross_masks(&snap.board, trie);
        let own_counts =
            rack_counts_from_tokens(&snap.racks[0].iter().map(Tile::token).collect::<Vec<_>>());
        let counter = generate_plays_best(&snap.board, &own_counts, &masks, trie).best;
        if let Some(mv) = counter {
            let (letters, blanks) = remaining_letters(&own_counts, &mv.placements);
            leave = leave_value(&letters, &blanks);
            apply_play(&mut snap, mv.placements, mv.horizontal, trie)
                .map_err(|e| e.into_pyerr())?;
        } else {
            apply_pass(&mut snap).map_err(|e| e.into_pyerr())?;
        }
    }
    let spread = (snap.scores[0] - snap.scores[1]) as f64;
    Ok((spread + if snap.over { 0.0 } else { leave }, rng))
}

#[derive(Default)]
pub struct Depth2DecisionStats {
    pub root_movegen_ms: f64,
    pub diagnostic_movegen_ms: f64,
    pub diagnostic_ranking_ms: f64,
    pub diagnostic_trial_body_ms: f64,
    pub diagnostic_reply_generation_ms: f64,
    pub diagnostic_trial_setup_ms: f64,
    pub diagnostic_our_response_ms: f64,
    pub diagnostic_refill_draw_ms: f64,
    pub diagnostic_cross_mask_ms: f64,
    pub diagnostic_response_calls: u64,
    pub diagnostic_response_duplicates: u64,
    pub diagnostic_response_board_duplicates: u64,
    pub diagnostic_response_duplicate_ms: f64,
    pub depth2_cap_hit: bool,
    pub movegen_deadline_interrupted: bool,
    pub root_movegen_interrupted: bool,
    pub depth2_trials_full: u32,
    pub depth2_trials_fallback_depth1: u32,
    pub depth2_equity_gated: bool,
    pub effective_cap_ms: f64,
    pub cap_meter_elapsed_ms: f64,
    pub move_stability_rounds: u32,
    pub move_stability_leader_changes: u32,
    pub move_stability_early_stop: bool,
    pub candidate_visits: Vec<u32>,
    pub candidate_mean_values: Vec<Option<f64>>,
    pub selected_candidate_index: Option<u32>,
    pub candidate_trial_elapsed_ms: Vec<Vec<f64>>,
    pub candidate_trial_elapsed_ns: Vec<Vec<u64>>,
    pub candidate_root_ids: Vec<String>,
    pub gumbel_pool_ranks: Vec<u32>,
    pub gumbel_selected_roots: Vec<u32>,
    pub gumbel_q_ranks: Vec<f64>,
    pub bingo_extension_trials: u32,
    pub bingo_threat_tests: u32,
    pub bingo_threats_found: u32,
    pub bingo_threat_extension_trials: u32,
    pub bingo_threats_closed: u32,
    pub bingo_threat_opponent_bingos: u32,
    pub lead_flip_extension_trials: u32,
    pub cross_mask_entries_updated: u64,
    pub movegen_contexts_built: u32,
    pub movegen_contexts_reused: u32,
    pub board_bingo_probabilities: Vec<f64>,
    pub board_bingo_support_fallbacks: u32,
    pub board_bingo_stratum_trials: u32,
    pub rave_shared_roots: u32,
    pub rave_shared_samples: u64,
    pub rave_mean_abs_adjustment: f64,
    pub parallel_worker_jobs: Vec<u32>,
    pub parallel_root_visits: Vec<u32>,
    pub parallel_root_peak_in_flight: u32,
    pub rack_point_cv_samples: u32,
    pub rack_point_cv_raw_variance: f64,
    pub rack_point_cv_adjusted_variance: f64,
    pub rack_point_cv_covariance: f64,
    pub antithetic_pair_count: u32,
    pub antithetic_pair_covariance: f64,
    pub antithetic_pair_correlation: f64,
    pub full_game_rollouts_completed: u32,
    pub full_game_rollouts_incomplete: u32,
    pub full_game_rollout_decisions: u32,
    pub full_game_rollouts_won: u32,
    pub full_game_rollout_spread_sum: f64,
    pub full_game_rollout_elapsed_ms: f64,
    pub mccfr_iterations: u32,
    pub mccfr_root_strategy: Vec<f64>,
    pub mccfr_root_entropy: f64,
    pub mccfr_response_visits: u64,
    pub mccfr_information_sets: u32,
    pub mccfr_fallback: bool,
    pub ismcts_iterations: u32,
    pub ismcts_root_visits: Vec<u32>,
    pub ismcts_root_values: Vec<f64>,
    pub ismcts_root_entropy: f64,
    pub ismcts_response_visits: u64,
    pub ismcts_response_availability: u64,
    pub ismcts_information_sets: u32,
    pub ismcts_sampled_rack_worlds: u32,
    pub ismcts_fallback: bool,
    pub peg1_preendgame_finalists: u32,
    pub peg1_preendgame_worlds_completed: u32,
    pub peg1_preendgame_nodes: u64,
    pub peg1_preendgame_terminal_leaves: u64,
    pub peg1_preendgame_greedy_leaves: u64,
    pub peg1_preendgame_fallback: bool,
    pub peg1_preendgame_elapsed_ms: f64,
    pub peg1_preendgame_stage0_ranks: Vec<u32>,
    pub peg1_iterative_tt_stage0_candidates: u32,
    pub peg1_iterative_tt_stage0_worlds_per_candidate: u32,
    pub peg1_iterative_tt_probes: u64,
    pub peg1_iterative_tt_hits: u64,
    pub peg1_iterative_tt_cutoffs: u64,
    pub peg1_iterative_tt_cross_world_probes: u64,
    pub peg1_iterative_tt_cross_world_hits: u64,
    pub peg1_iterative_tt_max_completed_depth: u8,
    pub peg1_lmr_reductions: u64,
    pub peg1_lmr_researches: u64,
    pub peg1_aspiration_fail_low: u64,
    pub peg1_aspiration_fail_high: u64,
    pub peg1_aspiration_researches: u64,
    pub peg1_pvs_scouts: u64,
    pub peg1_pvs_researches: u64,
    pub peg1_bstar_expansions: u32,
    pub peg1_bstar_bound_updates: u32,
    pub peg1_bstar_proof_terminations: u32,
    pub peg1_bstar_invalid_intervals: u32,
    pub cvar_active: bool,
    pub cvar_eligible_candidates: u32,
    pub cvar_mean_fallback: bool,
    pub cvar_state_band: i8,
    pub cvar_lower_active: bool,
    pub cvar_upper_active: bool,
}

const IMM_BACKUP_ALPHA: f64 = 0.25;
const IMM_BACKUP_MIN_WORLDS: usize = 16;

fn imm_backup_mix(legacy: f64, heuristic: f64) -> f64 {
    (1.0 - IMM_BACKUP_ALPHA) * legacy + IMM_BACKUP_ALPHA * heuristic
}

fn imm_backup_mean(values: &[f64]) -> Option<f64> {
    (!values.is_empty()).then(|| values.iter().sum::<f64>() / values.len() as f64)
}

fn imm_backup_coverage_active(coverage: &[u32]) -> bool {
    coverage
        .iter()
        .filter(|&&worlds| worlds as usize >= IMM_BACKUP_MIN_WORLDS)
        .count()
        >= 2
}

fn imm_backup_worst_response(values: &[f64]) -> Option<f64> {
    values.iter().copied().reduce(f64::min)
}

fn imm_backup_add_reply(replies: &mut Vec<ScoredPlacement>, reply: Option<ScoredPlacement>) {
    if let Some(reply) = reply {
        if !replies
            .iter()
            .any(|seen| seen.horizontal == reply.horizontal && seen.placements == reply.placements)
        {
            replies.push(reply);
        }
    }
}

fn imm_backup_response_value(
    root_score: i32,
    opponent_reply: Option<&ScoredPlacement>,
    opponent_rack: &[i32; 27],
    own_rack: &[i32; 27],
    board_after_root: &[u8; CELLS],
    trie: &Trie,
) -> f64 {
    let (board_after_reply, opponent_leave, reply_score) = if let Some(reply) = opponent_reply {
        let (letters, blanks) = remaining_letters(opponent_rack, &reply.placements);
        let remaining = letters_to_rack_counts(&letters, &blanks);
        (
            apply_placements(board_after_root, &reply.placements),
            rack_counts_to_leave(&remaining),
            reply.score,
        )
    } else {
        (*board_after_root, rack_counts_to_leave(opponent_rack), 0)
    };
    let own_masks = pack_cross_masks(&board_after_reply, trie);
    let counter =
        generate_plays_best_static_equity(&board_after_reply, own_rack, &own_masks, trie).best;
    let (counter_score, own_leave) = if let Some(counter) = counter {
        let (letters, blanks) = remaining_letters(own_rack, &counter.placements);
        (
            counter.score,
            rack_counts_to_leave(&letters_to_rack_counts(&letters, &blanks)),
        )
    } else {
        (0, rack_counts_to_leave(own_rack))
    };
    (root_score - reply_score + counter_score) as f64 + own_leave - opponent_leave
}

/// Evaluate the two registered opponent replies in one sampled physical tile
/// world. The root refill is drawn once and shared by both continuation lines.
fn imm_backup_trial_value(
    py: Python<'_>,
    play: &ScoredPlacement,
    board_after_root: &[u8; CELLS],
    rack_counts: &[i32; 27],
    sampled: &[String],
    unseen: &[(String, u32)],
    bag_scratch: &mut BagVec,
    bag_count: usize,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    trie: &Trie,
) -> PyResult<Option<f64>> {
    imm_backup_trial_value_with_interrupt_check(
        py,
        play,
        board_after_root,
        rack_counts,
        sampled,
        unseen,
        bag_scratch,
        bag_count,
        started,
        cap_ms,
        rng,
        trie,
        || cap_reached(started, cap_ms),
    )
}

fn imm_backup_trial_value_with_interrupt_check<F>(
    py: Python<'_>,
    play: &ScoredPlacement,
    board_after_root: &[u8; CELLS],
    rack_counts: &[i32; 27],
    sampled: &[String],
    unseen: &[(String, u32)],
    bag_scratch: &mut BagVec,
    bag_count: usize,
    started: Instant,
    cap_ms: f64,
    rng: Py<PyAny>,
    trie: &Trie,
    mut interrupted: F,
) -> PyResult<Option<f64>>
where
    F: FnMut() -> bool,
{
    let _ = (started, cap_ms); // Used by the production interruption closure.
    if interrupted() || !multiset_legal_sample(unseen, sampled) {
        return Ok(None);
    }
    reset_bag_from_unseen(bag_scratch, unseen);
    if !subtract_keys_bag(bag_scratch, sampled) {
        return Ok(None);
    }
    let (own_letters, own_blanks) = remaining_letters(rack_counts, &play.placements);
    let mut own_rack = letters_to_rack_counts(&own_letters, &own_blanks);
    let need = RACK_SIZE.saturating_sub(own_rack.iter().map(|&count| count.max(0) as usize).sum());
    if bag_count > 0 && need > 0 && bag_total(bag_scratch) > 0 {
        let (drawn, _new_rng) = draw_tiles(py, bag_scratch, need, rng)?;
        for token in drawn {
            if let Some(tile) = Tile::from_token(&token) {
                if tile.rack_blank {
                    own_rack[26] += 1;
                } else {
                    own_rack[tile.letter_idx as usize] += 1;
                }
            }
        }
    }
    if interrupted() {
        return Ok(None);
    }

    let opponent_rack = rack_counts_from_tokens(sampled);
    let reply_masks = pack_cross_masks(board_after_root, trie);
    let max_score_reply =
        generate_plays_best(board_after_root, &opponent_rack, &reply_masks, trie).best;
    if interrupted() {
        return Ok(None);
    }
    let max_equity_reply =
        generate_plays_best_static_equity(board_after_root, &opponent_rack, &reply_masks, trie)
            .best;
    if interrupted() {
        return Ok(None);
    }

    let mut replies = Vec::with_capacity(2);
    imm_backup_add_reply(&mut replies, max_score_reply);
    imm_backup_add_reply(&mut replies, max_equity_reply);
    if replies.is_empty() {
        return Ok(Some(imm_backup_response_value(
            play.score,
            None,
            &opponent_rack,
            &own_rack,
            board_after_root,
            trie,
        )));
    }

    let mut response_values = Vec::with_capacity(replies.len());
    for reply in &replies {
        if interrupted() {
            return Ok(None);
        }
        let value = imm_backup_response_value(
            play.score,
            Some(reply),
            &opponent_rack,
            &own_rack,
            board_after_root,
            trie,
        );
        if interrupted() {
            return Ok(None);
        }
        response_values.push(value);
    }
    Ok(imm_backup_worst_response(&response_values))
}

const DESPOT_BRANCH_PENALTY: f64 = 2.0;
// Bound the one-ply score-difference plus continuation equity used by the
// DESPOT policy arms. A legal move uses at most seven new tiles on a 15x15
// board; even assigning every face value the maximum (10), every new letter
// a 3x letter premium, three 3x word premiums on the main word, seven maximum
// cross words, a 50-point bingo, and the maximum exposure penalty gives a
// score below 20,000. The continuation adds another legal move and a leave
// lookup. The 100,000 envelope leaves ample room for KLV values and rejects
// corrupted/non-finite utility before it can affect pruning. Values outside
// it disable bound guidance for that decision and trigger the equity fallback.
const DESPOT_RETURN_ABS_BOUND: f64 = 100_000.0;
const DESPOT_CONFIDENCE_DELTA: f64 = 0.05;

fn despot_observation_key(reply: &[(usize, usize, u8, bool)], refill: &[String]) -> String {
    let mut visible_refill = refill.to_vec();
    visible_refill.sort();
    format!("{:?}|{:?}", reply, visible_refill)
}

fn despot_regularized_value(mean_leaf_value: f64, observation_branches: usize) -> f64 {
    mean_leaf_value - DESPOT_BRANCH_PENALTY * observation_branches as f64
}

fn despot_confidence_bounds(
    samples: &[f64],
    branch_count: usize,
    candidate_count: usize,
    max_scenarios: usize,
) -> (f64, f64) {
    if samples.is_empty() {
        return (f64::NEG_INFINITY, f64::INFINITY);
    }
    if samples
        .iter()
        .any(|value| !value.is_finite() || value.abs() > DESPOT_RETURN_ABS_BOUND)
    {
        return (f64::NEG_INFINITY, f64::INFINITY);
    }
    let n = samples.len() as f64;
    let mean = samples.iter().sum::<f64>() / n;
    let log_term = (2.0 * candidate_count.max(1) as f64 * max_scenarios.max(1) as f64
        / DESPOT_CONFIDENCE_DELTA)
        .ln();
    let radius = 2.0 * DESPOT_RETURN_ABS_BOUND * (log_term / (2.0 * n)).sqrt();
    let known_penalty = DESPOT_BRANCH_PENALTY * branch_count as f64;
    let remaining = max_scenarios.saturating_sub(samples.len());
    let lower = mean - radius - DESPOT_BRANCH_PENALTY * (branch_count + remaining) as f64;
    (lower, mean + radius - known_penalty)
}

#[derive(Default)]
struct DespotBranch {
    values: Vec<f64>,
    board: Option<[u8; CELLS]>,
    own_counts: Option<[i32; 27]>,
    continuation_value: Option<f64>,
}

fn despot_incomplete_stats(
    branches: &[BTreeMap<String, DespotBranch>],
    scenarios: usize,
    cap_ms: f64,
) -> Depth2DecisionStats {
    let branch_counts: Vec<u32> = branches
        .iter()
        .map(|candidate| candidate.len() as u32)
        .collect();
    let total_branches = branch_counts.iter().copied().sum();
    let merged: u32 = branches
        .iter()
        .flat_map(|candidate| candidate.values())
        .map(|branch| branch.values.len().saturating_sub(1) as u32)
        .sum();
    Depth2DecisionStats {
        depth2_cap_hit: true,
        depth2_trials_full: (scenarios * branches.len()) as u32,
        depth2_trials_fallback_depth1: 1,
        effective_cap_ms: cap_ms,
        candidate_visits: vec![scenarios as u32; branches.len()],
        candidate_trial_elapsed_ms: Vec::new(),
        ismcts_iterations: scenarios as u32,
        ismcts_root_visits: branch_counts,
        ismcts_response_visits: merged as u64,
        ismcts_information_sets: total_branches,
        ismcts_sampled_rack_worlds: scenarios as u32,
        ismcts_fallback: true,
        ..Depth2DecisionStats::default()
    }
}

/// A shallow sparse scenario policy: each sampled hidden rack and residual
/// draw order is evaluated for every root candidate, then continuation moves
/// are selected once per observable (reply, own refill) branch.
fn choose_despot_sparse_policy(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    ranked: &[ScoredPlacement],
    scenarios_requested: usize,
    cap_ms: f64,
    reject_sacrifice: bool,
    bound_guided: bool,
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>, Depth2DecisionStats)> {
    let started = Instant::now();
    let opponent_pool = expand_unseen_pool(unseen);
    let equity_top = ranked[0].clone();
    let mut rng = rng_state;
    let mut candidate_branches: Vec<BTreeMap<String, DespotBranch>> =
        (0..ranked.len()).map(|_| BTreeMap::new()).collect();
    let mut candidate_policy_samples: Vec<Vec<f64>> = vec![Vec::new(); ranked.len()];
    let mut candidate_active = vec![true; ranked.len()];
    let mut bound_prunes = 0u32;
    let mut bound_updates = 0u32;
    let mut invalid_bounds = 0u32;
    let mut completed_scenarios = 0usize;
    let mut cap_hit = false;

    for _ in 0..scenarios_requested {
        if bound_guided && candidate_active.iter().filter(|active| **active).count() <= 1 {
            break;
        }
        if cap_reached(started, cap_ms) {
            cap_hit = true;
            break;
        }
        let (sampled, next_rng) =
            sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?;
        rng = next_rng;
        let Some(mut world_order) = pool_without_rack(&opponent_pool, &sampled) else {
            cap_hit = true;
            break;
        };
        rng = shuffle_strings(py, rng.bind(py), &mut world_order)?;

        // A scenario is admitted only when all candidates finish, keeping
        // candidate coverage exactly matched under the hard decision cap.
        let mut candidate_order: Vec<usize> = (0..ranked.len())
            .filter(|index| !bound_guided || candidate_active[*index])
            .collect();
        if bound_guided {
            candidate_order.sort_by(|&left, &right| {
                let left_branches = candidate_branches[left].len();
                let right_branches = candidate_branches[right].len();
                let (_, left_upper) = despot_confidence_bounds(
                    &candidate_policy_samples[left],
                    left_branches,
                    ranked.len(),
                    scenarios_requested,
                );
                let (_, right_upper) = despot_confidence_bounds(
                    &candidate_policy_samples[right],
                    right_branches,
                    ranked.len(),
                    scenarios_requested,
                );
                right_upper
                    .partial_cmp(&left_upper)
                    .unwrap_or(std::cmp::Ordering::Equal)
                    .then_with(|| left.cmp(&right))
            });
        }
        let mut pending: Vec<(usize, String, f64, [u8; CELLS], [i32; 27], Option<f64>)> =
            Vec::new();
        let mut complete = true;
        for candidate_index in candidate_order {
            let root = &ranked[candidate_index];
            if cap_reached(started, cap_ms) {
                complete = false;
                cap_hit = true;
                break;
            }
            let board_after_root = apply_placements(board, &root.placements);
            let (own_letters, own_blanks) = remaining_letters(rack_counts, &root.placements);
            let mut own = letters_to_rack_counts(&own_letters, &own_blanks);
            let mut bag = unseen_to_bag(unseen);
            if !subtract_keys_bag(&mut bag, &sampled) {
                complete = false;
                cap_hit = true;
                break;
            }
            let mut draw_cursor = 0usize;
            let own_need =
                RACK_SIZE.saturating_sub(own.iter().map(|&n| n.max(0) as usize).sum::<usize>());
            let own_draw =
                draw_tiles_from_world(&mut bag, &world_order, &mut draw_cursor, own_need)?;
            for (index, count) in rack_counts_from_tokens(&own_draw).iter().enumerate() {
                own[index] += count;
            }

            let opp_counts = rack_counts_from_tokens(&sampled);
            let root_masks = pack_cross_masks(&board_after_root, trie);
            let reply = generate_plays_best(&board_after_root, &opp_counts, &root_masks, trie).best;
            if cap_reached(started, cap_ms) {
                complete = false;
                cap_hit = true;
                break;
            }
            let mut board_after_reply = board_after_root;
            let reply_score = if let Some(reply) = reply.as_ref() {
                board_after_reply = apply_placements(&board_after_reply, &reply.placements);
                let (opp_letters, opp_blanks) = remaining_letters(&opp_counts, &reply.placements);
                let opp_left = letters_to_rack_counts(&opp_letters, &opp_blanks);
                let opp_need = RACK_SIZE
                    .saturating_sub(opp_left.iter().map(|&n| n.max(0) as usize).sum::<usize>());
                let _opp_refill =
                    draw_tiles_from_world(&mut bag, &world_order, &mut draw_cursor, opp_need)?;
                reply.score as f64
            } else {
                0.0
            };
            let reply_key = reply
                .as_ref()
                .map(|mv| mv.placements.clone())
                .unwrap_or_default();
            let branch_key = despot_observation_key(&reply_key, &own_draw);
            let scenario_policy_value = if bound_guided {
                let cached = candidate_branches[candidate_index]
                    .get(&branch_key)
                    .and_then(|branch| branch.continuation_value);
                let continuation_value = if let Some(value) = cached {
                    value
                } else {
                    let masks = pack_cross_masks(&board_after_reply, trie);
                    let continuation =
                        generate_plays_best_static_equity(&board_after_reply, &own, &masks, trie)
                            .best;
                    if cap_reached(started, cap_ms) {
                        complete = false;
                        cap_hit = true;
                        break;
                    }
                    continuation.as_ref().map_or(0.0, |mv| {
                        crate::evaluate::equity(&board_after_reply, &own, mv)
                    })
                };
                Some(root.score as f64 - reply_score + continuation_value)
            } else {
                None
            };
            pending.push((
                candidate_index,
                branch_key,
                root.score as f64 - reply_score,
                board_after_reply,
                own,
                scenario_policy_value,
            ));
        }
        if !complete {
            if bound_guided {
                for (candidate_index, key, immediate, leaf_board, own, policy_value) in pending {
                    let branch = candidate_branches[candidate_index].entry(key).or_default();
                    if branch.board.is_none() {
                        branch.board = Some(leaf_board);
                        branch.own_counts = Some(own);
                    }
                    branch.values.push(immediate);
                    if let Some(value) = policy_value {
                        branch.continuation_value = Some(value - immediate);
                        candidate_policy_samples[candidate_index].push(value);
                        if !value.is_finite() || value.abs() > DESPOT_RETURN_ABS_BOUND {
                            invalid_bounds = invalid_bounds.saturating_add(1);
                        }
                    }
                }
            }
            break;
        }
        for (candidate_index, key, immediate, leaf_board, own, policy_value) in pending {
            let branch = candidate_branches[candidate_index].entry(key).or_default();
            branch.values.push(immediate);
            if branch.board.is_none() {
                branch.board = Some(leaf_board);
                branch.own_counts = Some(own);
            }
            if let Some(value) = policy_value {
                branch.continuation_value = Some(value - immediate);
                candidate_policy_samples[candidate_index].push(value);
                if !value.is_finite() || value.abs() > DESPOT_RETURN_ABS_BOUND {
                    invalid_bounds = invalid_bounds.saturating_add(1);
                }
            }
        }
        completed_scenarios += 1;
        if bound_guided {
            bound_updates = bound_updates.saturating_add(1);
            let mut incumbent: Option<(usize, f64)> = None;
            for index in 0..ranked.len() {
                if !candidate_active[index] || candidate_policy_samples[index].is_empty() {
                    continue;
                }
                let (lower, _) = despot_confidence_bounds(
                    &candidate_policy_samples[index],
                    candidate_branches[index].len(),
                    ranked.len(),
                    scenarios_requested,
                );
                if incumbent.map_or(true, |(_, best_lower)| lower > best_lower) {
                    incumbent = Some((index, lower));
                }
            }
            if let Some((incumbent_index, incumbent_lower)) = incumbent {
                for index in 0..ranked.len() {
                    if index == incumbent_index || !candidate_active[index] {
                        continue;
                    }
                    let (_, upper) = despot_confidence_bounds(
                        &candidate_policy_samples[index],
                        candidate_branches[index].len(),
                        ranked.len(),
                        scenarios_requested,
                    );
                    if upper <= incumbent_lower {
                        candidate_active[index] = false;
                        bound_prunes = bound_prunes.saturating_add(1);
                    }
                }
            }
        }
    }

    let mut candidate_values = Vec::with_capacity(ranked.len());
    let mut candidate_branch_counts = Vec::with_capacity(ranked.len());
    let mut all_branches = 0u32;
    let mut merged_scenarios = 0u32;
    for (candidate_index, branches) in candidate_branches.iter().enumerate() {
        let mut value_sum = 0.0;
        let mut value_count = 0usize;
        if bound_guided {
            value_sum = candidate_policy_samples[candidate_index].iter().sum();
            value_count = candidate_policy_samples[candidate_index].len();
        }
        if !bound_guided {
            for branch in branches.values() {
                if cap_reached(started, cap_ms) {
                    let chosen =
                        apply_score_sacrifice_guard(&equity_top, &equity_top, reject_sacrifice);
                    return Ok((
                        Some(chosen),
                        rng,
                        despot_incomplete_stats(&candidate_branches, completed_scenarios, cap_ms),
                    ));
                }
                let Some(leaf_board) = branch.board.as_ref() else {
                    continue;
                };
                let Some(own) = branch.own_counts.as_ref() else {
                    continue;
                };
                let masks = pack_cross_masks(leaf_board, trie);
                let continuation =
                    generate_plays_best_static_equity(leaf_board, own, &masks, trie).best;
                if cap_reached(started, cap_ms) {
                    let chosen =
                        apply_score_sacrifice_guard(&equity_top, &equity_top, reject_sacrifice);
                    return Ok((
                        Some(chosen),
                        rng,
                        despot_incomplete_stats(&candidate_branches, completed_scenarios, cap_ms),
                    ));
                }
                let continuation_value = continuation
                    .as_ref()
                    .map_or(0.0, |mv| crate::evaluate::equity(leaf_board, own, mv));
                for immediate in &branch.values {
                    value_sum += immediate + continuation_value;
                    value_count += 1;
                }
                if branch.values.len() > 1 {
                    merged_scenarios += branch.values.len().saturating_sub(1) as u32;
                }
            }
        }
        let branch_count = branches.len();
        all_branches += branch_count as u32;
        candidate_branch_counts.push(branch_count as u32);
        let mean = if value_count > 0 {
            value_sum / value_count as f64
        } else {
            f64::NEG_INFINITY
        };
        candidate_values.push(despot_regularized_value(mean, branch_count));
    }
    let best_index = if bound_guided {
        candidate_values
            .iter()
            .enumerate()
            .filter(|(index, value)| {
                value.is_finite() && candidate_policy_samples[*index].len() >= 2
            })
            .max_by(|(ia, _), (ib, _)| {
                let (left, _) = despot_confidence_bounds(
                    &candidate_policy_samples[*ia],
                    candidate_branch_counts[*ia] as usize,
                    ranked.len(),
                    scenarios_requested,
                );
                let (right, _) = despot_confidence_bounds(
                    &candidate_policy_samples[*ib],
                    candidate_branch_counts[*ib] as usize,
                    ranked.len(),
                    scenarios_requested,
                );
                left.partial_cmp(&right)
                    .unwrap_or(std::cmp::Ordering::Equal)
                    .then_with(|| {
                        candidate_values[*ia]
                            .partial_cmp(&candidate_values[*ib])
                            .unwrap_or(std::cmp::Ordering::Equal)
                    })
            })
            .map(|(index, _)| index)
            .unwrap_or(0)
    } else {
        candidate_values
            .iter()
            .enumerate()
            .filter(|(_, value)| value.is_finite())
            .max_by(|(ia, a), (ib, b)| {
                a.partial_cmp(b)
                    .unwrap_or(std::cmp::Ordering::Equal)
                    .then_with(|| ib.cmp(ia))
            })
            .map(|(index, _)| index)
            .unwrap_or(0)
    };
    let any_candidate_sampled = candidate_policy_samples
        .iter()
        .any(|samples| !samples.is_empty());
    let meets_partial_incumbent_gate = candidate_policy_samples
        .iter()
        .filter(|samples| samples.len() >= 16)
        .count()
        >= 2;
    let best = if (completed_scenarios == 0 && !any_candidate_sampled)
        || (bound_guided && cap_hit && !meets_partial_incumbent_gate)
        || (bound_guided && invalid_bounds > 0)
    {
        equity_top.clone()
    } else {
        ranked[best_index].clone()
    };
    let chosen = apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice);
    let selected_index = ranked
        .iter()
        .position(|play| play.placements == chosen.placements)
        .unwrap_or(best_index);
    let selected_policy_size = candidate_branch_counts
        .get(selected_index)
        .copied()
        .unwrap_or(0);
    Ok((
        Some(chosen),
        rng,
        Depth2DecisionStats {
            depth2_cap_hit: cap_hit,
            depth2_trials_full: if bound_guided {
                candidate_policy_samples
                    .iter()
                    .map(|samples| samples.len() as u32)
                    .sum()
            } else {
                (completed_scenarios * ranked.len()) as u32
            },
            depth2_trials_fallback_depth1: u32::from(
                bound_guided
                    && (invalid_bounds > 0
                        || (cap_hit && !meets_partial_incumbent_gate)
                        || !any_candidate_sampled),
            ),
            effective_cap_ms: cap_ms,
            candidate_visits: if bound_guided {
                candidate_policy_samples
                    .iter()
                    .map(|samples| samples.len() as u32)
                    .collect()
            } else {
                vec![completed_scenarios as u32; ranked.len()]
            },
            candidate_trial_elapsed_ms: Vec::new(),
            // The existing information-set counters carry the scenario-tree
            // totals through the stable native diagnostics tuple. Python
            // aliases these to explicit DESPOT field names for reports.
            ismcts_iterations: candidate_policy_samples
                .iter()
                .map(|samples| samples.len())
                .max()
                .unwrap_or(completed_scenarios) as u32,
            ismcts_root_visits: candidate_branch_counts.clone(),
            ismcts_response_visits: merged_scenarios as u64,
            ismcts_response_availability: selected_policy_size as u64,
            ismcts_information_sets: all_branches,
            ismcts_sampled_rack_worlds: candidate_policy_samples
                .iter()
                .map(|samples| samples.len())
                .max()
                .unwrap_or(completed_scenarios) as u32,
            ismcts_root_values: if bound_guided {
                let mut bounds: Vec<(usize, f64, f64)> = candidate_policy_samples
                    .iter()
                    .enumerate()
                    .filter(|(_, samples)| !samples.is_empty())
                    .map(|(index, samples)| {
                        let (lower, upper) = despot_confidence_bounds(
                            samples,
                            candidate_branch_counts[index] as usize,
                            ranked.len(),
                            scenarios_requested,
                        );
                        (index, lower, upper)
                    })
                    .collect();
                let global_lower = bounds
                    .iter()
                    .map(|(_, lower, _)| *lower)
                    .fold(f64::NEG_INFINITY, f64::max);
                let mut global_upper = bounds
                    .drain(..)
                    .map(|(_, _, upper)| upper)
                    .fold(f64::NEG_INFINITY, f64::max);
                if candidate_policy_samples.iter().any(Vec::is_empty) {
                    global_upper = global_upper.max(DESPOT_RETURN_ABS_BOUND);
                }
                if global_lower.is_finite() && global_upper.is_finite() {
                    vec![
                        global_lower,
                        global_upper,
                        (global_upper - global_lower).max(0.0),
                    ]
                } else {
                    vec![
                        0.0,
                        2.0 * DESPOT_RETURN_ABS_BOUND,
                        2.0 * DESPOT_RETURN_ABS_BOUND,
                    ]
                }
            } else {
                candidate_values
            },
            peg1_bstar_expansions: candidate_policy_samples
                .iter()
                .map(|samples| samples.len() as u32)
                .sum(),
            peg1_bstar_bound_updates: bound_updates,
            peg1_bstar_proof_terminations: bound_prunes,
            peg1_bstar_invalid_intervals: invalid_bounds,
            ..Depth2DecisionStats::default()
        },
    ))
}

fn mccfr_response_band(best_score: Option<i32>) -> usize {
    match best_score {
        Some(score) if score >= 50 => 2,
        Some(score) if score >= 30 => 1,
        Some(_) => 0,
        None => 3,
    }
}

fn mccfr_rack_payoffs(
    board: &[u8; CELLS],
    own_counts: &[i32; 27],
    root: &ScoredPlacement,
    opponent_rack: &[String],
    draw_order: &[String],
    trie: &Trie,
) -> (usize, Vec<f64>) {
    let root_board = apply_placements(board, &root.placements);
    let opp_counts = rack_counts_from_tokens(opponent_rack);
    let root_left = {
        let (letters, blanks) = remaining_letters(own_counts, &root.placements);
        letters_to_rack_counts(&letters, &blanks)
    };
    let root_masks = pack_cross_masks(&root_board, trie);
    let score_replies = generate_plays_topk_score(&root_board, &opp_counts, &root_masks, trie, 4);
    let band = mccfr_response_band(score_replies.first().map(|(_, play)| play.score));
    let mut replies: Vec<ScoredPlacement> =
        score_replies.into_iter().map(|(_, play)| play).collect();
    if let Some((_, best_equity)) =
        generate_plays_topk_static_equity(&root_board, &opp_counts, &root_masks, trie, 1)
            .into_iter()
            .next()
    {
        if !replies.iter().any(|reply| {
            reply.horizontal == best_equity.horizontal && reply.placements == best_equity.placements
        }) {
            replies.push(best_equity);
        }
    }
    if replies.is_empty() {
        let counter = generate_plays_best(&root_board, &root_left, &root_masks, trie).best;
        let counter_score = counter.as_ref().map_or(0, |play| play.score) as f64;
        let mut final_root = root_left;
        if let Some(play) = counter {
            let (letters, blanks) = remaining_letters(&final_root, &play.placements);
            final_root = letters_to_rack_counts(&letters, &blanks);
        }
        return (
            band,
            vec![root.score as f64 + counter_score + rack_counts_to_leave(&final_root)],
        );
    }
    let mut values = Vec::with_capacity(replies.len());
    for reply in replies {
        let after_reply = apply_placements(&root_board, &reply.placements);
        let (opp_letters, opp_blanks) = remaining_letters(&opp_counts, &reply.placements);
        let mut opp_left = letters_to_rack_counts(&opp_letters, &opp_blanks);
        let mut cursor = 0usize;
        for token in draw_order.iter().take(
            RACK_SIZE.saturating_sub(
                opp_left
                    .iter()
                    .map(|&count| count.max(0) as usize)
                    .sum::<usize>(),
            ),
        ) {
            if let Some(tile) = Tile::from_token(token) {
                if tile.rack_blank {
                    opp_left[26] += 1;
                } else {
                    opp_left[tile.letter_idx as usize] += 1;
                }
                cursor += 1;
            }
        }
        let mut our_left = root_left;
        for token in draw_order.iter().skip(cursor).take(
            RACK_SIZE.saturating_sub(
                our_left
                    .iter()
                    .map(|&count| count.max(0) as usize)
                    .sum::<usize>(),
            ),
        ) {
            if let Some(tile) = Tile::from_token(token) {
                if tile.rack_blank {
                    our_left[26] += 1;
                } else {
                    our_left[tile.letter_idx as usize] += 1;
                }
            }
        }
        let reply_masks = pack_cross_masks(&after_reply, trie);
        let counter = generate_plays_best(&after_reply, &our_left, &reply_masks, trie).best;
        let (final_root, counter_score) = if let Some(counter) = counter {
            let (letters, blanks) = remaining_letters(&our_left, &counter.placements);
            (
                letters_to_rack_counts(&letters, &blanks),
                counter.score as f64,
            )
        } else {
            (our_left, 0.0)
        };
        values.push(
            root.score as f64 - reply.score as f64
                + counter_score
                + rack_counts_to_leave(&final_root)
                - rack_counts_to_leave(&opp_left),
        );
    }
    (band, values)
}

fn run_mccfr_rack_response(
    py: Python<'_>,
    board: &[u8; CELLS],
    own_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    roots: &[ScoredPlacement],
    started: Instant,
    cap_ms: f64,
    rng: &mut Py<PyAny>,
    trie: &Trie,
) -> PyResult<(usize, Vec<f64>, u32, u64, u32, bool)> {
    let mut solver = MccfrPlus::new(roots.len(), 4, 5);
    let pool = expand_unseen_pool(unseen);
    let mut observed_sets = vec![[false; 4]; roots.len()];
    for _ in 0..512 {
        if cap_reached(started, cap_ms) {
            break;
        }
        let (rack, next_rng) =
            sample_opponent_from_pool(py, &pool, opponent_rack_size, rng.bind(py))?;
        *rng = next_rng;
        let mut residual = pool_without_rack(&pool, &rack).ok_or_else(|| {
            PyValueError::new_err("MCCFR sampled rack exceeds unseen tile multiplicity")
        })?;
        *rng = shuffle_strings(py, rng.bind(py), &mut residual)?;
        let mut bands = Vec::with_capacity(roots.len());
        let mut utilities = Vec::with_capacity(roots.len());
        for (index, root) in roots.iter().enumerate() {
            if cap_reached(started, cap_ms) {
                break;
            }
            let (band, payoff) =
                mccfr_rack_payoffs(board, own_counts, root, &rack, &residual, trie);
            bands.push(band);
            utilities.push(payoff);
            observed_sets[index][band] = true;
        }
        if utilities.len() != roots.len() {
            break;
        }
        solver.update(&bands, &utilities);
    }
    let strategy = solver.average_root_strategy();
    let fallback = solver.iterations() == 0;
    let selected = if fallback {
        0
    } else {
        let weights: Vec<f64> = strategy.iter().map(|p| p.max(0.0)).collect();
        let (index, next_rng) = weighted_index(py, rng.bind(py), &weights)?;
        *rng = next_rng;
        index
    };
    let information_sets = observed_sets
        .iter()
        .map(|bands| bands.iter().filter(|seen| **seen).count() as u32)
        .sum();
    Ok((
        selected,
        strategy,
        solver.iterations(),
        solver.response_visits(),
        information_sets,
        fallback,
    ))
}

type IsmctsMoveKey = (bool, Vec<(usize, usize, u8, bool)>);

#[derive(Default)]
struct IsmctsResult {
    selected: usize,
    root_visits: Vec<u32>,
    root_values: Vec<f64>,
    iterations: u32,
    response_visits: u64,
    response_availability: u64,
    information_sets: u32,
    sampled_rack_worlds: u32,
    root_entropy: f64,
    fallback: bool,
}

fn ismcts_replies_and_values(
    board: &[u8; CELLS],
    own_counts: &[i32; 27],
    root: &ScoredPlacement,
    opponent_rack: &[String],
    draw_order: &[String],
    trie: &Trie,
) -> Vec<(IsmctsMoveKey, f64)> {
    let root_board = apply_placements(board, &root.placements);
    let opp_counts = rack_counts_from_tokens(opponent_rack);
    let (root_letters, root_blanks) = remaining_letters(own_counts, &root.placements);
    let root_left = letters_to_rack_counts(&root_letters, &root_blanks);
    let masks = pack_cross_masks(&root_board, trie);
    let score_replies = generate_plays_topk_score(&root_board, &opp_counts, &masks, trie, 4);
    let mut replies: Vec<ScoredPlacement> =
        score_replies.into_iter().map(|(_, play)| play).collect();
    if let Some((_, equity_reply)) =
        generate_plays_topk_static_equity(&root_board, &opp_counts, &masks, trie, 1)
            .into_iter()
            .next()
    {
        if !replies.iter().any(|reply| {
            reply.horizontal == equity_reply.horizontal
                && reply.placements == equity_reply.placements
        }) {
            replies.push(equity_reply);
        }
    }
    if replies.is_empty() {
        let counter = generate_plays_best(&root_board, &root_left, &masks, trie).best;
        let counter_score = counter.as_ref().map_or(0, |play| play.score) as f64;
        let mut final_root = root_left;
        let mut key = (false, Vec::new()); // A pass/exchange action in this compact response abstraction.
        if let Some(play) = counter {
            key = (play.horizontal, play.placements.clone());
            let (letters, blanks) = remaining_letters(&final_root, &play.placements);
            final_root = letters_to_rack_counts(&letters, &blanks);
        }
        return vec![(
            key,
            root.score as f64 + counter_score + rack_counts_to_leave(&final_root),
        )];
    }
    let mut result = Vec::with_capacity(replies.len());
    for reply in replies {
        let key = (reply.horizontal, reply.placements.clone());
        let after_reply = apply_placements(&root_board, &reply.placements);
        let (opp_letters, opp_blanks) = remaining_letters(&opp_counts, &reply.placements);
        let mut opp_left = letters_to_rack_counts(&opp_letters, &opp_blanks);
        let mut cursor = 0usize;
        for token in draw_order.iter().take(
            RACK_SIZE.saturating_sub(
                opp_left
                    .iter()
                    .map(|&count| count.max(0) as usize)
                    .sum::<usize>(),
            ),
        ) {
            if let Some(tile) = Tile::from_token(token) {
                if tile.rack_blank {
                    opp_left[26] += 1;
                } else {
                    opp_left[tile.letter_idx as usize] += 1;
                }
                cursor += 1;
            }
        }
        let mut our_left = root_left;
        for token in draw_order.iter().skip(cursor).take(
            RACK_SIZE.saturating_sub(
                our_left
                    .iter()
                    .map(|&count| count.max(0) as usize)
                    .sum::<usize>(),
            ),
        ) {
            if let Some(tile) = Tile::from_token(token) {
                if tile.rack_blank {
                    our_left[26] += 1;
                } else {
                    our_left[tile.letter_idx as usize] += 1;
                }
            }
        }
        let counter_masks = pack_cross_masks(&after_reply, trie);
        let counter = generate_plays_best(&after_reply, &our_left, &counter_masks, trie).best;
        let (final_root, counter_score) = if let Some(counter) = counter {
            let (letters, blanks) = remaining_letters(&our_left, &counter.placements);
            (
                letters_to_rack_counts(&letters, &blanks),
                counter.score as f64,
            )
        } else {
            (our_left, 0.0)
        };
        result.push((
            key,
            root.score as f64 - reply.score as f64
                + counter_score
                + rack_counts_to_leave(&final_root)
                - rack_counts_to_leave(&opp_left),
        ));
    }
    result
}

fn run_ismcts_rack_response(
    py: Python<'_>,
    board: &[u8; CELLS],
    own_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    roots: &[ScoredPlacement],
    started: Instant,
    cap_ms: f64,
    rng: &mut Py<PyAny>,
    trie: &Trie,
) -> PyResult<IsmctsResult> {
    let mut root_stats = vec![ActionStats::default(); roots.len()];
    let mut response_stats: Vec<HashMap<IsmctsMoveKey, ActionStats>> =
        (0..roots.len()).map(|_| HashMap::new()).collect();
    let mut rack_worlds: HashSet<Vec<String>> = HashSet::new();
    let mut pool = expand_unseen_pool(unseen);
    pool.sort(); // Canonicalize the public unseen multiset; Counter insertion order can reflect hidden rack order.
    let mut iterations = 0u32;
    let mut response_visits = 0u64;
    let mut response_availability = 0u64;
    for _ in 0..512 {
        if cap_reached(started, cap_ms) {
            break;
        }
        let (rack, next_rng) =
            sample_opponent_from_pool(py, &pool, opponent_rack_size, rng.bind(py))?;
        *rng = next_rng;
        let mut rack_key = rack.clone();
        rack_key.sort();
        rack_worlds.insert(rack_key);
        let residual = pool_without_rack(&pool, &rack).ok_or_else(|| {
            PyValueError::new_err("ISMCTS sampled rack exceeds unseen tile multiplicity")
        })?;
        let mut draw_order = residual;
        *rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;

        let root_index = (0..roots.len())
            .max_by(|&a, &b| {
                let sa = ucb_score(root_stats[a], 0.7);
                let sb = ucb_score(root_stats[b], 0.7);
                sa.total_cmp(&sb).then_with(|| b.cmp(&a))
            })
            .unwrap_or(0);
        let options = ismcts_replies_and_values(
            board,
            own_counts,
            &roots[root_index],
            &rack,
            &draw_order,
            trie,
        );
        if options.is_empty() {
            break;
        }
        let legal = options
            .iter()
            .map(|(key, _)| {
                response_stats[root_index]
                    .get(key)
                    .copied()
                    .unwrap_or_default()
            })
            .collect::<Vec<_>>();
        let mut available = legal;
        let legal_mask = vec![true; options.len()];
        mark_available(&mut available, &legal_mask);
        for ((key, _), stats) in options.iter().zip(available.iter().copied()) {
            response_stats[root_index].insert(key.clone(), stats);
            response_availability += 1;
        }
        let reply_index = (0..options.len())
            .max_by(|&a, &b| {
                let sa = ucb_score(available[a], 0.7);
                let sb = ucb_score(available[b], 0.7);
                sa.total_cmp(&sb).then_with(|| b.cmp(&a))
            })
            .unwrap_or(0);
        let (reply_key, payoff) = &options[reply_index];
        let mut reply_stats = response_stats[root_index]
            .get(reply_key)
            .copied()
            .unwrap_or_default();
        reply_stats.visits = reply_stats.visits.saturating_add(1);
        reply_stats.reward_sum += -payoff / 100.0; // Opponent selects against root spread.
        response_stats[root_index].insert(reply_key.clone(), reply_stats);
        response_visits += 1;
        for stats in &mut root_stats {
            stats.availability = stats.availability.saturating_add(1);
        }
        root_stats[root_index].visits = root_stats[root_index].visits.saturating_add(1);
        root_stats[root_index].reward_sum += payoff / 100.0;
        iterations += 1;
    }
    let visits: Vec<u32> = root_stats.iter().map(|stats| stats.visits).collect();
    let values: Vec<f64> = root_stats
        .iter()
        .map(|stats| stats.mean() * 100.0)
        .collect();
    let total_visits = visits.iter().sum::<u32>();
    let entropy = if total_visits > 0 {
        visits
            .iter()
            .filter(|&&count| count > 0)
            .map(|&count| {
                let p = count as f64 / total_visits as f64;
                -p * p.ln()
            })
            .sum()
    } else {
        0.0
    };
    let selected = (0..roots.len())
        .max_by(|&a, &b| {
            visits[a]
                .cmp(&visits[b])
                .then_with(|| values[a].total_cmp(&values[b]))
                .then_with(|| b.cmp(&a))
        })
        .unwrap_or(0);
    Ok(IsmctsResult {
        selected,
        root_visits: visits,
        root_values: values,
        iterations,
        response_visits,
        response_availability,
        information_sets: response_stats
            .iter()
            .filter(|node| !node.is_empty())
            .count() as u32,
        sampled_rack_worlds: rack_worlds.len() as u32,
        root_entropy: entropy,
        fallback: iterations == 0,
    })
}

#[derive(Clone)]
struct ParallelTrialJob {
    candidate_index: usize,
    candidate_trial_index: usize,
    sampled: Vec<String>,
    draw_order: Vec<String>,
    bingo_stratum: Option<bool>,
}

type PersistentTrialResult = (usize, ParallelTrialJob, Option<f64>, u64, usize);

struct PersistentLegacyWorkers {
    senders: Vec<mpsc::Sender<Option<Vec<(usize, ParallelTrialJob)>>>>,
    results: mpsc::Receiver<(usize, Vec<PersistentTrialResult>)>,
}

impl PersistentLegacyWorkers {
    fn new<'scope, 'env>(
        scope: &'scope thread::Scope<'scope, 'env>,
        worker_count: usize,
        ranked: &'scope [ScoredPlacement],
        afters: &'scope [[u8; CELLS]],
        after_masks: &'scope [Vec<u32>],
        rack_counts: &'scope [i32; 27],
        unseen: &'scope [(String, u32)],
        bag_count: usize,
        trie: &'scope Trie,
        started: Instant,
        cap_ms: f64,
        collect_elapsed_ns: bool,
    ) -> Self
    where
        'env: 'scope,
    {
        let (result_sender, results) = mpsc::channel();
        let mut senders = Vec::with_capacity(worker_count);
        for worker in 0..worker_count {
            let (sender, receiver) = mpsc::channel::<Option<Vec<(usize, ParallelTrialJob)>>>();
            senders.push(sender);
            let result_sender = result_sender.clone();
            scope.spawn(move || {
                while let Ok(Some(batch)) = receiver.recv() {
                    let mut local = Vec::with_capacity(batch.len());
                    for (job_index, job) in batch {
                        let task_started = collect_elapsed_ns.then(Instant::now);
                        let value = parallel_legacy_trial_value(
                            &afters[job.candidate_index],
                            &ranked[job.candidate_index],
                            rack_counts,
                            unseen,
                            &job.sampled,
                            &job.draw_order,
                            bag_count,
                            2,
                            None,
                            &after_masks[job.candidate_index],
                            trie,
                            started,
                            cap_ms,
                        );
                        let elapsed_ns = task_started
                            .map(|instant| {
                                instant.elapsed().as_nanos().min(u64::MAX as u128) as u64
                            })
                            .unwrap_or(0);
                        local.push((job_index, job, value, elapsed_ns, worker));
                    }
                    if result_sender.send((worker, local)).is_err() {
                        break;
                    }
                }
            });
        }
        drop(result_sender);
        Self { senders, results }
    }

    fn run_jobs(&self, jobs: Vec<ParallelTrialJob>) -> Vec<PersistentTrialResult> {
        let worker_count = self.senders.len();
        let mut batches = (0..worker_count)
            .map(|_| Vec::new())
            .collect::<Vec<Vec<(usize, ParallelTrialJob)>>>();
        for (job_index, job) in jobs.into_iter().enumerate() {
            batches[job_index % worker_count].push((job_index, job));
        }
        for (sender, batch) in self.senders.iter().zip(batches) {
            sender
                .send(Some(batch))
                .expect("persistent rollout worker disconnected");
        }
        let mut results = Vec::new();
        for _ in 0..self.senders.len() {
            let (_, mut local) = self
                .results
                .recv()
                .expect("persistent rollout worker returned no batch");
            results.append(&mut local);
        }
        results.sort_by_key(|(job_index, job, _, _, worker)| {
            (
                job.candidate_index,
                job.candidate_trial_index,
                *worker,
                *job_index,
            )
        });
        results
    }
}

struct ParallelRootScheduler {
    queues: Vec<Vec<ParallelTrialJob>>,
    next: Vec<usize>,
    visits: Vec<usize>,
    sums: Vec<f64>,
    in_flight: Vec<usize>,
    assigned: usize,
    budget: usize,
    minimum: usize,
    beta: f64,
    peak_in_flight: usize,
}

impl ParallelRootScheduler {
    fn new(queues: Vec<Vec<ParallelTrialJob>>, budget: usize, minimum: usize, beta: f64) -> Self {
        let roots = queues.len();
        Self {
            queues,
            next: vec![0; roots],
            visits: vec![0; roots],
            sums: vec![0.0; roots],
            in_flight: vec![0; roots],
            assigned: 0,
            budget,
            minimum,
            beta,
            peak_in_flight: 0,
        }
    }

    fn reserve(&mut self) -> Option<ParallelTrialJob> {
        if self.assigned >= self.budget {
            return None;
        }
        let total_observed: usize = self.visits.iter().sum();
        let total_pending: usize = self.in_flight.iter().sum();
        let floor_root = (0..self.queues.len())
            .filter(|&root| {
                self.visits[root] + self.in_flight[root] < self.minimum
                    && self.next[root] < self.queues[root].len()
            })
            .min_by_key(|&root| (self.visits[root] + self.in_flight[root], root));
        let selected = floor_root.or_else(|| {
            (0..self.queues.len())
                .filter(|&root| self.next[root] < self.queues[root].len())
                .max_by(|&left, &right| {
                    let score = |root: usize| {
                        let count = self.visits[root] + self.in_flight[root];
                        if count == 0 {
                            return f64::INFINITY;
                        }
                        let mean = self.sums[root] / self.visits[root].max(1) as f64;
                        let log_n = (total_observed + total_pending).max(2) as f64;
                        mean + self.beta * (2.0 * log_n.ln() / count as f64).sqrt()
                    };
                    score(left)
                        .total_cmp(&score(right))
                        .then_with(|| right.cmp(&left))
                })
        })?;
        let job = self.queues[selected][self.next[selected]].clone();
        self.next[selected] += 1;
        self.in_flight[selected] += 1;
        self.assigned += 1;
        self.peak_in_flight = self.peak_in_flight.max(self.in_flight.iter().sum());
        Some(job)
    }

    fn complete(&mut self, root: usize, value: f64) {
        self.in_flight[root] = self.in_flight[root].saturating_sub(1);
        self.visits[root] += 1;
        self.sums[root] += value;
    }
}

#[derive(Clone)]
struct TopTwoRootScheduler {
    queues: Vec<Vec<ParallelTrialJob>>,
    next: Vec<usize>,
    visits: Vec<usize>,
    sums: Vec<f64>,
    sums_sq: Vec<f64>,
    in_flight: Vec<usize>,
    assigned: usize,
    budget: usize,
    minimum: usize,
    rng: u64,
    peak_in_flight: usize,
}

impl TopTwoRootScheduler {
    fn new(queues: Vec<Vec<ParallelTrialJob>>, budget: usize, minimum: usize, seed: u64) -> Self {
        let roots = queues.len();
        Self {
            queues,
            next: vec![0; roots],
            visits: vec![0; roots],
            sums: vec![0.0; roots],
            sums_sq: vec![0.0; roots],
            in_flight: vec![0; roots],
            assigned: 0,
            budget,
            minimum,
            rng: seed,
            peak_in_flight: 0,
        }
    }

    fn next_u64(&mut self) -> u64 {
        self.rng = self.rng.wrapping_add(0x9e3779b97f4a7c15);
        let mut z = self.rng;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
        z ^ (z >> 31)
    }

    fn uniform_open(&mut self) -> f64 {
        let mantissa = self.next_u64() >> 11;
        (mantissa as f64 + 0.5) / ((1u64 << 53) as f64)
    }

    fn standard_normal(&mut self) -> f64 {
        let radius = (-2.0 * self.uniform_open().ln()).sqrt();
        let angle = std::f64::consts::TAU * self.uniform_open();
        radius * angle.cos()
    }

    fn gamma_unit(&mut self, shape: f64) -> f64 {
        if shape < 1.0 {
            return self.gamma_unit(shape + 1.0) * self.uniform_open().powf(1.0 / shape);
        }
        let d = shape - 1.0 / 3.0;
        let c = 1.0 / (9.0 * d).sqrt();
        loop {
            let x = self.standard_normal();
            let base = 1.0 + c * x;
            if base <= 0.0 {
                continue;
            }
            let v = base * base * base;
            let u = self.uniform_open();
            if u < 1.0 - 0.0331 * x.powi(4) || u.ln() < 0.5 * x * x + d * (1.0 - v + v.ln()) {
                return d * v;
            }
        }
    }

    fn posterior_mean_sample(&mut self, root: usize) -> f64 {
        // Weak Normal-Inverse-Gamma prior: mean 0, kappa .01, alpha 2,
        // beta 10,000 points^2. In-flight jobs shrink uncertainty without
        // pretending their unknown returns have already been observed.
        const KAPPA0: f64 = 0.01;
        const ALPHA0: f64 = 2.0;
        const BETA0: f64 = 10_000.0;
        let n = self.visits[root] as f64;
        let in_flight = self.in_flight[root] as f64;
        if n == 0.0 {
            return self.standard_normal() * (BETA0 / (ALPHA0 - 1.0) / KAPPA0).sqrt();
        }
        let mean = self.sums[root] / n;
        let m2 = (self.sums_sq[root] - n * mean * mean).max(0.0);
        let kappa_n = KAPPA0 + n + in_flight;
        let mean_n = n * mean / (KAPPA0 + n);
        let alpha_n = ALPHA0 + n / 2.0;
        let beta_n = BETA0 + 0.5 * m2 + (KAPPA0 * n * mean * mean) / (2.0 * (KAPPA0 + n));
        let variance = beta_n / self.gamma_unit(alpha_n).max(f64::MIN_POSITIVE);
        mean_n + self.standard_normal() * (variance / kappa_n).sqrt()
    }

    fn reserve(&mut self) -> Option<ParallelTrialJob> {
        if self.assigned >= self.budget {
            return None;
        }
        let floor_root = (0..self.queues.len())
            .filter(|&root| {
                self.visits[root] + self.in_flight[root] < self.minimum
                    && self.next[root] < self.queues[root].len()
            })
            .min_by_key(|&root| (self.visits[root] + self.in_flight[root], root));
        let selected = if let Some(root) = floor_root {
            root
        } else {
            let eligible: Vec<usize> = (0..self.queues.len())
                .filter(|&root| self.next[root] < self.queues[root].len())
                .collect();
            if eligible.is_empty() {
                return None;
            }
            let mut draws: Vec<(f64, usize)> = eligible
                .iter()
                .map(|&root| (self.posterior_mean_sample(root), root))
                .collect();
            draws.sort_by(|left, right| {
                right
                    .0
                    .total_cmp(&left.0)
                    .then_with(|| left.1.cmp(&right.1))
            });
            let first = draws[0].1;
            let second = draws.get(1).map(|item| item.1).unwrap_or(first);
            if self.uniform_open() < 0.5 {
                first
            } else {
                second
            }
        };
        let job = self.queues[selected][self.next[selected]].clone();
        self.next[selected] += 1;
        self.in_flight[selected] += 1;
        self.assigned += 1;
        self.peak_in_flight = self.peak_in_flight.max(self.in_flight.iter().sum());
        Some(job)
    }

    fn complete(&mut self, root: usize, value: f64) {
        self.in_flight[root] = self.in_flight[root].saturating_sub(1);
        self.visits[root] += 1;
        self.sums[root] += value;
        self.sums_sq[root] += value * value;
    }
}

fn top_two_scheduler_seed(board: &[u8; CELLS], rack_counts: &[i32; 27], bag_count: usize) -> u64 {
    board.iter().fold(0xcbf29ce484222325u64, |hash, value| {
        (hash ^ *value as u64).wrapping_mul(0x100000001b3)
    }) ^ rack_counts
        .iter()
        .fold(0x9e3779b97f4a7c15u64, |hash, value| {
            (hash ^ *value as u64).wrapping_mul(0xbf58476d1ce4e5b9)
        })
        ^ (bag_count as u64).rotate_left(17)
}

struct RaveRanking {
    means: Vec<f64>,
    shared_roots: u32,
    shared_samples: u64,
    mean_abs_adjustment: f64,
}

fn rack_leave_signature(rack_counts: &[i32; 27], play: &ScoredPlacement) -> [u8; 27] {
    let mut leave = *rack_counts;
    for &(_, _, letter_idx, is_blank) in &play.placements {
        let index = if is_blank { 26 } else { letter_idx as usize };
        if index < leave.len() {
            leave[index] = leave[index].saturating_sub(1);
        }
    }
    std::array::from_fn(|index| leave[index].max(0).min(u8::MAX as i32) as u8)
}

fn rave_ranking(
    plays: &[ScoredPlacement],
    totals: &[f64],
    direct_counts: &[usize],
    rack_counts: &[i32; 27],
) -> RaveRanking {
    let mut groups: HashMap<[u8; 27], (f64, usize, usize)> = HashMap::new();
    for (index, play) in plays.iter().enumerate() {
        let entry = groups
            .entry(rack_leave_signature(rack_counts, play))
            .or_default();
        entry.0 += totals[index];
        entry.1 += direct_counts[index];
        entry.2 += 1;
    }
    let mut means = Vec::with_capacity(plays.len());
    let mut shared_roots = 0u32;
    let mut shared_samples = 0u64;
    let mut adjustment_total = 0.0;
    for (index, play) in plays.iter().enumerate() {
        let n_direct = direct_counts[index];
        let direct_mean = if n_direct > 0 {
            totals[index] / n_direct as f64
        } else {
            f64::NEG_INFINITY
        };
        let Some(&(group_total, group_count, group_candidates)) =
            groups.get(&rack_leave_signature(rack_counts, play))
        else {
            means.push(direct_mean);
            continue;
        };
        let n_shared = group_count.saturating_sub(n_direct);
        if group_candidates <= 1 || n_shared == 0 || n_direct == 0 {
            means.push(direct_mean);
            continue;
        }
        let shared_mean = (group_total - totals[index]) / n_shared as f64;
        let n = n_direct as f64;
        let shared = n_shared as f64;
        let beta = shared / (n + shared + 0.04 * n * shared);
        let blended = (1.0 - beta) * direct_mean + beta * shared_mean;
        shared_roots += 1;
        shared_samples += n_shared as u64;
        adjustment_total += (blended - direct_mean).abs();
        means.push(blended);
    }
    let mean_abs_adjustment = if shared_roots > 0 {
        adjustment_total / shared_roots as f64
    } else {
        0.0
    };
    RaveRanking {
        means,
        shared_roots,
        shared_samples,
        mean_abs_adjustment,
    }
}

fn puct_priors(equities: &[f64]) -> Vec<f64> {
    let top = equities.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let weights: Vec<f64> = equities.iter().map(|e| ((e - top) / 20.0).exp()).collect();
    let sum = weights.iter().sum::<f64>();
    weights.into_iter().map(|w| w / sum).collect()
}

fn puct_next(priors: &[f64], totals: &[f64], visits: &[usize]) -> usize {
    let n = visits.iter().sum::<usize>().max(1) as f64;
    let mut best = 0;
    let mut best_score = f64::NEG_INFINITY;
    for i in 0..visits.len() {
        let q = if visits[i] == 0 {
            0.0
        } else {
            totals[i] / visits[i] as f64
        };
        let score = q + 25.0 * priors[i] * n.sqrt() / (1.0 + visits[i] as f64);
        if score > best_score {
            best = i;
            best_score = score;
        }
    }
    best
}

fn ucbv_reward(value: f64) -> f64 {
    (value.clamp(-512.0, 512.0) + 512.0) / 1024.0
}

fn ucbv_next(samples: &[Vec<f64>], total_budget: usize) -> usize {
    let total = total_budget.max(2) as f64;
    let log_total = total.ln();
    let mut best_index = 0usize;
    let mut best_score = f64::NEG_INFINITY;
    for (index, values) in samples.iter().enumerate() {
        let n = values.len();
        if n == 0 {
            return index;
        }
        let rewards: Vec<f64> = values.iter().map(|&value| ucbv_reward(value)).collect();
        let mean = rewards.iter().sum::<f64>() / n as f64;
        let variance = if n > 1 {
            rewards
                .iter()
                .map(|reward| (reward - mean).powi(2))
                .sum::<f64>()
                / (n - 1) as f64
        } else {
            0.0
        };
        let score =
            mean + (2.0 * variance * log_total / n as f64).sqrt() + 3.0 * log_total / n as f64;
        if score > best_score {
            best_score = score;
            best_index = index;
        }
    }
    best_index
}

fn uniform_total_next(visits: &[usize]) -> usize {
    visits
        .iter()
        .enumerate()
        .min_by_key(|(index, count)| (**count, *index))
        .map_or(0, |(index, _)| index)
}

fn progressive_widening_active_roots(completed_trials: usize, root_count: usize) -> usize {
    (4 + completed_trials / 8).min(root_count)
}

fn equal_budget_halving_rounds(
    candidate_count: usize,
    trials_per_candidate: usize,
    active_count: usize,
) -> Option<usize> {
    if candidate_count == 0 || active_count <= 1 {
        return None;
    }
    // Candidate generation can produce fewer legal roots than the configured
    // maximum. Find this active set's stage using the *runtime* candidate count.
    let mut stage_index = 0usize;
    let mut stage_active_count = candidate_count;
    while stage_active_count > 1 && stage_active_count != active_count {
        stage_active_count = (stage_active_count + 1) / 2;
        stage_index += 1;
    }
    if stage_active_count != active_count {
        return None;
    }

    let mut stages = 0usize;
    let mut active_counts = Vec::new();
    let mut remaining = candidate_count;
    while remaining > 1 {
        stages += 1;
        active_counts.push(remaining);
        remaining = (remaining + 1) / 2;
    }
    if active_counts.get(stage_index).copied() != Some(active_count) {
        return None;
    }
    let total_budget = candidate_count.checked_mul(trials_per_candidate)?;
    if stages > 0 && total_budget % stages == 0 {
        let stage_budget = total_budget / stages;
        // Keep the exact equal-work schedule only when every stage can use
        // the same integer candidate-trial budget. Otherwise use a balanced
        // exact-total schedule for all stages; mixing the two loses budget.
        if active_counts
            .iter()
            .all(|&stage_active| stage_budget % stage_active == 0)
        {
            return Some(stage_budget / active_count);
        }
    }

    // For runtime root counts such as 8 with 8 nominal trials, exact equal
    // stage budgets are not integer-divisible. Use the same positive-integer
    // exact-total schedule as the explicitly balanced allocator instead of
    // panicking during a game.
    balanced_equal_budget_halving_schedule(candidate_count, trials_per_candidate)?
        .get(stage_index)
        .copied()
}

// Allocate an exact k*trials budget across ceil-halving stages when equal
// per-stage budgets are not integer-divisible by every active-set size.
fn balanced_equal_budget_halving_schedule(
    candidate_count: usize,
    trials_per_candidate: usize,
) -> Option<Vec<usize>> {
    if candidate_count < 2 || trials_per_candidate == 0 {
        return None;
    }
    let total_budget = candidate_count.checked_mul(trials_per_candidate)?;
    let mut active_counts = Vec::new();
    let mut active = candidate_count;
    while active > 1 {
        active_counts.push(active);
        active = (active + 1) / 2;
    }
    let stage_count = active_counts.len();
    if total_budget < active_counts.iter().sum::<usize>() {
        return None;
    }

    // Dynamic programming chooses positive integer rounds for each stage,
    // exactly consuming the total budget while minimizing squared deviation
    // from equal total work per stage.
    let mut costs = vec![None; total_budget + 1];
    costs[0] = Some(0u128);
    let mut parents = vec![vec![None; total_budget + 1]; stage_count + 1];
    for (stage_index, &active_count) in active_counts.iter().enumerate() {
        let mut next_costs = vec![None; total_budget + 1];
        for used in 0..=total_budget {
            let Some(previous_cost) = costs[used] else {
                continue;
            };
            let max_rounds = (total_budget - used) / active_count;
            for rounds in 1..=max_rounds {
                let stage_work = active_count * rounds;
                let next_used = used + stage_work;
                let scaled_work = (stage_work as u128) * (stage_count as u128);
                let scaled_budget = total_budget as u128;
                let deviation = scaled_work.abs_diff(scaled_budget);
                let cost = previous_cost + deviation * deviation;
                if next_costs[next_used].map_or(true, |best| cost < best) {
                    next_costs[next_used] = Some(cost);
                    parents[stage_index + 1][next_used] = Some((used, rounds));
                }
            }
        }
        costs = next_costs;
    }
    costs[total_budget]?;
    let mut schedule = vec![0; stage_count];
    let mut used = total_budget;
    for stage_index in (1..=stage_count).rev() {
        let (previous, rounds) = parents[stage_index][used]?;
        schedule[stage_index - 1] = rounds;
        used = previous;
    }
    (used == 0).then_some(schedule)
}

fn branch_complexity_cap(base_cap_ms: f64, legal_moves: usize, equity_gap: f64) -> f64 {
    let complexity =
        ((legal_moves.max(1) as f64) / 12.0).sqrt() / (1.0 + equity_gap.max(0.0) / 20.0);
    base_cap_ms * complexity.clamp(0.5, 1.5)
}

fn move_stability_leader(trial_values: &[Vec<f64>]) -> Option<(usize, Vec<f64>)> {
    if trial_values.is_empty() {
        return None;
    }
    let means = trial_values
        .iter()
        .map(|values| {
            if values.is_empty() {
                f64::NEG_INFINITY
            } else {
                values.iter().sum::<f64>() / values.len() as f64
            }
        })
        .collect::<Vec<_>>();
    let leader = means
        .iter()
        .enumerate()
        .max_by(|(_, left), (_, right)| left.total_cmp(right))
        .map(|(index, _)| index)?;
    Some((leader, means))
}

fn move_stability_clear_leader(
    completed_leaders: &[usize],
    trial_values: &[Vec<f64>],
) -> Option<usize> {
    if completed_leaders.len() < 4 || trial_values.len() < 2 {
        return None;
    }
    let (leader, means) = move_stability_leader(trial_values)?;
    if !completed_leaders[completed_leaders.len() - 3..]
        .iter()
        .all(|&candidate| candidate == leader)
    {
        return None;
    }
    let runner_up = (0..means.len())
        .filter(|&index| index != leader)
        .max_by(|&left, &right| means[left].total_cmp(&means[right]))?;
    let sample_variance = |values: &[f64]| -> Option<f64> {
        if values.len() < 2 {
            return None;
        }
        let mean = values.iter().sum::<f64>() / values.len() as f64;
        Some(
            values
                .iter()
                .map(|value| (value - mean).powi(2))
                .sum::<f64>()
                / (values.len() - 1) as f64,
        )
    };
    let leader_values = &trial_values[leader];
    let runner_values = &trial_values[runner_up];
    let (leader_var, runner_var) = (
        sample_variance(leader_values)?,
        sample_variance(runner_values)?,
    );
    let standard_error =
        (leader_var / leader_values.len() as f64 + runner_var / runner_values.len() as f64).sqrt();
    (means[leader] - means[runner_up] > 1.96 * standard_error).then_some(leader)
}

fn choose_legal_state_depth2(
    py: Python<'_>,
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    unseen: &[(String, u32)],
    opponent_rack_size: usize,
    ranked: &[ScoredPlacement],
    trials: usize,
    cap_ms: f64,
    reject_sacrifice: bool,
    endgame_mode: &str,
    consecutive_zeros: u32,
    bingo_stratified: bool,
    bingo_patterns: &BTreeSet<[u8; 27]>,
    rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>, Depth2DecisionStats)> {
    let started = Instant::now();
    let pool = expand_unseen_pool(unseen);
    let mut rng = rng_state;
    let mut totals = vec![0.0; ranked.len()];
    let mut bingo_totals = vec![0.0; ranked.len()];
    let mut other_totals = vec![0.0; ranked.len()];
    let mut cap_hit = false;
    let mut full = 0u32;
    let mut fallback = 0u32;
    let (weighted, bingo_mass, total_mass) = if bingo_stratified && opponent_rack_size == 7 {
        bingo_pattern_weights(unseen, bingo_patterns)
    } else {
        (Vec::new(), 0, 0)
    };
    let stratified = bingo_stratified
        && opponent_rack_size == 7
        && trials >= 2
        && trials % 2 == 0
        && bingo_mass > 0
        && bingo_mass < total_mass;
    let weighted_values: Vec<f64> = weighted.iter().map(|(_, weight)| *weight as f64).collect();
    let complement_weighted = if stratified && (total_mass - bingo_mass) * 20 < total_mass {
        non_bingo_pattern_weights(unseen, bingo_patterns)
    } else {
        Vec::new()
    };
    let complement_values: Vec<f64> = complement_weighted
        .iter()
        .map(|(_, weight)| *weight as f64)
        .collect();
    let bingo_probability = if total_mass > 0 {
        bingo_mass as f64 / total_mass as f64
    } else {
        0.0
    };
    let pool_patterns = bingo_patterns;
    for trial in 0..trials {
        for (index, play) in ranked.iter().enumerate() {
            let bingo_draw = stratified && trial % 2 == 0;
            let (sampled, next_rng) = if stratified {
                sample_bingo_stratum(
                    py,
                    &pool,
                    opponent_rack_size,
                    &weighted,
                    &weighted_values,
                    &complement_weighted,
                    &complement_values,
                    pool_patterns,
                    bingo_draw,
                    rng.bind(py),
                )?
            } else {
                sample_opponent_from_pool(py, &pool, opponent_rack_size, rng.bind(py))?
            };
            rng = next_rng;
            if cap_reached(started, cap_ms) {
                cap_hit = true;
            }
            let (value, next_rng) = legal_state_trial_value(
                py,
                board,
                rack_counts,
                unseen,
                &sampled,
                play,
                endgame_mode,
                consecutive_zeros,
                !cap_hit,
                rng,
                trie,
            )?;
            rng = next_rng;
            totals[index] += value;
            if stratified {
                if bingo_draw {
                    bingo_totals[index] += value;
                } else {
                    other_totals[index] += value;
                }
            }
            if cap_hit {
                fallback += 1;
            } else {
                full += 1;
            }
        }
    }
    let mut best = ranked[0].clone();
    let mut best_mean = f64::NEG_INFINITY;
    for (index, play) in ranked.iter().enumerate() {
        let mean = if stratified {
            bingo_probability * (bingo_totals[index] / (trials / 2) as f64)
                + (1.0 - bingo_probability) * (other_totals[index] / (trials / 2) as f64)
        } else {
            totals[index] / trials.max(1) as f64
        };
        if mean > best_mean {
            best_mean = mean;
            best = play.clone();
        }
    }
    let chosen = apply_score_sacrifice_guard(&best, &ranked[0], reject_sacrifice);
    Ok((
        Some(chosen),
        rng,
        Depth2DecisionStats {
            depth2_cap_hit: cap_hit,
            depth2_trials_full: full,
            depth2_trials_fallback_depth1: fallback,
            depth2_equity_gated: false,
            effective_cap_ms: cap_ms,
            candidate_visits: vec![0; ranked.len()],
            candidate_trial_elapsed_ms: Vec::new(),
            bingo_extension_trials: 0,
            cross_mask_entries_updated: 0,
            board_bingo_probabilities: Vec::new(),
            board_bingo_support_fallbacks: 0,
            board_bingo_stratum_trials: 0,
            rave_shared_roots: 0,
            rave_shared_samples: 0,
            rave_mean_abs_adjustment: 0.0,
            parallel_worker_jobs: Vec::new(),
            antithetic_pair_count: 0,
            antithetic_pair_covariance: 0.0,
            antithetic_pair_correlation: 0.0,
            full_game_rollouts_completed: 0,
            full_game_rollouts_incomplete: 0,
            full_game_rollout_decisions: 0,
            full_game_rollouts_won: 0,
            full_game_rollout_spread_sum: 0.0,
            full_game_rollout_elapsed_ms: 0.0,
            mccfr_iterations: 0,
            mccfr_root_strategy: Vec::new(),
            mccfr_root_entropy: 0.0,
            mccfr_response_visits: 0,
            mccfr_information_sets: 0,
            mccfr_fallback: false,
            ..Depth2DecisionStats::default()
        },
    ))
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

fn empirical_lower_cvar(values: &[f64], alpha: f64) -> Option<f64> {
    if values.is_empty() || !alpha.is_finite() || !(0.0 < alpha && alpha <= 1.0) {
        return None;
    }
    let mut sorted = values.to_vec();
    sorted.sort_by(f64::total_cmp);
    let tail_mass = alpha * sorted.len() as f64;
    let whole = tail_mass.floor() as usize;
    let fraction = tail_mass - whole as f64;
    let mut sum = sorted.iter().take(whole).sum::<f64>();
    if fraction > 0.0 {
        sum += fraction * sorted.get(whole).copied()?;
    }
    Some(sum / tail_mass)
}

fn empirical_upper_cvar(values: &[f64], alpha: f64) -> Option<f64> {
    if values.is_empty() || !alpha.is_finite() || !(0.0 < alpha && alpha <= 1.0) {
        return None;
    }
    let mut sorted = values.to_vec();
    sorted.sort_by(|left, right| right.total_cmp(left));
    let tail_mass = alpha * sorted.len() as f64;
    let whole = tail_mass.floor() as usize;
    let fraction = tail_mass - whole as f64;
    let mut sum = sorted.iter().take(whole).sum::<f64>();
    if fraction > 0.0 {
        sum += fraction * sorted.get(whole).copied()?;
    }
    Some(sum / tail_mass)
}

// 0 means the objective is not state-conditioned; 1 is a clear lead,
// -1 a clear deficit, and 2 the near-parity band.
fn margin_cvar_state_band(initial_spread: f64, unseen_tiles: usize) -> i8 {
    let sigma = (18.0 + 8.0 * (unseen_tiles as f64).sqrt()).max(12.0);
    let normalized_margin = (initial_spread - 8.0) / sigma;
    if normalized_margin >= 1.0 {
        1
    } else if normalized_margin <= -1.0 {
        -1
    } else {
        2
    }
}

fn win_probs_indistinguishable(left: f64, right: f64) -> bool {
    if (left - right).abs() <= WIN_PROB_TIE_EPS {
        return true;
    }
    let certain = 1.0 - WIN_PROB_SATURATION;
    (left > certain && right > certain)
        || (left < WIN_PROB_SATURATION && right < WIN_PROB_SATURATION)
}

fn win_prob_beats(win: f64, equity: f64, best_win: f64, best_equity: f64) -> bool {
    if win_probs_indistinguishable(win, best_win) {
        equity > best_equity
    } else {
        win > best_win
    }
}

fn empirical_win_rate(samples: &[f64], initial_spread: f64) -> Option<f64> {
    if samples.is_empty() {
        return None;
    }
    let score = samples.iter().fold(0.0, |total, value| {
        total
            + if initial_spread + value > 0.0 {
                1.0
            } else if initial_spread + value == 0.0 {
                0.5
            } else {
                0.0
            }
    });
    Some(score / samples.len() as f64)
}

fn record_empirical_trial(
    samples: &mut [Vec<f64>],
    candidate_index: usize,
    completed_value: Option<f64>,
) {
    if let Some(value) = completed_value {
        samples[candidate_index].push(value);
    }
}

fn empirical_outcome(final_spread: f64) -> f64 {
    if final_spread > 0.0 {
        1.0
    } else if final_spread == 0.0 {
        0.5
    } else {
        0.0
    }
}

fn post_stratified_win_rate(
    bingo_probability: f64,
    bingo_sum: f64,
    bingo_count: usize,
    other_sum: f64,
    other_count: usize,
) -> Option<f64> {
    match (bingo_count > 0, other_count > 0) {
        (true, true) => Some(
            bingo_probability * (bingo_sum / bingo_count as f64)
                + (1.0 - bingo_probability) * (other_sum / other_count as f64),
        ),
        (true, false) => Some(bingo_sum / bingo_count as f64),
        (false, true) => Some(other_sum / other_count as f64),
        (false, false) => None,
    }
}

fn empirical_win_rate_beats(rate: f64, spread: f64, best_rate: f64, best_spread: f64) -> bool {
    rate > best_rate || (rate == best_rate && spread > best_spread)
}

fn peg1_bstar_upper(total: f64, total_squares: f64, n: usize) -> Option<f64> {
    if n < 2 {
        return Some(f64::INFINITY);
    }
    let mean = total / n as f64;
    let variance = ((total_squares - total * total / n as f64) / (n - 1) as f64).max(0.0);
    let upper = mean + 3.5 * (variance / n as f64).sqrt();
    upper.is_finite().then_some(upper)
}

fn peg1_bstar_exact_mean(world_values: &[f64]) -> Option<f64> {
    if world_values.is_empty() || world_values.iter().any(|value| !value.is_finite()) {
        return None;
    }
    Some(world_values.iter().sum::<f64>() / world_values.len() as f64)
}

fn peg1_bstar_separated(
    best_index: usize,
    best_value: f64,
    refined: &[(usize, f64)],
    totals: &[f64],
    total_squares: &[f64],
    sample_counts: &[usize],
) -> Option<bool> {
    if totals.len() != total_squares.len() || totals.len() != sample_counts.len() {
        return None;
    }
    for index in 0..totals.len() {
        if index == best_index {
            continue;
        }
        if let Some((_, exact)) = refined.iter().find(|(seen, _)| *seen == index) {
            if best_value <= *exact {
                return Some(false);
            }
            continue;
        }
        let upper = peg1_bstar_upper(totals[index], total_squares[index], sample_counts[index])?;
        if best_value <= upper {
            return Some(false);
        }
    }
    Some(true)
}

fn accumulate_trial(
    totals: &mut [f64],
    total_squares: &mut [f64],
    equity_totals: &mut [f64],
    index: usize,
    legacy_value: f64,
    win_prob: bool,
    initial_spread: f64,
    tiles_unseen: usize,
) {
    equity_totals[index] += legacy_value;
    let value = if win_prob {
        win_prob_from_margin(initial_spread + legacy_value, tiles_unseen)
    } else {
        legacy_value
    };
    totals[index] += value;
    total_squares[index] += value * value;
}

fn evaluate_depth2_candidate_trial_world(
    py: Python<'_>,
    rng: &mut Py<PyAny>,
    cap_hit: &mut bool,
    trials_full: &mut u32,
    trials_fallback: &mut u32,
    candidate_trial_elapsed_ms: &mut [Vec<f64>],
    totals: &mut [f64],
    total_squares: &mut [f64],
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
    counter_search_mode: u8,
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
) -> PyResult<f64> {
    if *cap_hit {
        record_depth2_cap_crossing(started);
        LAST_DEPTH2_POST_CAP_FALLBACK_CALLS.with(|calls| calls.set(calls.get().saturating_add(1)));
        *trials_fallback += 1;
        let value = legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
        accumulate_trial(
            totals,
            total_squares,
            equity_totals,
            cand_index,
            value,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(value);
    }
    if cap_reached(started, cap_ms) {
        *cap_hit = true;
        record_depth2_cap_crossing(started);
        *trials_fallback += 1;
        let value = legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
        accumulate_trial(
            totals,
            total_squares,
            equity_totals,
            cand_index,
            value,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(value);
    }
    let candidate_trial_started = Instant::now();
    let legal = sampled.len() == opponent_rack_size && multiset_legal_sample(unseen, sampled);
    if !legal {
        *trials_fallback += 1;
        let value = legacy_trial_value(
            &afters[cand_index],
            play,
            rack_counts,
            sampled,
            &after_masks[cand_index],
            trie,
        ) + margin_bias;
        accumulate_trial(
            totals,
            total_squares,
            equity_totals,
            cand_index,
            value,
            win_prob,
            initial_spread,
            tiles_unseen,
        );
        return Ok(value);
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
        counter_search_mode,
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
                let adjusted = value + margin_bias;
                accumulate_trial(
                    totals,
                    total_squares,
                    equity_totals,
                    cand_index,
                    adjusted,
                    win_prob,
                    initial_spread,
                    tiles_unseen,
                );
                *trials_full += 1;
                candidate_trial_elapsed_ms[cand_index]
                    .push(candidate_trial_started.elapsed().as_secs_f64() * 1000.0);
                return Ok(adjusted);
            }
            *rng = rng_before;
            *cap_hit = true;
            record_depth2_cap_crossing(started);
        }
        Err(_) => {
            *rng = rng_before;
            *cap_hit = true;
            record_depth2_cap_crossing(started);
        }
    }
    *trials_fallback += 1;
    let value = legacy_trial_value(
        &afters[cand_index],
        play,
        rack_counts,
        sampled,
        &after_masks[cand_index],
        trie,
    ) + margin_bias;
    accumulate_trial(
        totals,
        total_squares,
        equity_totals,
        cand_index,
        value,
        win_prob,
        initial_spread,
        tiles_unseen,
    );
    Ok(value)
}

enum Depth2TrialFold {
    Value(f64),
    Incomplete,
    Error,
}

fn complete_depth2_trial_or_none(
    py: Python<'_>,
    rng: &mut Py<PyAny>,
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
    counter_search_mode: u8,
    depth: usize,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    trie: &Trie,
) -> PyResult<Depth2TrialFold> {
    if cap_reached(started, cap_ms) {
        return Ok(Depth2TrialFold::Incomplete);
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
        counter_search_mode,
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
        Ok((value, true, new_rng)) => {
            *rng = new_rng;
            Ok(Depth2TrialFold::Value(value))
        }
        Ok((_, false, _)) => {
            *rng = rng_before;
            Ok(Depth2TrialFold::Incomplete)
        }
        Err(_) => {
            *rng = rng_before;
            Ok(Depth2TrialFold::Error)
        }
    }
}

fn bai_ensure_ordinal_world(
    py: Python<'_>,
    worlds: &mut Vec<(Vec<String>, Vec<String>)>,
    ordinal: usize,
    opponent_pool: &[String],
    opponent_rack_size: usize,
    unseen: &[(String, u32)],
    posterior_racks: Option<&[(Vec<String>, f64)]>,
    rng: &mut Py<PyAny>,
) -> PyResult<()> {
    bai::fill_through_ordinal(worlds, ordinal, || {
        let (sampled, new_rng) = sample_opponent_for_trial(
            py,
            opponent_pool,
            opponent_rack_size,
            0.0,
            posterior_racks,
            rng.bind(py),
        )?;
        *rng = new_rng;
        let mut residual = unseen_to_bag(unseen);
        let draw_order = if subtract_keys_bag(&mut residual, &sampled) {
            let mut order = expand_bag_pool(&residual);
            *rng = shuffle_strings(py, rng.bind(py), &mut order)?;
            order
        } else {
            Vec::new()
        };
        Ok((sampled, draw_order))
    })
}

fn evaluate_depth2_candidate_trial(
    py: Python<'_>,
    rng: &mut Py<PyAny>,
    cap_hit: &mut bool,
    trials_full: &mut u32,
    trials_fallback: &mut u32,
    candidate_trial_elapsed_ms: &mut [Vec<f64>],
    totals: &mut [f64],
    total_squares: &mut [f64],
    trial_values: &mut [Vec<f64>],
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
    counter_search_mode: u8,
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
) -> PyResult<f64> {
    let full_before = *trials_full;
    let imm_backup_enabled = trial_values.len() == totals.len() * 2;
    let imm_backup_rng = if imm_backup_enabled {
        Some(rng.clone_ref(py))
    } else {
        None
    };
    let value = evaluate_depth2_candidate_trial_world(
        py,
        rng,
        cap_hit,
        trials_full,
        trials_fallback,
        candidate_trial_elapsed_ms,
        totals,
        total_squares,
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
        counter_search_mode,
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
    )?;
    record_empirical_trial(
        trial_values,
        cand_index,
        (*trials_full > full_before).then_some(value),
    );
    if let Some(backup_rng) = imm_backup_rng {
        if let Some(heuristic) = imm_backup_trial_value(
            py,
            play,
            &afters[cand_index],
            rack_counts,
            sampled,
            unseen,
            bag_scratch,
            bag_count,
            started,
            cap_ms,
            backup_rng,
            trie,
        )? {
            let candidate_count = totals.len();
            trial_values[candidate_count + cand_index].push(heuristic);
        } else if cap_reached(started, cap_ms) {
            *cap_hit = true;
        }
    }
    Ok(value)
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
    peg1_preendgame: bool,
    peg1_iterative_tt: bool,
    peg1_shared_tt: bool,
    peg1_group_duplicate_draws: bool,
    peg1_round_robin_worlds: bool,
    peg1_lmr: bool,
    peg1_aspiration: bool,
    peg1_pvs: bool,
    rollout_depth: usize,
    stop99: bool,
    reply_topk: usize,
    reply_tau: f64,
    reply_score_uniform: bool,
    pure_depth2: bool,
    posterior_racks: Option<&[(Vec<String>, f64)]>,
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
    bingo_threat_extension: bool,
    lead_flip_extension: bool,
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
    parallel_trial_movegen_context_cache: bool,
    parallel_inner_movegen: bool,
    gumbel_root_policy_improvement: bool,
    include_root_gen_in_cap: bool,
    cooperative_movegen_deadline: bool,
    diagnostic_stage_timing: bool,
    diagnostic_response_cache_probe: bool,
    cached_equity_rank_keys: bool,
    decision_diagnostics: bool,
    partial_opponent_rack_draw: bool,
    symmetric_root_support: bool,
    diagnostic_fixed_root_keys: Option<&[Vec<(usize, usize, u8, bool)>]>,
    mut rng_state: Py<PyAny>,
    trie: &Trie,
) -> PyResult<(Option<ScoredPlacement>, Py<PyAny>, Depth2DecisionStats)> {
    let _depth2_config_guard = Depth2ConfigGuard::install(
        diagnostic_stage_timing,
        diagnostic_response_cache_probe,
        bingo_quiescence_extension,
        depth2_inner_eval == "score_exch",
        bingo_threat_extension,
        lead_flip_extension,
        initial_spread,
        incremental_cross_masks,
        parallel_inner_movegen,
        partial_opponent_rack_draw,
    );
    LAST_DEPTH2_CAP_CROSSING_MS.with(|elapsed| elapsed.set(-1.0));
    LAST_DEPTH2_POST_CAP_FALLBACK_CALLS.with(|calls| calls.set(0));
    LAST_DEPTH2_PARTIAL_ROOT_COMPARISON.with(|comparison| *comparison.borrow_mut() = None);
    set_last_depth2_bai_telemetry(0, 0, 0, 0, 0);
    let m952_court =
        candidates == 12 && trials == 8 && (cap_ms - 6000.0).abs() < 1e-6;
    LAST_SYMMETRIC_ROOT_SUPPORT_BOARD.with(|flag| flag.set(false));
    LAST_SYMMETRIC_ROOT_SUPPORT_ORBITS_REMOVED.with(|count| count.set(0));
    if symmetric_root_support
        && !m952_court
        && (candidate_pool != "equity_score_union"
            || pair_trial_samples
            || sequential_halving
            || stop99
            || pure_depth2
            || rollout_depth != 2
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_inner_eval != "score"
            || depth2_allocator != "uniform"
            || depth2_equity_gap_max.is_some()
            || match_margin_bias != 0.0
            || reply_topk > 0
            || reply_score_uniform
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || bingo_threat_extension
            || lead_flip_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || parallel_root_policy != "legacy_fixed"
            || parallel_root_movegen
            || rack_point_control_variate
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || include_root_gen_in_cap
            || cooperative_movegen_deadline
            || posterior_racks.is_some()
            || trial_rebalance_top_k != 0
            || leave_weighted_rack_sample != 0.0
            || gumbel_root_policy_improvement)
    {
        return Err(PyValueError::new_err(
            "symmetric_root_support requires the registered M952 12x8@6000ms serial independent-world depth-2 court",
        ));
    }
    let call_started = Instant::now();
    DEPTH2_STAGE_PROFILE_ENABLED.with(|enabled| enabled.set(diagnostic_stage_timing));
    DEPTH2_TRIAL_BODY_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_REPLY_GENERATION_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_TRIAL_SETUP_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_OUR_RESPONSE_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_REFILL_DRAW_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_CROSS_MASK_MS.with(|elapsed| elapsed.set(0.0));
    DEPTH2_RESPONSE_PROBE_ENABLED.with(|enabled| enabled.set(diagnostic_response_cache_probe));
    DEPTH2_RESPONSE_KEYS.with(|keys| keys.borrow_mut().clear());
    DEPTH2_RESPONSE_BOARD_KEYS.with(|keys| keys.borrow_mut().clear());
    DEPTH2_RESPONSE_CALLS.with(|n| n.set(0));
    DEPTH2_RESPONSE_DUPLICATES.with(|n| n.set(0));
    DEPTH2_RESPONSE_BOARD_DUPLICATES.with(|n| n.set(0));
    DEPTH2_RESPONSE_DUPLICATE_MS.with(|n| n.set(0.0));
    let root_partial_rank_reserve_ms = (cap_ms.max(0.0) * 0.1).min(15.0);
    let movegen_deadline = cooperative_movegen_deadline.then(|| {
        call_started
            + Duration::from_secs_f64((cap_ms.max(0.0) - root_partial_rank_reserve_ms) / 1000.0)
    });
    let movegen_deadline_guard = MovegenDeadlineGuard::new(movegen_deadline);
    BINGO_QUIESCENCE_ENABLED.with(|enabled| enabled.set(bingo_quiescence_extension));
    BINGO_QUIESCENCE_EXTENSIONS.with(|count| count.set(0));
    INNER_EXCHANGES_ENABLED.with(|enabled| enabled.set(depth2_inner_eval == "score_exch"));
    BINGO_THREAT_ENABLED.with(|enabled| enabled.set(bingo_threat_extension));
    BINGO_THREAT_TESTS.with(|count| count.set(0));
    BINGO_THREATS_FOUND.with(|count| count.set(0));
    BINGO_THREAT_EXTENSIONS.with(|count| count.set(0));
    BINGO_THREATS_CLOSED.with(|count| count.set(0));
    BINGO_THREAT_BINGOS.with(|count| count.set(0));
    LEAD_FLIP_EXTENSION_ENABLED.with(|enabled| enabled.set(lead_flip_extension));
    LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(|spread| spread.set(initial_spread));
    LEAD_FLIP_EXTENSION_TRIALS.with(|count| count.set(0));
    INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(incremental_cross_masks));
    set_parallel_inner_best_movegen(parallel_inner_movegen);
    PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(|enabled| enabled.set(partial_opponent_rack_draw));
    CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
    LEAVE_WEIGHTED_RACK_DRAWS.with(|count| count.set(0));
    if peg1_preendgame
        && (rollout_depth != 2
            || cap_ms != 6000.0
            || candidates != 12
            || trials != 64
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || reply_score_uniform
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || sequential_halving
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0)
    {
        return Err(PyValueError::new_err(
            "peg1_preendgame requires the serial 6000 ms exploration court",
        ));
    }
    if (peg1_iterative_tt || peg1_lmr || peg1_aspiration || peg1_pvs)
        && (rollout_depth != 2
            || cap_ms != 6000.0
            || candidates != 12
            || trials != 64
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || peg1_preendgame
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0)
    {
        return Err(PyValueError::new_err(
            "PEG iterative refinement requires the registered exploration court",
        ));
    }
    if peg1_iterative_tt && peg1_lmr {
        return Err(PyValueError::new_err(
            "peg1_iterative_tt and peg1_lmr are mutually exclusive",
        ));
    }
    if peg1_aspiration && (peg1_iterative_tt || peg1_lmr) {
        return Err(PyValueError::new_err(
            "peg1_aspiration is a standalone iterative PEG mode",
        ));
    }
    if peg1_pvs && (peg1_iterative_tt || peg1_lmr || peg1_aspiration) {
        return Err(PyValueError::new_err(
            "peg1_pvs is a standalone iterative PEG mode",
        ));
    }
    if peg1_round_robin_worlds && (!peg1_iterative_tt || peg1_shared_tt) {
        return Err(PyValueError::new_err(
            "peg1_round_robin_worlds requires iterative TT with shared TT disabled",
        ));
    }
    if bingo_quiescence_extension
        && (rollout_depth != 2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || posterior_racks.is_some()
            || depth2_allocator != "uniform"
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || depth2_objective != "spread"
            || clock_policy != "flat"
            || pv_candidate_first)
    {
        return Err(PyValueError::new_err(
            "bingo quiescence extension requires the EX-182 depth-2 court",
        ));
    }
    if bingo_threat_extension
        && (rollout_depth != 2
            || cap_ms > 6000.0
            || candidates != 12
            || trials != 48
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform_total"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || peg1_preendgame
            || peg1_iterative_tt
            || peg1_lmr
            || peg1_aspiration
            || peg1_pvs
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform)
    {
        return Err(PyValueError::new_err(
            "predictive bingo-threat extension requires the preregistered EX-261 posterior court",
        ));
    }
    if rave_rack_leave
        && (rollout_depth != 2
            || candidates != 12
            || trials < 8
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first)
    {
        return Err(PyValueError::new_err(
            "rave_rack_leave requires the frozen EX-182 depth-2 court",
        ));
    }
    if parallel_rollouts
        && (rollout_depth != 2
            && !((rollout_depth == 4 || rollout_depth == 6)
                && (9..=14).contains(&bag_count.saturating_add(opponent_rack_size)))
            || (candidates != 12
                && !(parallel_root_policy == "top_two_thompson" && candidates == 24))
            || trials < 8
            || trials % 2 != 0
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || (depth2_objective != "spread"
                && !(depth2_objective == "empirical_win_prob"
                    && depth2_allocator == "uniform"
                    && parallel_root_policy == "legacy_fixed"
                    && !rack_point_control_variate))
            || depth2_transition != "legacy"
            || (depth2_allocator != "uniform"
                && depth2_allocator != "parallel_paired_sequential_halving"
                && depth2_allocator != "parallel_uniform_fixed12")
            || (depth2_allocator == "parallel_paired_sequential_halving"
                && (candidates != 12 || trials != 8 || parallel_root_policy != "legacy_fixed"))
            || (depth2_allocator == "parallel_uniform_fixed12"
                && (candidates != 12 || trials != 8 || parallel_root_policy != "legacy_fixed"))
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0)
    {
        return Err(PyValueError::new_err(
            "parallel_rollouts requires the frozen EX-182 depth-2 court",
        ));
    }
    if parallel_root_policy != "legacy_fixed"
        && parallel_root_policy != "fixed"
        && parallel_root_policy != "wu_uct"
        && parallel_root_policy != "top_two_thompson"
    {
        return Err(PyValueError::new_err("unknown parallel_root_policy"));
    }
    if (parallel_root_policy == "fixed" || parallel_root_policy == "wu_uct")
        && (!parallel_rollouts
            || candidates != 12
            || trials != 64
            || board_bingo_stratified
            || bingo_stratified
            || rack_point_control_variate)
    {
        return Err(PyValueError::new_err(
            "fixed and WU-UCT root policies require the uniform 12x64 parallel court",
        ));
    }
    if parallel_root_policy == "top_two_thompson"
        && (!parallel_rollouts
            || candidates != 24
            || trials != 32
            || board_bingo_stratified
            || bingo_stratified
            || rack_point_control_variate)
    {
        return Err(PyValueError::new_err(
            "top_two_thompson requires the uniform 24x32, 768-job parallel court",
        ));
    }
    if parallel_root_movegen
        && (!parallel_rollouts
            || parallel_root_policy != "fixed"
            || candidates != 12
            || trials != 64)
    {
        return Err(PyValueError::new_err(
            "parallel_root_movegen requires the fixed 12x64 parallel rollout court",
        ));
    }
    if rack_point_control_variate
        && (!parallel_rollouts || board_bingo_stratified || bingo_stratified)
    {
        return Err(PyValueError::new_err(
            "rack_point_control_variate requires uniform parallel rollouts",
        ));
    }
    if movegen_context_cache && (rollout_depth != 2 || parallel_rollouts) {
        return Err(PyValueError::new_err(
            "movegen_context_cache requires serial depth-2 rollouts",
        ));
    }
    if parallel_inner_movegen
        && (rollout_depth != 2
            || parallel_rollouts
            || parallel_root_movegen
            || movegen_context_cache
            || parallel_trial_movegen_context_cache
            || incremental_cross_masks
            || candidates != 12
            || trials != 64
            || (cap_ms != 3_600_000.0
                && cap_ms != 6000.0
                && cap_ms != 1200.0
                && cap_ms != 1185.0)
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || stop99
            || pure_depth2
            || reply_topk > 0
            || reply_score_uniform
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || bingo_threat_extension
            || lead_flip_extension
            || rave_rack_leave
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample != 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || match_margin_bias != 0.0
            || partial_opponent_rack_draw
        )
    {
        return Err(PyValueError::new_err(
            "parallel_inner_movegen requires the M-1016 serial 12x64 legacy depth-2 court",
        ));
    }
    if parallel_trial_movegen_context_cache
        && (!parallel_rollouts
            || rollout_depth != 2
            || candidates != 12
            || trials != 8
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || parallel_root_policy != "legacy_fixed"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0
            || movegen_context_cache)
    {
        return Err(PyValueError::new_err(
            "parallel_trial_movegen_context_cache requires the frozen EX-182 12x8 parallel legacy court",
        ));
    }
    let partial_rack_clocked_court =
        candidates == 6 && trials == 4 && (cap_ms - 2000.0).abs() < 1e-6;
    let partial_rack_m1005_court =
        candidates == 12 && trials == 64 && (cap_ms - 3_600_000.0).abs() < 1e-6;
    if partial_opponent_rack_draw
        && (rollout_depth != 2
            || !(partial_rack_clocked_court || partial_rack_m1005_court)
            || !pair_trial_samples
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0
            || movegen_context_cache
            || parallel_trial_movegen_context_cache)
    {
        return Err(PyValueError::new_err(
            "partial_opponent_rack_draw requires the M-1005 serial 12x64 or M1241 clocked 6x4 pair_trial_samples court",
        ));
    }
    if antithetic_rack_pairs
        && (rollout_depth != 2
            || candidates != 12
            || trials != 8
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0)
    {
        return Err(PyValueError::new_err(
            "antithetic_rack_pairs requires the serial frozen EX-182 depth-2 court",
        ));
    }
    if complete_game_rollouts
        && (rollout_depth != 2
            || candidates != 12
            || trials != 8
            || cap_ms != 6000.0
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || posterior_racks.is_some()
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0)
    {
        return Err(PyValueError::new_err(
            "complete_game_rollouts requires the registered 6000 ms EX-240 court",
        ));
    }
    if mccfr_rack_response
        && (rollout_depth != 2
            || candidates != 12
            || cap_ms != 6000.0
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || posterior_racks.is_some()
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || complete_game_rollouts
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0
            || reply_tau != 10.0
            || depth2_objective != "spread")
    {
        return Err(PyValueError::new_err(
            "mccfr_rack_response requires the registered 6000 ms EX-241 court",
        ));
    }
    if ismcts_rack_response
        && (rollout_depth != 2
            || candidates != 12
            || trials != 64
            || cap_ms != 6000.0
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || reply_score_uniform
            || reply_tau != 10.0
            || bingo_stratified
            || board_bingo_stratified
            || posterior_racks.is_some()
            || complete_game_rollouts
            || parallel_rollouts
            || antithetic_rack_pairs
            || mccfr_rack_response
            || rave_rack_leave
            || bingo_quiescence_extension
            || incremental_cross_masks
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || clock_policy != "flat"
            || pv_candidate_first
            || match_margin_bias != 0.0)
    {
        return Err(PyValueError::new_err(
            "ISMCTS rack response requires the registered EX-242 exploration court",
        ));
    }
    if depth2_transition != "legacy" && depth2_transition != "legal_state" {
        return Err(PyValueError::new_err("unknown depth2_transition"));
    }
    if bingo_stratified && depth2_transition != "legal_state" {
        return Err(PyValueError::new_err(
            "bingo_stratified requires legal_state transitions",
        ));
    }
    if bingo_stratified && trials != 8 {
        return Err(PyValueError::new_err(
            "bingo_stratified requires eight trials",
        ));
    }
    if board_bingo_stratified
        && (depth2_transition != "legacy"
            || trials < 8
            || trials % 2 != 0
            || depth2_allocator != "uniform"
            || bingo_stratified
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || posterior_racks.is_some()
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || depth2_inner_eval != "score"
            || (depth2_objective != "spread" && depth2_objective != "empirical_win_prob")
            || clock_policy != "flat"
            || bingo_quiescence_extension
            || incremental_cross_masks
            || depth2_equity_gap_max.is_some()
            || pv_candidate_first
            || reply_score_uniform)
    {
        return Err(PyValueError::new_err(
            "board_bingo_stratified requires the EX-182 depth-2 court with seven-tile opponent racks",
        ));
    }
    if clock_policy != "flat"
        && clock_policy != "branch_complexity"
        && clock_policy != "move_stability"
        && clock_policy != "game_time_fixed"
        && clock_policy != "game_time_bank"
    {
        return Err(PyValueError::new_err("unknown search_clock_policy"));
    }
    if (clock_policy == "move_stability"
        || clock_policy == "game_time_fixed"
        || clock_policy == "game_time_bank")
        && (rollout_depth != 2
            || candidates != 12
            || (clock_policy != "game_time_bank" && trials != 64)
            || (clock_policy == "game_time_bank"
                && (trials < 4 || trials > 128 || trials % 4 != 0))
            || (clock_policy == "move_stability" && cap_ms != 6000.0)
            || (clock_policy == "game_time_fixed" && (cap_ms < 0.0 || cap_ms > 6000.0))
            || (clock_policy == "game_time_bank" && (cap_ms < 0.0 || cap_ms > 12000.0))
            || candidate_pool != "equity_score_union"
            || depth2_inner_eval != "score"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_allocator != "uniform"
            || parallel_rollouts
            || parallel_root_policy != "legacy_fixed"
            || pair_trial_samples
            || sequential_halving
            || stop99
            || pure_depth2
            || peg1_worlds
            || peg1_preendgame
            || peg1_iterative_tt
            || peg1_lmr
            || peg1_aspiration
            || peg1_pvs
            || bingo_stratified
            || board_bingo_stratified
            || bingo_quiescence_extension
            || bingo_threat_extension
            || lead_flip_extension
            || incremental_cross_masks
            || rave_rack_leave
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || gumbel_root_policy_improvement
            || posterior_racks.is_some()
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || pv_candidate_first
            || reply_topk > 0
            || reply_score_uniform
            || rack_point_control_variate
            || antithetic_rack_pairs
            || match_margin_bias != 0.0)
    {
        return Err(PyValueError::new_err(
            "move_stability/game_time_fixed/game_time_bank require the serial 12x64 spread court",
        ));
    }
    if depth2_allocator != "uniform"
        && depth2_allocator != "puct_root"
        && depth2_allocator != "progressive_widening"
        && depth2_allocator != "paired_sequential_halving"
        && depth2_allocator != "wide_paired_sequential_halving"
        && depth2_allocator != "parallel_paired_sequential_halving"
        && depth2_allocator != "parallel_uniform_fixed12"
        && depth2_allocator != "uniform_fixed12"
        && depth2_allocator != "uniform_total"
        && depth2_allocator != "ucbv_root"
        && depth2_allocator != "serial_top_two_ids_gk16"
    {
        return Err(PyValueError::new_err("unknown search_depth2_allocator"));
    }
    if depth2_allocator == "parallel_paired_sequential_halving" && !parallel_rollouts {
        return Err(PyValueError::new_err(
            "parallel_paired_sequential_halving requires parallel_rollouts",
        ));
    }
    if depth2_allocator == "parallel_uniform_fixed12" && !parallel_rollouts {
        return Err(PyValueError::new_err(
            "parallel_uniform_fixed12 requires parallel_rollouts",
        ));
    }
    if depth2_allocator == "ucbv_root" || depth2_allocator == "uniform_total" {
        if rollout_depth != 2
            || trials != 48
            || candidates != 12
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || depth2_objective != "spread"
            || bingo_stratified
            || board_bingo_stratified
        {
            return Err(PyValueError::new_err(
                "ucbv_root and uniform_total require the preregistered EX-260 court",
            ));
        }
    } else if depth2_allocator == "paired_sequential_halving"
        && (rollout_depth != 2
            || (trials != 8 && trials != 12)
            || candidates != 12
            || sequential_halving
            || pair_trial_samples
            || peg1_worlds
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || depth2_objective != "spread"
            || bingo_stratified
            || board_bingo_stratified)
    {
        return Err(PyValueError::new_err(
            "paired_sequential_halving requires the frozen 12-candidate, 8- or 12-trial depth-2 court",
        ));
    } else if depth2_allocator == "wide_paired_sequential_halving"
        && (rollout_depth != 2
            || !((candidates == 12 && trials == 4)
                || (candidates == 24 && (trials == 4 || trials == 8)))
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || posterior_racks.is_some()
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || depth2_objective != "spread"
            || bingo_stratified
            || board_bingo_stratified
            || parallel_rollouts
            || (!include_root_gen_in_cap && cap_ms != 6000.0 && cap_ms != 12000.0))
    {
        return Err(PyValueError::new_err(
            "wide_paired_sequential_halving requires serial depth-2: 12x4 for at most 24 union roots, or 24x4/24x8 for wider unions",
        ));
    } else if depth2_allocator == "uniform_fixed12"
        && (rollout_depth != 2
            || trials != 8
            || candidates != 12
            || sequential_halving
            || pair_trial_samples
            || peg1_worlds
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || depth2_objective != "spread"
            || bingo_stratified
            || board_bingo_stratified)
    {
        return Err(PyValueError::new_err(
            "uniform_fixed12 requires the frozen M-379 12-candidate, 8-trial depth-2 court",
        ));
    } else if depth2_allocator == "serial_top_two_ids_gk16"
        && (rollout_depth != 2
            || trials != 256
            || candidates != 12
            || sequential_halving
            || pair_trial_samples
            || peg1_worlds
            || peg1_preendgame
            || peg1_iterative_tt
            || peg1_shared_tt
            || peg1_group_duplicate_draws
            || peg1_round_robin_worlds
            || peg1_lmr
            || peg1_aspiration
            || peg1_pvs
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || reply_score_uniform
            || depth2_objective != "spread"
            || bingo_stratified
            || board_bingo_stratified
            || parallel_rollouts
            || bingo_quiescence_extension
            || bingo_threat_extension
            || lead_flip_extension
            || match_margin_bias != 0.0
            || posterior_racks.is_some()
            || incremental_cross_masks
            || rave_rack_leave
            || antithetic_rack_pairs
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response
            || movegen_context_cache
            || gumbel_root_policy_improvement
            || rack_point_control_variate
            || clock_policy != "flat"
            || pv_candidate_first
            || depth2_equity_gap_max.is_some()
            || candidate_pool != "equity_score_union")
    {
        return Err(PyValueError::new_err(
            "serial_top_two_ids_gk16 requires the serial 12x256 spread court without extensions",
        ));
    } else if depth2_allocator != "uniform"
        && depth2_allocator != "wide_paired_sequential_halving"
        && depth2_allocator != "serial_top_two_ids_gk16"
        && (rollout_depth != 2
            || (trials != 8 && !(depth2_allocator == "paired_sequential_halving" && trials == 12))
            || candidates != 12
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || depth2_inner_eval != "score"
            || depth2_transition != "legacy"
            || posterior_racks.is_some()
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || reply_topk > 0
            || depth2_objective != "spread"
            || bingo_stratified)
    {
        return Err(PyValueError::new_err(
            "root allocator requires its registered depth-2 court",
        ));
    }
    if depth2_transition == "legal_state"
        && (depth2_inner_eval != "score"
            || rollout_depth != 2
            || pair_trial_samples
            || sequential_halving
            || peg1_worlds
            || stop99
            || pure_depth2
            || reply_topk > 0
            || depth2_objective != "spread"
            || leave_weighted_rack_sample > 0.0
            || trial_rebalance_top_k > 0
            || posterior_racks.is_some())
    {
        return Err(PyValueError::new_err(
            "legal_state requires the EX-225 depth-2 court",
        ));
    }
    let counter_search_mode = match depth2_inner_eval {
        "counter_search" => 1,
        "counter_search_expected" => 2,
        "counter_search_expected4" => 3,
        "counter_search_racing" => 4,
        _ => 0,
    };
    if counter_search_mode != 0 && (rollout_depth != 2 || reply_topk > 0) {
        return Err(PyValueError::new_err(
            "counter_search modes require depth 2 and no stochastic reply overlay",
        ));
    }
    let (inner_select_equity, inner_charge_opp) = match depth2_inner_eval {
        "score"
        | "score_exch"
        | "counter_search"
        | "counter_search_expected"
        | "counter_search_expected4"
        | "counter_search_racing"
        => (false, false),
        "static_equity" => (true, true),
        "equity_select" => (true, false),
        "equity_charge" => (false, true),
        other => {
            return Err(PyValueError::new_err(format!(
                "unknown depth2_inner_eval: {other}"
            )))
        }
    };
    let (win_prob, empirical_win_prob, cvar25, margin_cvar25, despot, despot_bound, imm_backup) =
        match depth2_objective {
            "spread" => (false, false, false, false, false, false, false),
            "win_prob" => (true, false, false, false, false, false, false),
            "empirical_win_prob" => (false, true, false, false, false, false, false),
            "cvar25" => (false, false, true, false, false, false, false),
            "margin_cvar25" => (false, false, false, true, false, false, false),
            "despot" => (false, false, false, false, true, false, false),
            "despot_bound" => (false, false, false, false, true, true, false),
            "imm_backup" => (false, false, false, false, false, false, true),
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
    if empirical_win_prob
        && (rollout_depth != 2
            || sequential_halving
            || stop99
            || pure_depth2
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || (board_bingo_stratified && parallel_rollouts))
    {
        return Err(PyValueError::new_err(
            "empirical_win_prob requires depth 2 with uniform independent trial allocation; board-bingo stratification requires serial rollouts",
        ));
    }
    if cvar25 && (sequential_halving || stop99 || pure_depth2 || rollout_depth != 2) {
        return Err(PyValueError::new_err(
            "cvar25 objective requires depth 2 with uniform trial allocation",
        ));
    }
    if margin_cvar25
        && (sequential_halving
            || stop99
            || pure_depth2
            || rollout_depth != 2
            || trials < 16
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || trial_rebalance_top_k > 0)
    {
        return Err(PyValueError::new_err(
            "margin_cvar25 requires depth 2, at least 16 trials, and uniform independent allocation",
        ));
    }
    if despot
        && (rollout_depth != 2
            || depth2_transition != "legacy"
            || depth2_inner_eval != "score"
            || bingo_stratified
            || board_bingo_stratified
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || stop99
            || pure_depth2
            || reply_topk > 0
            || complete_game_rollouts
            || mccfr_rack_response
            || ismcts_rack_response)
    {
        return Err(PyValueError::new_err(
            "despot objective requires the preregistered uniform legacy depth-2 court",
        ));
    }
    if imm_backup
        && (rollout_depth != 2
            || cap_ms != 6000.0
            || candidates != 12
            || trials != 64
            || candidate_pool != "equity_score_union"
            || depth2_transition != "legacy"
            || depth2_inner_eval != "score"
            || depth2_allocator != "uniform"
            || pair_trial_samples
            || sequential_halving
            || stop99
            || pure_depth2
            || reply_topk > 0
            || bingo_stratified
            || board_bingo_stratified
            || depth2_equity_gap_max.is_some()
            || trial_rebalance_top_k > 0
            || leave_weighted_rack_sample > 0.0
            || posterior_racks.is_some()
            || clock_policy != "flat"
            || mccfr_rack_response
            || ismcts_rack_response
            || complete_game_rollouts
            || bingo_quiescence_extension
            || incremental_cross_masks
            || rave_rack_leave
            || parallel_rollouts
            || antithetic_rack_pairs
            || movegen_context_cache
            || peg1_worlds
            || peg1_preendgame
            || peg1_iterative_tt
            || peg1_shared_tt
            || peg1_group_duplicate_draws
            || peg1_round_robin_worlds
            || peg1_lmr
            || peg1_aspiration
            || peg1_pvs
            || pv_candidate_first
            || reply_score_uniform
            || match_margin_bias != 0.0)
    {
        return Err(PyValueError::new_err(
            "imm_backup requires the preregistered uniform 6000 ms legacy depth-2 court",
        ));
    }
    let movegen_context_cache_guard = MovegenContextCacheGuard::new(movegen_context_cache);
    let tiles_unseen = bag_count.saturating_add(opponent_rack_size);
    let root_movegen_started = Instant::now();
    let movegen_started = diagnostic_stage_timing.then(Instant::now);
    let all = if parallel_root_movegen {
        generate_plays_all_parallel(board, rack_counts, cross_masks, trie, 4)
    } else {
        generate_plays_all(board, rack_counts, cross_masks, trie)
    };
    let root_movegen_interrupted = movegen_deadline_guard.was_interrupted();
    LAST_DEPTH2_ROOT_PLAY_COUNT.with(|count| count.set(all.plays.len()));
    let root_generation_cap_hit = include_root_gen_in_cap
        && (root_movegen_interrupted || cap_reached(call_started, cap_ms));
    let diagnostic_movegen_ms =
        movegen_started.map_or(0.0, |started| started.elapsed().as_secs_f64() * 1000.0);
    let root_movegen_ms = root_movegen_started.elapsed().as_secs_f64() * 1000.0;
    LAST_DEPTH2_ROOT_MOVEGEN_MS.with(|elapsed| elapsed.set(root_movegen_ms));
    if root_generation_cap_hit {
        let partial_rank_deadline = call_started + Duration::from_secs_f64(cap_ms.max(0.0) / 1000.0);
        let partial_ranked = if candidate_pool == "equity" || candidate_pool == "equity_score_union" {
            rank_equity_pool_until(
                board,
                rack_counts,
                &all.plays,
                candidates,
                candidate_pool,
                partial_rank_deadline,
                cached_equity_rank_keys,
            )
            .0
        } else {
            Vec::new()
        };
        let score_only_fallback = all
            .plays
            .iter()
            .min_by(|a, b| cmp_score_rank(a, b))
            .cloned();
        let equity_fallback = partial_ranked.first().cloned();
        if diagnostic_stage_timing {
            if let (Some(score_only), Some(equity_ranked)) =
                (score_only_fallback.as_ref(), equity_fallback.as_ref())
            {
                LAST_DEPTH2_PARTIAL_ROOT_COMPARISON.with(|comparison| {
                    *comparison.borrow_mut() = Some((score_only.clone(), equity_ranked.clone()));
                });
            }
        }
        let fallback = equity_fallback.or(score_only_fallback);
        record_depth2_cap_crossing(call_started);
        return Ok((
            fallback,
            rng_state,
            Depth2DecisionStats {
                root_movegen_ms,
                depth2_cap_hit: true,
                movegen_deadline_interrupted: movegen_deadline_guard.was_interrupted(),
                root_movegen_interrupted,
                effective_cap_ms: cap_ms,
                ..Depth2DecisionStats::default()
            },
        ));
    }
    let effective_cap_ms = if clock_policy == "branch_complexity" && !all.plays.is_empty() {
        let mut equities: Vec<f64> = all
            .plays
            .iter()
            .map(|play| equity(board, rack_counts, play))
            .collect();
        equities.sort_by(|a, b| b.partial_cmp(a).unwrap_or(std::cmp::Ordering::Equal));
        let gap = if equities.len() >= 2 {
            equities[0] - equities[1]
        } else {
            0.0
        };
        branch_complexity_cap(cap_ms, all.plays.len(), gap)
    } else {
        cap_ms
    };
    let cap_ms = effective_cap_ms;
    if all.plays.is_empty() {
        return Ok((
            None,
            rng_state,
            Depth2DecisionStats {
                root_movegen_ms,
                depth2_cap_hit: root_generation_cap_hit,
                movegen_deadline_interrupted: movegen_deadline_guard.was_interrupted(),
                root_movegen_interrupted,
                depth2_trials_full: 0,
                depth2_trials_fallback_depth1: 0,
                depth2_equity_gated: false,
                effective_cap_ms,
                candidate_visits: Vec::new(),
                candidate_trial_elapsed_ms: Vec::new(),
                bingo_extension_trials: 0,
                cross_mask_entries_updated: 0,
                movegen_contexts_built: 0,
                movegen_contexts_reused: 0,
                board_bingo_probabilities: Vec::new(),
                board_bingo_support_fallbacks: 0,
                board_bingo_stratum_trials: 0,
                rave_shared_roots: 0,
                rave_shared_samples: 0,
                rave_mean_abs_adjustment: 0.0,
                parallel_worker_jobs: Vec::new(),
                antithetic_pair_count: 0,
                antithetic_pair_covariance: 0.0,
                antithetic_pair_correlation: 0.0,
                full_game_rollouts_completed: 0,
                full_game_rollouts_incomplete: 0,
                full_game_rollout_decisions: 0,
                full_game_rollouts_won: 0,
                full_game_rollout_spread_sum: 0.0,
                full_game_rollout_elapsed_ms: 0.0,
                mccfr_iterations: 0,
                mccfr_root_strategy: Vec::new(),
                mccfr_root_entropy: 0.0,
                mccfr_response_visits: 0,
                mccfr_information_sets: 0,
                mccfr_fallback: false,
                ismcts_iterations: 0,
                ismcts_root_visits: Vec::new(),
                ismcts_root_values: Vec::new(),
                ismcts_root_entropy: 0.0,
                ismcts_response_visits: 0,
                ismcts_response_availability: 0,
                ismcts_information_sets: 0,
                ismcts_sampled_rack_worlds: 0,
                ismcts_fallback: false,
                ..Depth2DecisionStats::default()
            },
        ));
    }
    let ranking_started = diagnostic_stage_timing.then(Instant::now);
    let fallback_legal_move = all
        .plays
        .iter()
        .min_by(|a, b| cmp_score_rank(a, b))
        .cloned();
    let rank_support_limit = if symmetric_root_support && transpose_symmetric_board(board) {
        // equity_score_union can return a wider, overlap-dependent set than
        // the configured width. Expand fourfold so the quotient can replace
        // duplicate orbits while preserving the baseline union's actual size.
        candidates.saturating_mul(4)
    } else {
        candidates
    };
    let mut root_ranking_interrupted = false;
    let mut gumbel_pool_ranks = Vec::new();
    let mut gumbel_logits = Vec::new();
    let mut gumbel_selected_roots = Vec::new();
    let mut gumbel_equity_top = None;
    let mut ranked = if let Some(keys) = diagnostic_fixed_root_keys {
        resolve_diagnostic_fixed_roots(&all.plays, keys).map_err(PyValueError::new_err)?
    } else if gumbel_root_policy_improvement {
        if rollout_depth != 2
            || candidates != 12
            || trials != 64
            || cap_ms != 6000.0
            || candidate_pool != "equity_score_union"
            || depth2_allocator != "uniform"
            || depth2_objective != "spread"
            || depth2_transition != "legacy"
            || depth2_inner_eval != "score"
            || posterior_racks.is_some()
        {
            return Err(PyValueError::new_err(
                "gumbel root policy requires the registered EX-266 court",
            ));
        }
        let mut pool = rank_search_candidates(
            board,
            rack_counts,
            all.plays.clone(),
            8,
            "equity_score_union",
        )
        .map_err(PyValueError::new_err)?;
        let fill = rank_search_candidates(board, rack_counts, all.plays.clone(), 16, "equity")
            .map_err(PyValueError::new_err)?;
        let mut seen = pool.iter().map(placement_identity).collect::<HashSet<_>>();
        for play in fill {
            if pool.len() >= 16 {
                break;
            }
            if seen.insert(placement_identity(&play)) {
                pool.push(play);
            }
        }
        pool = take_stable_top(&pool, pool.len(), |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        if pool.len() < candidates {
            return Err(PyValueError::new_err(
                "gumbel root policy needs at least 12 legal candidates",
            ));
        }
        gumbel_equity_top = pool.first().cloned();
        let prior_logits = gumbel_rank_prior(pool.len());
        let (gumbels, next_rng) = standard_gumbels(py, rng_state.bind(py), pool.len())?;
        rng_state = next_rng;
        let logits = prior_logits
            .iter()
            .zip(gumbels)
            .map(|(prior, g)| prior + g)
            .collect::<Vec<_>>();
        let selected = gumbel_select_roots(&logits, candidates);
        gumbel_pool_ranks = (1..=pool.len() as u32).collect();
        gumbel_selected_roots = selected.iter().map(|index| *index as u32 + 1).collect();
        gumbel_logits = selected.iter().map(|index| logits[*index]).collect();
        selected
            .into_iter()
            .map(|index| pool[index].clone())
            .collect()
    } else if include_root_gen_in_cap
        && (candidate_pool == "equity" || candidate_pool == "equity_score_union")
    {
        let (pool, interrupted) = rank_equity_pool_until(
            board,
            rack_counts,
            &all.plays,
            rank_support_limit,
            candidate_pool,
            call_started + Duration::from_secs_f64(cap_ms.max(0.0) / 1000.0),
            cached_equity_rank_keys,
        );
        root_ranking_interrupted = interrupted;
        pool
    } else {
        rank_search_candidates(
            board,
            rack_counts,
            all.plays.clone(),
            rank_support_limit,
            candidate_pool,
        )
            .map_err(PyValueError::new_err)?
    };
    if root_ranking_interrupted {
        if diagnostic_stage_timing {
            if let (Some(score_only), Some(equity_ranked)) =
                (fallback_legal_move.as_ref(), ranked.first())
            {
                LAST_DEPTH2_PARTIAL_ROOT_COMPARISON.with(|comparison| {
                    *comparison.borrow_mut() = Some((score_only.clone(), equity_ranked.clone()));
                });
            }
        }
        record_depth2_cap_crossing(call_started);
        return Ok((
            ranked.first().cloned().or(fallback_legal_move),
            rng_state,
            Depth2DecisionStats {
                root_movegen_ms,
                diagnostic_movegen_ms,
                diagnostic_ranking_ms: ranking_started
                    .map_or(0.0, |started| started.elapsed().as_secs_f64() * 1000.0),
                depth2_cap_hit: true,
                movegen_deadline_interrupted: movegen_deadline_guard.was_interrupted(),
                root_movegen_interrupted,
                effective_cap_ms,
                cap_meter_elapsed_ms: call_started.elapsed().as_secs_f64() * 1000.0,
                candidate_visits: vec![0; ranked.len()],
                ..Depth2DecisionStats::default()
            },
        ));
    }
    if symmetric_root_support && transpose_symmetric_board(board) {
        LAST_SYMMETRIC_ROOT_SUPPORT_BOARD.with(|flag| flag.set(true));
        let before_dedup = ranked.len();
        let baseline_root_count = rank_search_candidates(
            board,
            rack_counts,
            all.plays.clone(),
            candidates,
            candidate_pool,
        )
        .map_err(PyValueError::new_err)?
        .len();
        ranked = deduplicate_symmetric_root_support(board, ranked);
        let after_dedup = ranked.len();
        LAST_SYMMETRIC_ROOT_SUPPORT_ORBITS_REMOVED.with(|count| {
            count.set(before_dedup.saturating_sub(after_dedup) as u32);
        });
        ranked.truncate(baseline_root_count);
    }
    if peg1_iterative_tt || peg1_lmr || peg1_aspiration || peg1_pvs {
        ranked.truncate(candidates);
    }
    if complete_game_rollouts || mccfr_rack_response || ismcts_rack_response {
        ranked.truncate(candidates);
    }
    if clock_policy == "move_stability"
        || clock_policy == "game_time_fixed"
        || clock_policy == "game_time_bank"
    {
        ranked.truncate(candidates);
    }
    if pv_candidate_first {
        reorder_pv_first(&mut ranked, pv_placement_key);
    }
    // Parallel root policies budget exactly candidates × trials. The equity/score
    // union can return more than the requested candidate count, so freeze the
    // shared treatment/control root set before sampling or allocating jobs.
    if parallel_root_policy != "legacy_fixed" {
        ranked.truncate(candidates);
    }
    // EX-229: `equity_score_union` may exceed the requested candidate count.
    // Freeze the PUCT root at 12 actions before priors and visit allocation.
    if depth2_allocator != "uniform"
        && depth2_allocator != "wide_paired_sequential_halving"
    {
        ranked.truncate(candidates);
    }
    let diagnostic_ranking_ms =
        ranking_started.map_or(0.0, |started| started.elapsed().as_secs_f64() * 1000.0);
    if let Some(gap_max) = depth2_equity_gap_max {
        if ranked.len() >= 2 {
            let top_eq = crate::evaluate::equity(board, rack_counts, &ranked[0]);
            let second_eq = crate::evaluate::equity(board, rack_counts, &ranked[1]);
            if top_eq - second_eq > gap_max {
                let (play, new_rng, _, _, _, _, _) = search_choose_legacy(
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
                    None,
                    false,
                    0,
                    None,
                    false,
                    false,
                    false,
                    None,
                    false,
                    false,
                    false,
                    false,
                    false,
                )?;
                return Ok((
                    play,
                    new_rng,
                    Depth2DecisionStats {
                        root_movegen_ms,
                        depth2_cap_hit: false,
                        depth2_trials_full: 0,
                        depth2_trials_fallback_depth1: 0,
                        depth2_equity_gated: true,
                        root_movegen_interrupted,
                        effective_cap_ms,
                        candidate_visits: Vec::new(),
                        candidate_trial_elapsed_ms: Vec::new(),
                        bingo_extension_trials: 0,
                        cross_mask_entries_updated: 0,
                        board_bingo_probabilities: Vec::new(),
                        board_bingo_support_fallbacks: 0,
                        board_bingo_stratum_trials: 0,
                        rave_shared_roots: 0,
                        rave_shared_samples: 0,
                        rave_mean_abs_adjustment: 0.0,
                        parallel_worker_jobs: Vec::new(),
                        antithetic_pair_count: 0,
                        antithetic_pair_covariance: 0.0,
                        antithetic_pair_correlation: 0.0,
                        full_game_rollouts_completed: 0,
                        full_game_rollouts_incomplete: 0,
                        full_game_rollout_decisions: 0,
                        full_game_rollouts_won: 0,
                        full_game_rollout_spread_sum: 0.0,
                        full_game_rollout_elapsed_ms: 0.0,
                        mccfr_iterations: 0,
                        mccfr_root_strategy: Vec::new(),
                        mccfr_root_entropy: 0.0,
                        mccfr_response_visits: 0,
                        mccfr_information_sets: 0,
                        mccfr_fallback: false,
                        ..Depth2DecisionStats::default()
                    },
                ));
            }
        }
    }
    let equity_top = gumbel_equity_top.unwrap_or_else(|| ranked[0].clone());

    if despot {
        let (play, rng, mut stats) = choose_despot_sparse_policy(
            py,
            board,
            rack_counts,
            unseen,
            opponent_rack_size,
            &ranked,
            trials,
            cap_ms,
            reject_sacrifice,
            despot_bound,
            rng_state,
            trie,
        )?;
        stats.root_movegen_ms = root_movegen_ms;
        return Ok((play, rng, stats));
    }

    if depth2_transition == "legal_state" {
        let bingo_patterns = if bingo_stratified {
            trie.bingo_rack_patterns()
        } else {
            BTreeSet::new()
        };
        let (play, rng, mut stats) = choose_legal_state_depth2(
            py,
            board,
            rack_counts,
            unseen,
            opponent_rack_size,
            &ranked,
            trials,
            cap_ms,
            reject_sacrifice,
            endgame_mode,
            consecutive_zeros,
            bingo_stratified,
            &bingo_patterns,
            rng_state,
            trie,
        )?;
        stats.root_movegen_ms = root_movegen_ms;
        return Ok((play, rng, stats));
    }

    let mut afters: Vec<[u8; CELLS]> = Vec::with_capacity(ranked.len());
    for play in &ranked {
        afters.push(apply_placements(board, &play.placements));
    }
    let root_masks_started = DEPTH2_STAGE_PROFILE_ENABLED
        .with(Cell::get)
        .then(Instant::now);
    let after_masks = prepare_depth2_root_masks(
        board,
        &afters,
        &ranked,
        trie,
        INCREMENTAL_CROSS_MASKS_ENABLED.with(Cell::get),
    );
    if let Some(started) = root_masks_started {
        DEPTH2_CROSS_MASK_MS.with(|elapsed| {
            elapsed.set(elapsed.get() + started.elapsed().as_secs_f64() * 1000.0);
        });
    }

    let started = if include_root_gen_in_cap {
        call_started
    } else {
        Instant::now()
    };
    let depth2_movegen_deadline = cooperative_movegen_deadline.then(|| {
        let reserve_ms = (cap_ms.max(0.0) * 0.1).min(15.0);
        started + Duration::from_secs_f64((cap_ms.max(0.0) - reserve_ms) / 1000.0)
    });
    let _depth2_movegen_deadline_guard = MovegenDeadlineGuard::new(depth2_movegen_deadline);
    let mut totals = vec![0.0f64; ranked.len()];
    let mut total_squares = vec![0.0f64; ranked.len()];
    let mut trial_values = vec![Vec::new(); ranked.len() * if imm_backup { 2 } else { 1 }];
    let mut equity_totals = vec![0.0f64; ranked.len()];
    let mut board_bingo_empirical_rates = vec![None; ranked.len()];
    let mut cap_hit = false;
    let mut full_game_rollouts_completed = 0u32;
    let mut full_game_rollouts_incomplete = 0u32;
    let mut full_game_rollout_decisions = 0u32;
    let mut full_game_rollouts_won = 0u32;
    let mut full_game_rollout_spread_sum = 0.0f64;
    let mut full_game_rollout_elapsed_ms = 0.0f64;
    let mut mccfr_choice: Option<usize> = None;
    let mut mccfr_iterations = 0u32;
    let mut mccfr_strategy = Vec::new();
    let mut mccfr_entropy = 0.0f64;
    let mut mccfr_response_visits = 0u64;
    let mut mccfr_information_sets = 0u32;
    let mut mccfr_fallback = false;
    let mut ismcts_choice: Option<usize> = None;
    let mut ismcts_iterations = 0u32;
    let mut ismcts_root_visits = Vec::new();
    let mut ismcts_root_values = Vec::new();
    let mut ismcts_root_entropy = 0.0;
    let mut ismcts_response_visits = 0u64;
    let mut ismcts_response_availability = 0u64;
    let mut ismcts_information_sets = 0u32;
    let mut ismcts_sampled_rack_worlds = 0u32;
    let mut ismcts_fallback = false;
    let mut trials_full = 0u32;
    let mut trials_fallback = 0u32;
    let trace_root_work_ns = std::env::var("MITSAKE_SEARCH_TRACE_ROOT_WORK_NS")
        .map(|value| value == "1")
        .unwrap_or(false)
        && matches!(
            depth2_allocator,
            "parallel_uniform_fixed12" | "parallel_paired_sequential_halving"
        );
    let mut candidate_trial_elapsed_ms = vec![Vec::new(); ranked.len()];
    let mut candidate_trial_elapsed_ns = if trace_root_work_ns {
        vec![Vec::new(); ranked.len()]
    } else {
        Vec::new()
    };
    let mut move_stability_rounds = 0u32;
    let mut move_stability_leader_changes = 0u32;
    let mut move_stability_early_stop = false;
    let mut peg1_preendgame_finalists = 0u32;
    let mut peg1_preendgame_worlds_completed = 0u32;
    let mut peg1_preendgame_nodes = 0u64;
    let mut peg1_preendgame_terminal_leaves = 0u64;
    let mut peg1_preendgame_greedy_leaves = 0u64;
    let mut peg1_preendgame_fallback = false;
    let mut peg1_preendgame_elapsed_ms = 0.0f64;
    let mut peg1_preendgame_refined: Option<Vec<(usize, f64)>> = None;
    let mut peg1_preendgame_stage0_ranks = Vec::new();
    let mut peg1_bstar_expansions = 0u32;
    let mut peg1_bstar_bound_updates = 0u32;
    let mut peg1_bstar_proof_terminations = 0u32;
    let mut peg1_bstar_invalid_intervals = 0u32;
    let mut rng = rng_state;
    let mut bag_scratch = unseen_to_bag(unseen);
    let opponent_pool = expand_unseen_pool(unseen);
    let use_leave_weight = leave_weighted_rack_sample > 0.0 && klv2::is_loaded();
    let trials = if candidate_pool == "equity4_score8_budget96" && !ranked.is_empty() {
        candidates
            .saturating_mul(trials)
            .div_ceil(ranked.len())
            .max(1)
    } else {
        trials
    };
    let capfill_allocator = candidate_pool == "equity4_score8_capfill"
        || candidate_pool == "equity_score_union_capfill";
    let mut trial_alloc = if capfill_allocator {
        vec![1usize; ranked.len()]
    } else if pair_trial_samples {
        vec![trials; ranked.len()]
    } else {
        depth2_trial_allocation(board, rack_counts, &ranked, trials, trial_rebalance_top_k)
    };
    if depth2_allocator == "parallel_uniform_fixed12" && ranked.len() != 12 {
        trial_alloc.fill(0);
    }

    let trial_samples: Vec<(Vec<String>, Vec<String>)> = if pair_trial_samples {
        let mut samples = Vec::with_capacity(trials);
        for _ in 0..trials {
            let (sampled, new_rng) = sample_opponent_for_trial(
                py,
                &opponent_pool,
                opponent_rack_size,
                if use_leave_weight {
                    leave_weighted_rack_sample
                } else {
                    0.0
                },
                posterior_racks,
                rng.bind(py),
            )?;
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
    let mut uniform_union_counts: Vec<usize> = Vec::new();
    let mut uniform_union_selection_valid = true;
    let mut account_pre_trial_deadline_fallbacks = false;
    if depth2_allocator == "uniform" && candidate_pool == "equity_score_union" {
        uniform_union_counts.resize(ranked.len(), 0);
    }
    let mut capfill_counts: Vec<usize> = if capfill_allocator {
        vec![0; ranked.len()]
    } else {
        Vec::new()
    };
    let mut peg1_counts: Vec<usize> = Vec::new();
    let mut stop99_counts: Vec<usize> = Vec::new();
    let mut pure_counts: Vec<usize> = Vec::new();
    let mut puct_counts: Vec<usize> = Vec::new();
    let mut board_bingo_probabilities = Vec::new();
    let mut board_bingo_support_fallbacks = 0u32;
    let mut board_bingo_stratum_trials = 0u32;
    let mut parallel_worker_jobs = Vec::new();
    let mut parallel_root_visits = Vec::new();
    let mut parallel_root_peak_in_flight = 0u32;
    let mut rack_point_cv_samples = 0u32;
    let mut rack_point_cv_raw_variance = 0.0;
    let mut rack_point_cv_adjusted_variance = 0.0;
    let mut rack_point_cv_covariance = 0.0;
    let mut antithetic_pair_values: Vec<Vec<(f64, f64)>> = vec![Vec::new(); ranked.len()];
    // EX-210: one tile left in the bag → enumerate every unseen-copy world
    // (deterministic opponent rack U−t, our refill t) instead of MC sampling.
    let mut peg1_iterative_tt_stage0_candidates = 0u32;
    let mut peg1_iterative_tt_stage0_worlds_per_candidate = 0u32;
    let mut peg1_iterative_tt_probes = 0u64;
    let mut peg1_iterative_tt_hits = 0u64;
    let mut peg1_iterative_tt_cutoffs = 0u64;
    let mut peg1_iterative_tt_cross_world_probes = 0u64;
    let mut peg1_iterative_tt_cross_world_hits = 0u64;
    let mut peg1_iterative_tt_max_completed_depth = 0u8;
    let mut peg1_lmr_reductions = 0u64;
    let mut peg1_lmr_researches = 0u64;
    let mut peg1_aspiration_fail_low = 0u64;
    let mut peg1_aspiration_fail_high = 0u64;
    let mut peg1_aspiration_researches = 0u64;
    let mut peg1_pvs_scouts = 0u64;
    let mut peg1_pvs_researches = 0u64;
    let peg1_active = (peg1_worlds
        || peg1_preendgame
        || peg1_iterative_tt
        || peg1_lmr
        || peg1_aspiration
        || peg1_pvs)
        && bag_count == 1
        && unseen.iter().map(|&(_, c)| c as usize).sum::<usize>() == opponent_rack_size + 1;
    if ismcts_rack_response {
        let result = run_ismcts_rack_response(
            py,
            board,
            rack_counts,
            unseen,
            opponent_rack_size,
            &ranked,
            started,
            cap_ms,
            &mut rng,
            trie,
        )?;
        ismcts_choice = Some(result.selected);
        ismcts_iterations = result.iterations;
        ismcts_root_visits = result.root_visits;
        ismcts_root_values = result.root_values;
        ismcts_root_entropy = result.root_entropy;
        ismcts_response_visits = result.response_visits;
        ismcts_response_availability = result.response_availability;
        ismcts_information_sets = result.information_sets;
        ismcts_sampled_rack_worlds = result.sampled_rack_worlds;
        ismcts_fallback = result.fallback;
        puct_counts = ismcts_root_visits.iter().map(|&n| n as usize).collect();
        trials_full = ismcts_iterations;
        cap_hit = ismcts_iterations < 512;
        pure_counts = vec![1; ranked.len()];
    } else if mccfr_rack_response {
        let (selected, strategy, iterations, response_visits, information_sets, fallback) =
            run_mccfr_rack_response(
                py,
                board,
                rack_counts,
                unseen,
                opponent_rack_size,
                &ranked,
                started,
                cap_ms,
                &mut rng,
                trie,
            )?;
        mccfr_choice = Some(selected);
        mccfr_iterations = iterations;
        mccfr_strategy = strategy;
        mccfr_entropy = mccfr_strategy
            .iter()
            .filter(|p| **p > 0.0)
            .map(|p| -p * p.ln())
            .sum();
        mccfr_response_visits = response_visits;
        mccfr_information_sets = information_sets;
        mccfr_fallback = fallback;
        trials_full = iterations;
        cap_hit = iterations < 512;
        pure_counts = vec![1; ranked.len()];
    } else if complete_game_rollouts {
        let mut counts = vec![0usize; ranked.len()];
        'rounds: for _ in 0..trials {
            for (cand_index, play) in ranked.iter().enumerate() {
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    break 'rounds;
                }
                let rollout_started = Instant::now();
                let (sampled, next_rng) = sample_opponent_from_pool(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    rng.bind(py),
                )?;
                rng = next_rng;
                let (value, next_rng) = full_game_rollout_value(
                    py,
                    board,
                    rack_counts,
                    unseen,
                    &sampled,
                    play,
                    initial_spread,
                    endgame_mode,
                    consecutive_zeros,
                    started,
                    cap_ms,
                    rng.clone_ref(py),
                    trie,
                )?;
                rng = next_rng;
                full_game_rollout_decisions += 1;
                full_game_rollout_elapsed_ms += rollout_started.elapsed().as_secs_f64() * 1000.0;
                if let Some(value) = value {
                    totals[cand_index] += value;
                    total_squares[cand_index] += value * value;
                    counts[cand_index] += 1;
                    full_game_rollouts_completed += 1;
                    full_game_rollout_spread_sum += value;
                    if value > 0.0 {
                        full_game_rollouts_won += 1;
                    }
                } else {
                    full_game_rollouts_incomplete += 1;
                    cap_hit = true;
                    break 'rounds;
                }
            }
        }
        // Do not select from a biased subset when some roots were never
        // completed. The shared final chooser then falls back to equity_top.
        if counts.iter().all(|&count| count > 0) {
            pure_counts = counts.into_iter().collect();
        } else {
            totals.fill(0.0);
            pure_counts = vec![0; ranked.len()];
        }
    } else if depth2_allocator == "puct_root" {
        let priors = puct_priors(
            &ranked
                .iter()
                .map(|p| equity(board, rack_counts, p))
                .collect::<Vec<_>>(),
        );
        let mut counts = vec![0usize; ranked.len()];
        let budget = (ranked.len() * trials).min(96);
        for cand_index in 0..ranked.len() {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break;
            }
            let (sampled, new_rng) =
                sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            evaluate_depth2_candidate_trial(
                py,
                &mut rng,
                &mut cap_hit,
                &mut trials_full,
                &mut trials_fallback,
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
                started,
                cap_ms,
                cand_index,
                &ranked[cand_index],
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                false,
                false,
                0,
                rollout_depth,
                0,
                10.0,
                false,
                opponent_rack_size,
                trie,
                match_margin_bias,
                false,
                initial_spread,
                tiles_unseen,
                &mut equity_totals,
            )?;
            counts[cand_index] += 1;
        }
        while counts.iter().sum::<usize>() < budget && !cap_reached(started, cap_ms) {
            let cand_index = puct_next(&priors, &totals, &counts);
            let (sampled, new_rng) =
                sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            evaluate_depth2_candidate_trial(
                py,
                &mut rng,
                &mut cap_hit,
                &mut trials_full,
                &mut trials_fallback,
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
                started,
                cap_ms,
                cand_index,
                &ranked[cand_index],
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                false,
                false,
                0,
                rollout_depth,
                0,
                10.0,
                false,
                opponent_rack_size,
                trie,
                match_margin_bias,
                false,
                initial_spread,
                tiles_unseen,
                &mut equity_totals,
            )?;
            counts[cand_index] += 1;
        }
        if counts.iter().sum::<usize>() < budget {
            cap_hit = true;
        }
        puct_counts = counts;
        debug_assert!(puct_counts.iter().sum::<usize>() <= 96);
    } else if depth2_allocator == "ucbv_root" || depth2_allocator == "uniform_total" {
        let mut counts = vec![0usize; ranked.len()];
        let budget = trials;
        for completed in 0..budget {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break;
            }
            let cand_index = if depth2_allocator == "ucbv_root" {
                if completed < ranked.len() * 2 {
                    completed / 2
                } else {
                    ucbv_next(&trial_values[..ranked.len()], budget)
                }
            } else {
                uniform_total_next(&counts)
            };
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
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
                started,
                cap_ms,
                cand_index,
                &ranked[cand_index],
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                inner_select_equity,
                inner_charge_opp,
                counter_search_mode,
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
        if counts.iter().sum::<usize>() < budget {
            cap_hit = true;
        }
        puct_counts = counts;
        debug_assert!(puct_counts.iter().sum::<usize>() <= budget);
    } else if depth2_allocator == "progressive_widening" {
        let all_equities = ranked
            .iter()
            .map(|p| equity(board, rack_counts, p))
            .collect::<Vec<_>>();
        let mut counts = vec![0usize; ranked.len()];
        let budget = (ranked.len() * trials).min(96);
        let mut active_roots = progressive_widening_active_roots(0, ranked.len());
        for cand_index in 0..active_roots {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break;
            }
            let (sampled, new_rng) =
                sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            evaluate_depth2_candidate_trial(
                py,
                &mut rng,
                &mut cap_hit,
                &mut trials_full,
                &mut trials_fallback,
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
                started,
                cap_ms,
                cand_index,
                &ranked[cand_index],
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                false,
                false,
                0,
                rollout_depth,
                0,
                10.0,
                false,
                opponent_rack_size,
                trie,
                match_margin_bias,
                false,
                initial_spread,
                tiles_unseen,
                &mut equity_totals,
            )?;
            counts[cand_index] += 1;
        }
        let mut next_widening_trial = 8usize;
        while counts.iter().sum::<usize>() < budget && !cap_reached(started, cap_ms) {
            let total = counts.iter().sum::<usize>();
            let cand_index = if active_roots < ranked.len() && total >= next_widening_trial {
                let next = active_roots;
                active_roots += 1;
                next_widening_trial += 8;
                next
            } else {
                let active_priors = puct_priors(&all_equities[..active_roots]);
                puct_next(
                    &active_priors,
                    &totals[..active_roots],
                    &counts[..active_roots],
                )
            };
            let (sampled, new_rng) =
                sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?;
            rng = new_rng;
            evaluate_depth2_candidate_trial(
                py,
                &mut rng,
                &mut cap_hit,
                &mut trials_full,
                &mut trials_fallback,
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
                started,
                cap_ms,
                cand_index,
                &ranked[cand_index],
                &sampled,
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                false,
                false,
                0,
                rollout_depth,
                0,
                10.0,
                false,
                opponent_rack_size,
                trie,
                match_margin_bias,
                false,
                initial_spread,
                tiles_unseen,
                &mut equity_totals,
            )?;
            counts[cand_index] += 1;
        }
        if counts.iter().sum::<usize>() < budget {
            cap_hit = true;
        }
        puct_counts = counts;
        debug_assert!(puct_counts.iter().sum::<usize>() <= 96);
    } else if (peg1_iterative_tt || peg1_lmr || peg1_aspiration || peg1_pvs) && peg1_active {
        let pool = expand_unseen_pool(unseen);
        let mut stage0_world_indices = Vec::new();
        let mut seen_tokens = BTreeSet::new();
        for (index, token) in pool.iter().enumerate() {
            if seen_tokens.insert(token.clone()) {
                stage0_world_indices.push(index);
                if stage0_world_indices.len() == 2 {
                    break;
                }
            }
        }
        for index in 0..pool.len() {
            if stage0_world_indices.len() >= 2 {
                break;
            }
            if !stage0_world_indices.contains(&index) {
                stage0_world_indices.push(index);
            }
        }
        let stage0_deadline = started + Duration::from_millis(1500);
        let mut counts = vec![0usize; ranked.len()];
        let mut stage0_incomplete = false;
        'screen: for draw_index in stage0_world_indices {
            let mut world = pool.clone();
            world.remove(draw_index);
            for (cand_index, play) in ranked.iter().enumerate() {
                if Instant::now() >= stage0_deadline {
                    stage0_incomplete = true;
                    break 'screen;
                }
                let mut stage0_cap_hit = false;
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut stage0_cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
                    started,
                    1500.0,
                    cand_index,
                    play,
                    &world,
                    &afters,
                    &after_masks,
                    rack_counts,
                    unseen,
                    &mut bag_scratch,
                    bag_count,
                    false,
                    false,
                    0,
                    rollout_depth,
                    0,
                    10.0,
                    false,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    false,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
                if stage0_cap_hit {
                    stage0_incomplete = true;
                    break 'screen;
                }
                counts[cand_index] += 1;
            }
        }
        if !stage0_incomplete && counts.iter().all(|&count| count == 2) {
            peg1_iterative_tt_stage0_candidates = ranked.len() as u32;
            peg1_iterative_tt_stage0_worlds_per_candidate = 2;
            peg1_counts = counts;
        } else {
            peg1_preendgame_fallback = true;
            peg1_counts = vec![0; ranked.len()];
        }
    } else if peg1_active {
        let pool = expand_unseen_pool(unseen);
        let mut counts = vec![0usize; ranked.len()];
        'worlds: for i in 0..pool.len() {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break;
            }
            let mut world = pool.clone();
            world.remove(i);
            for (cand_index, play) in ranked.iter().enumerate() {
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    break 'worlds;
                }
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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
        peg1_counts = counts;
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
                &mut candidate_trial_elapsed_ms,
                &mut totals,
                &mut total_squares,
                &mut trial_values,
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
                counter_search_mode,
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
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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
    } else if depth2_allocator == "serial_top_two_ids_gk16" {
        let leave_bound = bai::heuristic_leave_abs_bound().max(klv2::leave_abs_bound());
        let spread_bound = bai::spread_abs_bound(leave_bound);
        let sample_limit = ranked.len().saturating_mul(trials);
        let mut arms: Vec<bai::ArmStats> = (0..ranked.len()).map(|_| bai::ArmStats::new()).collect();
        let mut counts = vec![0usize; ranked.len()];
        let mut worlds: Vec<(Vec<String>, Vec<String>)> = Vec::new();
        let mut scheduled = 0u32;
        let mut folded = 0u32;
        let mut bai_fallback = 0u32;
        let mut stop_code: u8 = 2;
        let mut continue_alloc = !ranked.is_empty();
        let mut schedule = Vec::new();
        for ordinal in 0..bai::SAMPLE_MINIMUM {
            for arm_index in 0..ranked.len() {
                schedule.push((arm_index, ordinal));
            }
        }
        let mut schedule_index = 0usize;
        while continue_alloc {
            if schedule_index >= schedule.len() {
                if (folded as usize) >= sample_limit {
                    stop_code = 2;
                    break;
                }
                if bai::gk16_stop(&arms, bai::astar_index(&arms), bai::GK16_DELTA) {
                    stop_code = 1;
                    break;
                }
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    stop_code = 3;
                    break;
                }
                let astar = bai::astar_index(&arms);
                let challenger = bai::challenger_index(&arms, astar);
                let share = if astar == challenger {
                    1.0
                } else {
                    bai::ids_astar_share(&arms[astar], &arms[challenger])
                };
                let remaining = sample_limit - folded as usize;
                let n = bai::ROUND_SIZE.min(remaining);
                if n == 0 {
                    stop_code = 2;
                    break;
                }
                let round = bai::schedule_top_two_round(astar, challenger, share, n);
                for arm_index in round {
                    let ordinal = counts[arm_index]
                        + schedule
                            .iter()
                            .skip(schedule_index)
                            .filter(|(index, _)| *index == arm_index)
                            .count();
                    schedule.push((arm_index, ordinal));
                }
            }
            let (arm_index, ordinal) = schedule[schedule_index];
            schedule_index += 1;
            scheduled = schedule.len() as u32;
            if folded as usize >= sample_limit {
                stop_code = 2;
                continue_alloc = false;
                break;
            }
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                stop_code = 3;
                continue_alloc = false;
                break;
            }
            bai_ensure_ordinal_world(
                py,
                &mut worlds,
                ordinal,
                &opponent_pool,
                opponent_rack_size,
                unseen,
                posterior_racks,
                &mut rng,
            )?;
            let (sampled, draw_order) = worlds[ordinal].clone();
            let outcome = complete_depth2_trial_or_none(
                py,
                &mut rng,
                started,
                cap_ms,
                arm_index,
                &ranked[arm_index],
                &sampled,
                Some(&draw_order),
                &afters,
                &after_masks,
                rack_counts,
                unseen,
                &mut bag_scratch,
                bag_count,
                inner_select_equity,
                inner_charge_opp,
                counter_search_mode,
                rollout_depth,
                reply_topk,
                reply_tau,
                reply_score_uniform,
                trie,
            )?;
            let sample = match outcome {
                Depth2TrialFold::Value(value) => bai::SampleOutcome::Complete(value),
                Depth2TrialFold::Incomplete => bai::SampleOutcome::Incomplete,
                Depth2TrialFold::Error => bai::SampleOutcome::Error,
            };
            match bai::apply_sample_outcome(&mut arms[arm_index], spread_bound, sample) {
                Ok(bai::FoldResult::Folded { spread: value }) => {
                    totals[arm_index] += value;
                    counts[arm_index] += 1;
                    folded += 1;
                    trials_full += 1;
                }
                Ok(bai::FoldResult::StopDeadline) => {
                    bai_fallback += 1;
                    cap_hit = true;
                    stop_code = 3;
                    continue_alloc = false;
                    break;
                }
                Ok(bai::FoldResult::StopTrialError) => {
                    stop_code = 4;
                    continue_alloc = false;
                    break;
                }
                Err(message) => return Err(PyValueError::new_err(message)),
            }
            if schedule_index >= schedule.len()
                && bai::gk16_stop(&arms, bai::astar_index(&arms), bai::GK16_DELTA)
            {
                stop_code = 1;
                continue_alloc = false;
            }
        }
        if continue_alloc && stop_code != 1 && stop_code != 4 {
            stop_code = if cap_reached(started, cap_ms) { 3 } else { 2 };
        }
        // Completed GK16 (1) or trial_error (4) must not become cap_hit just
        // because the clock elapsed after the last completed trial.
        let (final_stop, final_cap) =
            bai::apply_post_loop_clock(stop_code, cap_hit, cap_reached(started, cap_ms));
        stop_code = final_stop;
        cap_hit = final_cap;
        sh_counts = counts;
        set_last_depth2_bai_telemetry(scheduled, folded, trials_full, bai_fallback, stop_code);
    } else if sequential_halving
        || depth2_allocator == "paired_sequential_halving"
        || depth2_allocator == "wide_paired_sequential_halving"
    {
        // Legacy EX-209 keeps fixed rounds; the M-378 allocator splits the
        // exact k×trials budget evenly across the elimination stages.
        let equal_budget = depth2_allocator == "paired_sequential_halving";
        let wide_schedule = if depth2_allocator == "wide_paired_sequential_halving" {
            Some(
                balanced_equal_budget_halving_schedule(ranked.len(), trials)
                    .expect("validated wide paired-halving schedule"),
            )
        } else {
            None
        };
        let mut stage_index = 0usize;
        let legacy_round_trials = (trials / 2).max(2);
        let mut survivors: Vec<usize> = (0..ranked.len()).collect();
        let mut counts: Vec<usize> = vec![0usize; ranked.len()];
        loop {
            if survivors.len() <= 1 || cap_reached(started, cap_ms) {
                if survivors.len() > 1 {
                    cap_hit = true;
                }
                break;
            }
            let round_trials = if equal_budget {
                equal_budget_halving_rounds(ranked.len(), trials, survivors.len())
                    .expect("validated equal-budget sequential-halving schedule")
            } else if let Some(schedule) = wide_schedule.as_ref() {
                *schedule
                    .get(stage_index)
                    .expect("wide paired-halving stage schedule")
            } else {
                legacy_round_trials
            };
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
                        &mut candidate_trial_elapsed_ms,
                        &mut totals,
                        &mut total_squares,
                        &mut trial_values,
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
                        counter_search_mode,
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
            stage_index += 1;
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
                    counter_search_mode,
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
        'paired_worlds: for (sampled, draw_order) in &trial_samples {
            if cap_reached(started, cap_ms) {
                cap_hit = true;
                break 'paired_worlds;
            }
            for (cand_index, play) in ranked.iter().enumerate() {
                evaluate_depth2_candidate_trial_world(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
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
                    counter_search_mode,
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
                // Paired worlds allocate one observation to every root in
                // each admitted world. Keep the uniform-union selector and
                // diagnostics in sync with the totals accumulated above.
                if !uniform_union_counts.is_empty() {
                    uniform_union_counts[cand_index] += 1;
                    if cap_hit {
                        // A capped candidate may have received a depth-1
                        // fallback estimate. Preserve work telemetry, but
                        // don't rank an incomplete paired round.
                        uniform_union_selection_valid = false;
                    }
                }
            }
            // Finish every root on the admitted world so all candidates keep
            // equal sample counts, then stop before another post-cap world.
            if cap_hit || cap_reached(started, cap_ms) {
                cap_hit = true;
                break 'paired_worlds;
            }
        }
    } else if board_bingo_stratified && parallel_rollouts && opponent_rack_size == 7 {
        let mut jobs = Vec::new();
        let mut probabilities = vec![0.0f64; ranked.len()];
        let mut bingo_sums = vec![0.0f64; ranked.len()];
        let mut other_sums = vec![0.0f64; ranked.len()];
        let mut bingo_equity_sums = vec![0.0f64; ranked.len()];
        let mut other_equity_sums = vec![0.0f64; ranked.len()];
        let mut bingo_counts = vec![0usize; ranked.len()];
        let mut other_counts = vec![0usize; ranked.len()];
        for (cand_index, _) in ranked.iter().enumerate() {
            let patterns = if cap_reached(started, cap_ms) {
                board_bingo_support_fallbacks += 1;
                BTreeSet::new()
            } else {
                board_bingo_rack_patterns(&afters[cand_index], &after_masks[cand_index], trie)
            };
            let (weighted, bingo_mass, total_mass) = bingo_pattern_weights(unseen, &patterns);
            let probability = if total_mass > 0 {
                (bingo_mass as f64 / total_mass as f64).clamp(0.0, 1.0)
            } else {
                0.0
            };
            probabilities[cand_index] = probability;
            board_bingo_probabilities.push(probability);
            let both_strata = bingo_mass > 0 && bingo_mass < total_mass;
            if !both_strata {
                board_bingo_support_fallbacks += 1;
            }
            let weighted_values: Vec<f64> = weighted.iter().map(|(_, mass)| *mass as f64).collect();
            let complement_weighted = if both_strata {
                non_bingo_pattern_weights(unseen, &patterns)
            } else {
                Vec::new()
            };
            let complement_values: Vec<f64> = complement_weighted
                .iter()
                .map(|(_, mass)| *mass as f64)
                .collect();
            let allocation = trial_alloc[cand_index];
            for trial in 0..allocation {
                let bingo_draw = board_bingo_trial_is_bingo(trial, bingo_mass, total_mass);
                let (sampled, next_rng) = if both_strata || bingo_draw {
                    sample_bingo_stratum(
                        py,
                        &opponent_pool,
                        opponent_rack_size,
                        &weighted,
                        &weighted_values,
                        &complement_weighted,
                        &complement_values,
                        &patterns,
                        bingo_draw,
                        rng.bind(py),
                    )?
                } else {
                    sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?
                };
                rng = next_rng;
                let mut residual = unseen_to_bag(unseen);
                let mut draw_order = Vec::new();
                if subtract_keys_bag(&mut residual, &sampled) {
                    draw_order = expand_bag_pool(&residual);
                    rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;
                }
                jobs.push(ParallelTrialJob {
                    candidate_index: cand_index,
                    candidate_trial_index: trial,
                    sampled,
                    draw_order,
                    bingo_stratum: Some(bingo_draw),
                });
            }
        }
        let (results, worker_jobs, _) = run_parallel_legacy_jobs(
            &jobs,
            &ranked,
            &afters,
            &after_masks,
            rack_counts,
            unseen,
            bag_count,
            rollout_depth,
            trie,
            started,
            cap_ms,
            4,
            false,
            false,
        );
        parallel_worker_jobs = worker_jobs;
        for (job_index, job) in jobs.iter().enumerate() {
            let value = results.get(job_index).and_then(|(_, value)| *value);
            let (value, used_fallback) = parallel_value_or_fallback(value, || {
                legacy_trial_value(
                    &afters[job.candidate_index],
                    &ranked[job.candidate_index],
                    rack_counts,
                    &job.sampled,
                    &after_masks[job.candidate_index],
                    trie,
                )
            });
            if used_fallback {
                cap_hit = true;
                trials_fallback += 1;
            } else {
                trials_full += 1;
            }
            let value = value + match_margin_bias;
            let cand_index = job.candidate_index;
            let equity_before = equity_totals[cand_index];
            let both_strata = probabilities[cand_index] > 0.0 && probabilities[cand_index] < 1.0;
            if both_strata {
                board_bingo_stratum_trials += 1;
            } else if job.bingo_stratum == Some(true) {
                board_bingo_stratum_trials += 1;
            }
            if job.bingo_stratum == Some(true) {
                bingo_sums[cand_index] += value;
                bingo_counts[cand_index] += 1;
            } else {
                other_sums[cand_index] += value;
                other_counts[cand_index] += 1;
            }
            accumulate_trial(
                &mut totals,
                &mut total_squares,
                &mut equity_totals,
                cand_index,
                value,
                false,
                initial_spread,
                tiles_unseen,
            );
            let equity_value = equity_totals[cand_index] - equity_before;
            if job.bingo_stratum == Some(true) {
                bingo_equity_sums[cand_index] += equity_value;
            } else {
                other_equity_sums[cand_index] += equity_value;
            }
        }
        for cand_index in 0..ranked.len() {
            let probability = probabilities[cand_index];
            let weighted_value = if probability > 0.0
                && probability < 1.0
                && bingo_counts[cand_index] > 0
                && other_counts[cand_index] > 0
            {
                probability * (bingo_sums[cand_index] / bingo_counts[cand_index] as f64)
                    + (1.0 - probability)
                        * (other_sums[cand_index] / other_counts[cand_index] as f64)
            } else if probability >= 1.0 && bingo_counts[cand_index] > 0 {
                bingo_sums[cand_index] / bingo_counts[cand_index] as f64
            } else if other_counts[cand_index] > 0 {
                other_sums[cand_index] / other_counts[cand_index] as f64
            } else {
                0.0
            };
            let weighted_equity = if probability > 0.0
                && probability < 1.0
                && bingo_counts[cand_index] > 0
                && other_counts[cand_index] > 0
            {
                probability * (bingo_equity_sums[cand_index] / bingo_counts[cand_index] as f64)
                    + (1.0 - probability)
                        * (other_equity_sums[cand_index] / other_counts[cand_index] as f64)
            } else if probability >= 1.0 && bingo_counts[cand_index] > 0 {
                bingo_equity_sums[cand_index] / bingo_counts[cand_index] as f64
            } else if other_counts[cand_index] > 0 {
                other_equity_sums[cand_index] / other_counts[cand_index] as f64
            } else {
                0.0
            };
            totals[cand_index] = weighted_value * trial_alloc[cand_index] as f64;
            equity_totals[cand_index] = weighted_equity * trial_alloc[cand_index] as f64;
        }
    } else if board_bingo_stratified && opponent_rack_size == 7 {
        debug_assert!(trials >= 8 && trials % 2 == 0);
        for (cand_index, play) in ranked.iter().enumerate() {
            let patterns = if cap_reached(started, cap_ms) {
                board_bingo_support_fallbacks += 1;
                BTreeSet::new()
            } else {
                board_bingo_rack_patterns(&afters[cand_index], &after_masks[cand_index], trie)
            };
            let (weighted, bingo_mass, total_mass) = bingo_pattern_weights(unseen, &patterns);
            let probability = if total_mass > 0 {
                (bingo_mass as f64 / total_mass as f64).clamp(0.0, 1.0)
            } else {
                0.0
            };
            board_bingo_probabilities.push(probability);
            let both_strata = bingo_mass > 0 && bingo_mass < total_mass;
            if !both_strata {
                board_bingo_support_fallbacks += 1;
            }
            let weighted_values: Vec<f64> = weighted.iter().map(|(_, mass)| *mass as f64).collect();
            let complement_weighted =
                if both_strata && (total_mass - bingo_mass).saturating_mul(20) < total_mass {
                    non_bingo_pattern_weights(unseen, &patterns)
                } else {
                    Vec::new()
                };
            let complement_values: Vec<f64> = complement_weighted
                .iter()
                .map(|(_, mass)| *mass as f64)
                .collect();
            let mut bingo_total = 0.0;
            let mut other_total = 0.0;
            let mut bingo_equity = 0.0;
            let mut other_equity = 0.0;
            let mut bingo_wdl = 0.0;
            let mut other_wdl = 0.0;
            let mut completed_bingo = 0usize;
            let mut completed_other = 0usize;
            let mut raw_total = 0.0;
            let mut raw_equity = 0.0;
            for trial in 0..trials {
                let bingo_draw = board_bingo_trial_is_bingo(trial, bingo_mass, total_mass);
                let (sampled, new_rng) = if both_strata || bingo_draw {
                    sample_bingo_stratum(
                        py,
                        &opponent_pool,
                        opponent_rack_size,
                        &weighted,
                        &weighted_values,
                        &complement_weighted,
                        &complement_values,
                        &patterns,
                        bingo_draw,
                        rng.bind(py),
                    )?
                } else {
                    sample_opponent_from_pool(py, &opponent_pool, opponent_rack_size, rng.bind(py))?
                };
                rng = new_rng;
                let before_value = totals[cand_index];
                let before_equity = equity_totals[cand_index];
                evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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
                let value = totals[cand_index] - before_value;
                let eq = equity_totals[cand_index] - before_equity;
                raw_total += value;
                raw_equity += eq;
                if both_strata {
                    board_bingo_stratum_trials += 1;
                    if bingo_draw {
                        bingo_total += value;
                        bingo_equity += eq;
                        bingo_wdl += empirical_outcome(initial_spread + value);
                        completed_bingo += 1;
                    } else {
                        other_total += value;
                        other_equity += eq;
                        other_wdl += empirical_outcome(initial_spread + value);
                        completed_other += 1;
                    }
                } else if bingo_draw {
                    board_bingo_stratum_trials += 1;
                    bingo_total += value;
                    bingo_equity += eq;
                    bingo_wdl += empirical_outcome(initial_spread + value);
                    completed_bingo += 1;
                } else {
                    other_total += value;
                    other_equity += eq;
                    other_wdl += empirical_outcome(initial_spread + value);
                    completed_other += 1;
                }
            }
            let weighted_value = if both_strata && completed_bingo > 0 && completed_other > 0 {
                probability * (bingo_total / completed_bingo as f64)
                    + (1.0 - probability) * (other_total / completed_other as f64)
            } else if bingo_mass == total_mass && completed_bingo > 0 {
                bingo_total / completed_bingo as f64
            } else if raw_total != 0.0 {
                raw_total / trials as f64
            } else {
                0.0
            };
            let weighted_eq = if both_strata && completed_bingo > 0 && completed_other > 0 {
                probability * (bingo_equity / completed_bingo as f64)
                    + (1.0 - probability) * (other_equity / completed_other as f64)
            } else if bingo_mass == total_mass && completed_bingo > 0 {
                bingo_equity / completed_bingo as f64
            } else if raw_equity != 0.0 {
                raw_equity / trials as f64
            } else {
                0.0
            };
            if empirical_win_prob {
                board_bingo_empirical_rates[cand_index] = post_stratified_win_rate(
                    probability,
                    bingo_wdl,
                    completed_bingo,
                    other_wdl,
                    completed_other,
                );
            }
            totals[cand_index] = weighted_value * trials as f64;
            equity_totals[cand_index] = weighted_eq * trials as f64;
        }
    } else if parallel_rollouts && depth2_allocator == "parallel_paired_sequential_halving" {
        let available_workers = thread::available_parallelism()
            .map(|count| count.get())
            .unwrap_or(1);
        let requested_workers = std::env::var("MITSAKE_SEARCH_PARALLEL_WORKERS")
            .ok()
            .and_then(|value| value.parse::<usize>().ok())
            .unwrap_or(4)
            .max(1);
        let worker_count = requested_workers.min(available_workers);
        parallel_worker_jobs = vec![0u32; worker_count];
        sh_counts = vec![0usize; ranked.len()];
        parallel_root_visits = vec![0u32; ranked.len()];

        // M758 uses the registered fixed 12-root court. Each stage samples a
        // shared rack and residual draw order, then evaluates every active
        // root against those same worlds in parallel. The exact-budget plan
        // is the existing M378 schedule; cap fallbacks preserve the current
        // serial allocator's behavior and are included in root means.
        if ranked.len() == 12 {
            let persistent_worker_reuse = std::env::var("MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS")
                .map(|value| value == "1")
                .unwrap_or(false);
            if persistent_worker_reuse {
                thread::scope(|scope| -> PyResult<()> {
                    let pool = PersistentLegacyWorkers::new(
                        scope,
                        worker_count,
                        &ranked,
                        &afters,
                        &after_masks,
                        rack_counts,
                        unseen,
                        bag_count,
                        trie,
                        started,
                        cap_ms,
                        trace_root_work_ns,
                    );
                    let mut survivors: Vec<usize> = (0..ranked.len()).collect();
                    let mut counts = vec![0usize; ranked.len()];
                    while survivors.len() > 1 {
                        let round_trials =
                            equal_budget_halving_rounds(ranked.len(), trials, survivors.len())
                                .expect("validated persistent paired-halving schedule");
                        let mut jobs = Vec::with_capacity(round_trials * survivors.len());
                        for world_index in 0..round_trials {
                            let (sampled, next_rng) = sample_opponent_from_pool(
                                py,
                                &opponent_pool,
                                opponent_rack_size,
                                rng.bind(py),
                            )?;
                            rng = next_rng;
                            let mut residual = unseen_to_bag(unseen);
                            let mut draw_order = Vec::new();
                            if subtract_keys_bag(&mut residual, &sampled) {
                                draw_order = expand_bag_pool(&residual);
                                rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;
                            }
                            for &cand_index in &survivors {
                                jobs.push(ParallelTrialJob {
                                    candidate_index: cand_index,
                                    candidate_trial_index: counts[cand_index] + world_index,
                                    sampled: sampled.clone(),
                                    draw_order: draw_order.clone(),
                                    bingo_stratum: None,
                                });
                            }
                        }

                        let round_job_count = jobs.len();
                        let outcomes = pool.run_jobs(jobs);
                        parallel_root_peak_in_flight = parallel_root_peak_in_flight
                            .max(worker_count.min(round_job_count) as u32);
                        for (_, job, raw_value, elapsed_ns, worker) in outcomes {
                            let value = if let Some(value) = raw_value {
                                trials_full += 1;
                                parallel_worker_jobs[worker] += 1;
                                if trace_root_work_ns {
                                    candidate_trial_elapsed_ns[job.candidate_index]
                                        .push(elapsed_ns);
                                }
                                value + match_margin_bias
                            } else {
                                cap_hit = true;
                                trials_fallback += 1;
                                legacy_trial_value(
                                    &afters[job.candidate_index],
                                    &ranked[job.candidate_index],
                                    rack_counts,
                                    &job.sampled,
                                    &after_masks[job.candidate_index],
                                    trie,
                                ) + match_margin_bias
                            };
                            accumulate_trial(
                                &mut totals,
                                &mut total_squares,
                                &mut equity_totals,
                                job.candidate_index,
                                value,
                                false,
                                initial_spread,
                                tiles_unseen,
                            );
                            counts[job.candidate_index] += 1;
                        }
                        survivors.sort_by(|&a, &b| {
                            let mean_a = totals[a] / counts[a].max(1) as f64;
                            let mean_b = totals[b] / counts[b].max(1) as f64;
                            mean_b
                                .partial_cmp(&mean_a)
                                .unwrap_or(std::cmp::Ordering::Equal)
                        });
                        survivors.truncate((survivors.len() + 1) / 2);
                    }
                    parallel_root_visits = counts.iter().map(|&count| count as u32).collect();
                    sh_counts = counts;
                    Ok(())
                })?;
            } else {
                let mut survivors: Vec<usize> = (0..ranked.len()).collect();
                let mut counts = vec![0usize; ranked.len()];
                while survivors.len() > 1 {
                    let round_trials =
                        equal_budget_halving_rounds(ranked.len(), trials, survivors.len())
                            .expect("validated parallel paired-halving schedule");
                    let mut jobs = Vec::with_capacity(round_trials * survivors.len());
                    for world_index in 0..round_trials {
                        let (sampled, next_rng) = sample_opponent_from_pool(
                            py,
                            &opponent_pool,
                            opponent_rack_size,
                            rng.bind(py),
                        )?;
                        rng = next_rng;
                        let mut residual = unseen_to_bag(unseen);
                        let mut draw_order = Vec::new();
                        if subtract_keys_bag(&mut residual, &sampled) {
                            draw_order = expand_bag_pool(&residual);
                            rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;
                        }
                        for &cand_index in &survivors {
                            jobs.push(ParallelTrialJob {
                                candidate_index: cand_index,
                                candidate_trial_index: counts[cand_index] + world_index,
                                sampled: sampled.clone(),
                                draw_order: draw_order.clone(),
                                bingo_stratum: None,
                            });
                        }
                    }

                    let (results, worker_jobs, elapsed_by_job) = run_parallel_legacy_jobs(
                        &jobs,
                        &ranked,
                        &afters,
                        &after_masks,
                        rack_counts,
                        unseen,
                        bag_count,
                        rollout_depth,
                        trie,
                        started,
                        cap_ms,
                        worker_count,
                        trace_root_work_ns,
                        false,
                    );
                    for (worker, completed) in worker_jobs.into_iter().enumerate() {
                        parallel_worker_jobs[worker] += completed;
                    }
                    parallel_root_peak_in_flight =
                        parallel_root_peak_in_flight.max(worker_count.min(jobs.len()) as u32);

                    for (job_index, raw_value) in results {
                        let job = &jobs[job_index];
                        let value = if let Some(value) = raw_value {
                            trials_full += 1;
                            if trace_root_work_ns {
                                candidate_trial_elapsed_ns[job.candidate_index]
                                    .push(elapsed_by_job[job_index]);
                            }
                            value + match_margin_bias
                        } else {
                            cap_hit = true;
                            trials_fallback += 1;
                            legacy_trial_value(
                                &afters[job.candidate_index],
                                &ranked[job.candidate_index],
                                rack_counts,
                                &job.sampled,
                                &after_masks[job.candidate_index],
                                trie,
                            ) + match_margin_bias
                        };
                        accumulate_trial(
                            &mut totals,
                            &mut total_squares,
                            &mut equity_totals,
                            job.candidate_index,
                            value,
                            false,
                            initial_spread,
                            tiles_unseen,
                        );
                        counts[job.candidate_index] += 1;
                    }

                    survivors.sort_by(|&a, &b| {
                        let mean_a = totals[a] / counts[a].max(1) as f64;
                        let mean_b = totals[b] / counts[b].max(1) as f64;
                        mean_b
                            .partial_cmp(&mean_a)
                            .unwrap_or(std::cmp::Ordering::Equal)
                    });
                    survivors.truncate((survivors.len() + 1) / 2);
                }
                parallel_root_visits = counts.iter().map(|&count| count as u32).collect();
                sh_counts = counts;
            }
        }
    } else if parallel_rollouts {
        // Pre-sample independent opponent racks and residual draw orders while
        // the caller owns the Python RNG. Workers then execute pure Rust trial
        // jobs in parallel without crossing the GIL.
        let mut jobs = Vec::new();
        for (cand_index, &allocation) in trial_alloc.iter().enumerate() {
            let pool_size = if parallel_root_policy == "legacy_fixed" {
                allocation
            } else {
                allocation * 2
            };
            for candidate_trial_index in 0..pool_size {
                let (sampled, next_rng) = sample_opponent_from_pool(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    rng.bind(py),
                )?;
                rng = next_rng;
                let mut residual = unseen_to_bag(unseen);
                let mut draw_order = Vec::new();
                if subtract_keys_bag(&mut residual, &sampled) {
                    draw_order = expand_bag_pool(&residual);
                    rng = shuffle_strings(py, rng.bind(py), &mut draw_order)?;
                }
                jobs.push(ParallelTrialJob {
                    candidate_index: cand_index,
                    candidate_trial_index,
                    sampled,
                    draw_order,
                    bingo_stratum: None,
                });
            }
        }
        // Preserve the historical four-worker baseline unless an explicit
        // research/benchmark override is supplied. Never oversubscribe the
        // process's available CPUs or the fixed trial-job pool.
        let available_workers = thread::available_parallelism()
            .map(|count| count.get())
            .unwrap_or(1);
        let requested_workers = std::env::var("MITSAKE_SEARCH_PARALLEL_WORKERS")
            .ok()
            .and_then(|value| value.parse::<usize>().ok())
            .unwrap_or(4)
            .max(1);
        let worker_count = requested_workers
            .min(available_workers)
            .min(jobs.len().max(1));
        let mut results: Vec<(ParallelTrialJob, Option<f64>, usize)> = Vec::with_capacity(768);
        let worker_slots = if depth2_allocator == "parallel_uniform_fixed12" {
            requested_workers.min(available_workers)
        } else {
            worker_count
        };
        parallel_worker_jobs = vec![0u32; worker_slots];
        if depth2_allocator == "parallel_uniform_fixed12" {
            parallel_root_peak_in_flight = worker_count.min(jobs.len()) as u32;
        }
        if parallel_root_policy == "wu_uct" {
            let mut queues = vec![Vec::new(); ranked.len()];
            for job in jobs {
                queues[job.candidate_index].push(job);
            }
            let scheduler = Mutex::new(ParallelRootScheduler::new(queues, 768, 8, 26.0));
            let completed = Mutex::new(Vec::with_capacity(768));
            thread::scope(|scope| {
                let mut handles = Vec::with_capacity(worker_count);
                for worker in 0..worker_count {
                    let scheduler_ref = &scheduler;
                    let completed_ref = &completed;
                    let ranked_ref = &ranked;
                    let afters_ref = &afters;
                    let masks_ref = &after_masks;
                    handles.push(scope.spawn(move || loop {
                        let Some(job) = scheduler_ref.lock().unwrap().reserve() else {
                            break;
                        };
                        let raw_value = parallel_legacy_trial_value(
                            &afters_ref[job.candidate_index],
                            &ranked_ref[job.candidate_index],
                            rack_counts,
                            unseen,
                            &job.sampled,
                            &job.draw_order,
                            bag_count,
                            rollout_depth,
                            None,
                            &masks_ref[job.candidate_index],
                            trie,
                            started,
                            cap_ms,
                        );
                        let scheduler_value = raw_value.unwrap_or_else(|| {
                            legacy_trial_value(
                                &afters_ref[job.candidate_index],
                                &ranked_ref[job.candidate_index],
                                rack_counts,
                                &job.sampled,
                                &masks_ref[job.candidate_index],
                                trie,
                            )
                        });
                        scheduler_ref
                            .lock()
                            .unwrap()
                            .complete(job.candidate_index, scheduler_value + match_margin_bias);
                        completed_ref.lock().unwrap().push((job, raw_value, worker));
                    }));
                }
                for handle in handles {
                    let _ = handle.join();
                }
            });
            let state = scheduler.into_inner().unwrap();
            parallel_root_peak_in_flight = state.peak_in_flight as u32;
            results = completed.into_inner().unwrap();
        } else if parallel_root_policy == "top_two_thompson" {
            let mut queues = vec![Vec::new(); ranked.len()];
            for job in jobs {
                queues[job.candidate_index].push(job);
            }
            let scheduler = Mutex::new(TopTwoRootScheduler::new(
                queues,
                ranked.len() * trials,
                8,
                top_two_scheduler_seed(board, rack_counts, bag_count),
            ));
            let completed = Mutex::new(Vec::with_capacity(ranked.len() * trials));
            thread::scope(|scope| {
                let mut handles = Vec::with_capacity(worker_count);
                for worker in 0..worker_count {
                    let scheduler_ref = &scheduler;
                    let completed_ref = &completed;
                    let ranked_ref = &ranked;
                    let afters_ref = &afters;
                    let masks_ref = &after_masks;
                    handles.push(scope.spawn(move || loop {
                        let Some(job) = scheduler_ref.lock().unwrap().reserve() else {
                            break;
                        };
                        let raw_value = parallel_legacy_trial_value(
                            &afters_ref[job.candidate_index],
                            &ranked_ref[job.candidate_index],
                            rack_counts,
                            unseen,
                            &job.sampled,
                            &job.draw_order,
                            bag_count,
                            rollout_depth,
                            None,
                            &masks_ref[job.candidate_index],
                            trie,
                            started,
                            cap_ms,
                        );
                        let scheduler_value = raw_value.unwrap_or_else(|| {
                            legacy_trial_value(
                                &afters_ref[job.candidate_index],
                                &ranked_ref[job.candidate_index],
                                rack_counts,
                                &job.sampled,
                                &masks_ref[job.candidate_index],
                                trie,
                            )
                        });
                        scheduler_ref
                            .lock()
                            .unwrap()
                            .complete(job.candidate_index, scheduler_value);
                        completed_ref.lock().unwrap().push((job, raw_value, worker));
                    }));
                }
                for handle in handles {
                    let _ = handle.join();
                }
            });
            let state = scheduler.into_inner().unwrap();
            parallel_root_peak_in_flight = state.peak_in_flight as u32;
            results = completed.into_inner().unwrap();
        } else {
            let active_jobs = if parallel_root_policy == "fixed" {
                jobs.iter()
                    .filter(|job| job.candidate_trial_index < trial_alloc[job.candidate_index])
                    .cloned()
                    .collect::<Vec<_>>()
            } else {
                jobs
            };
            if parallel_root_policy == "fixed" {
                parallel_root_peak_in_flight = worker_count as u32;
            }
            let mut elapsed_jobs: Vec<(usize, usize, u64)> = Vec::new();
            thread::scope(|scope| {
                let mut handles = Vec::with_capacity(worker_count);
                for worker in 0..worker_count {
                    let jobs_ref = &active_jobs;
                    let ranked_ref = &ranked;
                    let afters_ref = &afters;
                    let masks_ref = &after_masks;
                    handles.push(scope.spawn(move || {
                        let mut local = Vec::new();
                        let mut local_elapsed = Vec::new();
                        for job_index in (worker..jobs_ref.len()).step_by(worker_count) {
                            let job = &jobs_ref[job_index];
                            let task_started = trace_root_work_ns.then(Instant::now);
                            let value = parallel_legacy_trial_value(
                                &afters_ref[job.candidate_index],
                                &ranked_ref[job.candidate_index],
                                rack_counts,
                                unseen,
                                &job.sampled,
                                &job.draw_order,
                                bag_count,
                                rollout_depth,
                                None,
                                &masks_ref[job.candidate_index],
                                trie,
                                started,
                                cap_ms,
                            );
                            if value.is_some() {
                                if let Some(task_started) = task_started {
                                    local_elapsed.push((
                                        job.candidate_index,
                                        job.candidate_trial_index,
                                        task_started.elapsed().as_nanos().min(u64::MAX as u128)
                                            as u64,
                                    ));
                                }
                            }
                            local.push((job.clone(), value, worker));
                        }
                        (local, local_elapsed)
                    }));
                }
                for handle in handles {
                    if let Ok((mut local, mut local_elapsed)) = handle.join() {
                        results.append(&mut local);
                        elapsed_jobs.append(&mut local_elapsed);
                    }
                }
            });
            elapsed_jobs.sort_by_key(|(candidate, trial, _)| (*candidate, *trial));
            for (candidate, _, elapsed_ns) in elapsed_jobs {
                candidate_trial_elapsed_ns[candidate].push(elapsed_ns);
            }
        }
        results.sort_by_key(|(job, _, worker)| {
            (job.candidate_index, job.candidate_trial_index, *worker)
        });
        // Reconstruct realized per-root work from results. Some parallel
        // policies prefill this with planned visits, while legacy-fixed left
        // it at zero; a completed result is the authoritative count for both.
        parallel_root_visits = vec![0; ranked.len()];
        let mut raw_by_candidate = vec![Vec::new(); ranked.len()];
        let mut adjusted_by_candidate = vec![Vec::new(); ranked.len()];
        let mut covariate_by_candidate = vec![Vec::new(); ranked.len()];
        for (job, value, worker) in results {
            // Count full evaluations and deadline fallback estimates alike,
            // because both contribute to the value used for root selection.
            parallel_root_visits[job.candidate_index] += 1;
            if let Some(raw_value) = value {
                let (rack_points, expected_rack_points) =
                    rack_points_and_expectation(&job.sampled, unseen, opponent_rack_size);
                let value = raw_value
                    + if rack_point_control_variate {
                        rack_points - expected_rack_points
                    } else {
                        0.0
                    };
                parallel_worker_jobs[worker] += 1;
                if empirical_win_prob {
                    record_empirical_trial(&mut trial_values, job.candidate_index, Some(raw_value));
                }
                if rack_point_control_variate {
                    raw_by_candidate[job.candidate_index].push(raw_value);
                    adjusted_by_candidate[job.candidate_index].push(value);
                    covariate_by_candidate[job.candidate_index]
                        .push(rack_points - expected_rack_points);
                }
                accumulate_trial(
                    &mut totals,
                    &mut total_squares,
                    &mut equity_totals,
                    job.candidate_index,
                    value + match_margin_bias,
                    false,
                    initial_spread,
                    tiles_unseen,
                );
                trials_full += 1;
            } else {
                cap_hit = true;
                trials_fallback += 1;
                let raw_value = legacy_trial_value(
                    &afters[job.candidate_index],
                    &ranked[job.candidate_index],
                    rack_counts,
                    &job.sampled,
                    &after_masks[job.candidate_index],
                    trie,
                );
                let (rack_points, expected_rack_points) =
                    rack_points_and_expectation(&job.sampled, unseen, opponent_rack_size);
                let value = raw_value
                    + if rack_point_control_variate {
                        rack_points - expected_rack_points
                    } else {
                        0.0
                    };
                if rack_point_control_variate {
                    raw_by_candidate[job.candidate_index].push(raw_value);
                    adjusted_by_candidate[job.candidate_index].push(value);
                    covariate_by_candidate[job.candidate_index]
                        .push(rack_points - expected_rack_points);
                }
                accumulate_trial(
                    &mut totals,
                    &mut total_squares,
                    &mut equity_totals,
                    job.candidate_index,
                    value + match_margin_bias,
                    false,
                    initial_spread,
                    tiles_unseen,
                );
            }
        }
        if rack_point_control_variate {
            let mut raw_var_sum = 0.0;
            let mut adjusted_var_sum = 0.0;
            let mut covariance_sum = 0.0;
            let mut contributing = 0usize;
            for index in 0..ranked.len() {
                let n = raw_by_candidate[index].len();
                if n < 2 {
                    continue;
                }
                let mean_raw = raw_by_candidate[index].iter().sum::<f64>() / n as f64;
                let mean_adj = adjusted_by_candidate[index].iter().sum::<f64>() / n as f64;
                let mean_x = covariate_by_candidate[index].iter().sum::<f64>() / n as f64;
                let denom = (n - 1) as f64;
                raw_var_sum += raw_by_candidate[index]
                    .iter()
                    .map(|v| (v - mean_raw).powi(2))
                    .sum::<f64>()
                    / denom;
                adjusted_var_sum += adjusted_by_candidate[index]
                    .iter()
                    .map(|v| (v - mean_adj).powi(2))
                    .sum::<f64>()
                    / denom;
                covariance_sum += raw_by_candidate[index]
                    .iter()
                    .zip(&covariate_by_candidate[index])
                    .map(|(y, x)| (y - mean_raw) * (x - mean_x))
                    .sum::<f64>()
                    / denom;
                contributing += 1;
                rack_point_cv_samples += n as u32;
            }
            if contributing > 0 {
                rack_point_cv_raw_variance = raw_var_sum / contributing as f64;
                rack_point_cv_adjusted_variance = adjusted_var_sum / contributing as f64;
                rack_point_cv_covariance = covariance_sum / contributing as f64;
            }
        }
    } else if antithetic_rack_pairs {
        let max_pairs = trial_alloc.iter().map(|n| n / 2).max().unwrap_or(0);
        let mut worlds: Vec<Vec<(Vec<String>, Vec<String>, bool)>> = vec![Vec::new(); ranked.len()];
        for pair_index in 0..max_pairs {
            for (cand_index, allocation) in trial_alloc.iter().enumerate() {
                if pair_index >= allocation / 2 {
                    continue;
                }
                let (first, second, is_antithetic, next_rng) = sample_antithetic_opponent_pair(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    rng.bind(py),
                )?;
                rng = next_rng;
                worlds[cand_index].push((first, second, is_antithetic));
            }
        }
        let mut first_values = vec![0.0; ranked.len()];
        for trial_index in 0..trial_alloc.iter().copied().max().unwrap_or(0) {
            for (cand_index, play) in ranked.iter().enumerate() {
                if trial_index >= trial_alloc[cand_index] {
                    continue;
                }
                let sampled = if trial_index < worlds[cand_index].len() * 2 {
                    let pair = trial_index / 2;
                    if trial_index % 2 == 0 {
                        &worlds[cand_index][pair].0
                    } else {
                        &worlds[cand_index][pair].1
                    }
                } else {
                    let (sampled, next_rng) = sample_opponent_from_pool(
                        py,
                        &opponent_pool,
                        opponent_rack_size,
                        rng.bind(py),
                    )?;
                    rng = next_rng;
                    worlds[cand_index].push((sampled.clone(), Vec::new(), false));
                    &worlds[cand_index].last().unwrap().0
                };
                let value = evaluate_depth2_candidate_trial(
                    py,
                    &mut rng,
                    &mut cap_hit,
                    &mut trials_full,
                    &mut trials_fallback,
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    false,
                    false,
                    0,
                    rollout_depth,
                    0,
                    10.0,
                    false,
                    opponent_rack_size,
                    trie,
                    match_margin_bias,
                    false,
                    initial_spread,
                    tiles_unseen,
                    &mut equity_totals,
                )?;
                if trial_index < worlds[cand_index].len() * 2 {
                    if trial_index % 2 == 0 {
                        first_values[cand_index] = value;
                    } else {
                        if worlds[cand_index][trial_index / 2].2 {
                            antithetic_pair_values[cand_index]
                                .push((first_values[cand_index], value));
                        }
                    }
                }
            }
        }
    } else if clock_policy == "move_stability"
        || clock_policy == "game_time_fixed"
        || clock_policy == "game_time_bank"
    {
        const TRIALS_PER_ROOT_PER_ROUND: usize = 4;
        let rounds_limit = trials / TRIALS_PER_ROOT_PER_ROUND;
        let mut completed_leaders: Vec<usize> = Vec::with_capacity(rounds_limit);
        let mut previous_leader: Option<usize> = None;
        'rounds: for _round in 0..rounds_limit {
            for (cand_index, play) in ranked.iter().enumerate() {
                for _ in 0..TRIALS_PER_ROOT_PER_ROUND {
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
                    evaluate_depth2_candidate_trial(
                        py,
                        &mut rng,
                        &mut cap_hit,
                        &mut trials_full,
                        &mut trials_fallback,
                        &mut candidate_trial_elapsed_ms,
                        &mut totals,
                        &mut total_squares,
                        &mut trial_values,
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
                        false,
                        false,
                        0,
                        rollout_depth,
                        0,
                        10.0,
                        false,
                        opponent_rack_size,
                        trie,
                        match_margin_bias,
                        false,
                        initial_spread,
                        tiles_unseen,
                        &mut equity_totals,
                    )?;
                }
            }
            move_stability_rounds += 1;
            let Some((leader, _)) = move_stability_leader(&trial_values[..ranked.len()]) else {
                continue;
            };
            if previous_leader.is_some_and(|previous| previous != leader) {
                move_stability_leader_changes += 1;
            }
            previous_leader = Some(leader);
            completed_leaders.push(leader);
            if cap_hit {
                break;
            }
            if move_stability_clear_leader(&completed_leaders, &trial_values[..ranked.len()])
                == Some(leader)
            {
                move_stability_early_stop = true;
                break;
            }
        }
    } else if capfill_allocator {
        // Balanced, anytime root evaluation. Stop before starting another root
        // after the rollout deadline; use actual visit counts for final means.
        'capfill_rounds: loop {
            let mut completed_any = false;
            for (cand_index, play) in ranked.iter().enumerate() {
                if cap_reached(started, cap_ms) {
                    cap_hit = true;
                    break 'capfill_rounds;
                }
                let (sampled, new_rng) = sample_opponent_for_trial(
                    py,
                    &opponent_pool,
                    opponent_rack_size,
                    if use_leave_weight {
                        leave_weighted_rack_sample
                    } else {
                        0.0
                    },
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
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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
                capfill_counts[cand_index] += 1;
                completed_any = true;
                if cap_hit {
                    break 'capfill_rounds;
                }
            }
            if !completed_any {
                break;
            }
        }
    } else if trial_rebalance_top_k == 0 {
        'uniform_trial_rounds: for _trial in 0..trials {
            for (cand_index, play) in ranked.iter().enumerate() {
                // The equity-score union path records actual uniform visits.
                // Once its deadline is exhausted, don't spend the remaining
                // schedule computing depth-1 fallback values for every root.
                // A partial round is not a fair basis for choosing among roots,
                // so use the existing equity-top fallback in that case.
                // If the clock was already expired before any trial, still
                // run the scheduled depth-1 estimates so fallback counts
                // match work; do not rank them.
                if !uniform_union_counts.is_empty() && (cap_hit || cap_reached(started, cap_ms)) {
                    cap_hit = true;
                    record_depth2_cap_crossing(started);
                    if cand_index != 0 {
                        uniform_union_selection_valid = false;
                    }
                    if trials_full + trials_fallback == 0 {
                        account_pre_trial_deadline_fallbacks = true;
                        uniform_union_selection_valid = false;
                    } else if !account_pre_trial_deadline_fallbacks {
                        break 'uniform_trial_rounds;
                    } else {
                        uniform_union_selection_valid = false;
                    }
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
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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
                if !uniform_union_counts.is_empty() {
                    uniform_union_counts[cand_index] += 1;
                    if cap_hit {
                        // This root received the depth-1 safety estimate after
                        // the depth-2 deadline. Discard the incomplete round so
                        // root order cannot decide which candidates are scored.
                        uniform_union_selection_valid = false;
                        if !account_pre_trial_deadline_fallbacks {
                            break 'uniform_trial_rounds;
                        }
                    }
                }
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
                    &mut candidate_trial_elapsed_ms,
                    &mut totals,
                    &mut total_squares,
                    &mut trial_values,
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
                    counter_search_mode,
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

    if (peg1_iterative_tt || peg1_lmr || peg1_aspiration || peg1_pvs) && peg1_active {
        peg1_preendgame_fallback = true;
        let world_count = expand_unseen_pool(unseen).len();
        let stage0_complete = !cap_hit
            && peg1_counts.iter().all(|&count| count == 2)
            && world_count == opponent_rack_size + 1
            && peg1_iterative_tt_stage0_candidates as usize == ranked.len();
        if stage0_complete {
            let mut order: Vec<usize> = (0..ranked.len()).collect();
            order.sort_by(|&left, &right| {
                if peg1_iterative_tt {
                    let upper = |index: usize| {
                        let n = trial_alloc[index].saturating_add(peg1_counts[index]);
                        peg1_bstar_upper(totals[index], total_squares[index], n)
                            .unwrap_or(f64::INFINITY)
                    };
                    upper(right)
                        .partial_cmp(&upper(left))
                        .unwrap_or(std::cmp::Ordering::Equal)
                        .then_with(|| left.cmp(&right))
                } else {
                    let left_mean = totals[left] / peg1_counts[left] as f64;
                    let right_mean = totals[right] / peg1_counts[right] as f64;
                    right_mean
                        .partial_cmp(&left_mean)
                        .unwrap_or(std::cmp::Ordering::Equal)
                        .then_with(|| left.cmp(&right))
                }
            });
            order.truncate(4.min(order.len()));
            peg1_preendgame_finalists = order.len() as u32;
            peg1_preendgame_stage0_ranks = order.iter().map(|&i| i as u32).collect();
            let refinement_started = Instant::now();
            let stage1_deadline = std::cmp::min(
                refinement_started + Duration::from_millis(4500),
                started + Duration::from_secs_f64(cap_ms.max(0.0) / 1000.0),
            );
            let mut refined = Vec::with_capacity(order.len());
            if peg1_round_robin_worlds {
                let finalists: Vec<_> = order.iter().map(|&index| ranked[index].clone()).collect();
                let mut stats = crate::endgame::Peg1ContinuationStats::default();
                let values = evaluate_peg1_candidates_round_robin(
                    py,
                    board,
                    rack_counts,
                    unseen,
                    opponent_rack_size,
                    &finalists,
                    initial_spread,
                    endgame_mode,
                    consecutive_zeros,
                    trie,
                    stage1_deadline,
                    3,
                    peg1_group_duplicate_draws,
                    &mut stats,
                );
                peg1_preendgame_worlds_completed = stats.worlds_completed;
                peg1_preendgame_nodes = stats.nodes;
                peg1_preendgame_terminal_leaves = stats.terminal_leaves;
                peg1_preendgame_greedy_leaves = stats.greedy_leaves;
                peg1_iterative_tt_probes = stats.tt_probes;
                peg1_iterative_tt_hits = stats.tt_hits;
                peg1_iterative_tt_cutoffs = stats.tt_cutoffs;
                peg1_iterative_tt_max_completed_depth = stats.completed_depth;
                if let Some((values, _common_depth)) = values {
                    refined.extend(order.iter().copied().zip(values));
                    peg1_preendgame_fallback = false;
                } else {
                    peg1_preendgame_fallback = true;
                    cap_hit = true;
                }
                if Instant::now() >= stage1_deadline {
                    cap_hit = true;
                }
            } else {
                let mut shared_peg1_tt = crate::endgame::Peg1TranspositionTable::default();
                for candidate_index in order {
                    if !peg1_shared_tt {
                        shared_peg1_tt.clear();
                    }
                    if peg1_iterative_tt {
                        peg1_bstar_expansions += 1;
                        peg1_bstar_bound_updates += ranked.len() as u32;
                    }
                    let mut stats = crate::endgame::Peg1ContinuationStats::default();
                    let mean = evaluate_peg1_candidate_iterative_tt(
                        py,
                        board,
                        rack_counts,
                        unseen,
                        opponent_rack_size,
                        &ranked[candidate_index],
                        initial_spread,
                        endgame_mode,
                        consecutive_zeros,
                        trie,
                        stage1_deadline,
                        &mut shared_peg1_tt,
                        peg1_shared_tt,
                        peg1_group_duplicate_draws,
                        peg1_lmr,
                        peg1_aspiration,
                        peg1_pvs,
                        &mut stats,
                    );
                    peg1_preendgame_worlds_completed += stats.worlds_completed;
                    peg1_preendgame_nodes += stats.nodes;
                    peg1_preendgame_terminal_leaves += stats.terminal_leaves;
                    peg1_preendgame_greedy_leaves += stats.greedy_leaves;
                    peg1_iterative_tt_probes += stats.tt_probes;
                    peg1_iterative_tt_hits += stats.tt_hits;
                    peg1_iterative_tt_cutoffs += stats.tt_cutoffs;
                    peg1_iterative_tt_cross_world_probes += stats.tt_cross_world_probes;
                    peg1_iterative_tt_cross_world_hits += stats.tt_cross_world_hits;
                    peg1_iterative_tt_max_completed_depth =
                        peg1_iterative_tt_max_completed_depth.max(stats.completed_depth);
                    peg1_lmr_reductions += stats.lmr_reductions;
                    peg1_lmr_researches += stats.lmr_researches;
                    peg1_aspiration_fail_low += stats.aspiration_fail_low;
                    peg1_aspiration_fail_high += stats.aspiration_fail_high;
                    peg1_aspiration_researches += stats.aspiration_researches;
                    peg1_pvs_scouts += stats.pvs_scouts;
                    peg1_pvs_researches += stats.pvs_researches;
                    if let Some(mean) = mean {
                        refined.push((candidate_index, mean));
                        if peg1_iterative_tt {
                            let best_refined = refined.iter().copied().max_by(|left, right| {
                                left.1
                                    .partial_cmp(&right.1)
                                    .unwrap_or(std::cmp::Ordering::Equal)
                            });
                            if let Some((best_index, best_value)) = best_refined {
                                let sample_counts: Vec<usize> = (0..ranked.len())
                                    .map(|index| {
                                        trial_alloc[index].saturating_add(peg1_counts[index])
                                    })
                                    .collect();
                                match peg1_bstar_separated(
                                    best_index,
                                    best_value,
                                    &refined,
                                    &totals,
                                    &total_squares,
                                    &sample_counts,
                                ) {
                                    Some(true) => {
                                        peg1_bstar_proof_terminations += 1;
                                        break;
                                    }
                                    None => peg1_bstar_invalid_intervals += 1,
                                    Some(false) => {}
                                }
                            }
                        }
                    } else {
                        peg1_preendgame_fallback = true;
                        cap_hit = true;
                        refined.clear();
                        break;
                    }
                }
            }
            peg1_preendgame_elapsed_ms = refinement_started.elapsed().as_secs_f64() * 1000.0;
            if refined.len() == peg1_preendgame_finalists as usize
                || (peg1_iterative_tt && peg1_bstar_proof_terminations > 0)
            {
                peg1_preendgame_refined = Some(refined);
                peg1_preendgame_fallback = false;
            }
        }
    } else if peg1_preendgame && peg1_active {
        peg1_preendgame_fallback = true;
        let world_count = expand_unseen_pool(unseen).len();
        let stage0_complete = !cap_hit
            && peg1_counts.iter().all(|&count| count == world_count)
            && world_count == opponent_rack_size + 1;
        if stage0_complete {
            let mut order: Vec<usize> = (0..ranked.len()).collect();
            order.sort_by(|&left, &right| {
                let left_mean = totals[left] / peg1_counts[left] as f64;
                let right_mean = totals[right] / peg1_counts[right] as f64;
                right_mean
                    .partial_cmp(&left_mean)
                    .unwrap_or(std::cmp::Ordering::Equal)
                    .then_with(|| left.cmp(&right))
            });
            order.truncate(4.min(order.len()));
            peg1_preendgame_finalists = order.len() as u32;
            peg1_preendgame_stage0_ranks = order.iter().map(|&i| i as u32).collect();
            let deadline = started + Duration::from_secs_f64(cap_ms.max(0.0) / 1000.0);
            let refinement_started = Instant::now();
            let mut refined = Vec::with_capacity(order.len());
            for candidate_index in order {
                let Some((mean, stats)) = evaluate_peg1_candidate(
                    py,
                    board,
                    rack_counts,
                    unseen,
                    opponent_rack_size,
                    &ranked[candidate_index],
                    initial_spread,
                    endgame_mode,
                    consecutive_zeros,
                    trie,
                    deadline,
                ) else {
                    peg1_preendgame_fallback = true;
                    cap_hit = true;
                    refined.clear();
                    break;
                };
                peg1_preendgame_worlds_completed += world_count as u32;
                peg1_preendgame_nodes += stats.nodes;
                peg1_preendgame_terminal_leaves += stats.terminal_leaves;
                peg1_preendgame_greedy_leaves += stats.greedy_leaves;
                refined.push((candidate_index, mean));
            }
            peg1_preendgame_elapsed_ms = refinement_started.elapsed().as_secs_f64() * 1000.0;
            if refined.len() == peg1_preendgame_finalists as usize {
                peg1_preendgame_refined = Some(refined);
                peg1_preendgame_fallback = false;
            }
        }
    }

    cap_hit |= movegen_deadline_guard.was_interrupted();
    let uniform_selection_counts_for_choice =
        uniform_union_selection_counts(&uniform_union_counts, uniform_union_selection_valid);
    let direct_counts: Vec<usize> = (0..ranked.len())
        .map(|cand_index| {
            if sequential_halving
                || depth2_allocator == "paired_sequential_halving"
                || depth2_allocator == "wide_paired_sequential_halving"
                || depth2_allocator == "parallel_paired_sequential_halving"
                || depth2_allocator == "serial_top_two_ids_gk16"
            {
                sh_counts[cand_index]
            } else if parallel_rollouts && !parallel_root_visits.is_empty() {
                parallel_root_visits[cand_index] as usize
            } else if !uniform_union_counts.is_empty() {
                uniform_selection_counts_for_choice[cand_index]
            } else if !puct_counts.is_empty() {
                puct_counts[cand_index]
            } else if !peg1_counts.is_empty() {
                peg1_counts[cand_index]
            } else if !stop99_counts.is_empty() {
                stop99_counts[cand_index]
            } else if !pure_counts.is_empty() {
                pure_counts[cand_index]
            } else if capfill_allocator {
                capfill_counts[cand_index]
            } else {
                trial_alloc[cand_index]
            }
        })
        .collect();
    let rave = if rave_rack_leave {
        Some(rave_ranking(&ranked, &totals, &direct_counts, rack_counts))
    } else {
        None
    };
    let mut antithetic_pair_count = 0u32;
    let mut covariance_sum = 0.0;
    let mut correlation_sum = 0.0;
    let mut covariance_candidates = 0usize;
    for pairs in &antithetic_pair_values {
        if pairs.len() < 2 {
            continue;
        }
        let count = pairs.len() as f64;
        let mean_a = pairs.iter().map(|(a, _)| a).sum::<f64>() / count;
        let mean_b = pairs.iter().map(|(_, b)| b).sum::<f64>() / count;
        let cov = pairs
            .iter()
            .map(|(a, b)| (a - mean_a) * (b - mean_b))
            .sum::<f64>()
            / (count - 1.0);
        let var_a = pairs.iter().map(|(a, _)| (a - mean_a).powi(2)).sum::<f64>() / (count - 1.0);
        let var_b = pairs.iter().map(|(_, b)| (b - mean_b).powi(2)).sum::<f64>() / (count - 1.0);
        covariance_sum += cov;
        if var_a > 0.0 && var_b > 0.0 {
            correlation_sum += cov / (var_a * var_b).sqrt();
        }
        covariance_candidates += 1;
        antithetic_pair_count += pairs.len() as u32;
    }
    let cvar_state_band = if margin_cvar25 {
        margin_cvar_state_band(initial_spread, bag_count.saturating_add(opponent_rack_size))
    } else {
        0
    };
    let cvar_requested = cvar25 || (margin_cvar25 && cvar_state_band != 2);
    let cvar_values: Vec<Option<f64>> = if cvar_requested {
        trial_values
            .iter()
            .map(|samples| {
                if samples.len() >= 16 {
                    if !margin_cvar25 || cvar_state_band == 1 {
                        empirical_lower_cvar(samples, 0.25)
                    } else {
                        empirical_upper_cvar(samples, 0.25)
                    }
                } else {
                    None
                }
            })
            .collect()
    } else {
        Vec::new()
    };
    let cvar_eligible_candidates = cvar_values.iter().filter(|value| value.is_some()).count();
    let cvar_active = cvar_requested && cvar_eligible_candidates >= 2;
    let cvar_mean_fallback = cvar_requested && !cvar_active;
    let cvar_lower_active = cvar_active && (!margin_cvar25 || cvar_state_band == 1);
    let cvar_upper_active = cvar_active && margin_cvar25 && cvar_state_band == -1;
    let imm_backup_candidate_coverage: Vec<u32> = if imm_backup {
        trial_values[ranked.len()..]
            .iter()
            .map(|values| values.len() as u32)
            .collect()
    } else {
        Vec::new()
    };
    let imm_backup_active =
        imm_backup && imm_backup_coverage_active(&imm_backup_candidate_coverage);
    let imm_backup_fallback = imm_backup && !imm_backup_active;
    let mut imm_backup_legacy_means = Vec::new();
    let mut imm_backup_heuristic_means = Vec::new();
    let mut imm_backup_mixed_means = Vec::new();
    if imm_backup {
        for index in 0..ranked.len() {
            let legacy = if direct_counts[index] > 0 {
                totals[index] / direct_counts[index] as f64
            } else {
                f64::NEG_INFINITY
            };
            let heuristic_samples = &trial_values[ranked.len() + index];
            let heuristic = imm_backup_mean(heuristic_samples).unwrap_or(0.0);
            let mixed = if imm_backup_active
                && heuristic_samples.len() >= IMM_BACKUP_MIN_WORLDS
                && legacy.is_finite()
            {
                imm_backup_mix(legacy, heuristic)
            } else {
                legacy
            };
            imm_backup_legacy_means.push(legacy);
            imm_backup_heuristic_means.push(heuristic);
            imm_backup_mixed_means.push(mixed);
        }
    }
    let mut best = equity_top.clone();
    let mut best_value = -1e18f64;
    let mut best_equity = -1e18f64;
    for (cand_index, play) in ranked.iter().enumerate() {
        if peg1_iterative_tt
            || peg1_lmr
            || peg1_aspiration
            || peg1_pvs && peg1_active && peg1_counts.get(cand_index).copied().unwrap_or(0) != 2
        {
            continue;
        }
        if peg1_preendgame
            && peg1_active
            && peg1_counts.get(cand_index).copied().unwrap_or(0) != expand_unseen_pool(unseen).len()
        {
            continue;
        }
        let n_eval = direct_counts[cand_index];
        if n_eval == 0 {
            continue;
        }
        let peg1_refined_mean = peg1_preendgame_refined
            .as_ref()
            .and_then(|values| values.iter().find(|(index, _)| *index == cand_index))
            .map(|(_, value)| *value);
        if peg1_preendgame_refined.is_some() && peg1_refined_mean.is_none() {
            continue;
        }
        let direct_mean = totals[cand_index] / n_eval as f64;
        let mean = if cvar_active {
            let Some(value) = cvar_values[cand_index] else {
                continue;
            };
            value
        } else if imm_backup {
            imm_backup_mixed_means[cand_index]
        } else {
            peg1_refined_mean.unwrap_or_else(|| {
                rave.as_ref()
                    .map_or(direct_mean, |ranking| ranking.means[cand_index])
            })
        };
        let mean_equity = equity_totals[cand_index] / n_eval as f64;
        let empirical_rate = if empirical_win_prob {
            board_bingo_empirical_rates[cand_index]
                .or_else(|| empirical_win_rate(&trial_values[cand_index], initial_spread))
        } else {
            None
        };
        let replace = if empirical_win_prob {
            let Some(rate) = empirical_rate else {
                continue;
            };
            if best_value < 0.0 {
                true
            } else {
                empirical_win_rate_beats(rate, direct_mean, best_value, best_equity)
            }
        } else if !win_prob {
            mean > best_value
        } else if best_value < -1.0 {
            true
        } else {
            win_prob_beats(mean, mean_equity, best_value, best_equity)
        };
        if replace {
            best_value = empirical_rate.unwrap_or(mean);
            best_equity = if empirical_win_prob {
                direct_mean
            } else {
                mean_equity
            };
            best = play.clone();
        }
    }
    let gumbel_q_ranks = if gumbel_root_policy_improvement {
        let means = (0..ranked.len())
            .map(|index| {
                (direct_counts[index] > 0).then_some(totals[index] / direct_counts[index] as f64)
            })
            .collect::<Vec<_>>();
        let q_ranks = normalized_mean_ranks(&means);
        let final_scores = gumbel_final_scores(&gumbel_logits, &q_ranks);
        if let Some(index) = (0..ranked.len()).max_by(|&left, &right| {
            final_scores[left]
                .total_cmp(&final_scores[right])
                .then_with(|| {
                    placement_identity(&ranked[right]).cmp(&placement_identity(&ranked[left]))
                })
        }) {
            best = ranked[index].clone();
        }
        q_ranks
    } else {
        Vec::new()
    };
    if let Some(index) = mccfr_choice {
        if let Some(play) = ranked.get(index) {
            best = play.clone();
        }
    }
    if let Some(index) = ismcts_choice {
        if let Some(play) = ranked.get(index) {
            best = play.clone();
        }
    }
    let chosen = apply_score_sacrifice_guard(&best, &equity_top, reject_sacrifice);
    let selected_candidate_index = if decision_diagnostics {
        ranked
            .iter()
            .position(|candidate| placement_identity(candidate) == placement_identity(&chosen))
            .map(|index| index as u32)
    } else {
        None
    };
    let candidate_mean_values = if decision_diagnostics {
        ranked.iter().enumerate().map(|(index, _)| {
            (direct_counts[index] > 0)
                .then_some(totals[index] / direct_counts[index] as f64)
        }).collect()
    } else {
        Vec::new()
    };
    let (movegen_contexts_built, movegen_contexts_reused) = movegen_context_cache_guard.stats();
    Ok((
        Some(chosen),
        rng,
        Depth2DecisionStats {
            root_movegen_ms,
            diagnostic_movegen_ms,
            diagnostic_ranking_ms,
            diagnostic_trial_body_ms: DEPTH2_TRIAL_BODY_MS.with(Cell::get),
            diagnostic_reply_generation_ms: DEPTH2_REPLY_GENERATION_MS.with(Cell::get),
            diagnostic_trial_setup_ms: DEPTH2_TRIAL_SETUP_MS.with(Cell::get),
            diagnostic_our_response_ms: DEPTH2_OUR_RESPONSE_MS.with(Cell::get),
            diagnostic_refill_draw_ms: DEPTH2_REFILL_DRAW_MS.with(Cell::get),
            diagnostic_cross_mask_ms: DEPTH2_CROSS_MASK_MS.with(Cell::get),
            diagnostic_response_calls: DEPTH2_RESPONSE_CALLS.with(Cell::get),
            diagnostic_response_duplicates: DEPTH2_RESPONSE_DUPLICATES.with(Cell::get),
            diagnostic_response_board_duplicates: DEPTH2_RESPONSE_BOARD_DUPLICATES.with(Cell::get),
            diagnostic_response_duplicate_ms: DEPTH2_RESPONSE_DUPLICATE_MS.with(Cell::get),
            depth2_cap_hit: cap_hit,
            movegen_deadline_interrupted: movegen_deadline_guard.was_interrupted(),
            root_movegen_interrupted,
            depth2_trials_full: trials_full,
            depth2_trials_fallback_depth1: trials_fallback,
            depth2_equity_gated: false,
            effective_cap_ms,
            cap_meter_elapsed_ms: started.elapsed().as_secs_f64() * 1000.0,
            move_stability_rounds,
            move_stability_leader_changes,
            move_stability_early_stop,
            gumbel_pool_ranks,
            gumbel_selected_roots,
            gumbel_q_ranks,
            candidate_visits: if capfill_allocator {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if candidate_pool == "equity4_score8"
                || candidate_pool == "equity4_score8_budget96"
            {
                trial_alloc.iter().map(|&count| count as u32).collect()
            } else if gumbel_root_policy_improvement {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if sequential_halving
                || depth2_allocator == "paired_sequential_halving"
                || depth2_allocator == "wide_paired_sequential_halving"
                || depth2_allocator == "serial_top_two_ids_gk16"
            {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if depth2_allocator == "parallel_paired_sequential_halving" {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if depth2_allocator == "parallel_uniform_fixed12" {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if depth2_allocator == "uniform_fixed12" {
                direct_counts.iter().map(|&count| count as u32).collect()
            } else if parallel_rollouts && !parallel_root_visits.is_empty() {
                parallel_root_visits.clone()
            } else if cvar25 || margin_cvar25 {
                trial_values
                    .iter()
                    .take(ranked.len())
                    .map(|values| values.len() as u32)
                    .collect()
            } else if imm_backup {
                imm_backup_candidate_coverage.clone()
            } else if depth2_allocator == "uniform" && candidate_pool == "equity_score_union" {
                uniform_union_counts.iter().map(|&count| count as u32).collect()
            } else {
                puct_counts.iter().map(|&n| n as u32).collect()
            },
            candidate_mean_values,
            selected_candidate_index,
            candidate_root_ids: if capfill_allocator
                || decision_diagnostics
                || depth2_allocator == "uniform_fixed12"
                || depth2_allocator == "paired_sequential_halving"
                || depth2_allocator == "wide_paired_sequential_halving"
                || depth2_allocator == "serial_top_two_ids_gk16"
                || (depth2_allocator == "uniform"
                    && candidate_pool == "equity_score_union"
                    && !cvar25
                    && !margin_cvar25
                    && !imm_backup)
                || (parallel_rollouts && candidates == 12)
                || candidate_pool == "equity4_score8_fill12"
                || candidate_pool == "equity4_score4_fill8"
            {
                ranked
                    .iter()
                    .map(|play| format!("{:?}", placement_identity(play)))
                    .collect()
            } else {
                Vec::new()
            },
            candidate_trial_elapsed_ms,
            candidate_trial_elapsed_ns,
            bingo_extension_trials: BINGO_QUIESCENCE_EXTENSIONS.with(Cell::get),
            bingo_threat_tests: BINGO_THREAT_TESTS.with(Cell::get),
            bingo_threats_found: BINGO_THREATS_FOUND.with(Cell::get),
            bingo_threat_extension_trials: BINGO_THREAT_EXTENSIONS.with(Cell::get),
            bingo_threats_closed: BINGO_THREATS_CLOSED.with(Cell::get),
            bingo_threat_opponent_bingos: BINGO_THREAT_BINGOS.with(Cell::get),
            lead_flip_extension_trials: LEAD_FLIP_EXTENSION_TRIALS.with(Cell::get),
            cross_mask_entries_updated: CROSS_MASK_ENTRIES_UPDATED.with(Cell::get),
            movegen_contexts_built,
            movegen_contexts_reused,
            board_bingo_probabilities,
            board_bingo_support_fallbacks,
            board_bingo_stratum_trials,
            rave_shared_roots: rave.as_ref().map_or(0, |ranking| ranking.shared_roots),
            rave_shared_samples: rave.as_ref().map_or(0, |ranking| ranking.shared_samples),
            rave_mean_abs_adjustment: rave
                .as_ref()
                .map_or(0.0, |ranking| ranking.mean_abs_adjustment),
            parallel_worker_jobs,
            parallel_root_visits,
            parallel_root_peak_in_flight,
            rack_point_cv_samples,
            rack_point_cv_raw_variance,
            rack_point_cv_adjusted_variance,
            rack_point_cv_covariance,
            antithetic_pair_count,
            antithetic_pair_covariance: if covariance_candidates > 0 {
                covariance_sum / covariance_candidates as f64
            } else {
                0.0
            },
            antithetic_pair_correlation: if covariance_candidates > 0 {
                correlation_sum / covariance_candidates as f64
            } else {
                0.0
            },
            full_game_rollouts_completed,
            full_game_rollouts_incomplete,
            full_game_rollout_decisions,
            full_game_rollouts_won,
            full_game_rollout_spread_sum,
            full_game_rollout_elapsed_ms,
            mccfr_iterations,
            mccfr_root_strategy: mccfr_strategy,
            mccfr_root_entropy: mccfr_entropy,
            mccfr_response_visits,
            mccfr_information_sets,
            mccfr_fallback,
            ismcts_iterations: if imm_backup {
                if imm_backup_active {
                    1
                } else {
                    0
                }
            } else {
                ismcts_iterations
            },
            ismcts_root_visits: if imm_backup {
                imm_backup_candidate_coverage.clone()
            } else {
                ismcts_root_visits
            },
            ismcts_root_values: if imm_backup {
                imm_backup_legacy_means
                    .iter()
                    .chain(imm_backup_heuristic_means.iter())
                    .chain(imm_backup_mixed_means.iter())
                    .copied()
                    .collect()
            } else {
                ismcts_root_values
            },
            ismcts_root_entropy,
            ismcts_response_visits,
            ismcts_response_availability,
            ismcts_information_sets,
            ismcts_sampled_rack_worlds,
            ismcts_fallback: if imm_backup {
                imm_backup_fallback
            } else {
                ismcts_fallback
            },
            peg1_preendgame_finalists,
            peg1_preendgame_worlds_completed,
            peg1_preendgame_nodes,
            peg1_preendgame_terminal_leaves,
            peg1_preendgame_greedy_leaves,
            peg1_preendgame_fallback,
            peg1_preendgame_elapsed_ms,
            peg1_preendgame_stage0_ranks,
            peg1_iterative_tt_stage0_candidates,
            peg1_iterative_tt_stage0_worlds_per_candidate,
            peg1_iterative_tt_probes,
            peg1_iterative_tt_hits,
            peg1_iterative_tt_cutoffs,
            peg1_iterative_tt_cross_world_probes,
            peg1_iterative_tt_cross_world_hits,
            peg1_iterative_tt_max_completed_depth,
            peg1_lmr_reductions,
            peg1_lmr_researches,
            peg1_aspiration_fail_low,
            peg1_aspiration_fail_high,
            peg1_aspiration_researches,
            peg1_pvs_scouts,
            peg1_pvs_researches,
            peg1_bstar_expansions,
            peg1_bstar_bound_updates,
            peg1_bstar_proof_terminations,
            peg1_bstar_invalid_intervals,
            cvar_active,
            cvar_eligible_candidates: cvar_eligible_candidates as u32,
            cvar_mean_fallback,
            cvar_state_band,
            cvar_lower_active,
            cvar_upper_active,
        },
    ))
}

#[cfg(test)]
mod symmetric_root_support_tests {
    use super::{
        deduplicate_symmetric_root_support, placement_identity, transpose_symmetric_board,
        ScoredPlacement,
    };
    use crate::board::CELLS;

    fn play(placements: Vec<(usize, usize, u8, bool)>) -> ScoredPlacement {
        ScoredPlacement {
            score: 10,
            main_word: "AB".into(),
            words: vec!["AB".into()],
            row: placements[0].0,
            col: placements[0].1,
            horizontal: true,
            placements,
        }
    }

    #[test]
    fn symmetric_board_collapses_only_exact_transpose_orbits() {
        let board = [0u8; CELLS];
        assert!(transpose_symmetric_board(&board));
        let horizontal = play(vec![(7, 6, 0, false), (7, 7, 1, true)]);
        let vertical = play(vec![(6, 7, 0, false), (7, 7, 1, true)]);
        let separate = play(vec![(5, 7, 0, false), (6, 7, 1, true)]);
        let result = deduplicate_symmetric_root_support(
            &board,
            vec![horizontal.clone(), vertical, separate.clone()],
        );
        assert_eq!(result.len(), 2);
        assert_eq!(placement_identity(&result[0]), placement_identity(&horizontal));
        assert_eq!(placement_identity(&result[1]), placement_identity(&separate));
    }

    #[test]
    fn non_symmetric_board_keeps_root_list_unchanged() {
        let mut board = [0u8; CELLS];
        board[1 * 15 + 4] = 3;
        assert!(!transpose_symmetric_board(&board));
        let plays = vec![
            play(vec![(7, 6, 0, false), (7, 7, 1, true)]),
            play(vec![(6, 7, 0, false), (7, 7, 1, true)]),
        ];
        let expected = plays.iter().map(placement_identity).collect::<Vec<_>>();
        let result = deduplicate_symmetric_root_support(&board, plays);
        assert_eq!(result.len(), expected.len());
        assert_eq!(
            result.iter().map(placement_identity).collect::<Vec<_>>(),
            expected
        );
    }
}

#[cfg(test)]
mod root_ranking_deadline_tests {
    use super::{
        placement_identity, rank_equity_pool_until, rank_search_candidates, ScoredPlacement,
    };
    use crate::board::CELLS;
    use std::time::{Duration, Instant};

    fn plays() -> Vec<ScoredPlacement> {
        vec![
            ScoredPlacement {
                score: 5,
                main_word: "AT".into(),
                words: vec!["AT".into()],
                row: 7,
                col: 7,
                horizontal: true,
                placements: vec![(7, 7, 0, false), (7, 8, 19, false)],
            },
            ScoredPlacement {
                score: 12,
                main_word: "TA".into(),
                words: vec!["TA".into()],
                row: 7,
                col: 7,
                horizontal: false,
                placements: vec![(7, 7, 19, false), (8, 7, 0, false)],
            },
            ScoredPlacement {
                score: 8,
                main_word: "ATE".into(),
                words: vec!["ATE".into()],
                row: 7,
                col: 7,
                horizontal: true,
                placements: vec![(7, 7, 0, false), (7, 8, 19, false), (7, 9, 4, false)],
            },
        ]
    }

    #[test]
    fn deadline_ranker_matches_exhaustive_support_when_budget_is_available() {
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let plays = plays();
        let expected = rank_search_candidates(
            &board,
            &rack,
            plays.clone(),
            2,
            "equity_score_union",
        )
        .unwrap();
        let (actual, interrupted) = rank_equity_pool_until(
            &board,
            &rack,
            &plays,
            2,
            "equity_score_union",
            Instant::now() + Duration::from_secs(1),
            true,
        );

        assert!(!interrupted);
        assert_eq!(
            actual.iter().map(placement_identity).collect::<Vec<_>>(),
            expected.iter().map(placement_identity).collect::<Vec<_>>()
        );
    }

    #[test]
    fn cached_union_matches_legacy_support_across_ties_and_widths() {
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 32;
        rack[4] = 32;
        rack[18] = 32;
        rack[19] = 32;

        let mut candidates = Vec::new();
        for index in 0..24usize {
            let row = index / 12;
            let col = index % 12;
            let letter = [0u8, 4, 18, 19][index % 4];
            candidates.push(ScoredPlacement {
                // Repeated scores force the secondary score/tie ordering to
                // decide support membership at several candidate boundaries.
                score: [8, 12, 8, 12, 5, 5][index % 6],
                main_word: format!("W{index}"),
                words: vec![format!("W{index}")],
                row,
                col,
                horizontal: index % 2 == 0,
                placements: vec![(row, col, letter, false)],
            });
        }

        let deadline = Instant::now() + Duration::from_secs(10);
        for rotation in [0usize, 1, 7, 13, 23] {
            let mut ordered = candidates.clone();
            ordered.rotate_left(rotation);
            for width in [1usize, 2, 3, 7, 12, 24, 30] {
                let (legacy, legacy_interrupted) = rank_equity_pool_until(
                    &board,
                    &rack,
                    &ordered,
                    width,
                    "equity_score_union",
                    deadline,
                    false,
                );
                let (cached, cached_interrupted) = rank_equity_pool_until(
                    &board,
                    &rack,
                    &ordered,
                    width,
                    "equity_score_union",
                    deadline,
                    true,
                );

                assert!(!legacy_interrupted);
                assert!(!cached_interrupted);
                assert_eq!(
                    cached.iter().map(placement_identity).collect::<Vec<_>>(),
                    legacy.iter().map(placement_identity).collect::<Vec<_>>(),
                    "cached/legacy support differs at rotation={rotation}, width={width}"
                );
            }
        }
    }

    #[test]
    fn cached_union_zero_width_skips_equity_and_preserves_expired_deadline() {
        let board = [0u8; CELLS];
        let rack = [0i32; 27];
        let plays = plays();

        let (empty, completed_interrupted) = rank_equity_pool_until(
            &board,
            &rack,
            &plays,
            0,
            "equity_score_union",
            Instant::now() + Duration::from_secs(1),
            true,
        );
        assert!(empty.is_empty());
        assert!(!completed_interrupted);

        let (empty, expired_interrupted) = rank_equity_pool_until(
            &board,
            &rack,
            &plays,
            0,
            "equity_score_union",
            Instant::now() - Duration::from_millis(1),
            true,
        );
        assert!(empty.is_empty());
        assert!(expired_interrupted);
    }

    #[test]
    fn expired_ranker_returns_interruption_without_invalid_moves() {
        let board = [0u8; CELLS];
        let rack = [0i32; 27];
        let plays = plays();
        let (partial, interrupted) = rank_equity_pool_until(
            &board,
            &rack,
            &plays,
            2,
            "equity_score_union",
            Instant::now() - Duration::from_millis(1),
            true,
        );

        assert!(interrupted);
        assert!(partial.is_empty());
        assert!(plays.iter().all(|play| {
            play.placements
                .iter()
                .all(|(row, col, _, _)| *row < 15 && *col < 15)
        }));
    }
}

#[cfg(test)]
mod uniform_union_deadline_tests {
    use super::uniform_union_selection_counts;

    #[test]
    fn incomplete_round_uses_equity_fallback_without_erasing_work_telemetry() {
        let actual_visits = vec![3, 3, 2, 1];
        let selection_visits = uniform_union_selection_counts(&actual_visits, false);

        assert_eq!(selection_visits, vec![0, 0, 0, 0]);
        assert_eq!(actual_visits, vec![3, 3, 2, 1]);
    }

    #[test]
    fn complete_round_keeps_completed_candidate_evidence() {
        let actual_visits = vec![3, 3, 3, 3];

        assert_eq!(
            uniform_union_selection_counts(&actual_visits, true),
            actual_visits
        );
    }
}

#[cfg(test)]
mod rack_point_cv_tests {
    use super::{rack_points_and_expectation, Tile, LETTER_VALUES};

    #[test]
    fn face_points_and_uniform_mean_include_blanks_as_zero() {
        let unseen = vec![
            ("A".to_string(), 2),
            ("E".to_string(), 1),
            ("?".to_string(), 1),
            ("Z".to_string(), 1),
        ];
        let (sampled, expected) =
            rack_points_and_expectation(&["Z".into(), "?".into()], &unseen, 2);
        assert_eq!(sampled, 10.0);
        assert_eq!(expected, 5.2);
        let (blank_sampled, _) = rack_points_and_expectation(&["a".into(), "?".into()], &unseen, 2);
        assert_eq!(blank_sampled, 0.0);
        let tiny = vec![
            "A".to_string(),
            "E".to_string(),
            "?".to_string(),
            "Z".to_string(),
        ];
        let tiny_unseen = tiny
            .iter()
            .cloned()
            .map(|token| (token, 1))
            .collect::<Vec<_>>();
        let mean = tiny
            .iter()
            .map(|token| {
                Tile::from_token(token)
                    .filter(|tile| !tile.is_blank)
                    .map(|tile| LETTER_VALUES[tile.letter_idx as usize] as f64)
                    .unwrap_or(0.0)
            })
            .sum::<f64>()
            * 2.0
            / tiny.len() as f64;
        let mut centered_sum = 0.0;
        let mut combinations = 0;
        for left in 0..tiny.len() {
            for right in left + 1..tiny.len() {
                let (points, expected) = rack_points_and_expectation(
                    &[tiny[left].clone(), tiny[right].clone()],
                    &tiny_unseen,
                    2,
                );
                assert_eq!(expected, mean);
                centered_sum += points - expected;
                combinations += 1;
            }
        }
        assert_eq!(combinations, 6);
        assert!(centered_sum.abs() < 1e-12);

        let sample_pairs = (0..tiny.len())
            .flat_map(|left| (left + 1..tiny.len()).map(move |right| (left, right)))
            .collect::<Vec<_>>();
        let raw = sample_pairs
            .iter()
            .map(|&(left, right)| {
                let x = rack_points_and_expectation(
                    &[tiny[left].clone(), tiny[right].clone()],
                    &tiny_unseen,
                    2,
                )
                .0;
                -2.0 * x
            })
            .collect::<Vec<_>>();
        let adjusted = sample_pairs
            .iter()
            .map(|&(left, right)| {
                let x = rack_points_and_expectation(
                    &[tiny[left].clone(), tiny[right].clone()],
                    &tiny_unseen,
                    2,
                )
                .0;
                -2.0 * x + x - mean
            })
            .collect::<Vec<_>>();
        let variance = |values: &[f64]| {
            let avg = values.iter().sum::<f64>() / values.len() as f64;
            values
                .iter()
                .map(|value| (value - avg).powi(2))
                .sum::<f64>()
                / values.len() as f64
        };
        assert!(variance(&adjusted) < variance(&raw));
    }
}

#[cfg(test)]
mod parallel_root_scheduler_tests {
    use super::{ParallelRootScheduler, ParallelTrialJob, TopTwoRootScheduler};

    fn job(candidate_index: usize, candidate_trial_index: usize) -> ParallelTrialJob {
        ParallelTrialJob {
            candidate_index,
            candidate_trial_index,
            sampled: Vec::new(),
            draw_order: Vec::new(),
            bingo_stratum: None,
        }
    }

    #[test]
    fn wu_uct_tracks_in_flight_counts_and_conserves_budget() {
        let queues = (0..12)
            .map(|root| (0..128).map(|trial| job(root, trial)).collect())
            .collect();
        let mut scheduler = ParallelRootScheduler::new(queues, 768, 8, 26.0);
        let mut in_flight = Vec::new();
        for expected_root in 0..4 {
            let selected = scheduler.reserve().unwrap();
            assert_eq!(selected.candidate_index, expected_root);
            in_flight.push(selected.candidate_index);
        }
        assert_eq!(scheduler.in_flight.iter().sum::<usize>(), 4);
        for root in in_flight.drain(..) {
            scheduler.complete(root, if root == 0 { 100.0 } else { 0.0 });
        }
        while scheduler.assigned < scheduler.budget {
            let selected = scheduler.reserve().unwrap();
            let root = selected.candidate_index;
            scheduler.complete(root, if root == 0 { 100.0 } else { 0.0 });
        }
        let total: usize = scheduler.visits.iter().sum();
        assert_eq!(total, 768);
        assert!(scheduler.visits.iter().all(|&n| (8..=128).contains(&n)));
        assert_eq!(scheduler.visits[0], 128);
        assert_eq!(scheduler.in_flight.iter().sum::<usize>(), 0);
        assert_eq!(scheduler.peak_in_flight, 4);
        assert!(scheduler
            .visits
            .iter()
            .enumerate()
            .all(|(i, &n)| i == 0 || n < 128));
    }

    #[test]
    fn top_two_thompson_is_deterministic_and_conserves_fixed_budget() {
        fn run(seed: u64) -> (Vec<usize>, usize) {
            let queues = (0..24)
                .map(|root| (0..64).map(|trial| job(root, trial)).collect())
                .collect();
            let mut scheduler = TopTwoRootScheduler::new(queues, 768, 8, seed);
            while scheduler.assigned < scheduler.budget {
                let selected = scheduler.reserve().expect("budget has available jobs");
                let root = selected.candidate_index;
                let trial = selected.candidate_trial_index;
                let value = if root == 0 { 80.0 } else { 0.0 }
                    + ((root * 17 + trial * 13) % 19) as f64
                    - 9.0;
                scheduler.complete(root, value);
            }
            (scheduler.visits, scheduler.peak_in_flight)
        }

        let (visits, peak) = run(123456);
        assert_eq!((visits.clone(), peak), run(123456));
        assert_eq!(visits.iter().sum::<usize>(), 768);
        assert!(visits.iter().all(|&count| (8..=64).contains(&count)));
        assert_eq!(visits[0], 64);
        assert!(visits.iter().skip(1).any(|&count| count < 64));
    }
}

#[cfg(test)]
mod gumbel_root_policy_tests {
    use super::{
        gumbel_final_scores, gumbel_rank_prior, gumbel_select_roots, normalized_mean_ranks,
    };

    #[test]
    fn rank_prior_is_inverse_rank_and_normalized() {
        let prior = gumbel_rank_prior(16);
        let mass = prior.iter().map(|value| value.exp()).sum::<f64>();
        assert!((mass - 1.0).abs() < 1e-12);
        assert!((prior[0].exp() / prior[1].exp() - 2.0).abs() < 1e-12);
    }

    #[test]
    fn gumbel_top_k_is_distinct_and_ties_keep_static_rank_order() {
        let logits = vec![1.0; 16];
        let selected = gumbel_select_roots(&logits, 12);
        assert_eq!(selected, (0..12).collect::<Vec<_>>());
        assert_eq!(
            selected
                .iter()
                .copied()
                .collect::<std::collections::HashSet<_>>()
                .len(),
            12
        );
    }

    #[test]
    fn q_rank_normalization_averages_ties_and_uses_half_for_all_ties() {
        let ranks = normalized_mean_ranks(&[Some(-3.0), Some(-1.0), Some(-1.0), Some(8.0)]);
        assert_eq!(ranks, vec![0.0, 0.5, 0.5, 1.0]);
        assert_eq!(
            normalized_mean_ranks(&[Some(4.0), Some(4.0)]),
            vec![0.5, 0.5]
        );
        assert_eq!(normalized_mean_ranks(&[None, None]), vec![0.5, 0.5]);
    }

    #[test]
    fn final_root_score_reuses_prior_gumbel_logit_and_adds_q_rank() {
        assert_eq!(
            gumbel_final_scores(&[0.2, -0.1, 1.0], &[0.0, 0.5, 0.25]),
            vec![0.2, 0.4, 1.25]
        );
    }
}

#[cfg(test)]
mod bingo_sampling_tests {
    use super::{
        bingo_pattern_weights, board_bingo_trial_is_bingo, choose_u128, parallel_value_or_fallback,
        stable_parallel_job_results,
    };
    use std::collections::BTreeSet;

    #[test]
    fn hypergeometric_bingo_mass_matches_tiny_bag_enumeration_and_weighted_payoff() {
        let unseen = vec![
            ("A".to_string(), 4),
            ("B".to_string(), 2),
            ("C".to_string(), 1),
            ("?".to_string(), 1),
        ];
        let mut first = [0u8; 27];
        first[0] = 4;
        first[1] = 2;
        first[2] = 1;
        let mut second = [0u8; 27];
        second[0] = 3;
        second[1] = 2;
        second[2] = 1;
        second[26] = 1;
        let patterns = BTreeSet::from([first, second]);
        let (weighted, mass, total) = bingo_pattern_weights(&unseen, &patterns);
        assert_eq!(total, choose_u128(8, 7));
        assert_eq!(mass, 5);
        assert_eq!(weighted.len(), 2);
        let weights: std::collections::BTreeMap<_, _> = weighted.into_iter().collect();
        assert_eq!(weights[&first], 1);
        assert_eq!(weights[&second], 4);

        // Enumerate all eight equally likely physical seven-tile draws by the
        // identity of the one omitted tile. Compare weighted conditional means.
        let mut bingo_payoffs = Vec::new();
        let mut other_payoffs = Vec::new();
        let physical = [0usize, 0, 0, 0, 1, 1, 2, 26];
        for omitted in 0..physical.len() {
            let mut rack = [0u8; 27];
            for (i, tile) in physical.iter().enumerate() {
                if i != omitted {
                    rack[*tile] += 1;
                }
            }
            let payoff = rack[0] as f64 * 2.0
                + rack[1] as f64 * 3.0
                + rack[2] as f64 * 5.0
                + rack[26] as f64 * 11.0;
            if patterns.contains(&rack) {
                bingo_payoffs.push(payoff);
            } else {
                other_payoffs.push(payoff);
            }
        }
        let p = mass as f64 / total as f64;
        let stratified = p * bingo_payoffs.iter().sum::<f64>() / bingo_payoffs.len() as f64
            + (1.0 - p) * other_payoffs.iter().sum::<f64>() / other_payoffs.len() as f64;
        let uniform = (bingo_payoffs.iter().sum::<f64>() + other_payoffs.iter().sum::<f64>()) / 8.0;
        assert!((stratified - uniform).abs() < 1e-12);
        // These are the exact conditional selection frequencies used by the
        // weighted sampler: one fifth and four fifths within the bingo class.
        assert!((weights[&first] as f64 / mass as f64 - 0.2).abs() < 1e-12);
        assert!((weights[&second] as f64 / mass as f64 - 0.8).abs() < 1e-12);
    }

    #[test]
    fn sixty_four_trial_schedule_balances_supported_classes_and_handles_degenerate_mass() {
        let split: Vec<_> = (0..64)
            .map(|trial| board_bingo_trial_is_bingo(trial, 3, 10))
            .collect();
        assert_eq!(split.iter().filter(|&&is_bingo| is_bingo).count(), 32);
        assert_eq!(split.iter().filter(|&&is_bingo| !is_bingo).count(), 32);
        assert!((0..64).all(|trial| !board_bingo_trial_is_bingo(trial, 0, 10)));
        assert!((0..64).all(|trial| board_bingo_trial_is_bingo(trial, 10, 10)));
        assert!(!(0..64).any(|trial| board_bingo_trial_is_bingo(trial, 0, 0)));
    }

    #[test]
    fn parallel_results_reduce_in_stable_job_order_and_fallback_only_when_capped() {
        let unordered = vec![(3, Some(4.0)), (0, Some(1.0)), (2, None), (1, Some(2.0))];
        let expected = vec![(0, Some(1.0)), (1, Some(2.0)), (2, None), (3, Some(4.0))];
        assert_eq!(stable_parallel_job_results(unordered), expected);
        assert_eq!(
            parallel_value_or_fallback(Some(7.0), || panic!("unused fallback")),
            (7.0, false)
        );
        assert_eq!(parallel_value_or_fallback(None, || -3.0), (-3.0, true));
    }
}

#[cfg(test)]
mod clock_allocation_tests {
    use super::{
        balanced_equal_budget_halving_schedule, branch_complexity_cap,
        equal_budget_halving_rounds, move_stability_clear_leader,
        move_stability_leader, progressive_widening_active_roots, ucbv_next, ucbv_reward,
        uniform_total_next,
    };

    #[test]
    fn branch_complexity_clock_is_bounded_and_uses_both_root_signals() {
        assert_eq!(branch_complexity_cap(1200.0, 12, 0.0), 1200.0);
        assert_eq!(branch_complexity_cap(1200.0, 48, 0.0), 1800.0);
        assert_eq!(branch_complexity_cap(1200.0, 12, 100.0), 600.0);
        assert!(branch_complexity_cap(1200.0, 1, 0.0) >= 600.0);
        assert!(branch_complexity_cap(1200.0, usize::MAX, 0.0) <= 1800.0);
    }

    #[test]
    fn move_stability_requires_minimum_rounds_and_three_matching_leaders() {
        let samples = vec![vec![10.0; 16], vec![0.0; 16]];
        assert_eq!(
            move_stability_leader(&samples).map(|(leader, _)| leader),
            Some(0)
        );
        assert_eq!(move_stability_clear_leader(&[0, 0, 0], &samples), None);
        assert_eq!(
            move_stability_clear_leader(&[1, 0, 0, 0], &samples),
            Some(0)
        );
        assert_eq!(move_stability_clear_leader(&[0, 0, 1, 0], &samples), None);
    }

    #[test]
    fn move_stability_confidence_gap_blocks_noisy_leader_and_accepts_clear_leader() {
        let noisy = vec![vec![0.0, 10.0, 0.0, 10.0], vec![4.9, 5.1, 4.9, 5.1]];
        assert_eq!(move_stability_clear_leader(&[0, 0, 0, 0], &noisy), None);

        let clear = vec![vec![10.0; 16], vec![0.0; 16]];
        assert_eq!(move_stability_clear_leader(&[0, 0, 0, 0], &clear), Some(0));
    }

    #[test]
    fn progressive_widening_adds_one_root_each_eight_trials_and_stops_at_twelve() {
        let schedule: Vec<usize> = (0..=96)
            .map(|trials| progressive_widening_active_roots(trials, 12))
            .collect();
        assert_eq!(schedule[0], 4);
        assert_eq!(schedule[7], 4);
        assert_eq!(schedule[8], 5);
        assert_eq!(schedule[16], 6);
        assert_eq!(schedule[63], 11);
        assert_eq!(schedule[64], 12);
        assert_eq!(schedule[96], 12);
        assert!(schedule.windows(2).all(|pair| pair[0] <= pair[1]));
        assert!(schedule.iter().all(|&roots| (4..=12).contains(&roots)));
    }

    #[test]
    fn ucbv_uses_clipped_unit_range_rewards_and_empirical_variance() {
        assert_eq!(ucbv_reward(-513.0), 0.0);
        assert_eq!(ucbv_reward(0.0), 0.5);
        assert_eq!(ucbv_reward(513.0), 1.0);

        let samples = vec![vec![240.0, 260.0], vec![0.0, 512.0]];
        assert_eq!(ucbv_next(&samples, 48), 1);
    }

    #[test]
    fn uniform_total_breaks_visit_ties_by_candidate_order() {
        assert_eq!(uniform_total_next(&[1, 1, 0, 1]), 2);
        assert_eq!(uniform_total_next(&[2, 2, 1, 1]), 2);
    }

    #[test]
    fn equal_budget_paired_halving_matches_twelve_by_eight_uniform_budget() {
        let active = [12usize, 6, 3, 2];
        let rounds: Vec<usize> = active
            .iter()
            .map(|&n| equal_budget_halving_rounds(12, 8, n).unwrap())
            .collect();
        assert_eq!(rounds, [2, 4, 8, 12]);
        assert_eq!(
            active
                .iter()
                .zip(&rounds)
                .map(|(n, r)| n * r)
                .sum::<usize>(),
            96
        );
        assert_eq!(equal_budget_halving_rounds(12, 8, 1), None);
    }

    #[test]
    fn paired_halving_supports_runtime_candidate_counts_below_configured_maximum() {
        for candidate_count in 2usize..=12 {
            let mut active_count = candidate_count;
            let mut total_work = 0usize;
            while active_count > 1 {
                let rounds = equal_budget_halving_rounds(candidate_count, 8, active_count).unwrap();
                assert!(rounds > 0, "candidate_count={candidate_count}");
                total_work += active_count * rounds;
                active_count = (active_count + 1) / 2;
            }
            assert_eq!(
                total_work,
                candidate_count * 8,
                "candidate_count={candidate_count}"
            );
        }
    }

    #[test]
    fn equal_budget_paired_halving_twelve_trial_schedule_is_144_calls() {
        let active = [12usize, 6, 3, 2];
        let rounds: Vec<usize> = active
            .iter()
            .map(|&n| equal_budget_halving_rounds(12, 12, n).unwrap())
            .collect();
        assert_eq!(rounds, [3, 6, 12, 18]);
        let mut visits = vec![0usize; 12];
        let mut survivors: Vec<usize> = (0..12).collect();
        for count in rounds {
            for &root in &survivors {
                visits[root] += count;
            }
            survivors.truncate((survivors.len() + 1) / 2);
        }
        visits.sort_unstable();
        assert_eq!(visits, [3, 3, 3, 3, 3, 3, 9, 9, 9, 21, 39, 39]);
        assert_eq!(visits.iter().sum::<usize>(), 144);
    }

    #[test]
    fn balanced_wide_halving_has_exact_positive_work_for_all_union_widths() {
        for candidate_count in 2..=64 {
            let schedule = balanced_equal_budget_halving_schedule(candidate_count, 8).unwrap();
            let mut active = candidate_count;
            let mut allocated = 0usize;
            for rounds in schedule {
                assert!(rounds > 0);
                allocated += active * rounds;
                active = (active + 1) / 2;
            }
            assert_eq!(active, 1);
            assert_eq!(allocated, candidate_count * 8, "k={candidate_count}");
        }
    }

    #[test]
    fn balanced_wide_halving_supports_fixed_24_by_4_work() {
        let schedule = balanced_equal_budget_halving_schedule(24, 4).unwrap();
        assert_eq!(schedule, vec![1, 1, 3, 6, 12]);
        assert_eq!(
            24 * schedule[0]
                + 12 * schedule[1]
                + 6 * schedule[2]
                + 3 * schedule[3]
                + 2 * schedule[4],
            96
        );
    }

    #[test]
    fn balanced_halving_preserves_the_existing_twelve_by_eight_schedule() {
        assert_eq!(
            balanced_equal_budget_halving_schedule(12, 8),
            Some(vec![2, 4, 8, 12])
        );
        assert_eq!(balanced_equal_budget_halving_schedule(1, 8), None);
        assert_eq!(balanced_equal_budget_halving_schedule(24, 0), None);
    }
}

#[cfg(test)]
mod lower_tail_cvar_tests {
    use super::{empirical_lower_cvar, empirical_upper_cvar, margin_cvar_state_band};

    #[test]
    fn lower_quartile_uses_sorted_observations_and_fractional_boundary_mass() {
        assert_eq!(empirical_lower_cvar(&[4.0, 1.0, 3.0, 2.0], 0.5), Some(1.5));
        assert_eq!(
            empirical_lower_cvar(&[4.0, 1.0, 3.0, 2.0], 0.375),
            Some(4.0 / 3.0)
        );
    }

    #[test]
    fn lower_tail_handles_ties_and_rejects_invalid_inputs() {
        assert_eq!(empirical_lower_cvar(&[7.0; 16], 0.25), Some(7.0));
        assert_eq!(empirical_lower_cvar(&[], 0.25), None);
        assert_eq!(empirical_lower_cvar(&[1.0], 0.0), None);
        assert_eq!(empirical_lower_cvar(&[1.0], 1.1), None);
    }

    #[test]
    fn upper_tail_uses_sorted_observations_and_fractional_boundary_mass() {
        assert_eq!(empirical_upper_cvar(&[4.0, 1.0, 3.0, 2.0], 0.5), Some(3.5));
        assert_eq!(
            empirical_upper_cvar(&[4.0, 1.0, 3.0, 2.0], 0.375),
            Some(11.0 / 3.0)
        );
        assert_eq!(empirical_upper_cvar(&[7.0; 16], 0.25), Some(7.0));
        assert_eq!(empirical_upper_cvar(&[], 0.25), None);
        assert_eq!(empirical_upper_cvar(&[1.0], 0.0), None);
    }

    #[test]
    fn margin_cvar_bands_use_the_preregistered_scale_and_inclusive_edges() {
        assert_eq!(margin_cvar_state_band(26.0, 0), 1);
        assert_eq!(margin_cvar_state_band(-10.0, 0), -1);
        assert_eq!(margin_cvar_state_band(25.99, 0), 2);
        assert_eq!(margin_cvar_state_band(-9.99, 0), 2);
    }
}

#[cfg(test)]
mod implicit_minimax_backup_tests {
    use super::{
        draw_tiles, imm_backup_add_reply, imm_backup_coverage_active, imm_backup_mean,
        imm_backup_mix, imm_backup_response_value, imm_backup_trial_value_with_interrupt_check,
        imm_backup_worst_response, rack_counts_from_tokens, subtract_keys_bag, unseen_to_bag,
    };
    use crate::board::{pack_cross_masks, CELLS};
    use crate::movegen::{generate_plays_best, generate_plays_best_static_equity};
    use crate::score::ScoredPlacement;
    use crate::trie::Trie;
    use pyo3::prelude::*;
    use std::time::Instant;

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

    #[test]
    fn fixed_mix_chance_mean_minimax_and_coverage_gates_match_preregistration() {
        assert_eq!(imm_backup_mix(80.0, 0.0), 60.0);
        assert_eq!(imm_backup_mean(&[90.0, -30.0]), Some(30.0));
        assert_eq!(imm_backup_worst_response(&[12.0, -7.0]), Some(-7.0));
        assert_eq!(imm_backup_mean(&[]), None);
        assert!(!imm_backup_coverage_active(&[16, 15, 15]));
        assert!(imm_backup_coverage_active(&[16, 16, 0]));
    }

    #[test]
    fn static_equity_and_max_score_replies_are_legal_and_worst_root_line_is_selected() {
        let trie = test_trie(&["AT", "TA", "CAT", "ACT", "TAC", "CTA", "TACT"]);
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = 3; // C
        let opp = rack_counts_from_tokens(&["A".to_string(), "T".to_string(), "A".to_string()]);
        let own = rack_counts_from_tokens(&["C".to_string(), "A".to_string(), "T".to_string()]);
        let masks = pack_cross_masks(&board, &trie);
        let score_reply = generate_plays_best(&board, &opp, &masks, &trie).best;
        let equity_reply = generate_plays_best_static_equity(&board, &opp, &masks, &trie).best;
        assert!(score_reply.is_some());
        assert!(equity_reply.is_some());
        let mut deduplicated = Vec::new();
        imm_backup_add_reply(&mut deduplicated, score_reply.clone());
        imm_backup_add_reply(&mut deduplicated, score_reply.clone());
        assert_eq!(deduplicated.len(), 1);
        let root = ScoredPlacement {
            score: 10,
            main_word: "AT".to_string(),
            words: vec!["AT".to_string()],
            row: 7,
            col: 7,
            horizontal: true,
            placements: vec![(7, 7, 0, false)],
        };
        let mut values = Vec::new();
        for reply in [score_reply, equity_reply].into_iter().flatten() {
            assert!(reply
                .placements
                .iter()
                .all(|(row, col, _, _)| board[row * 15 + col] == 0));
            values.push(imm_backup_response_value(
                root.score,
                Some(&reply),
                &opp,
                &own,
                &board,
                &trie,
            ));
        }
        assert_eq!(
            imm_backup_worst_response(&values),
            values.iter().copied().reduce(f64::min)
        );
        let pass_value = imm_backup_response_value(root.score, None, &opp, &own, &board, &trie);
        assert!(pass_value.is_finite());
    }

    #[test]
    fn sampled_rack_and_root_refill_conserve_the_tiny_physical_bag() {
        Python::initialize();
        Python::attach(|py| {
            let unseen = vec![
                ("A".to_string(), 1),
                ("B".to_string(), 1),
                ("C".to_string(), 1),
            ];
            let mut bag = unseen_to_bag(&unseen);
            let sampled = vec!["A".to_string()];
            assert!(subtract_keys_bag(&mut bag, &sampled));
            let random = PyModule::import(py, "random").unwrap();
            let rng = random.getattr("Random").unwrap().call1((7,)).unwrap();
            let state = rng.call_method0("getstate").unwrap().unbind();
            let (drawn, _) = draw_tiles(py, &mut bag, 2, state).unwrap();
            assert_eq!(drawn.len(), 2);
            assert!(bag.is_empty());
            let mut total = sampled;
            total.extend(drawn);
            total.sort();
            assert_eq!(total, vec!["A", "B", "C"]);
        });
    }

    #[test]
    fn interruption_after_reply_generation_discards_the_incomplete_world() {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&["AT", "TA", "CAT", "ACT", "TAC", "CTA", "TACT"]);
            let mut board = [0u8; CELLS];
            board[7 * 15 + 7] = 3; // C
            board[7 * 15 + 8] = 1; // Root's placed A
            let root = ScoredPlacement {
                score: 2,
                main_word: "CA".to_string(),
                words: vec!["CA".to_string()],
                row: 7,
                col: 7,
                horizontal: true,
                placements: vec![(7, 8, 0, false)],
            };
            let rack = rack_counts_from_tokens(&["A".to_string(), "T".to_string()]);
            let unseen = vec![
                ("A".to_string(), 1),
                ("T".to_string(), 1),
                ("E".to_string(), 1),
                ("R".to_string(), 1),
            ];
            let sampled = vec!["A".to_string(), "T".to_string()];
            let rng = PyModule::import(py, "random")
                .unwrap()
                .getattr("Random")
                .unwrap()
                .call1((19,))
                .unwrap();
            let state = rng.call_method0("getstate").unwrap().unbind();
            let mut bag = Vec::new();
            let mut checks = 0;
            let result = imm_backup_trial_value_with_interrupt_check(
                py,
                &root,
                &board,
                &rack,
                &sampled,
                &unseen,
                &mut bag,
                2,
                Instant::now(),
                6000.0,
                state,
                &trie,
                || {
                    checks += 1;
                    checks == 5
                },
            )
            .unwrap();
            assert!(result.is_none());
            assert_eq!(checks, 5); // Expired after reply generation, before continuation.
        });
    }
}

#[cfg(test)]
mod incremental_cross_mask_trial_tests {
    use super::{
        apply_placements, depth2_trial_value, prepare_depth2_root_masks, rack_counts_from_tokens,
        CROSS_MASK_ENTRIES_UPDATED, INCREMENTAL_CROSS_MASKS_ENABLED,
    };
    use crate::board::{pack_cross_masks, CELLS};
    use crate::movegen::MovegenContextCacheGuard;
    use crate::score::ScoredPlacement;
    use crate::trie::Trie;
    use pyo3::prelude::*;
    use std::cell::Cell;
    use std::time::Instant;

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

    #[test]
    fn candidate_root_masks_match_full_rebuild_for_multiple_plays() {
        let trie = test_trie(&["CA", "CAT", "CAR"]);
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = b'C' - b'A' + 1;
        let plays = vec![
            ScoredPlacement {
                score: 2,
                main_word: "CA".to_string(),
                words: vec!["CA".to_string()],
                row: 7,
                col: 7,
                horizontal: true,
                placements: vec![(7, 8, b'A' - b'A', false)],
            },
            ScoredPlacement {
                score: 0,
                main_word: "CA".to_string(),
                words: vec!["CA".to_string()],
                row: 7,
                col: 7,
                horizontal: false,
                placements: vec![(8, 7, b'A' - b'A', true)],
            },
            ScoredPlacement {
                score: 0,
                main_word: String::new(),
                words: Vec::new(),
                row: 0,
                col: 0,
                horizontal: true,
                placements: Vec::new(),
            },
        ];
        let afters = plays
            .iter()
            .map(|play| apply_placements(&board, &play.placements))
            .collect::<Vec<_>>();

        INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(false));
        CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
        let rebuilt = prepare_depth2_root_masks(&board, &afters, &plays, &trie, false);
        assert_eq!(CROSS_MASK_ENTRIES_UPDATED.with(Cell::get), 0);

        INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(true));
        CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
        let incremental = prepare_depth2_root_masks(&board, &afters, &plays, &trie, true);
        let updates = CROSS_MASK_ENTRIES_UPDATED.with(Cell::get);
        INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(false));

        assert!(updates > 0);
        assert_eq!(incremental, rebuilt);
    }

    #[test]
    fn opponent_leave_charge_uses_retained_tiles_not_refill() {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&["AT", "ATE"]);
            let before = [0u8; CELLS];
            let root = ScoredPlacement {
                score: 4, main_word: "AT".into(), words: vec!["AT".into()],
                row: 7, col: 7, horizontal: true,
                placements: vec![(7, 7, 0, false), (7, 8, 19, false)],
            };
            let after = apply_placements(&before, &root.placements);
            let masks = pack_cross_masks(&after, &trie);
            let own = rack_counts_from_tokens(&["A".into(), "T".into(), "S".into()]);
            let sampled = vec!["E".to_string(), "S".to_string()];
            let expected_charge = super::rack_counts_to_leave(
                &rack_counts_from_tokens(&["S".into()])
            );
            assert_ne!(expected_charge, 0.0);
            for refill_face in ["B", "Z"] {
                let unseen = vec![("E".into(), 1), ("S".into(), 1), (refill_face.into(), 6)];
                let draws = vec![refill_face.to_string(); 6];
                let evaluate = |charge| {
                    depth2_trial_value(
                        py, &after, &root, &own, &unseen, &mut Vec::new(), 6,
                        &sampled, Some(&draws), false, charge, 0, 2,
                        0, 10.0, false, Instant::now(), f64::INFINITY,
                        py.None(), &masks, &trie,
                    ).unwrap()
                };
                let (uncharged, complete, _) = evaluate(false);
                assert!(complete);
                let (charged, complete, _) = evaluate(true);
                assert!(complete);
                assert!((uncharged - charged - expected_charge).abs() < 1e-9,
                    "opponent's retained S must be charged before {refill_face} refill");
            }
        });
    }

    #[test]
    fn depth2_trial_value_matches_with_incremental_masks_enabled() {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&[
                "AT", "AR", "CA", "CAR", "CAT", "RA", "TA", "TAR", "ART", "RAT",
            ]);
            let mut before = [0u8; CELLS];
            before[7 * 15 + 7] = b'C' - b'A' + 1;
            let root_play = ScoredPlacement {
                score: 2,
                main_word: "CA".to_string(),
                words: vec!["CA".to_string()],
                row: 7,
                col: 7,
                horizontal: true,
                placements: vec![(7, 8, b'A' - b'A', false)],
            };
            let after = apply_placements(&before, &root_play.placements);
            let root_masks = pack_cross_masks(&after, &trie);
            let rack = rack_counts_from_tokens(&["A".into(), "T".into(), "R".into()]);
            // Leave an unplayable Q so opponent cannot empty the rack on a
            // bagless reply. Terminal rack-out is covered by the dedicated
            // diagnostic; this fixture must reach own-response mask updates.
            let unseen = vec![
                ("A".to_string(), 1),
                ("Q".to_string(), 1),
                ("R".to_string(), 1),
                ("T".to_string(), 1),
            ];
            let sampled = vec!["T".to_string(), "A".to_string(), "R".to_string(), "Q".to_string()];
            let mut bag = Vec::new();

            INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(false));
            CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
            let (rebuilt_value, rebuilt_complete, _) = depth2_trial_value(
                py,
                &after,
                &root_play,
                &rack,
                &unseen,
                &mut bag,
                0,
                &sampled,
                None,
                false,
                false,
                0,
                2,
                0,
                10.0,
                false,
                Instant::now(),
                f64::INFINITY,
                py.None(),
                &root_masks,
                &trie,
            )
            .unwrap();
            assert!(rebuilt_complete);
            assert_eq!(CROSS_MASK_ENTRIES_UPDATED.with(Cell::get), 0);

            INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(true));
            CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
            let (incremental_value, incremental_complete, _) = depth2_trial_value(
                py,
                &after,
                &root_play,
                &rack,
                &unseen,
                &mut bag,
                0,
                &sampled,
                None,
                false,
                false,
                0,
                2,
                0,
                10.0,
                false,
                Instant::now(),
                f64::INFINITY,
                py.None(),
                &root_masks,
                &trie,
            )
            .unwrap();
            let incremental_updates = CROSS_MASK_ENTRIES_UPDATED.with(Cell::get);
            INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(false));

            assert!(incremental_complete);
            assert!(
                incremental_updates > 0,
                "fixture did not exercise incremental updates"
            );
            assert_eq!(incremental_value, rebuilt_value);

            INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(true));
            CROSS_MASK_ENTRIES_UPDATED.with(|count| count.set(0));
            let context_guard = MovegenContextCacheGuard::new(true);
            let (combined_value, combined_complete, _) = depth2_trial_value(
                py,
                &after,
                &root_play,
                &rack,
                &unseen,
                &mut bag,
                0,
                &sampled,
                None,
                false,
                false,
                0,
                2,
                0,
                10.0,
                false,
                Instant::now(),
                f64::INFINITY,
                py.None(),
                &root_masks,
                &trie,
            )
            .unwrap();
            let combined_updates = CROSS_MASK_ENTRIES_UPDATED.with(Cell::get);
            let (contexts_built, contexts_reused) = context_guard.stats();
            drop(context_guard);
            INCREMENTAL_CROSS_MASKS_ENABLED.with(|enabled| enabled.set(false));

            assert!(combined_complete);
            assert!(combined_updates > 0);
            assert!(contexts_built > 0);
            assert_eq!(combined_value, rebuilt_value);
            assert_eq!(
                contexts_reused, 0,
                "single fixed world should not reuse a board"
            );
        });
    }

}

#[cfg(test)]
mod diagnostic_fixed_draw_trial_tests {
    use super::{
        apply_placements, complete_depth2_trial_or_none, depth2_trial_value,
        diagnostic_legacy_depth2_trial_value_fixed_draw, rack_counts_from_tokens, Depth2TrialFold,
    };
    use crate::board::{pack_cross_masks, CELLS};
    use crate::movegen::generate_plays_all;
    use crate::trie::Trie;
    use pyo3::prelude::*;
    use std::time::Instant;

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

    #[test]
    fn fixed_draw_wrapper_matches_explicit_world_depth2_trial_value() {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&[
                "AT", "AR", "CA", "CAR", "CAT", "RA", "TA", "TAR", "ART", "RAT",
            ]);
            let mut before = [0u8; CELLS];
            before[7 * 15 + 7] = b'C' - b'A' + 1;
            let rack = rack_counts_from_tokens(&["A".into(), "T".into(), "R".into()]);
            let masks = pack_cross_masks(&before, &trie);
            let root_play = generate_plays_all(&before, &rack, &masks, &trie)
                .plays
                .into_iter()
                .find(|play| play.placements.as_slice() == [(7, 8, 0, false)].as_slice())
                .expect("CA placement must be legal");
            let after = apply_placements(&before, &root_play.placements);
            let root_masks = pack_cross_masks(&after, &trie);
            let unseen = vec![
                ("?".to_string(), 1),
                ("A".to_string(), 1),
                ("B".to_string(), 1),
                ("C".to_string(), 1),
                ("E".to_string(), 1),
                ("Q".to_string(), 1),
                ("R".to_string(), 1),
                ("S".to_string(), 1),
                ("T".to_string(), 1),
            ];
            let sampled = vec![
                "?".to_string(),
                "T".to_string(),
                "A".to_string(),
                "R".to_string(),
                "Q".to_string(),
                "B".to_string(),
                "C".to_string(),
            ];
            let draw_order = vec!["E".to_string(), "S".to_string()];
            let mut bag = Vec::new();
            let (direct, direct_complete, _) = depth2_trial_value(
                py,
                &after,
                &root_play,
                &rack,
                &unseen,
                &mut bag,
                2,
                &sampled,
                Some(&draw_order),
                false,
                false,
                0,
                2,
                0,
                10.0,
                false,
                Instant::now(),
                f64::INFINITY,
                py.None(),
                &root_masks,
                &trie,
            )
            .unwrap();
            let (wrapped, wrapped_complete) = diagnostic_legacy_depth2_trial_value_fixed_draw(
                py,
                &before,
                &rack,
                &unseen,
                &sampled,
                &draw_order,
                &root_play.placements,
                py.None(),
                &trie,
            )
            .unwrap();
            assert!(direct_complete);
            assert!(wrapped_complete);
            assert!(direct.is_finite());
            assert!(wrapped.is_finite());
            assert_eq!(wrapped, direct);
        });
    }

    #[test]
    fn interrupted_inner_movegen_is_discarded_as_incomplete_trial() {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&[
                "AT", "AR", "CA", "CAR", "CAT", "RA", "TA", "TAR", "ART", "RAT",
            ]);
            let mut before = [0u8; CELLS];
            before[7 * 15 + 7] = b'C' - b'A' + 1;
            let rack = rack_counts_from_tokens(&["A".into(), "T".into(), "R".into()]);
            let masks = pack_cross_masks(&before, &trie);
            let play = generate_plays_all(&before, &rack, &masks, &trie)
                .plays
                .into_iter()
                .find(|play| play.placements.as_slice() == [(7, 8, 0, false)].as_slice())
                .expect("CA placement must be legal");
            let after = apply_placements(&before, &play.placements);
            let after_masks = pack_cross_masks(&after, &trie);
            let unseen = vec![("A".to_string(), 1), ("R".to_string(), 1), ("T".to_string(), 1)];
            let sampled = vec!["A".to_string(), "R".to_string(), "T".to_string()];
            let afters = vec![after];
            let after_masks_by_candidate = vec![after_masks];
            let mut bag = Vec::new();
            let mut rng = py.None();
            let expired = super::MovegenDeadlineGuard::new(Some(
                Instant::now() - std::time::Duration::from_millis(1),
            ));
            let result = complete_depth2_trial_or_none(
                py,
                &mut rng,
                Instant::now(),
                f64::INFINITY,
                0,
                &play,
                &sampled,
                None,
                &afters,
                &after_masks_by_candidate,
                &rack,
                &unseen,
                &mut bag,
                0,
                false,
                false,
                0,
                2,
                0,
                10.0,
                false,
                &trie,
            )
            .unwrap();
            assert!(expired.was_interrupted());
            assert!(matches!(result, Depth2TrialFold::Incomplete));
        });
    }

    fn unseen_nine_with_blank() -> Vec<(String, u32)> {
        vec![
            ("?".to_string(), 1),
            ("A".to_string(), 1),
            ("B".to_string(), 1),
            ("C".to_string(), 1),
            ("E".to_string(), 1),
            ("Q".to_string(), 1),
            ("R".to_string(), 1),
            ("S".to_string(), 1),
            ("T".to_string(), 1),
        ]
    }

    fn legal_seven_with_blank() -> Vec<String> {
        vec![
            "?".to_string(),
            "T".to_string(),
            "A".to_string(),
            "R".to_string(),
            "Q".to_string(),
            "B".to_string(),
            "C".to_string(),
        ]
    }

    fn assert_fixed_draw_value_error(
        unseen: &[(String, u32)],
        sampled: &[String],
        draw_order: &[String],
        needle: &str,
    ) {
        Python::initialize();
        Python::attach(|py| {
            let trie = test_trie(&["AT"]);
            let board = [0u8; CELLS];
            let rack = rack_counts_from_tokens(&["A".into()]);
            let err = diagnostic_legacy_depth2_trial_value_fixed_draw(
                py,
                &board,
                &rack,
                unseen,
                sampled,
                draw_order,
                &[],
                py.None(),
                &trie,
            )
            .unwrap_err();
            let message = err.to_string();
            assert!(
                message.contains(needle),
                "error {message:?} should contain {needle:?}"
            );
        });
    }

    #[test]
    fn fixed_draw_wrapper_rejects_wrong_rack_size() {
        let sampled = vec![
            "?".to_string(),
            "T".to_string(),
            "A".to_string(),
            "R".to_string(),
            "Q".to_string(),
            "B".to_string(),
        ];
        let draw_order = vec!["C".to_string(), "E".to_string(), "S".to_string()];
        assert_fixed_draw_value_error(
            &unseen_nine_with_blank(),
            &sampled,
            &draw_order,
            "exactly 7 legal tile tokens",
        );
    }

    #[test]
    fn fixed_draw_wrapper_rejects_overdrawn_rack() {
        let mut sampled = legal_seven_with_blank();
        sampled[1] = "?".to_string();
        let draw_order = vec!["T".to_string(), "E".to_string(), "S".to_string()];
        assert_fixed_draw_value_error(
            &unseen_nine_with_blank(),
            &sampled,
            &draw_order,
            "physical submultiset",
        );
    }

    #[test]
    fn fixed_draw_wrapper_rejects_wrong_missing_and_extra_residual() {
        let sampled = legal_seven_with_blank();
        let unseen = unseen_nine_with_blank();
        assert_fixed_draw_value_error(
            &unseen,
            &sampled,
            &["E".to_string(), "Z".to_string()],
            "remaining unseen physical multiset",
        );
        assert_fixed_draw_value_error(
            &unseen,
            &sampled,
            &["E".to_string()],
            "remaining unseen physical multiset",
        );
        assert_fixed_draw_value_error(
            &unseen,
            &sampled,
            &["E".to_string(), "S".to_string(), "A".to_string()],
            "remaining unseen physical multiset",
        );
    }
}

#[cfg(test)]
mod board_bingo_pattern_tests {
    use super::{bingo_pattern_weights, board_bingo_rack_patterns, non_bingo_pattern_weights};
    use crate::board::{pack_cross_masks, CELLS};
    use crate::trie::Trie;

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

    #[test]
    fn board_filter_keeps_only_racks_for_legal_all_seven_tile_bingos() {
        let mut board = [0u8; CELLS];
        board[7 * 15 + 7] = 1; // Existing A; ABCDEFGH uses seven rack tiles.
        let trie = test_trie(&["ABCDEFGH", "IJKLMNO"]);
        let masks = pack_cross_masks(&board, &trie);
        let patterns = board_bingo_rack_patterns(&board, &masks, &trie);
        let mut bingo_rack = [0u8; 27];
        for letter in b"BCDEFGH" {
            bingo_rack[(letter - b'A') as usize] += 1;
        }
        let mut unreachable_rack = [0u8; 27];
        for letter in b"IJKLMNO" {
            unreachable_rack[(letter - b'A') as usize] += 1;
        }
        assert!(patterns.contains(&bingo_rack));
        assert!(!patterns.contains(&unreachable_rack));
        assert!(patterns
            .iter()
            .all(|rack| rack.iter().map(|&n| n as usize).sum::<usize>() == 7));
        let unseen = ["B", "C", "D", "E", "F", "G", "H", "I"]
            .into_iter()
            .map(|token| (token.to_string(), 1))
            .collect::<Vec<_>>();
        let (_, bingo_mass, total_mass) = bingo_pattern_weights(&unseen, &patterns);
        assert_eq!(bingo_mass, 1);
        assert_eq!(total_mass, 8);
        let complement = non_bingo_pattern_weights(&unseen, &patterns);
        assert_eq!(complement.iter().map(|(_, ways)| ways).sum::<u128>(), 7);
        // Exact exhaustive expectation and the four/four stratified estimator
        // agree on a toy payoff that is 10 for the sole bingo rack and 0 otherwise.
        let bingo_mean = 10.0;
        let non_bingo_mean = 0.0;
        let stratified = (bingo_mass as f64 / total_mass as f64) * bingo_mean
            + ((total_mass - bingo_mass) as f64 / total_mass as f64) * non_bingo_mean;
        let ordinary = (10.0 + 7.0 * 0.0) / 8.0;
        assert_eq!(stratified, ordinary);
    }
}

#[cfg(test)]
mod rave_rack_leave_tests {
    use super::{rack_leave_signature, rave_ranking};
    use crate::score::ScoredPlacement;

    fn play(main_word: &str, placements: Vec<(usize, usize, u8, bool)>) -> ScoredPlacement {
        ScoredPlacement {
            score: 0,
            main_word: main_word.to_string(),
            words: vec![main_word.to_string()],
            row: placements.first().map_or(0, |p| p.0),
            col: placements.first().map_or(0, |p| p.1),
            horizontal: true,
            placements,
        }
    }

    #[test]
    fn physical_leave_counts_blanks_separately_from_the_letter_they_represent() {
        let mut rack = [0i32; 27];
        rack[0] = 2;
        rack[19] = 1;
        rack[26] = 1;
        let candidate = play("AT", vec![(0, 0, 0, false), (0, 1, 19, true)]);
        let leave = rack_leave_signature(&rack, &candidate);
        assert_eq!(leave[0], 1);
        assert_eq!(leave[19], 1);
        assert_eq!(leave[26], 0);
    }

    #[test]
    fn rave_blends_siblings_with_same_leave_and_leaves_singletons_direct() {
        let mut rack = [0i32; 27];
        rack[0] = 2;
        rack[19] = 1;
        let plays = vec![
            play("AT", vec![(0, 0, 0, false)]),
            play("AT", vec![(2, 0, 0, false)]),
            play("TA", vec![(4, 0, 19, false)]),
        ];
        let totals = [80.0, 0.0, 40.0];
        let counts = [8, 8, 8];
        let result = rave_ranking(&plays, &totals, &counts, &rack);
        let beta = 8.0 / (8.0 + 8.0 + 0.04 * 8.0 * 8.0);
        assert!((result.means[0] - (1.0 - beta) * 10.0).abs() < 1e-9);
        assert!((result.means[1] - beta * 10.0).abs() < 1e-9);
        assert_eq!(result.means[2], 5.0);
        assert_eq!(result.shared_roots, 2);
        assert_eq!(result.shared_samples, 16);
        assert!(result.mean_abs_adjustment > 0.0);
    }
}

#[cfg(test)]
mod bingo_quiescence_tests {
    use super::should_extend_bingo_line;

    #[test]
    fn extends_only_after_first_seven_tile_opponent_reply_with_tiles_remaining() {
        assert!(should_extend_bingo_line(true, 2, 0, 7, 7, 1));
        assert!(!should_extend_bingo_line(false, 2, 0, 7, 7, 1));
        assert!(!should_extend_bingo_line(true, 4, 0, 7, 7, 1));
        assert!(!should_extend_bingo_line(true, 2, 1, 7, 7, 1));
        assert!(!should_extend_bingo_line(true, 2, 0, 6, 6, 1));
        assert!(!should_extend_bingo_line(true, 2, 0, 7, 7, 0));
    }
}

#[cfg(test)]
mod paired_world_tests {
    use super::{
        bag_total, draw_tiles_from_world, empirical_outcome, empirical_win_rate,
        empirical_win_rate_beats, post_stratified_win_rate, record_empirical_trial, win_prob_beats,
        win_prob_from_margin, refill_rack_from_world, BagVec,
    };

    #[test]
    fn empirical_win_rate_counts_wins_and_splits_draws() {
        assert_eq!(empirical_win_rate(&[1.0, 0.0, -1.0], 0.0), Some(0.5));
        assert_eq!(empirical_win_rate(&[1.0, 1.0, -1.0, -1.0], 0.0), Some(0.5));
        assert_eq!(empirical_win_rate(&[], 0.0), None);
    }

    #[test]
    fn serial_and_parallel_recording_share_completed_return_semantics() {
        let returns = [vec![12.0, -4.0, 0.0], vec![5.0, -2.0, 8.0]];
        let mut serial = vec![Vec::new(); 2];
        let mut parallel = vec![Vec::new(); 2];
        for (candidate, values) in returns.iter().enumerate() {
            for value in values {
                record_empirical_trial(&mut serial, candidate, Some(*value));
                record_empirical_trial(&mut parallel, candidate, Some(*value));
            }
        }
        // A capped/incomplete rollout is not an empirical W/D/L observation.
        record_empirical_trial(&mut serial, 0, None);
        record_empirical_trial(&mut parallel, 0, None);
        assert_eq!(serial, parallel);
        assert_eq!(serial[0].len(), 3);
        assert_eq!(empirical_win_rate(&serial[0], 0.0), Some(0.5));
        assert_eq!(empirical_win_rate(&serial[1], 0.0), Some(2.0 / 3.0));
        assert!(empirical_win_rate_beats(2.0 / 3.0, 11.0, 0.5, 12.0));
    }

    #[test]
    fn board_bingo_post_stratified_wdl_matches_uniform_rack_expectation() {
        let bingo = [1.0, 1.0, 0.5];
        let other = [0.0, 0.5, 0.0];
        let weighted = post_stratified_win_rate(
            0.2,
            bingo.iter().sum(),
            bingo.len(),
            other.iter().sum(),
            other.len(),
        )
        .unwrap();
        let exhaustive =
            (2.0 * bingo.iter().sum::<f64>() + 8.0 * other.iter().sum::<f64>()) / 10.0 / 3.0;
        assert!((weighted - exhaustive).abs() < 1e-12);
        assert_eq!(empirical_outcome(0.0), 0.5);
        assert_eq!(empirical_outcome(1.0), 1.0);
        assert_eq!(empirical_outcome(-1.0), 0.0);
    }

    #[test]
    fn board_bingo_wdl_falls_back_to_the_only_supported_stratum() {
        assert_eq!(post_stratified_win_rate(0.2, 0.0, 0, 1.5, 3), Some(0.5));
        assert_eq!(
            post_stratified_win_rate(0.2, 2.0, 3, 0.0, 0),
            Some(2.0 / 3.0)
        );
        assert_eq!(post_stratified_win_rate(0.2, 0.0, 0, 0.0, 0), None);
    }

    #[test]
    fn empirical_win_rate_breaks_probability_ties_by_mean_spread() {
        assert!(empirical_win_rate_beats(0.5, 10.0, 0.5, 9.0));
        assert!(!empirical_win_rate_beats(0.5, 8.0, 0.5, 9.0));
        assert!(empirical_win_rate_beats(0.51, -20.0, 0.5, 90.0));
    }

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
    fn root_refill_uses_world_tiles_before_opponent_refill() {
        let order = vec!["A".to_owned(), "B".to_owned(), "C".to_owned()];
        let mut bag: BagVec = order.iter().cloned().map(|tile| (tile, 1)).collect();
        let mut root_rack = [0i32; 27];
        root_rack[0] = 5;
        let mut cursor = 0;

        refill_rack_from_world(&mut bag, &order, &mut cursor, &mut root_rack).unwrap();
        assert_eq!(root_rack[0], 6);
        assert_eq!(root_rack[1], 1);
        assert_eq!(cursor, 2);

        let opponent_refill = draw_tiles_from_world(&mut bag, &order, &mut cursor, 1).unwrap();
        assert_eq!(opponent_refill, vec!["C"]);
        assert_eq!(bag_total(&bag), 0);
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

#[cfg(test)]
mod antithetic_sampling_tests {
    use super::{peg1_bstar_exact_mean, peg1_bstar_separated, peg1_bstar_upper, pool_without_rack};
    use std::collections::BTreeMap;

    fn combinations(items: &[String], size: usize) -> Vec<Vec<String>> {
        fn visit(
            items: &[String],
            size: usize,
            start: usize,
            current: &mut Vec<String>,
            out: &mut Vec<Vec<String>>,
        ) {
            if current.len() == size {
                out.push(current.clone());
                return;
            }
            for index in start..items.len() {
                current.push(items[index].clone());
                visit(items, size, index + 1, current, out);
                current.pop();
            }
        }
        let mut out = Vec::new();
        visit(items, size, 0, &mut Vec::new(), &mut out);
        out
    }

    fn rack_type(rack: &[String]) -> String {
        let mut sorted = rack.to_vec();
        sorted.sort();
        sorted.join("")
    }

    #[test]
    fn without_replacement_pair_preserves_uniform_marginal_and_removes_physical_copies() {
        let pool = ["A", "A", "B", "B", "C", "C"].map(str::to_string);
        let first_racks = combinations(&pool, 2);
        let mut first_counts = BTreeMap::new();
        let mut second_counts = BTreeMap::new();
        for first in &first_racks {
            let residual = pool_without_rack(&pool, first).unwrap();
            assert_eq!(residual.len(), 4);
            for rack in combinations(&residual, 2) {
                *first_counts.entry(rack_type(first)).or_insert(0usize) += 1;
                *second_counts.entry(rack_type(&rack)).or_insert(0usize) += 1;
            }
        }
        assert_eq!(first_counts, second_counts);
        assert!(
            pool_without_rack(&pool, &["A".to_string(), "A".to_string(), "A".to_string()])
                .is_none()
        );
    }

    #[test]
    fn bstar_stage_zero_interval_is_ordered_and_unbounded_without_samples() {
        assert_eq!(peg1_bstar_upper(0.0, 0.0, 0), Some(f64::INFINITY));
        let upper = peg1_bstar_upper(40.0, 1000.0, 4).unwrap();
        let mean = 10.0;
        assert!(upper >= mean);
        let narrow = peg1_bstar_upper(40.0, 404.0, 4).unwrap();
        assert!(narrow < upper);
        assert!(peg1_bstar_upper(f64::NAN, 0.0, 4).is_none());
    }

    #[test]
    fn bstar_exhaustive_finite_world_fixture_validates_refinement_and_fallback() {
        let worlds = [
            vec![10.0, 10.0, 10.0],
            vec![0.0, 0.0, 0.0],
            vec![2.0, 2.0, 2.0],
        ];
        let stage0_totals: Vec<f64> = worlds
            .iter()
            .map(|values| values[..2].iter().sum())
            .collect();
        let stage0_squares: Vec<f64> = worlds
            .iter()
            .map(|values| values[..2].iter().map(|value| value * value).sum())
            .collect();
        let stage0_counts = vec![2usize; worlds.len()];
        let upper: Vec<f64> = (0..worlds.len())
            .map(|index| {
                peg1_bstar_upper(
                    stage0_totals[index],
                    stage0_squares[index],
                    stage0_counts[index],
                )
                .unwrap()
            })
            .collect();
        assert!(upper[0] > upper[2] && upper[2] > upper[1]);

        let exhaustive: Vec<f64> = worlds
            .iter()
            .map(|values| peg1_bstar_exact_mean(values).unwrap())
            .collect();
        assert_eq!(exhaustive, vec![10.0, 0.0, 2.0]);
        assert_eq!(
            exhaustive[0],
            worlds[0].iter().sum::<f64>() / worlds[0].len() as f64
        );

        let refined = vec![(0usize, exhaustive[0])];
        assert_eq!(
            peg1_bstar_separated(
                0,
                exhaustive[0],
                &refined,
                &stage0_totals,
                &stage0_squares,
                &stage0_counts,
            ),
            Some(true)
        );

        // With only one stage-zero sample the rival bounds are unbounded, so a
        // deadline must leave the unchanged stage-zero choice in place.
        let fallback_totals = vec![10.0, 0.0, 2.0];
        let fallback_squares = vec![100.0, 0.0, 4.0];
        let fallback_counts = vec![1usize; worlds.len()];
        assert_eq!(
            peg1_bstar_separated(
                0,
                exhaustive[0],
                &refined,
                &fallback_totals,
                &fallback_squares,
                &fallback_counts,
            ),
            Some(false)
        );
        let unchanged_stage0_choice = (0..worlds.len())
            .max_by(|&left, &right| {
                (fallback_totals[left] / fallback_counts[left] as f64)
                    .partial_cmp(&(fallback_totals[right] / fallback_counts[right] as f64))
                    .unwrap()
            })
            .unwrap();
        assert_eq!(unchanged_stage0_choice, 0);
    }
}

#[cfg(test)]
mod despot_policy_tests {
    use super::{
        despot_confidence_bounds, despot_observation_key, despot_regularized_value,
        draw_tiles_from_world, pool_without_rack, DESPOT_BRANCH_PENALTY, DESPOT_RETURN_ABS_BOUND,
    };

    #[test]
    fn scenario_rack_and_residual_pool_conserve_physical_tiles() {
        let pool = vec!["A".into(), "A".into(), "B".into(), "?".into()];
        let rack = vec!["A".into(), "?".into()];
        let residual = pool_without_rack(&pool, &rack).unwrap();
        assert_eq!(residual.len() + rack.len(), pool.len());
        assert_eq!(residual, vec!["A".to_string(), "B".to_string()]);
        assert!(pool_without_rack(&pool, &["Z".into()]).is_none());
    }

    #[test]
    fn own_and_opponent_refills_consume_distinct_tiles_from_one_world_order() {
        let pool = vec!["A".into(), "A".into(), "B".into(), "C".into()];
        let rack = vec!["A".into()];
        let residual = pool_without_rack(&pool, &rack).unwrap();
        let mut bag: Vec<(String, u32)> = residual.iter().map(|tile| (tile.clone(), 1)).collect();
        let mut cursor = 0usize;
        let own_draw = draw_tiles_from_world(&mut bag, &residual, &mut cursor, 1).unwrap();
        let opponent_draw = draw_tiles_from_world(&mut bag, &residual, &mut cursor, 2).unwrap();
        assert_eq!(
            own_draw.len() + opponent_draw.len() + rack.len(),
            pool.len()
        );
        assert!(bag.is_empty());
        let mut consumed = rack;
        consumed.extend(own_draw);
        consumed.extend(opponent_draw);
        consumed.sort();
        let mut expected = pool;
        expected.sort();
        assert_eq!(consumed, expected);
    }

    #[test]
    fn observation_key_uses_public_reply_and_refill_as_an_unordered_rack() {
        let reply = vec![(7, 7, 0, false), (7, 8, 1, true)];
        assert_eq!(
            despot_observation_key(&reply, &["B".into(), "A".into()]),
            despot_observation_key(&reply, &["A".into(), "B".into()]),
        );
        assert_ne!(
            despot_observation_key(&reply, &["A".into(), "B".into()]),
            despot_observation_key(&reply, &["A".into(), "C".into()]),
        );
        assert_ne!(
            despot_observation_key(&reply, &["A".into(), "B".into()]),
            despot_observation_key(&[(7, 7, 0, false)], &["A".into(), "B".into()]),
        );
    }

    #[test]
    fn regularization_charges_each_distinct_continuation_branch() {
        assert_eq!(despot_regularized_value(20.0, 3), 14.0);
        assert_eq!(despot_regularized_value(20.0, 0), 20.0);
    }

    #[test]
    fn confidence_bounds_enclose_bounded_policy_value_and_charge_known_branches() {
        let samples = vec![10.0, 10.0, 10.0, 10.0];
        let (lower_one, upper_one) = despot_confidence_bounds(&samples, 1, 12, 4);
        let (lower_two, upper_two) = despot_confidence_bounds(&samples, 2, 12, 4);
        let exact_one_branch = 10.0 - DESPOT_BRANCH_PENALTY;
        assert!(lower_one <= exact_one_branch);
        assert!(upper_one >= exact_one_branch);
        assert!((lower_one - lower_two - DESPOT_BRANCH_PENALTY).abs() < 1e-8);
        assert!((upper_one - upper_two - DESPOT_BRANCH_PENALTY).abs() < 1e-8);
    }

    #[test]
    fn confidence_bounds_tighten_with_more_shared_scenario_samples() {
        let few = vec![3.0; 4];
        let many = vec![3.0; 32];
        let (_, few_upper) = despot_confidence_bounds(&few, 2, 12, 32);
        let (_, many_upper) = despot_confidence_bounds(&many, 2, 12, 32);
        assert!(many_upper - 3.0 + 2.0 < few_upper - 3.0 + 2.0);
    }

    #[test]
    fn invalid_policy_return_disables_its_confidence_bound() {
        let (lower, upper) = despot_confidence_bounds(&[DESPOT_RETURN_ABS_BOUND + 1.0], 0, 12, 64);
        assert_eq!(lower, f64::NEG_INFINITY);
        assert_eq!(upper, f64::INFINITY);
    }
}

#[cfg(test)]
mod bingo_threat_extension_tests {
    use super::{rack_has_legal_bingo, rack_supports_bingo_pattern};
    use crate::board::{pack_cross_masks, CELLS};
    use crate::trie::Trie;

    fn trie(words: &[&str]) -> Trie {
        let mut nodes: Vec<(bool, Vec<(u8, usize)>)> = vec![(false, Vec::new())];
        for word in words {
            let mut node = 0usize;
            for byte in word.bytes() {
                let letter = byte - b'A';
                let child = if let Some((_, child)) = nodes[node]
                    .1
                    .iter()
                    .find(|(existing, _)| *existing == letter)
                {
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

    #[test]
    fn threat_rack_matching_requires_seven_tiles_and_honors_blank_substitution() {
        let mut pattern = [0u8; 27];
        for letter in 0..7 {
            pattern[letter] = 1;
        }
        let mut exact = [0i32; 27];
        exact[..7].fill(1);
        assert!(rack_supports_bingo_pattern(&exact, &pattern));

        let mut with_blank = exact;
        with_blank[6] = 0;
        with_blank[26] = 1;
        assert!(rack_supports_bingo_pattern(&with_blank, &pattern));
        with_blank[26] = 0;
        with_blank[7] = 1;
        assert!(!rack_supports_bingo_pattern(&with_blank, &pattern));

        exact[7] = 1;
        assert!(!rack_supports_bingo_pattern(&exact, &pattern));
    }

    #[test]
    fn predictive_threat_detector_uses_board_legal_bingo_patterns() {
        let lexicon = trie(&["ABCDEFG"]);
        let board = [0u8; CELLS];
        let masks = pack_cross_masks(&board, &lexicon);
        let mut rack = [0i32; 27];
        rack[..7].fill(1);
        assert!(rack_has_legal_bingo(&board, &masks, &rack, &lexicon));

        // An unrelated seven-letter rack has no legal word on this one-word lexicon.
        rack.fill(0);
        rack[7] = 7;
        assert!(!rack_has_legal_bingo(&board, &masks, &rack, &lexicon));
    }
}

#[cfg(test)]
mod lead_flip_extension_tests {
    use super::should_extend_lead_flip_line;

    #[test]
    fn extends_only_on_a_finite_depth_two_opponent_reply_sign_crossing() {
        assert!(should_extend_lead_flip_line(true, 2, 0, 1.0, -1.0));
        assert!(should_extend_lead_flip_line(true, 2, 0, -1.0, 0.0));
        assert!(!should_extend_lead_flip_line(true, 2, 0, 1.0, 0.0));
        assert!(!should_extend_lead_flip_line(true, 2, 0, -1.0, -2.0));
        assert!(!should_extend_lead_flip_line(false, 2, 0, 1.0, -1.0));
        assert!(!should_extend_lead_flip_line(true, 4, 0, 1.0, -1.0));
        assert!(!should_extend_lead_flip_line(true, 2, 1, 1.0, -1.0));
        assert!(!should_extend_lead_flip_line(true, 2, 0, f64::NAN, -1.0));
    }
}

#[cfg(test)]
mod streamed_reply_temperature_tests {
    use super::streamed_reply_temperature;

    #[test]
    fn phase_temperature_uses_projected_public_bag_boundary() {
        assert_eq!(streamed_reply_temperature(-1.0, 20, 3), 6.0);
        assert_eq!(streamed_reply_temperature(-1.0, 13, 3), 6.0);
        assert_eq!(streamed_reply_temperature(-1.0, 12, 3), 4.0);
        assert_eq!(streamed_reply_temperature(-1.0, 0, 3), 4.0);
        assert_eq!(streamed_reply_temperature(2.5, 12, 3), 2.5);
    }

    #[test]
    fn m706_profile_temperatures_are_frozen_and_phase_invariant() {
        for (bag, placed) in [(20, 0), (12, 3), (9, 1), (0, 0)] {
            assert_eq!(streamed_reply_temperature(-2.0, bag, placed), 2.0);
            assert_eq!(streamed_reply_temperature(-3.0, bag, placed), 6.0);
        }
    }
}

#[cfg(test)]
mod movegen_context_reply_tests {
    use super::legacy_trial_value;
    use super::{
        Depth2ConfigGuard, BINGO_QUIESCENCE_ENABLED, BINGO_THREAT_ENABLED,
        DEPTH2_RESPONSE_PROBE_ENABLED, DEPTH2_STAGE_PROFILE_ENABLED,
        INCREMENTAL_CROSS_MASKS_ENABLED, INNER_EXCHANGES_ENABLED,
        LEAD_FLIP_EXTENSION_ENABLED, LEAD_FLIP_EXTENSION_ROOT_SPREAD,
        PARTIAL_OPPONENT_RACK_DRAW_ENABLED,
    };
    use crate::board::{BOARD_SIZE, CELLS};
    use crate::movegen::MovegenContextCacheGuard;
    use crate::score::ScoredPlacement;
    use crate::trie::Trie;
    use std::cell::Cell;

    fn trie(words: &[&str]) -> Trie {
        let mut nodes: Vec<(bool, Vec<(u8, usize)>)> = vec![(false, Vec::new())];
        for word in words {
            let mut node = 0usize;
            for byte in word.bytes() {
                let letter = byte - b'A';
                let child = if let Some((_, child)) = nodes[node]
                    .1
                    .iter()
                    .find(|(existing, _)| *existing == letter)
                {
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

    #[test]
    fn legacy_max_score_reply_path_reuses_the_opt_in_context() {
        let trie = trie(&["AT", "TA"]);
        let board = [0u8; CELLS];
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        let play = ScoredPlacement {
            score: 12,
            main_word: "AT".to_string(),
            words: vec!["AT".to_string()],
            row: BOARD_SIZE / 2,
            col: BOARD_SIZE / 2,
            horizontal: true,
            placements: Vec::new(),
        };
        let guard = MovegenContextCacheGuard::new(true);
        let first = legacy_trial_value(&board, &play, &rack, &["A".to_string()], &masks, &trie);
        let second = legacy_trial_value(&board, &play, &rack, &["T".to_string()], &masks, &trie);

        assert!(first.is_finite() && second.is_finite());
        assert_eq!(guard.stats(), (1, 1));
    }

    #[test]
    fn depth2_config_guard_restores_previous_thread_configuration() {
        DEPTH2_STAGE_PROFILE_ENABLED.with(|value| value.set(true));
        DEPTH2_RESPONSE_PROBE_ENABLED.with(|value| value.set(false));
        BINGO_QUIESCENCE_ENABLED.with(|value| value.set(true));
        INNER_EXCHANGES_ENABLED.with(|value| value.set(false));
        BINGO_THREAT_ENABLED.with(|value| value.set(true));
        LEAD_FLIP_EXTENSION_ENABLED.with(|value| value.set(false));
        LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(|value| value.set(42.0));
        INCREMENTAL_CROSS_MASKS_ENABLED.with(|value| value.set(true));
        crate::movegen::set_parallel_inner_best_movegen(false);
        PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(|value| value.set(true));
        {
            let _guard = Depth2ConfigGuard::install(
                false, true, false, true, false, true, -7.0, false, true, false,
            );
            assert!(!DEPTH2_STAGE_PROFILE_ENABLED.with(Cell::get));
            assert!(DEPTH2_RESPONSE_PROBE_ENABLED.with(Cell::get));
            assert!(!BINGO_QUIESCENCE_ENABLED.with(Cell::get));
            assert!(INNER_EXCHANGES_ENABLED.with(Cell::get));
            assert!(!BINGO_THREAT_ENABLED.with(Cell::get));
            assert!(LEAD_FLIP_EXTENSION_ENABLED.with(Cell::get));
            assert_eq!(LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(Cell::get), -7.0);
            assert!(!INCREMENTAL_CROSS_MASKS_ENABLED.with(Cell::get));
            assert!(crate::movegen::parallel_inner_best_movegen_enabled());
            assert!(!PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(Cell::get));
        }
        assert!(DEPTH2_STAGE_PROFILE_ENABLED.with(Cell::get));
        assert!(!DEPTH2_RESPONSE_PROBE_ENABLED.with(Cell::get));
        assert!(BINGO_QUIESCENCE_ENABLED.with(Cell::get));
        assert!(!INNER_EXCHANGES_ENABLED.with(Cell::get));
        assert!(BINGO_THREAT_ENABLED.with(Cell::get));
        assert!(!LEAD_FLIP_EXTENSION_ENABLED.with(Cell::get));
        assert_eq!(LEAD_FLIP_EXTENSION_ROOT_SPREAD.with(Cell::get), 42.0);
        assert!(INCREMENTAL_CROSS_MASKS_ENABLED.with(Cell::get));
        assert!(!crate::movegen::parallel_inner_best_movegen_enabled());
        assert!(PARTIAL_OPPONENT_RACK_DRAW_ENABLED.with(Cell::get));
    }
}

#[cfg(test)]
mod pareto_support_tests {
    use super::*;
    use crate::board::CELLS;
    use std::time::{Duration, Instant};

    fn brute_support(
        board: &[u8; CELLS],
        rack_counts: &[i32; 27],
        input: Vec<ScoredPlacement>,
        candidates: usize,
    ) -> Vec<Vec<(usize, usize, u8, bool)>> {
        let mut seen = HashSet::new();
        let plays = input
            .into_iter()
            .filter(|play| seen.insert(placement_identity(play)))
            .collect::<Vec<_>>();
        if plays.is_empty() || candidates == 0 {
            return Vec::new();
        }
        let by_equity = take_stable_top(&plays, candidates, |a, b| {
            cmp_play_rank(board, rack_counts, a, b)
        });
        let by_score = take_stable_top(&plays, candidates, cmp_score_rank);
        let mut control_seen = HashSet::new();
        let mut control = Vec::new();
        for play in by_equity.iter().chain(by_score.iter()) {
            if control_seen.insert(placement_identity(play)) {
                control.push(play.clone());
            }
        }
        let target = control.len();
        if target == 0 {
            return Vec::new();
        }
        let metrics = plays
            .iter()
            .map(|play| {
                let (letters, blanks) = remaining_letters(rack_counts, &play.placements);
                (
                    play.score,
                    leave_value(&letters, &blanks),
                    exposure_penalty(board, &play.placements) / 3.0,
                )
            })
            .collect::<Vec<_>>();
        let dominated = {
            let mut edges = vec![Vec::<usize>::new(); plays.len()];
            let mut counts = vec![0usize; plays.len()];
            for i in 0..plays.len() {
                for j in (i + 1)..plays.len() {
                    let a = metrics[i];
                    let b = metrics[j];
                    if a.0 >= b.0
                        && a.1 >= b.1
                        && a.2 <= b.2
                        && (a.0 > b.0 || a.1 > b.1 || a.2 < b.2)
                    {
                        edges[i].push(j);
                        counts[j] += 1;
                    } else if b.0 >= a.0
                        && b.1 >= a.1
                        && b.2 <= a.2
                        && (b.0 > a.0 || b.1 > a.1 || b.2 < a.2)
                    {
                        edges[j].push(i);
                        counts[i] += 1;
                    }
                }
            }
            let mut front = (0..plays.len())
                .filter(|&index| counts[index] == 0)
                .collect::<Vec<_>>();
            let mut selected = Vec::<usize>::new();
            while !front.is_empty() && selected.len() < target {
                front.sort_by(|&a, &b| {
                    cmp_play_rank(board, rack_counts, &plays[a], &plays[b])
                });
                let members = front.clone();
                for index in members {
                    if selected.len() == target {
                        break;
                    }
                    selected.push(index);
                }
                let mut next = Vec::new();
                for index in front {
                    for &below in &edges[index] {
                        counts[below] -= 1;
                        if counts[below] == 0 {
                            next.push(below);
                        }
                    }
                }
                front = next;
            }
            selected
        };
        dominated
            .into_iter()
            .map(|index| placement_identity(&plays[index]))
            .collect()
    }

    fn synthetic_plays(n: usize) -> Vec<ScoredPlacement> {
        let letters = [0u8, 4, 8, 13, 17, 19];
        (0..n)
            .map(|i| {
                let square = i % (CELLS - 100);
                let row = square / 15;
                let col = square % 15;
                let letter = letters[i % letters.len()];
                ScoredPlacement {
                    score: ((i * 37) % 97 + 1) as i32,
                    main_word: format!("W{i}"),
                    words: vec![format!("W{i}")],
                    row,
                    col,
                    horizontal: i % 2 == 0,
                    placements: vec![(row, col, letter, false)],
                }
            })
            .collect()
    }

    #[test]
    fn front_peeling_matches_full_dominance_graph_support() {
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        for letter in [0usize, 4, 8, 13, 17, 19] {
            rack[letter] = 32;
        }
        for n in [8usize, 20, 64, 120] {
            let base = synthetic_plays(n);
            for rotation in [0usize, 1, 7, 23] {
                let mut ordered = base.clone();
                let rotation = rotation % ordered.len();
                ordered.rotate_left(rotation);
                for candidates in [1usize, 2, 6, 12] {
                    let expected = brute_support(&board, &rack, ordered.clone(), candidates);
                    let actual = pareto_score_leave_exposure_support(
                        &board, &rack, ordered.clone(), candidates, None,
                    )
                    .unwrap()
                    .iter()
                    .map(placement_identity)
                    .collect::<Vec<_>>();
                    assert_eq!(
                        actual, expected,
                        "n={n} rotation={rotation} candidates={candidates}"
                    );
                }
            }
        }
    }

    #[test]
    fn expired_deadline_returns_legal_control_support() {
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        for letter in [0usize, 4, 8, 13, 17, 19] {
            rack[letter] = 32;
        }
        let plays = synthetic_plays(120);
        let all_ids = plays
            .iter()
            .map(placement_identity)
            .collect::<HashSet<_>>();
        let by_equity = take_stable_top(&plays, 6, |a, b| {
            cmp_play_rank(&board, &rack, a, b)
        });
        let by_score = take_stable_top(&plays, 6, cmp_score_rank);
        let mut seen_control = HashSet::new();
        let expected_control = by_equity
            .iter()
            .chain(by_score.iter())
            .filter(|play| seen_control.insert(placement_identity(play)))
            .map(placement_identity)
            .collect::<Vec<_>>();
        let expired = Some(Instant::now() - Duration::from_millis(1));
        let fallback = pareto_score_leave_exposure_support(
            &board,
            &rack,
            plays.clone(),
            6,
            expired,
        )
        .unwrap();
        let fallback_ids = fallback.iter().map(placement_identity).collect::<Vec<_>>();
        assert!(!fallback_ids.is_empty());
        assert!(fallback_ids.len() <= 12);
        assert_eq!(fallback_ids, expected_control);
        assert_eq!(fallback_ids.len(), {
            let unique: HashSet<_> = fallback_ids.iter().cloned().collect();
            unique.len()
        });
        assert!(fallback_ids.iter().all(|id| all_ids.contains(id)));
        let exact = pareto_score_leave_exposure_support(&board, &rack, plays.clone(), 6, None)
            .unwrap()
            .iter()
            .map(placement_identity)
            .collect::<Vec<_>>();
        assert_ne!(
            fallback_ids, exact,
            "expired fallback test data must distinguish deadline handling"
        );
        let via_rank = rank_search_candidates_until(
            &board,
            &rack,
            plays,
            6,
            "pareto_score_leave_exposure",
            expired,
        )
        .unwrap();
        assert_eq!(
            via_rank.iter().map(placement_identity).collect::<Vec<_>>(),
            fallback_ids
        );
    }
}
