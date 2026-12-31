use crate::board::{
    anchors, board_empty, cell_letter, coord, cross_mask_index, BLANK_RACK_IDX, BOARD_SIZE, CELLS,
    CENTER,
};
use crate::evaluate::remaining_letters;
use crate::rules::RACK_SIZE;
use crate::score::{
    beats_incumbent, face_value, placement_score_total, placement_scored_play, premium_at,
    ScoredPlacement,
};
use crate::trie::Trie;
use std::cell::{Cell, RefCell};
#[cfg(feature = "maxscore-profile")]
use std::collections::BTreeMap;
use std::collections::HashMap;
#[cfg(feature = "maxscore-profile")]
use std::sync::OnceLock;
use std::thread;
use std::time::Instant;

pub struct MaxScoreResult {
    pub max_score: i32,
    pub count: i32,
}

pub struct BestPlayResult {
    pub best: Option<ScoredPlacement>,
    pub count: i32,
}

#[cfg(feature = "maxscore-profile")]
#[derive(Clone, Debug)]
pub struct WalkLineProfile {
    pub horizontal: bool,
    pub fixed: usize,
    pub elapsed_ticks: Option<u64>,
    pub occupied_ops: u64,
    pub empty_ops: u64,
    pub terminal_ops: u64,
}

fn elapsed_ns(start: Instant) -> u64 {
    start.elapsed().as_nanos().min(u128::from(u64::MAX)) as u64
}

/// One ordered TSC sample. Values are raw timestamp-counter ticks, not core
/// cycles and not nanoseconds.
#[cfg(feature = "maxscore-profile")]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct TscRead {
    tsc: u64,
    aux: u32,
}

#[derive(Clone, Copy)]
enum SplitMark {
    Instant(Instant),
    #[cfg(feature = "maxscore-profile")]
    Tsc(TscRead),
}

#[cfg(feature = "maxscore-profile")]
fn rdtscp_supported_cached() -> bool {
    static CACHED: OnceLock<bool> = OnceLock::new();
    *CACHED.get_or_init(cpuid_rdtscp_edx27)
}

/// CPUID extended leaf `0x80000001` EDX bit 27 (RDTSCP). Never executes RDTSCP.
#[cfg(feature = "maxscore-profile")]
fn cpuid_rdtscp_edx27() -> bool {
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    {
        #[cfg(target_arch = "x86_64")]
        use std::arch::x86_64::__cpuid;
        #[cfg(target_arch = "x86")]
        use std::arch::x86::__cpuid;
        let max_ext = __cpuid(0x8000_0000);
        if max_ext.eax < 0x8000_0001 {
            return false;
        }
        let ext = __cpuid(0x8000_0001);
        (ext.edx & (1u32 << 27)) != 0
    }
    #[cfg(not(any(target_arch = "x86", target_arch = "x86_64")))]
    false
}

#[cfg(feature = "maxscore-profile")]
fn rdtscp_supported() -> bool {
    #[cfg(all(test, feature = "maxscore-profile"))]
    if TEST_FORCE_RDTSCP_UNAVAILABLE.with(Cell::get) {
        return false;
    }
    rdtscp_supported_cached()
}

#[cfg(feature = "maxscore-profile")]
fn rdtscp_unavailable_reason() -> Option<&'static str> {
    #[cfg(not(any(target_arch = "x86", target_arch = "x86_64")))]
    {
        let _ = rdtscp_supported();
        return Some("not_x86");
    }
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    {
        if rdtscp_supported() {
            None
        } else {
            Some("rdtscp_cpuid_unsupported")
        }
    }
}

/// Elapsed TSC ticks between two ordered samples. `None` if `TSC_AUX` differs
/// (thread migrated across cores). Not a nanosecond or core-cycle conversion.
#[cfg(feature = "maxscore-profile")]
fn tsc_interval_ticks(start: TscRead, end: TscRead) -> Option<u64> {
    if start.aux != end.aux {
        None
    } else {
        Some(end.tsc.wrapping_sub(start.tsc))
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn tsc_start_ordered() -> TscRead {
    debug_assert!(
        rdtscp_supported(),
        "RDTSCP must be CPUID-available before tsc_start_ordered"
    );
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    {
        #[cfg(target_arch = "x86_64")]
        use std::arch::x86_64::{__rdtscp, _mm_lfence};
        #[cfg(target_arch = "x86")]
        use std::arch::x86::{__rdtscp, _mm_lfence};
        // Equivalent ordered start: LFENCE then RDTSCP so the start sample
        // includes TSC_AUX. RDTSCP waits for prior instructions; LFENCE
        // additionally orders prior loads. Not a cycle or ns conversion.
        // SAFETY: caller checked CPUID RDTSCP bit 27.
        unsafe {
            _mm_lfence();
            let mut aux = 0u32;
            let tsc = __rdtscp(&mut aux);
            TscRead { tsc, aux }
        }
    }
    #[cfg(not(any(target_arch = "x86", target_arch = "x86_64")))]
    {
        TscRead { tsc: 0, aux: 0 }
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn tsc_end_ordered() -> TscRead {
    debug_assert!(
        rdtscp_supported(),
        "RDTSCP must be CPUID-available before tsc_end_ordered"
    );
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    {
        #[cfg(target_arch = "x86_64")]
        use std::arch::x86_64::{__rdtscp, _mm_lfence};
        #[cfg(target_arch = "x86")]
        use std::arch::x86::{__rdtscp, _mm_lfence};
        // End: RDTSCP then LFENCE so later instructions cannot start before
        // the sample. SAFETY: caller checked CPUID RDTSCP bit 27.
        unsafe {
            let mut aux = 0u32;
            let tsc = __rdtscp(&mut aux);
            _mm_lfence();
            TscRead { tsc, aux }
        }
    }
    #[cfg(not(any(target_arch = "x86", target_arch = "x86_64")))]
    {
        TscRead { tsc: 0, aux: 0 }
    }
}

#[inline(always)]
fn split_mark_begin() -> SplitMark {
    #[cfg(feature = "maxscore-profile")]
    if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get) {
        return SplitMark::Tsc(tsc_start_ordered());
    }
    SplitMark::Instant(Instant::now())
}

#[inline(always)]
fn split_mark_elapsed(mark: SplitMark) -> Option<u64> {
    match mark {
        SplitMark::Instant(started) => Some(elapsed_ns(started)),
        #[cfg(feature = "maxscore-profile")]
        SplitMark::Tsc(start) => match tsc_interval_ticks(start, tsc_end_ordered()) {
            Some(ticks) => Some(ticks),
            None => {
                PROFILE_SPLIT_TSC_MIGRATION_REJECTS
                    .with(|cell| cell.set(cell.get().saturating_add(1)));
                None
            }
        },
    }
}

#[cfg(feature = "maxscore-profile")]
const WALK_SPLIT_SAMPLE_PERIOD: u64 = 32;
#[cfg(feature = "maxscore-profile")]
const WALK_SPLIT_TIMER_CALIBRATION_PAIRS: u64 = 512;
#[cfg(feature = "maxscore-profile")]
const WALK_SPLIT_SCALE_METHOD: &str =
    "scaled_ns = sampled_ns * category_ops / sampled_ops; residual = nested_remaining - scaled_occupied - scaled_empty - scaled_terminal; overshoot if scaled sum exceeds remaining";

#[cfg(feature = "maxscore-profile")]
#[derive(Clone, Default)]
struct CoversFalseAgg {
    covers_false_records: u64,
    no_future_anchor_records: u64,
    remaining_insufficient_records: u64,
    reachable_records: u64,
    placed_len: BTreeMap<u64, u64>,
    leftmost: BTreeMap<i64, u64>,
    rightmost: BTreeMap<i64, u64>,
    next_anchor: BTreeMap<i64, u64>,
    empty_span: BTreeMap<i64, u64>,
    remaining_rack: BTreeMap<u64, u64>,
    reachable: BTreeMap<u64, u64>,
    walk_start: BTreeMap<u64, u64>,
    fixed: BTreeMap<u64, u64>,
    horizontal: BTreeMap<u64, u64>,
    composite: BTreeMap<(u8, u8, u8, i8, i8, u8, u8), u64>,
}

#[cfg(feature = "maxscore-profile")]
fn hist_bump_u64(map: &mut BTreeMap<u64, u64>, key: u64) {
    let slot = map.entry(key).or_insert(0);
    *slot = slot.saturating_add(1);
}

#[cfg(feature = "maxscore-profile")]
fn hist_bump_i64(map: &mut BTreeMap<i64, u64>, key: i64) {
    let slot = map.entry(key).or_insert(0);
    *slot = slot.saturating_add(1);
}

#[cfg(feature = "maxscore-profile")]
fn scale_sampled_ns(sampled_ns: u64, sampled_ops: u64, total_ops: u64) -> u64 {
    if sampled_ops == 0 {
        return 0;
    }
    sampled_ns.saturating_mul(total_ops) / sampled_ops
}

#[cfg(feature = "maxscore-profile")]
fn reset_walk_split_buckets() {
    PROFILE_SPLIT_SAMPLE_PHASE.with(|phase| {
        let next = PROFILE_SPLIT_SAMPLE_PHASE_NEXT.with(|next| {
            let phase = next.get();
            next.set((phase + 1) % WALK_SPLIT_SAMPLE_PERIOD);
            phase
        });
        phase.set(next);
    });
    PROFILE_WALK_SPLIT_ENABLED.with(|cell| cell.set(false));
    PROFILE_SPLIT_TIMING_ENABLED.with(|cell| cell.set(false));
    PROFILE_DIAG_COUNTS_ENABLED.with(|cell| cell.set(false));
    PROFILE_SPLIT_OCCUPIED_OPS.with(|cell| cell.set(0));
    PROFILE_SPLIT_OCCUPIED_SAMPLED.with(|cell| cell.set(0));
    PROFILE_SPLIT_OCCUPIED_NS.with(|cell| cell.set(0));
    PROFILE_SPLIT_EMPTY_OPS.with(|cell| cell.set(0));
    PROFILE_SPLIT_EMPTY_SAMPLED.with(|cell| cell.set(0));
    PROFILE_SPLIT_EMPTY_NS.with(|cell| cell.set(0));
    PROFILE_SPLIT_EMPTY_SEGMENTS.with(|cell| cell.set(0));
    PROFILE_SPLIT_PLACED_STACK_SAMPLED.with(|cell| cell.set(0));
    PROFILE_SPLIT_TIMER_PAIR_OVERHEAD_NS.with(|cell| cell.set(0));
    PROFILE_SPLIT_CLOCK_TSC.with(|cell| cell.set(false));
    PROFILE_SPLIT_CLOCK_TSC_LINES.with(|cell| cell.set(false));
    PROFILE_SPLIT_TSC_UNAVAILABLE_REASON.with(|cell| cell.set(""));
    PROFILE_SPLIT_TSC_MIGRATION_REJECTS.with(|cell| cell.set(0));
    PROFILE_WALK_ELAPSED_TICKS.with(|cell| cell.set(0));
    PROFILE_SPLIT_OCCUPIED_TICKS.with(|cell| cell.set(0));
    PROFILE_SPLIT_EMPTY_TICKS.with(|cell| cell.set(0));
    PROFILE_SPLIT_TERMINAL_TICKS.with(|cell| cell.set(0));
    PROFILE_WALK_LINE_PROFILES.with(|profiles| profiles.borrow_mut().clear());
    PROFILE_SPLIT_TERMINAL_OPS.with(|cell| cell.set(0));
    PROFILE_SPLIT_TERMINAL_SAMPLED.with(|cell| cell.set(0));
    PROFILE_SPLIT_TERMINAL_NS.with(|cell| cell.set(0));
    PROFILE_RECORD_CALLS.with(|cell| cell.set(0));
    PROFILE_COVERS_EVAL_CALLS.with(|cell| cell.set(0));
    PROFILE_PLACEMENT_SCORE_EVAL_CALLS.with(|cell| cell.set(0));
    PROFILE_WALK_HORIZONTAL.with(|cell| cell.set(false));
    PROFILE_WALK_FIXED.with(|cell| cell.set(0));
    PROFILE_WALK_START.with(|cell| cell.set(0));
    PROFILE_RACK_TILE_SUM.with(|cell| cell.set(0));
    PROFILE_COVERS_ORIGIN_HITS.with(|hits| hits.borrow_mut().clear());
    PROFILE_COVERS_FALSE_AGG.with(|agg| *agg.borrow_mut() = CoversFalseAgg::default());
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn walk_split_should_sample(operation_index: u64) -> bool {
    if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get)
        || PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get)
    {
        // TSC reads are ordered and their fixed cost dominates small sampled
        // intervals. Time every operation in this diagnostic so category
        // totals are not amplified by 1-in-32 sampling.
        return true;
    }
    let phase = PROFILE_SPLIT_SAMPLE_PHASE.with(Cell::get);
    operation_index % WALK_SPLIT_SAMPLE_PERIOD == phase
}

#[cfg(feature = "maxscore-profile")]
struct MaxScoreWalkSplitGuard;

#[cfg(feature = "maxscore-profile")]
impl MaxScoreWalkSplitGuard {
    fn new() -> Self {
        reset_walk_split_buckets();
        PROFILE_WALK_SPLIT_ENABLED.with(|cell| cell.set(true));
        PROFILE_SPLIT_TIMING_ENABLED.with(|cell| cell.set(true));
        PROFILE_DIAG_COUNTS_ENABLED.with(|cell| cell.set(true));
        Self
    }
}

#[cfg(feature = "maxscore-profile")]
struct BestPlayWalkSplitGuard;

#[cfg(feature = "maxscore-profile")]
impl BestPlayWalkSplitGuard {
    fn new(enable_timing: bool, want_tsc: bool, want_tsc_lines: bool) -> Self {
        reset_walk_split_buckets();
        let wants_rdtscp = want_tsc || want_tsc_lines;
        let unavailable = if wants_rdtscp {
            rdtscp_unavailable_reason()
        } else {
            None
        };
        if let Some(reason) = unavailable {
            PROFILE_SPLIT_TSC_UNAVAILABLE_REASON.with(|cell| cell.set(reason));
        }
        let use_tsc = enable_timing && want_tsc && !want_tsc_lines && unavailable.is_none();
        let use_tsc_lines = enable_timing && want_tsc_lines && unavailable.is_none();
        PROFILE_SPLIT_CLOCK_TSC.with(|cell| cell.set(use_tsc));
        PROFILE_SPLIT_CLOCK_TSC_LINES.with(|cell| cell.set(use_tsc_lines));
        if use_tsc || use_tsc_lines {
            PROFILE_SPLIT_SAMPLE_PHASE.with(|phase| phase.set(0));
        }
        if enable_timing && !use_tsc && !use_tsc_lines {
            let timer_pair_overhead_ns = measure_instant_pair_overhead_ns();
            PROFILE_SPLIT_TIMER_PAIR_OVERHEAD_NS.with(|cell| cell.set(timer_pair_overhead_ns));
        }
        PROFILE_DIAG_COUNTS_ENABLED.with(|cell| cell.set(false));
        PROFILE_WALK_SPLIT_ENABLED.with(|cell| cell.set(true));
        PROFILE_SPLIT_TIMING_ENABLED.with(|cell| cell.set(enable_timing && !use_tsc_lines));
        Self
    }
}

#[cfg(feature = "maxscore-profile")]
fn measure_instant_pair_overhead_ns() -> u64 {
    let mut elapsed_sum = 0u64;
    for _ in 0..WALK_SPLIT_TIMER_CALIBRATION_PAIRS {
        elapsed_sum = elapsed_sum.saturating_add(elapsed_ns(Instant::now()));
    }
    elapsed_sum / WALK_SPLIT_TIMER_CALIBRATION_PAIRS
}

#[cfg(feature = "maxscore-profile")]
impl Drop for BestPlayWalkSplitGuard {
    fn drop(&mut self) {
        PROFILE_WALK_SPLIT_ENABLED.with(|cell| cell.set(false));
        PROFILE_SPLIT_TIMING_ENABLED.with(|cell| cell.set(false));
    }
}

#[cfg(feature = "maxscore-profile")]
impl Drop for MaxScoreWalkSplitGuard {
    fn drop(&mut self) {
        PROFILE_WALK_SPLIT_ENABLED.with(|cell| cell.set(false));
        PROFILE_SPLIT_TIMING_ENABLED.with(|cell| cell.set(false));
        PROFILE_DIAG_COUNTS_ENABLED.with(|cell| cell.set(false));
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn bump_record_call() {
    if PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) {
        PROFILE_RECORD_CALLS.with(|slot| slot.set(slot.get().saturating_add(1)));
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn bump_covers_eval() {
    if PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) {
        PROFILE_COVERS_EVAL_CALLS.with(|slot| slot.set(slot.get().saturating_add(1)));
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn bump_placement_score_eval() {
    if PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) {
        PROFILE_PLACEMENT_SCORE_EVAL_CALLS.with(|slot| slot.set(slot.get().saturating_add(1)));
    }
}

#[cfg(feature = "maxscore-profile")]
#[derive(Clone, Copy)]
struct CoversOriginHit {
    horizontal: bool,
    fixed: u8,
    walk_start: u8,
    leftmost_placed_index: u8,
    leftmost_placed_row: u8,
    leftmost_placed_col: u8,
    leftmost_covered_anchor_index: i8,
    leftmost_covered_anchor_row: i8,
    leftmost_covered_anchor_col: i8,
    placed_len: u8,
    key: u128,
}

#[cfg(feature = "maxscore-profile")]
#[derive(Clone)]
pub struct CoversOriginSummary {
    pub covers_passing_records: u64,
    pub unique_keys: u64,
    pub multiplicity_histogram: Vec<(u64, u64)>,
    pub opposite_orientation_single_tile_records: u64,
    pub same_lane_extra_start_records: u64,
    pub leftmost_placed_ne_leftmost_covered_anchor_records: u64,
    pub ambiguous_unclassifiable_records: u64,
    pub missing_leftmost_covered_anchor_records: u64,
    pub mixed_orientation_multitile_records: u64,
    pub overlap_orientation_and_extra_start_records: u64,
    pub same_key_same_orientation_multiple_fixed_records: u64,
    pub duplicate_same_start_records: u64,
}

#[cfg(feature = "maxscore-profile")]
fn empty_covers_origin_summary() -> CoversOriginSummary {
    CoversOriginSummary {
        covers_passing_records: 0,
        unique_keys: 0,
        multiplicity_histogram: Vec::new(),
        opposite_orientation_single_tile_records: 0,
        same_lane_extra_start_records: 0,
        leftmost_placed_ne_leftmost_covered_anchor_records: 0,
        ambiguous_unclassifiable_records: 0,
        missing_leftmost_covered_anchor_records: 0,
        mixed_orientation_multitile_records: 0,
        overlap_orientation_and_extra_start_records: 0,
        same_key_same_orientation_multiple_fixed_records: 0,
        duplicate_same_start_records: 0,
    }
}

fn lane_index(row: usize, col: usize, horizontal: bool) -> usize {
    if horizontal {
        col
    } else {
        row
    }
}

fn lane_anchor_mask(anchor_indexes: &[usize]) -> u16 {
    let mut mask = 0u16;
    for &index in anchor_indexes {
        mask |= 1u16 << index;
    }
    mask
}

#[cfg(feature = "maxscore-profile")]
fn set_covers_origin_walk(horizontal: bool, fixed: usize, start: usize) {
    if !PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) {
        return;
    }
    PROFILE_WALK_HORIZONTAL.with(|cell| cell.set(horizontal));
    PROFILE_WALK_FIXED.with(|cell| cell.set(fixed));
    PROFILE_WALK_START.with(|cell| cell.set(start));
}

#[cfg(feature = "maxscore-profile")]
fn capture_covers_origin_if_armed(
    placed: &[(usize, usize, u8, bool)],
    horizontal: bool,
    fixed: usize,
    anchors: &std::collections::HashSet<(usize, usize)>,
    board_empty: bool,
) {
    if !PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) || placed.is_empty() {
        return;
    }
    let mut leftmost_placed_index = usize::MAX;
    let mut leftmost_placed_row = 0usize;
    let mut leftmost_placed_col = 0usize;
    for &(row, col, _, _) in placed {
        let index = lane_index(row, col, horizontal);
        if index < leftmost_placed_index {
            leftmost_placed_index = index;
            leftmost_placed_row = row;
            leftmost_placed_col = col;
        }
    }
    let mut leftmost_covered_anchor_index: Option<usize> = None;
    let mut leftmost_covered_anchor_row = 0usize;
    let mut leftmost_covered_anchor_col = 0usize;
    for &(row, col, _, _) in placed {
        let covered = if board_empty {
            row == CENTER && col == CENTER
        } else {
            anchors.contains(&(row, col))
        };
        if !covered {
            continue;
        }
        let index = lane_index(row, col, horizontal);
        let better = match leftmost_covered_anchor_index {
            None => true,
            Some(best) => index < best,
        };
        if better {
            leftmost_covered_anchor_index = Some(index);
            leftmost_covered_anchor_row = row;
            leftmost_covered_anchor_col = col;
        }
    }
    let walk_start = PROFILE_WALK_START.with(Cell::get);
    let (anchor_index, anchor_row, anchor_col) = match leftmost_covered_anchor_index {
        Some(index) => (index as i8, leftmost_covered_anchor_row as i8, leftmost_covered_anchor_col as i8),
        None => (-1, -1, -1),
    };
    PROFILE_COVERS_ORIGIN_HITS.with(|hits| {
        hits.borrow_mut().push(CoversOriginHit {
            horizontal,
            fixed: fixed as u8,
            walk_start: walk_start as u8,
            leftmost_placed_index: leftmost_placed_index as u8,
            leftmost_placed_row: leftmost_placed_row as u8,
            leftmost_placed_col: leftmost_placed_col as u8,
            leftmost_covered_anchor_index: anchor_index,
            leftmost_covered_anchor_row: anchor_row,
            leftmost_covered_anchor_col: anchor_col,
            placed_len: placed.len() as u8,
            key: compact_placement_key(placed),
        });
    });
}

#[cfg(feature = "maxscore-profile")]
fn summarize_covers_origins(hits: &[CoversOriginHit]) -> CoversOriginSummary {
    let mut summary = empty_covers_origin_summary();
    summary.covers_passing_records = hits.len() as u64;
    if hits.is_empty() {
        return summary;
    }
    let mut by_key: HashMap<u128, Vec<usize>> = HashMap::new();
    for (index, hit) in hits.iter().enumerate() {
        by_key.entry(hit.key).or_default().push(index);
        if hit.leftmost_covered_anchor_index < 0 {
            summary.missing_leftmost_covered_anchor_records =
                summary.missing_leftmost_covered_anchor_records.saturating_add(1);
        } else if hit.leftmost_placed_index as i8 != hit.leftmost_covered_anchor_index
            || hit.leftmost_placed_row != hit.leftmost_covered_anchor_row as u8
            || hit.leftmost_placed_col != hit.leftmost_covered_anchor_col as u8
        {
            summary.leftmost_placed_ne_leftmost_covered_anchor_records = summary
                .leftmost_placed_ne_leftmost_covered_anchor_records
                .saturating_add(1);
        }
    }
    summary.unique_keys = by_key.len() as u64;
    let mut histogram: std::collections::BTreeMap<u64, u64> = std::collections::BTreeMap::new();
    let mut ambiguous = vec![false; hits.len()];
    for missing in hits.iter().enumerate().filter_map(|(i, hit)| {
        if hit.leftmost_covered_anchor_index < 0 {
            Some(i)
        } else {
            None
        }
    }) {
        ambiguous[missing] = true;
    }
    for indices in by_key.values() {
        let multiplicity = indices.len() as u64;
        *histogram.entry(multiplicity).or_insert(0) += 1;
        let both_orients = indices.iter().any(|&i| hits[i].horizontal)
            && indices.iter().any(|&i| !hits[i].horizontal);
        let all_single_tile = indices.iter().all(|&i| hits[i].placed_len == 1);
        if both_orients && !all_single_tile {
            for &i in indices {
                summary.mixed_orientation_multitile_records =
                    summary.mixed_orientation_multitile_records.saturating_add(1);
                ambiguous[i] = true;
            }
        }
        if both_orients && all_single_tile {
            for &_i in indices {
                summary.opposite_orientation_single_tile_records = summary
                    .opposite_orientation_single_tile_records
                    .saturating_add(1);
            }
        }
        let mut by_orient_fixed: HashMap<(bool, u8), Vec<usize>> = HashMap::new();
        for &i in indices {
            by_orient_fixed
                .entry((hits[i].horizontal, hits[i].fixed))
                .or_default()
                .push(i);
        }
        if both_orients && all_single_tile {
            // expected: one lane per orientation (fixed = the other axis of the cell)
        } else {
            let mut orients_seen: HashMap<bool, u8> = HashMap::new();
            for &i in indices {
                match orients_seen.get(&hits[i].horizontal) {
                    Some(&fixed) if fixed != hits[i].fixed => {
                        summary.same_key_same_orientation_multiple_fixed_records = summary
                            .same_key_same_orientation_multiple_fixed_records
                            .saturating_add(1);
                        ambiguous[i] = true;
                    }
                    None => {
                        orients_seen.insert(hits[i].horizontal, hits[i].fixed);
                    }
                    _ => {}
                }
            }
        }
        for group in by_orient_fixed.values() {
            let mut starts: Vec<u8> = group.iter().map(|&i| hits[i].walk_start).collect();
            starts.sort_unstable();
            let min_start = starts[0];
            let mut seen_start: HashMap<u8, usize> = HashMap::new();
            for &i in group {
                let start = hits[i].walk_start;
                let prior = seen_start.entry(start).or_insert(0);
                *prior += 1;
                if *prior > 1 {
                    summary.duplicate_same_start_records =
                        summary.duplicate_same_start_records.saturating_add(1);
                    ambiguous[i] = true;
                    continue;
                }
                if start > min_start {
                    summary.same_lane_extra_start_records =
                        summary.same_lane_extra_start_records.saturating_add(1);
                }
            }
        }
        if both_orients && all_single_tile {
            let extra_in_key = by_orient_fixed.values().any(|group| {
                group
                    .iter()
                    .map(|&i| hits[i].walk_start)
                    .collect::<std::collections::HashSet<_>>()
                    .len()
                    > 1
            });
            if extra_in_key {
                for &i in indices {
                    summary.overlap_orientation_and_extra_start_records = summary
                        .overlap_orientation_and_extra_start_records
                        .saturating_add(1);
                    ambiguous[i] = true;
                }
            }
        }
    }
    summary.multiplicity_histogram = histogram.into_iter().collect();
    summary.ambiguous_unclassifiable_records = ambiguous.iter().filter(|flag| **flag).count() as u64;
    summary
}

#[cfg(feature = "maxscore-profile")]
#[derive(Clone)]
pub struct CoversFalseSummary {
    pub covers_false_records: u64,
    pub no_future_anchor_records: u64,
    pub remaining_insufficient_records: u64,
    pub reachable_records: u64,
    pub placed_len_histogram: Vec<(u64, u64)>,
    pub leftmost_histogram: Vec<(i64, u64)>,
    pub rightmost_histogram: Vec<(i64, u64)>,
    pub next_anchor_histogram: Vec<(i64, u64)>,
    pub empty_span_histogram: Vec<(i64, u64)>,
    pub remaining_rack_histogram: Vec<(u64, u64)>,
    pub reachable_histogram: Vec<(u64, u64)>,
    pub walk_start_histogram: Vec<(u64, u64)>,
    pub fixed_histogram: Vec<(u64, u64)>,
    pub horizontal_histogram: Vec<(u64, u64)>,
    pub composite_histogram: Vec<(String, u64)>,
}

#[cfg(feature = "maxscore-profile")]
fn empty_covers_false_summary() -> CoversFalseSummary {
    CoversFalseSummary {
        covers_false_records: 0,
        no_future_anchor_records: 0,
        remaining_insufficient_records: 0,
        reachable_records: 0,
        placed_len_histogram: Vec::new(),
        leftmost_histogram: Vec::new(),
        rightmost_histogram: Vec::new(),
        next_anchor_histogram: Vec::new(),
        empty_span_histogram: Vec::new(),
        remaining_rack_histogram: Vec::new(),
        reachable_histogram: Vec::new(),
        walk_start_histogram: Vec::new(),
        fixed_histogram: Vec::new(),
        horizontal_histogram: Vec::new(),
        composite_histogram: Vec::new(),
    }
}

#[cfg(feature = "maxscore-profile")]
fn capture_covers_false_if_armed(
    placed: &[(usize, usize, u8, bool)],
    board: &[u8; CELLS],
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
) {
    if !PROFILE_DIAG_COUNTS_ENABLED.with(Cell::get) || placed.is_empty() {
        return;
    }
    let mut leftmost = usize::MAX;
    let mut rightmost = 0usize;
    for &(row, col, _, _) in placed {
        let index = lane_index(row, col, horizontal);
        leftmost = leftmost.min(index);
        rightmost = rightmost.max(index);
    }
    let next_anchor = anchor_indexes.iter().copied().find(|&anchor| anchor > rightmost);
    let remaining = PROFILE_RACK_TILE_SUM
        .with(Cell::get)
        .saturating_sub(placed.len() as u64);
    let walk_start = PROFILE_WALK_START.with(Cell::get);
    let (next_key, empty_span, reachable, no_future, insufficient) = match next_anchor {
        None => (-1i8, -1i8, false, true, false),
        Some(anchor) => {
            let mut empty_incl = 0u8;
            let mut empty_after = 0u8;
            for index in rightmost..=anchor {
                let (row, col) = coord(fixed, index, horizontal);
                if board[row * BOARD_SIZE + col] == 0 {
                    empty_incl = empty_incl.saturating_add(1);
                    if index > rightmost {
                        empty_after = empty_after.saturating_add(1);
                    }
                }
            }
            let reachable = remaining >= u64::from(empty_after);
            (
                anchor as i8,
                empty_incl as i8,
                reachable,
                false,
                !reachable,
            )
        }
    };
    PROFILE_COVERS_FALSE_AGG.with(|agg| {
        let mut agg = agg.borrow_mut();
        agg.covers_false_records = agg.covers_false_records.saturating_add(1);
        if no_future {
            agg.no_future_anchor_records = agg.no_future_anchor_records.saturating_add(1);
        } else if insufficient {
            agg.remaining_insufficient_records =
                agg.remaining_insufficient_records.saturating_add(1);
        } else if reachable {
            agg.reachable_records = agg.reachable_records.saturating_add(1);
        }
        hist_bump_u64(&mut agg.placed_len, placed.len() as u64);
        hist_bump_i64(&mut agg.leftmost, leftmost as i64);
        hist_bump_i64(&mut agg.rightmost, rightmost as i64);
        hist_bump_i64(&mut agg.next_anchor, i64::from(next_key));
        hist_bump_i64(&mut agg.empty_span, i64::from(empty_span));
        hist_bump_u64(&mut agg.remaining_rack, remaining);
        hist_bump_u64(&mut agg.reachable, u64::from(reachable));
        hist_bump_u64(&mut agg.walk_start, walk_start as u64);
        hist_bump_u64(&mut agg.fixed, fixed as u64);
        hist_bump_u64(&mut agg.horizontal, u64::from(horizontal));
        let composite_key = (
            placed.len() as u8,
            leftmost as u8,
            rightmost as u8,
            next_key,
            empty_span,
            remaining.min(u64::from(u8::MAX)) as u8,
            u8::from(reachable),
        );
        let slot = agg.composite.entry(composite_key).or_insert(0);
        *slot = slot.saturating_add(1);
    });
}

#[cfg(feature = "maxscore-profile")]
fn summarize_covers_false(agg: &CoversFalseAgg) -> CoversFalseSummary {
    let mut summary = empty_covers_false_summary();
    summary.covers_false_records = agg.covers_false_records;
    summary.no_future_anchor_records = agg.no_future_anchor_records;
    summary.remaining_insufficient_records = agg.remaining_insufficient_records;
    summary.reachable_records = agg.reachable_records;
    summary.placed_len_histogram = agg.placed_len.iter().map(|(&k, &v)| (k, v)).collect();
    summary.leftmost_histogram = agg.leftmost.iter().map(|(&k, &v)| (k, v)).collect();
    summary.rightmost_histogram = agg.rightmost.iter().map(|(&k, &v)| (k, v)).collect();
    summary.next_anchor_histogram = agg.next_anchor.iter().map(|(&k, &v)| (k, v)).collect();
    summary.empty_span_histogram = agg.empty_span.iter().map(|(&k, &v)| (k, v)).collect();
    summary.remaining_rack_histogram = agg.remaining_rack.iter().map(|(&k, &v)| (k, v)).collect();
    summary.reachable_histogram = agg.reachable.iter().map(|(&k, &v)| (k, v)).collect();
    summary.walk_start_histogram = agg.walk_start.iter().map(|(&k, &v)| (k, v)).collect();
    summary.fixed_histogram = agg.fixed.iter().map(|(&k, &v)| (k, v)).collect();
    summary.horizontal_histogram = agg.horizontal.iter().map(|(&k, &v)| (k, v)).collect();
    summary.composite_histogram = agg
        .composite
        .iter()
        .map(|(key, &count)| {
            (
                format!(
                    "p{};l{};r{};a{};e{};rem{};ok{}",
                    key.0, key.1, key.2, key.3, key.4, key.5, key.6
                ),
                count,
            )
        })
        .collect();
    summary
}

struct PauseTimer {
    active: bool,
    start: Option<SplitMark>,
    acc: u64,
    #[cfg(feature = "maxscore-profile")]
    segments: u64,
    #[cfg(feature = "maxscore-profile")]
    sampled: bool,
}

impl PauseTimer {
    fn new(active: bool, _sampled: bool) -> Self {
        Self {
            active,
            start: if active { Some(split_mark_begin()) } else { None },
            acc: 0,
            #[cfg(feature = "maxscore-profile")]
            segments: u64::from(active),
            #[cfg(feature = "maxscore-profile")]
            sampled: _sampled,
        }
    }

    #[inline(always)]
    fn pause(&mut self) {
        if let Some(start) = self.start.take() {
            if let Some(delta) = split_mark_elapsed(start) {
                self.acc = self.acc.saturating_add(delta);
            }
        }
    }

    #[inline(always)]
    fn resume(&mut self) {
        if self.active && self.start.is_none() {
            self.start = Some(split_mark_begin());
            #[cfg(feature = "maxscore-profile")]
            {
                self.segments = self.segments.saturating_add(1);
            }
        }
    }

    #[cfg(feature = "maxscore-profile")]
    #[inline(always)]
    fn is_active(&self) -> bool {
        self.active
    }

    #[cfg(feature = "maxscore-profile")]
    #[inline(always)]
    fn is_sampled(&self) -> bool {
        self.sampled
    }

    #[allow(dead_code)]
    fn finish(mut self) -> (u64, u64) {
        self.pause();
        #[cfg(feature = "maxscore-profile")]
        return (self.acc, self.segments);
        #[cfg(not(feature = "maxscore-profile"))]
        (self.acc, 0)
    }
}

#[cfg(feature = "maxscore-profile")]
#[inline(always)]
fn walk_split_placed_stack_mutation<const SPLIT: bool>(timer: &PauseTimer) {
    if SPLIT && timer.is_sampled() {
        PROFILE_SPLIT_PLACED_STACK_SAMPLED.with(|sampled| {
            sampled.set(sampled.get().saturating_add(1));
        });
    }
}

#[inline(always)]
fn walk_split_occupied_begin<const PROFILE: bool>() -> Option<SplitMark> {
    if !PROFILE {
        return None;
    }
    #[cfg(feature = "maxscore-profile")]
    {
        let sample = PROFILE_WALK_SPLIT_ENABLED.with(Cell::get)
            && PROFILE_SPLIT_OCCUPIED_OPS.with(|ops| {
                let n = ops.get().saturating_add(1);
                ops.set(n);
                if walk_split_should_sample(n) {
                    PROFILE_SPLIT_OCCUPIED_SAMPLED
                        .with(|sampled| sampled.set(sampled.get().saturating_add(1)));
                    true
                } else {
                    false
                }
            });
        if sample && PROFILE_SPLIT_TIMING_ENABLED.with(Cell::get) {
            return Some(split_mark_begin());
        }
    }
    None
}

#[inline(always)]
fn walk_split_occupied_end<const PROFILE: bool>(_started: Option<SplitMark>) {
    if !PROFILE {
        return;
    }
    #[cfg(feature = "maxscore-profile")]
    if let Some(started) = _started {
        if let Some(delta) = split_mark_elapsed(started) {
            if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get) {
                PROFILE_SPLIT_OCCUPIED_TICKS
                    .with(|cell| cell.set(cell.get().saturating_add(delta)));
            } else {
                PROFILE_SPLIT_OCCUPIED_NS
                    .with(|cell| cell.set(cell.get().saturating_add(delta)));
            }
        }
    }
}

#[inline(always)]
fn walk_split_empty_begin<const PROFILE: bool>() -> PauseTimer {
    if !PROFILE {
        return PauseTimer::new(false, false);
    }
    #[cfg(feature = "maxscore-profile")]
    {
        let sample = PROFILE_WALK_SPLIT_ENABLED.with(Cell::get)
            && PROFILE_SPLIT_EMPTY_OPS.with(|ops| {
                let n = ops.get().saturating_add(1);
                ops.set(n);
                if walk_split_should_sample(n) {
                    PROFILE_SPLIT_EMPTY_SAMPLED
                        .with(|sampled| sampled.set(sampled.get().saturating_add(1)));
                    true
                } else {
                    false
                }
            });
        let timing_enabled = PROFILE_SPLIT_TIMING_ENABLED.with(Cell::get);
        return PauseTimer::new(sample && timing_enabled, sample);
    }
    #[cfg(not(feature = "maxscore-profile"))]
    PauseTimer::new(false, false)
}

#[inline(always)]
fn walk_split_empty_end<const PROFILE: bool>(timer: PauseTimer) {
    if !PROFILE {
        return;
    }
    #[cfg(feature = "maxscore-profile")]
    {
        let (elapsed, segments) = timer.finish();
        PROFILE_SPLIT_EMPTY_SEGMENTS
            .with(|cell| cell.set(cell.get().saturating_add(segments)));
        if elapsed > 0 {
            if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get) {
                PROFILE_SPLIT_EMPTY_TICKS
                    .with(|cell| cell.set(cell.get().saturating_add(elapsed)));
            } else {
                PROFILE_SPLIT_EMPTY_NS.with(|cell| cell.set(cell.get().saturating_add(elapsed)));
            }
        }
    }
    #[cfg(not(feature = "maxscore-profile"))]
    {
        let _ = timer;
    }
}

#[inline(always)]
fn walk_split_terminal_begin<const PROFILE: bool>() -> Option<(SplitMark, u64, u64)> {
    if !PROFILE {
        return None;
    }
    #[cfg(feature = "maxscore-profile")]
    {
        let sample = PROFILE_WALK_SPLIT_ENABLED.with(Cell::get)
            && PROFILE_SPLIT_TERMINAL_OPS.with(|ops| {
                let n = ops.get().saturating_add(1);
                ops.set(n);
                if walk_split_should_sample(n) {
                    PROFILE_SPLIT_TERMINAL_SAMPLED
                        .with(|sampled| sampled.set(sampled.get().saturating_add(1)));
                    true
                } else {
                    false
                }
            });
        if sample && PROFILE_SPLIT_TIMING_ENABLED.with(Cell::get) {
            return Some((
                split_mark_begin(),
                PROFILE_DEDUP_NS.with(Cell::get),
                PROFILE_SCORE_NS.with(Cell::get),
            ));
        }
    }
    None
}

#[inline(always)]
fn walk_split_terminal_end<const PROFILE: bool>(_started: Option<(SplitMark, u64, u64)>) {
    if !PROFILE {
        return;
    }
    #[cfg(feature = "maxscore-profile")]
    if let Some((started, dedup0, score0)) = _started {
        if let Some(total) = split_mark_elapsed(started) {
            let contrib = if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get) {
                total
            } else {
                let nested = PROFILE_DEDUP_NS
                    .with(Cell::get)
                    .saturating_sub(dedup0)
                    .saturating_add(PROFILE_SCORE_NS.with(Cell::get).saturating_sub(score0));
                total.saturating_sub(nested)
            };
            if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get) {
                PROFILE_SPLIT_TERMINAL_TICKS
                    .with(|cell| cell.set(cell.get().saturating_add(contrib)));
            } else {
                PROFILE_SPLIT_TERMINAL_NS
                    .with(|cell| cell.set(cell.get().saturating_add(contrib)));
            }
        }
    }
}

fn sorted_placement_dedup_key(
    placed: &[(usize, usize, u8, bool)],
) -> Vec<(usize, usize, u8, bool)> {
    let mut key = placed.to_vec();
    key.sort_by(|a, b| (a.0, a.1, a.2, a.3).cmp(&(b.0, b.1, b.2, b.3)));
    key
}

#[inline(always)]
fn nested_profile_timing_enabled<const PROFILE: bool>() -> bool {
    if !PROFILE {
        return false;
    }
    #[cfg(feature = "maxscore-profile")]
    {
        // TSC category timing measures the complete callback window. Avoid
        // nesting Instant timers inside it; those counters are intentionally
        // left at zero for the TSC diagnostic.
        !PROFILE_SPLIT_CLOCK_TSC.with(Cell::get)
            && !PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get)
    }
    #[cfg(not(feature = "maxscore-profile"))]
    {
        true
    }
}

fn profiled_dedup_key<const PROFILE: bool>(
    placed: &[(usize, usize, u8, bool)],
    seen: &std::collections::HashSet<Vec<(usize, usize, u8, bool)>>,
) -> Option<Vec<(usize, usize, u8, bool)>> {
    if nested_profile_timing_enabled::<PROFILE>() {
        let started = Instant::now();
        let key = sorted_placement_dedup_key(placed);
        let duplicate = seen.contains(&key);
        PROFILE_DEDUP_NS.with(|cell| cell.set(cell.get().saturating_add(elapsed_ns(started))));
        if duplicate {
            None
        } else {
            Some(key)
        }
    } else {
        let key = sorted_placement_dedup_key(placed);
        if seen.contains(&key) {
            None
        } else {
            Some(key)
        }
    }
}

fn profiled_seen_insert<const PROFILE: bool>(
    seen: &mut std::collections::HashSet<Vec<(usize, usize, u8, bool)>>,
    key: Vec<(usize, usize, u8, bool)>,
) {
    if nested_profile_timing_enabled::<PROFILE>() {
        let started = Instant::now();
        seen.insert(key);
        PROFILE_DEDUP_NS.with(|cell| cell.set(cell.get().saturating_add(elapsed_ns(started))));
    } else {
        seen.insert(key);
    }
}

fn profiled_placement_scored_play<const PROFILE: bool>(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    horizontal: bool,
    trie: &Trie,
) -> Option<ScoredPlacement> {
    #[cfg(feature = "maxscore-profile")]
    bump_placement_score_eval();
    if nested_profile_timing_enabled::<PROFILE>() {
        let started = Instant::now();
        let scored = placement_scored_play(board, placed, horizontal, trie);
        PROFILE_SCORE_NS.with(|cell| cell.set(cell.get().saturating_add(elapsed_ns(started))));
        scored
    } else {
        placement_scored_play(board, placed, horizontal, trie)
    }
}

fn profiled_placement_score_total<const PROFILE: bool>(
    board: &[u8; CELLS],
    placed: &[(usize, usize, u8, bool)],
    horizontal: bool,
    trie: &Trie,
) -> Option<i32> {
    #[cfg(feature = "maxscore-profile")]
    bump_placement_score_eval();
    if nested_profile_timing_enabled::<PROFILE>() {
        let started = Instant::now();
        let total = placement_score_total(board, placed, horizontal, trie);
        PROFILE_SCORE_NS.with(|cell| cell.set(cell.get().saturating_add(elapsed_ns(started))));
        total
    } else {
        placement_score_total(board, placed, horizontal, trie)
    }
}

/// Opt-in `generate_plays_best` timings. Buckets (a) and (b) are disjoint; (c)
/// is walk time minus (a) and (b). Clocks run only on this API.
pub struct BestPlayProfile {
    pub result: BestPlayResult,
    /// Wall time of this profiling entry, including context setup.
    pub total_elapsed_ns: u64,
    /// Time of the `scan_line` loops only (includes record work).
    pub walk_elapsed_ns: u64,
    /// (a) Dedup key to_vec/sort, HashSet contains, and HashSet insert.
    pub dedup_key_construct_lookup_insert_ns: u64,
    /// (b) `placement_scored_play` only.
    pub placement_scored_play_ns: u64,
    /// (c) `walk_elapsed_ns - (a) - (b)`: trie walk, covers checks, best-update.
    pub remaining_traversal_ns: u64,
    /// Existing `MOVEGEN_NODE_COUNT` visits; enabled only while this API runs.
    pub walk_node_visits: u64,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_sample_period: u64,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_sample_phase: u64,
    #[cfg(feature = "maxscore-profile")]
    pub walk_line_profiles: Vec<WalkLineProfile>,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_timing_enabled: bool,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_timer_pair_overhead_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_sampled_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_sampled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_scaled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_sampled_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_sampled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_sampled_segments: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_scaled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub placed_stack_sampled_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_record_prologue_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_record_prologue_sampled_ops: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_record_prologue_sampled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_callback_scaled_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_scaled_sum_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub traversal_control_residual_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub split_overshoot_ns: u64,
    #[cfg(feature = "maxscore-profile")]
    pub split_trustworthy: bool,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_clock: &'static str,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_unit: &'static str,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_tsc_available: bool,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_tsc_unavailable_reason: &'static str,
    #[cfg(feature = "maxscore-profile")]
    pub walk_elapsed_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_sampled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub occupied_child_lookup_scaled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_sampled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub empty_cell_process_scaled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_record_prologue_sampled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub terminal_callback_scaled_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub walk_split_scaled_sum_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub traversal_control_residual_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub split_overshoot_ticks: u64,
    #[cfg(feature = "maxscore-profile")]
    pub tsc_migration_rejected_intervals: u64,
    #[cfg(feature = "maxscore-profile")]
    pub split_trustworthy_ticks: bool,
}

pub struct AllPlaysResult {
    pub plays: Vec<ScoredPlacement>,
}

pub struct StreamingPlaysResult {
    pub generation_complete: bool,
    pub deadline_interrupted: bool,
    pub generated: usize,
}

/// Immutable board-only data used by move generation. A depth-2 search asks for
/// replies on the same post-root board with many different racks, so anchors
/// and per-lane anchor indexes can be shared across those calls.
pub struct MovegenBoardContext {
    board: [u8; CELLS],
    anchor_set: std::collections::HashSet<(usize, usize)>,
    lane_anchor_indexes: Vec<Vec<usize>>,
}

impl MovegenBoardContext {
    pub fn new(board: &[u8; CELLS]) -> Self {
        let anchor_set: std::collections::HashSet<(usize, usize)> =
            anchors(board).into_iter().collect();
        let mut lane_anchor_indexes = vec![Vec::new(); 2 * BOARD_SIZE];
        for (direction_index, horizontal) in [true, false].into_iter().enumerate() {
            for fixed in 0..BOARD_SIZE {
                let indexes = (0..BOARD_SIZE)
                    .filter(|&index| {
                        let (row, col) = coord(fixed, index, horizontal);
                        anchor_set.contains(&(row, col))
                    })
                    .collect();
                lane_anchor_indexes[direction_index * BOARD_SIZE + fixed] = indexes;
            }
        }
        Self {
            board: *board,
            anchor_set,
            lane_anchor_indexes,
        }
    }

    /// Derive a child-board context by updating anchors touched by a placement.
    /// The caller supplies the completed child board and the cells placed on it.
    /// All other anchor memberships are unchanged because anchors depend only on
    /// occupancy and orthogonal adjacency.
    #[cfg(test)]
    pub fn after_placements(
        &self,
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> Self {
        let mut affected = [false; CELLS];
        for &(row, col, _, _) in placements {
            debug_assert!(row < BOARD_SIZE && col < BOARD_SIZE);
            let cell = row * BOARD_SIZE + col;
            debug_assert_eq!(
                self.board[cell], 0,
                "placement must fill an empty parent cell"
            );
            debug_assert_ne!(board[cell], 0, "placement must occupy its child cell");
            affected[cell] = true;
            if row > 0 {
                affected[cell - BOARD_SIZE] = true;
            }
            if row + 1 < BOARD_SIZE {
                affected[cell + BOARD_SIZE] = true;
            }
            if col > 0 {
                affected[cell - 1] = true;
            }
            if col + 1 < BOARD_SIZE {
                affected[cell + 1] = true;
            }
        }

        let mut anchor_set = self.anchor_set.clone();
        let mut changed_anchors = Vec::with_capacity(placements.len() * 5);
        for (cell, is_affected) in affected.iter().copied().enumerate() {
            if !is_affected {
                continue;
            }
            let row = cell / BOARD_SIZE;
            let col = cell % BOARD_SIZE;
            let is_anchor = board[cell] == 0
                && ((row > 0 && board[cell - BOARD_SIZE] != 0)
                    || (row + 1 < BOARD_SIZE && board[cell + BOARD_SIZE] != 0)
                    || (col > 0 && board[cell - 1] != 0)
                    || (col + 1 < BOARD_SIZE && board[cell + 1] != 0));
            let was_anchor = anchor_set.contains(&(row, col));
            if is_anchor {
                anchor_set.insert((row, col));
            } else {
                anchor_set.remove(&(row, col));
            }
            if is_anchor != was_anchor {
                changed_anchors.push((row, col, is_anchor));
            }
        }
        if board_empty(board) {
            anchor_set.clear();
            anchor_set.insert((CENTER, CENTER));
        }

        let mut lane_anchor_indexes = self.lane_anchor_indexes.clone();
        for (row, col, new_anchor) in changed_anchors {
            set_lane_anchor(&mut lane_anchor_indexes[row], col, new_anchor);
            set_lane_anchor(&mut lane_anchor_indexes[BOARD_SIZE + col], row, new_anchor);
        }

        Self {
            board: *board,
            anchor_set,
            lane_anchor_indexes,
        }
    }

    fn lane_anchor_indexes(&self, horizontal: bool, fixed: usize) -> &[usize] {
        let direction_index = if horizontal { 0 } else { 1 };
        &self.lane_anchor_indexes[direction_index * BOARD_SIZE + fixed]
    }
}

#[cfg(test)]
fn set_lane_anchor(indexes: &mut Vec<usize>, index: usize, present: bool) {
    match indexes.binary_search(&index) {
        Ok(position) if !present => {
            indexes.remove(position);
        }
        Err(position) if present => indexes.insert(position, index),
        _ => {}
    }
}

thread_local! {
    static PARALLEL_INNER_BEST_MOVEGEN_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_CONTEXT_CACHE_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_CONTEXT_CACHE: RefCell<HashMap<[u8; CELLS], MovegenBoardContext>> = RefCell::new(HashMap::new());
    static MOVEGEN_CONTEXTS_BUILT: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_CONTEXTS_REUSED: Cell<u32> = const { Cell::new(0) };
    static MOVEGEN_DEADLINE: Cell<Option<Instant>> = const { Cell::new(None) };
    static MOVEGEN_DEADLINE_INTERRUPTED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_NODE_COUNT_ENABLED: Cell<bool> = const { Cell::new(false) };
    static MOVEGEN_NODE_COUNT: Cell<u64> = const { Cell::new(0) };
    static PROFILE_DEDUP_NS: Cell<u64> = const { Cell::new(0) };
    static PROFILE_SCORE_NS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_SPLIT_ENABLED: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TIMING_ENABLED: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_SAMPLE_PHASE: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_SAMPLE_PHASE_NEXT: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_OCCUPIED_OPS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_OCCUPIED_SAMPLED: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_OCCUPIED_NS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_EMPTY_OPS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_EMPTY_SAMPLED: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_EMPTY_NS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_EMPTY_SEGMENTS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_PLACED_STACK_SAMPLED: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TIMER_PAIR_OVERHEAD_NS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_CLOCK_TSC: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_CLOCK_TSC_LINES: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TSC_UNAVAILABLE_REASON: Cell<&'static str> = const { Cell::new("") };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TSC_MIGRATION_REJECTS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_ELAPSED_TICKS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_OCCUPIED_TICKS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_EMPTY_TICKS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TERMINAL_TICKS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_LINE_PROFILES: RefCell<Vec<WalkLineProfile>> = RefCell::new(Vec::new());
    #[cfg(all(test, feature = "maxscore-profile"))]
    static TEST_FORCE_RDTSCP_UNAVAILABLE: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TERMINAL_OPS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TERMINAL_SAMPLED: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_SPLIT_TERMINAL_NS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_DIAG_COUNTS_ENABLED: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_RECORD_CALLS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_COVERS_EVAL_CALLS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_PLACEMENT_SCORE_EVAL_CALLS: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_HORIZONTAL: Cell<bool> = const { Cell::new(false) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_FIXED: Cell<usize> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_WALK_START: Cell<usize> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_COVERS_ORIGIN_HITS: RefCell<Vec<CoversOriginHit>> = RefCell::new(Vec::new());
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_RACK_TILE_SUM: Cell<u64> = const { Cell::new(0) };
    #[cfg(feature = "maxscore-profile")]
    static PROFILE_COVERS_FALSE_AGG: RefCell<CoversFalseAgg> = RefCell::new(CoversFalseAgg {
        covers_false_records: 0,
        no_future_anchor_records: 0,
        remaining_insufficient_records: 0,
        reachable_records: 0,
        placed_len: BTreeMap::new(),
        leftmost: BTreeMap::new(),
        rightmost: BTreeMap::new(),
        next_anchor: BTreeMap::new(),
        empty_span: BTreeMap::new(),
        remaining_rack: BTreeMap::new(),
        reachable: BTreeMap::new(),
        walk_start: BTreeMap::new(),
        fixed: BTreeMap::new(),
        horizontal: BTreeMap::new(),
        composite: BTreeMap::new(),
    });
    #[cfg(test)]
    static MOVEGEN_TEST_VISIT_BUDGET: Cell<Option<usize>> = const { Cell::new(None) };
    #[cfg(test)]
    static MOVEGEN_TEST_VISIT_COUNT: Cell<usize> = const { Cell::new(0) };
}

/// Installs a cooperative deadline for GADDAG traversals on the current thread.
/// The normal move-generation APIs remain exhaustive when no guard is active.
pub struct MovegenDeadlineGuard {
    previous_deadline: Option<Instant>,
    previous_interrupted: bool,
}

struct MovegenNodeCountGuard;

impl MovegenNodeCountGuard {
    fn new() -> Self {
        MOVEGEN_NODE_COUNT.with(|count| count.set(0));
        MOVEGEN_NODE_COUNT_ENABLED.with(|enabled| enabled.set(true));
        Self
    }

    fn count(&self) -> u64 {
        MOVEGEN_NODE_COUNT.with(Cell::get)
    }
}

impl Drop for MovegenNodeCountGuard {
    fn drop(&mut self) {
        MOVEGEN_NODE_COUNT_ENABLED.with(|enabled| enabled.set(false));
    }
}

impl MovegenDeadlineGuard {
    pub fn new(deadline: Option<Instant>) -> Self {
        if let Some(new_deadline) = deadline {
            // A nested finite deadline may tighten the active outer deadline but
            // must never extend or erase it. Preserve any existing interruption
            // state so an expired outer scope remains visible to inner checks.
            let previous_deadline = MOVEGEN_DEADLINE.with(|slot| {
                let previous = slot.get();
                let effective = previous.map_or(new_deadline, |outer| outer.min(new_deadline));
                slot.set(Some(effective));
                previous
            });
            let previous_interrupted = MOVEGEN_DEADLINE_INTERRUPTED.with(Cell::get);
            Self {
                previous_deadline,
                previous_interrupted,
            }
        } else {
            // Explicit no-deadline scopes intentionally disable cooperative
            // interruption for exhaustive internal helpers, then restore the
            // enclosing scope on drop (see M825 regression test).
            let previous_deadline = MOVEGEN_DEADLINE.with(|slot| slot.replace(None));
            let previous_interrupted = MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.replace(false));
            Self {
                previous_deadline,
                previous_interrupted,
            }
        }
    }

    pub fn was_interrupted(&self) -> bool {
        MOVEGEN_DEADLINE_INTERRUPTED.with(Cell::get)
    }

    pub fn current_deadline() -> Option<Instant> {
        MOVEGEN_DEADLINE.with(Cell::get)
    }

    pub fn mark_current_interrupted() {
        MOVEGEN_DEADLINE_INTERRUPTED.with(|interrupted| interrupted.set(true));
    }

    pub fn deadline_expired_current() -> bool {
        MOVEGEN_DEADLINE.with(Cell::get).is_some() && movegen_deadline_expired()
    }

}

impl Drop for MovegenDeadlineGuard {
    fn drop(&mut self) {
        MOVEGEN_DEADLINE.with(|slot| slot.set(self.previous_deadline));
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(self.previous_interrupted));
    }
}

fn movegen_deadline_expired() -> bool {
    if MOVEGEN_DEADLINE_INTERRUPTED.with(Cell::get) {
        return true;
    }
    #[cfg(test)]
    if MOVEGEN_TEST_VISIT_BUDGET.with(|slot| {
        let Some(remaining) = slot.get() else {
            return false;
        };
        MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(count.get() + 1));
        if remaining == 0 {
            return true;
        }
        slot.set(Some(remaining - 1));
        false
    }) {
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(true));
        return true;
    }
    let expired = MOVEGEN_DEADLINE.with(|slot| {
        slot.get()
            .is_some_and(|deadline| Instant::now() >= deadline)
    });
    if expired {
        MOVEGEN_DEADLINE_INTERRUPTED.with(|slot| slot.set(true));
    }
    expired
}

pub struct MovegenContextCacheGuard {
    previous_cache: HashMap<[u8; CELLS], MovegenBoardContext>,
    previous_enabled: bool,
    previous_built: u32,
    previous_reused: u32,
    // A thread-local scope must be dropped on its creating thread.
    _thread: std::marker::PhantomData<std::rc::Rc<()>>,
}

impl MovegenContextCacheGuard {
    pub fn new(enabled: bool) -> Self {
        Self {
            previous_cache: MOVEGEN_CONTEXT_CACHE.with(RefCell::take),
            previous_enabled: MOVEGEN_CONTEXT_CACHE_ENABLED.with(|flag| flag.replace(enabled)),
            previous_built: MOVEGEN_CONTEXTS_BUILT.with(|count| count.replace(0)),
            previous_reused: MOVEGEN_CONTEXTS_REUSED.with(|count| count.replace(0)),
            _thread: std::marker::PhantomData,
        }
    }

    pub fn stats(&self) -> (u32, u32) {
        let built = MOVEGEN_CONTEXTS_BUILT.with(Cell::get);
        let reused = MOVEGEN_CONTEXTS_REUSED.with(Cell::get);
        (built, reused)
    }
}

impl Drop for MovegenContextCacheGuard {
    fn drop(&mut self) {
        MOVEGEN_CONTEXT_CACHE.with(|cache| cache.replace(std::mem::take(&mut self.previous_cache)));
        MOVEGEN_CONTEXT_CACHE_ENABLED.with(|flag| flag.set(self.previous_enabled));
        MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(self.previous_built));
        MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(self.previous_reused));
    }
}

/// Enables a fresh per-thread cache for one parallel worker batch.
pub struct WorkerMovegenCacheScope;

impl WorkerMovegenCacheScope {
    pub fn enable() -> MovegenContextCacheGuard {
        MovegenContextCacheGuard::new(true)
    }
}

/// Prime the opt-in per-decision context cache for a child board formed by a
/// move. Repeated reply racks for that candidate then reuse the delta-derived
/// context instead of rebuilding anchors and lane indexes from scratch.
#[cfg(test)]
pub fn cache_child_context_after_placements(
    parent: &[u8; CELLS],
    child: &[u8; CELLS],
    placements: &[(usize, usize, u8, bool)],
) {
    if !MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return;
    }
    MOVEGEN_CONTEXT_CACHE.with(|cache| {
        let mut cache = cache.borrow_mut();
        if cache.contains_key(child) {
            MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
            return;
        }
        if !cache.contains_key(parent) {
            cache.insert(*parent, MovegenBoardContext::new(parent));
            MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
        }
        let child_context = cache
            .get(parent)
            .expect("parent movegen context is cached")
            .after_placements(child, placements);
        cache.insert(*child, child_context);
        MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
    });
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct CompactPlay {
    pub score: i32,
    pub horizontal: bool,
    pub len: u8,
    pub packed: [u16; 7],
}

impl CompactPlay {
    fn from_placements(
        score: i32,
        horizontal: bool,
        placed: &[(usize, usize, u8, bool)],
    ) -> Self {
        let mut packed = [0u16; 7];
        let count = placed.len().min(7);
        for (index, &(row, col, letter_idx, is_blank)) in placed.iter().take(count).enumerate() {
            packed[index] = ((row as u16) & 0x0f)
                | (((col as u16) & 0x0f) << 4)
                | (((letter_idx as u16) & 0x1f) << 8)
                | ((is_blank as u16) << 13);
        }
        Self {
            score,
            horizontal,
            len: count as u8,
            packed,
        }
    }
}

struct ScanAcc {
    running_max: i32,
    running_count: i32,
    seen: std::collections::HashSet<Vec<(usize, usize, u8, bool)>>,
    best: Option<ScoredPlacement>,
    track_best: bool,
    track_all: bool,
    track_compact_all: bool,
    compact_all: Vec<CompactPlay>,
    compact_seen: std::collections::HashSet<u128>,
    /// EX-206: track best by score + leave(remaining rack) instead of score.
    track_equity: bool,
    track_softmax: bool,
    softmax_compact_dedup: bool,
    softmax_temperature: f64,
    softmax_max: f64,
    softmax_sum: f64,
    softmax_observed_value: Option<f64>,
    softmax_observed_key: u128,
    softmax_seen: std::collections::HashSet<u128>,
    softmax_sample_rng: Option<u64>,
    softmax_sampled: Option<(f64, ScoredPlacement)>,
    best_equity: f64,
    orig_counts: [i32; 27],
    /// EX-215: also keep the top-K static-equity plays (empty Vec when off).
    topk: Vec<(f64, ScoredPlacement)>,
    topk_k: usize,
    topk_by_score: bool,
    all: Vec<ScoredPlacement>,
    track_bingo_patterns: bool,
    stop_on_bingo: bool,
    bingo_len_7_8_only: bool,
    bingo_patterns: std::collections::BTreeSet<[u8; 27]>,
}

pub fn generate_plays_max_score(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> MaxScoreResult {
    if MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_max_score_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    context,
                )
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_max_score_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    cache.get(board).expect("inserted movegen context"),
                )
            }
        });
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return MaxScoreResult {
            max_score: 0,
            count: 0,
        };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    MaxScoreResult {
        max_score: acc.running_max,
        count: acc.running_count,
    }
}

fn generate_plays_max_score_with_context(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> MaxScoreResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return MaxScoreResult {
            max_score: 0,
            count: 0,
        };
    }
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
                horizontal,
                fixed,
                anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    MaxScoreResult {
        max_score: acc.running_max,
        count: acc.running_count,
    }
}

/// Opt-in diagnostic for the official uncached max-score generator.
/// Compiled only with `--features maxscore-profile`. Never consults
/// `MovegenBoardContext` or the context cache.
#[cfg(feature = "maxscore-profile")]
pub struct MaxScoreProfile {
    pub result: MaxScoreResult,
    pub total_elapsed_ns: u64,
    pub setup_elapsed_ns: u64,
    pub walk_elapsed_ns: u64,
    pub nested_dedup_key_construct_lookup_insert_ns: u64,
    pub nested_placement_scored_play_ns: u64,
    pub nested_remaining_traversal_ns: u64,
    pub walk_node_visits: u64,
    pub movegen_context_cache_enabled: bool,
    pub walk_split_sample_period: u64,
    pub walk_split_scale_method: &'static str,
    pub occupied_child_lookup_ops: u64,
    pub occupied_child_lookup_sampled_ops: u64,
    pub occupied_child_lookup_sampled_ns: u64,
    pub occupied_child_lookup_scaled_ns: u64,
    pub empty_cell_process_ops: u64,
    pub empty_cell_process_sampled_ops: u64,
    pub empty_cell_process_sampled_ns: u64,
    pub empty_cell_process_scaled_ns: u64,
    pub terminal_record_prologue_ops: u64,
    pub terminal_record_prologue_sampled_ops: u64,
    pub terminal_record_prologue_sampled_ns: u64,
    pub terminal_record_prologue_scaled_ns: u64,
    pub walk_split_scaled_sum_ns: u64,
    pub walk_split_residual_ns: u64,
    pub walk_split_overshoot_ns: u64,
    pub walk_split_trustworthy: bool,
    pub record_calls: u64,
    pub covers_eval_calls: u64,
    pub placement_score_eval_calls: u64,
    pub covers_origin: CoversOriginSummary,
    pub covers_false: CoversFalseSummary,
}

#[cfg(feature = "maxscore-profile")]
fn empty_max_score_profile(
    total_started: Instant,
    setup_elapsed_ns: u64,
    cache_enabled: bool,
    walk_node_visits: u64,
) -> MaxScoreProfile {
    MaxScoreProfile {
        result: MaxScoreResult {
            max_score: 0,
            count: 0,
        },
        total_elapsed_ns: elapsed_ns(total_started),
        setup_elapsed_ns,
        walk_elapsed_ns: 0,
        nested_dedup_key_construct_lookup_insert_ns: 0,
        nested_placement_scored_play_ns: 0,
        nested_remaining_traversal_ns: 0,
        walk_node_visits,
        movegen_context_cache_enabled: cache_enabled,
        walk_split_sample_period: WALK_SPLIT_SAMPLE_PERIOD,
        walk_split_scale_method: WALK_SPLIT_SCALE_METHOD,
        occupied_child_lookup_ops: 0,
        occupied_child_lookup_sampled_ops: 0,
        occupied_child_lookup_sampled_ns: 0,
        occupied_child_lookup_scaled_ns: 0,
        empty_cell_process_ops: 0,
        empty_cell_process_sampled_ops: 0,
        empty_cell_process_sampled_ns: 0,
        empty_cell_process_scaled_ns: 0,
        terminal_record_prologue_ops: 0,
        terminal_record_prologue_sampled_ops: 0,
        terminal_record_prologue_sampled_ns: 0,
        terminal_record_prologue_scaled_ns: 0,
        walk_split_scaled_sum_ns: 0,
        walk_split_residual_ns: 0,
        walk_split_overshoot_ns: 0,
        walk_split_trustworthy: false,
        record_calls: 0,
        covers_eval_calls: 0,
        placement_score_eval_calls: 0,
        covers_origin: empty_covers_origin_summary(),
        covers_false: empty_covers_false_summary(),
    }
}

#[cfg(feature = "maxscore-profile")]
pub fn generate_plays_max_score_profiled(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> MaxScoreProfile {
    let total_started = Instant::now();
    PROFILE_DEDUP_NS.with(|cell| cell.set(0));
    PROFILE_SCORE_NS.with(|cell| cell.set(0));
    let split_guard = MaxScoreWalkSplitGuard::new();
    let rack_tile_sum: u64 = rack_counts.iter().map(|&count| count.max(0) as u64).sum();
    PROFILE_RACK_TILE_SUM.with(|cell| cell.set(rack_tile_sum));
    let node_guard = MovegenNodeCountGuard::new();
    let cache_enabled = MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get);

    let setup_started = Instant::now();
    let raw_anchors = anchors(board);
    if raw_anchors.is_empty() {
        let setup_elapsed_ns = elapsed_ns(setup_started);
        let walk_node_visits = node_guard.count();
        drop(node_guard);
        return empty_max_score_profile(
            total_started,
            setup_elapsed_ns,
            cache_enabled,
            walk_node_visits,
        );
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = raw_anchors.into_iter().collect();
    let mut setup_elapsed_ns = elapsed_ns(setup_started);

    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    let mut walk_elapsed_ns = 0u64;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let collect_started = Instant::now();
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            setup_elapsed_ns = setup_elapsed_ns.saturating_add(elapsed_ns(collect_started));
            if anchor_indexes.is_empty() {
                continue;
            }
            let walk_started = Instant::now();
            scan_line_inner::<true, true, true>(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
            walk_elapsed_ns = walk_elapsed_ns.saturating_add(elapsed_ns(walk_started));
        }
    }

    let nested_dedup_key_construct_lookup_insert_ns = PROFILE_DEDUP_NS.with(Cell::get);
    let nested_placement_scored_play_ns = PROFILE_SCORE_NS.with(Cell::get);
    let nested_remaining_traversal_ns = walk_elapsed_ns
        .saturating_sub(nested_dedup_key_construct_lookup_insert_ns)
        .saturating_sub(nested_placement_scored_play_ns);
    let occupied_child_lookup_ops = PROFILE_SPLIT_OCCUPIED_OPS.with(Cell::get);
    let occupied_child_lookup_sampled_ops = PROFILE_SPLIT_OCCUPIED_SAMPLED.with(Cell::get);
    let occupied_child_lookup_sampled_ns = PROFILE_SPLIT_OCCUPIED_NS.with(Cell::get);
    let occupied_child_lookup_scaled_ns = scale_sampled_ns(
        occupied_child_lookup_sampled_ns,
        occupied_child_lookup_sampled_ops,
        occupied_child_lookup_ops,
    );
    let empty_cell_process_ops = PROFILE_SPLIT_EMPTY_OPS.with(Cell::get);
    let empty_cell_process_sampled_ops = PROFILE_SPLIT_EMPTY_SAMPLED.with(Cell::get);
    let empty_cell_process_sampled_ns = PROFILE_SPLIT_EMPTY_NS.with(Cell::get);
    let empty_cell_process_scaled_ns = scale_sampled_ns(
        empty_cell_process_sampled_ns,
        empty_cell_process_sampled_ops,
        empty_cell_process_ops,
    );
    let terminal_record_prologue_ops = PROFILE_SPLIT_TERMINAL_OPS.with(Cell::get);
    let terminal_record_prologue_sampled_ops = PROFILE_SPLIT_TERMINAL_SAMPLED.with(Cell::get);
    let terminal_record_prologue_sampled_ns = PROFILE_SPLIT_TERMINAL_NS.with(Cell::get);
    let terminal_record_prologue_scaled_ns = scale_sampled_ns(
        terminal_record_prologue_sampled_ns,
        terminal_record_prologue_sampled_ops,
        terminal_record_prologue_ops,
    );
    let walk_split_scaled_sum_ns = occupied_child_lookup_scaled_ns
        .saturating_add(empty_cell_process_scaled_ns)
        .saturating_add(terminal_record_prologue_scaled_ns);
    let walk_split_residual_ns =
        nested_remaining_traversal_ns.saturating_sub(walk_split_scaled_sum_ns);
    let walk_split_overshoot_ns =
        walk_split_scaled_sum_ns.saturating_sub(nested_remaining_traversal_ns);
    let walk_split_trustworthy = walk_split_overshoot_ns == 0
        && occupied_child_lookup_sampled_ops > 0
        && empty_cell_process_sampled_ops > 0
        && terminal_record_prologue_sampled_ops > 0;
    let record_calls = PROFILE_RECORD_CALLS.with(Cell::get);
    let covers_eval_calls = PROFILE_COVERS_EVAL_CALLS.with(Cell::get);
    let placement_score_eval_calls = PROFILE_PLACEMENT_SCORE_EVAL_CALLS.with(Cell::get);
    let covers_origin = PROFILE_COVERS_ORIGIN_HITS.with(|hits| summarize_covers_origins(&hits.borrow()));
    let covers_false = PROFILE_COVERS_FALSE_AGG.with(|agg| summarize_covers_false(&agg.borrow()));
    let walk_node_visits = node_guard.count();
    drop(node_guard);
    drop(split_guard);
    MaxScoreProfile {
        result: MaxScoreResult {
            max_score: acc.running_max,
            count: acc.running_count,
        },
        total_elapsed_ns: elapsed_ns(total_started),
        setup_elapsed_ns,
        walk_elapsed_ns,
        nested_dedup_key_construct_lookup_insert_ns,
        nested_placement_scored_play_ns,
        nested_remaining_traversal_ns,
        walk_node_visits,
        movegen_context_cache_enabled: cache_enabled,
        walk_split_sample_period: WALK_SPLIT_SAMPLE_PERIOD,
        walk_split_scale_method: WALK_SPLIT_SCALE_METHOD,
        occupied_child_lookup_ops,
        occupied_child_lookup_sampled_ops,
        occupied_child_lookup_sampled_ns,
        occupied_child_lookup_scaled_ns,
        empty_cell_process_ops,
        empty_cell_process_sampled_ops,
        empty_cell_process_sampled_ns,
        empty_cell_process_scaled_ns,
        terminal_record_prologue_ops,
        terminal_record_prologue_sampled_ops,
        terminal_record_prologue_sampled_ns,
        terminal_record_prologue_scaled_ns,
        walk_split_scaled_sum_ns,
        walk_split_residual_ns,
        walk_split_overshoot_ns,
        walk_split_trustworthy,
        record_calls,
        covers_eval_calls,
        placement_score_eval_calls,
        covers_origin,
        covers_false,
    }
}

#[cfg(all(test, feature = "maxscore-profile"))]
mod maxscore_profile_tests {
    use super::{
        generate_plays_best, generate_plays_best_profiled, generate_plays_best_profiled_tsc,
        generate_plays_best_profiled_tsc_lines, generate_plays_best_profiled_without_timers,
        generate_plays_max_score, generate_plays_max_score_profiled, MovegenContextCacheGuard,
    };
    use crate::board::{CELLS, CENTER};
    use crate::trie::Trie;

    #[test]
    fn pause_timer_counts_each_sampled_active_interval() {
        let mut timer = super::PauseTimer::new(true, true);
        timer.pause();
        timer.resume();
        timer.pause();
        timer.resume();
        let (_, segments) = timer.finish();
        assert_eq!(segments, 3);
    }

    #[test]
    fn walk_split_sampling_phase_rotates_across_all_offsets() {
        let mut phases = Vec::with_capacity(super::WALK_SPLIT_SAMPLE_PERIOD as usize);
        let mut sampled = [0u8; (super::WALK_SPLIT_SAMPLE_PERIOD * 8) as usize];
        for _ in 0..super::WALK_SPLIT_SAMPLE_PERIOD {
            super::reset_walk_split_buckets();
            phases.push(super::PROFILE_SPLIT_SAMPLE_PHASE.with(std::cell::Cell::get));
            for operation_index in 1..=sampled.len() as u64 {
                if super::walk_split_should_sample(operation_index) {
                    sampled[(operation_index - 1) as usize] += 1;
                }
            }
        }
        phases.sort_unstable();
        assert_eq!(
            phases,
            (0..super::WALK_SPLIT_SAMPLE_PERIOD).collect::<Vec<_>>()
        );
        assert!(sampled.into_iter().all(|count| count == 1));
    }

    fn trie(words: &[&str]) -> Trie {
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
    fn profiled_max_score_matches_ordinary_uncached_generator() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;
        let uncached = MovegenContextCacheGuard::new(false);
        let expected = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let profiled = generate_plays_max_score_profiled(&board, &rack, &masks, &lexicon);
        drop(uncached);
        assert_eq!(expected.max_score, profiled.result.max_score);
        assert_eq!(expected.count, profiled.result.count);
        assert!(!profiled.movegen_context_cache_enabled);
        assert_eq!(profiled.walk_split_sample_period, 32);
        assert_eq!(
            profiled
                .nested_remaining_traversal_ns
                .saturating_add(profiled.walk_split_overshoot_ns),
            profiled
                .walk_split_residual_ns
                .saturating_add(profiled.walk_split_scaled_sum_ns)
        );
        assert_eq!(
            profiled.walk_split_scaled_sum_ns,
            profiled
                .occupied_child_lookup_scaled_ns
                .saturating_add(profiled.empty_cell_process_scaled_ns)
                .saturating_add(profiled.terminal_record_prologue_scaled_ns)
        );
        if profiled.walk_split_overshoot_ns > 0 {
            assert!(!profiled.walk_split_trustworthy);
        }
        assert!(profiled.record_calls >= profiled.result.count as u64);
        assert!(profiled.covers_eval_calls <= profiled.record_calls);
        assert!(profiled.placement_score_eval_calls >= profiled.result.count as u64);
        assert!(profiled.record_calls <= profiled.terminal_record_prologue_ops);
        assert!(profiled.covers_origin.covers_passing_records <= profiled.covers_eval_calls);
        assert_eq!(
            profiled.covers_eval_calls,
            profiled
                .covers_origin
                .covers_passing_records
                .saturating_add(profiled.covers_false.covers_false_records)
        );
        assert_eq!(
            profiled.covers_false.covers_false_records,
            profiled
                .covers_false
                .no_future_anchor_records
                .saturating_add(profiled.covers_false.remaining_insufficient_records)
                .saturating_add(profiled.covers_false.reachable_records)
        );
        let false_placed: u64 = profiled
            .covers_false
            .placed_len_histogram
            .iter()
            .map(|(_, count)| *count)
            .sum();
        assert_eq!(false_placed, profiled.covers_false.covers_false_records);
        let hist_records: u64 = profiled
            .covers_origin
            .multiplicity_histogram
            .iter()
            .map(|(multiplicity, keys)| multiplicity * keys)
            .sum();
        assert_eq!(hist_records, profiled.covers_origin.covers_passing_records);
        assert!(profiled.covers_origin.unique_keys >= profiled.result.count as u64);
        assert!(
            profiled.covers_origin.opposite_orientation_single_tile_records
                <= profiled.covers_origin.covers_passing_records
        );
        assert!(
            profiled.covers_origin.same_lane_extra_start_records
                <= profiled.covers_origin.covers_passing_records
        );
        assert!(
            profiled
                .covers_origin
                .leftmost_placed_ne_leftmost_covered_anchor_records
                <= profiled.covers_origin.covers_passing_records
        );
        assert!(
            profiled.covers_origin.ambiguous_unclassifiable_records
                <= profiled.covers_origin.covers_passing_records
        );
    }

    #[test]
    fn profiled_max_score_does_not_consult_context_cache() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        let mut alternate = [0i32; 27];
        alternate[2] = 1;
        alternate[19] = 1;
        alternate[0] = 1;

        let expected_guard = MovegenContextCacheGuard::new(false);
        let expected = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let expected_alt = generate_plays_max_score(&board, &alternate, &masks, &lexicon);
        drop(expected_guard);

        let guard = MovegenContextCacheGuard::new(true);
        assert_eq!(guard.stats(), (0, 0));
        let profiled = generate_plays_max_score_profiled(&board, &rack, &masks, &lexicon);
        assert_eq!(guard.stats(), (0, 0));
        let profiled_alt = generate_plays_max_score_profiled(&board, &alternate, &masks, &lexicon);
        assert_eq!(guard.stats(), (0, 0));
        assert_eq!(expected.max_score, profiled.result.max_score);
        assert_eq!(expected.count, profiled.result.count);
        assert_eq!(expected_alt.max_score, profiled_alt.result.max_score);
        assert_eq!(expected_alt.count, profiled_alt.result.count);
        assert!(profiled.movegen_context_cache_enabled);
        let cached = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.max_score, cached.max_score);
        assert_eq!(guard.stats(), (1, 0));
    }

    #[test]
    fn official_worker_source_does_not_enable_movegen_context_cache() {
        let src = include_str!("search.rs");
        let mut cursor = 0usize;
        let mut spawn_count = 0usize;
        while let Some(rel) = src[cursor..].find("scope.spawn") {
            let start = cursor + rel;
            let body = &src[start..start.saturating_add(2500).min(src.len())];
            if body.contains("parallel_legacy_trial_value") || body.contains("PersistentLegacyWorkers")
            {
                spawn_count += 1;
                assert!(
                    !body.contains("MovegenContextCacheGuard"),
                    "official worker spawn must not construct MovegenContextCacheGuard"
                );
            }
            cursor = start + 11;
        }
        assert!(
            spawn_count >= 1,
            "expected at least one official parallel worker spawn to inspect"
        );
        assert!(src.contains("MovegenContextCacheGuard::new(movegen_context_cache)"));
    }

    #[test]
    fn profiled_best_play_split_matches_ordinary_move_and_bucket_identity() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;

        let expected = generate_plays_best(&board, &rack, &masks, &lexicon);
        let profiled = generate_plays_best_profiled(&board, &rack, &masks, &lexicon);
        let counts_only =
            generate_plays_best_profiled_without_timers(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.count, profiled.result.count);
        assert_eq!(expected.count, counts_only.result.count);
        assert_eq!(
            expected
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
            profiled
                .result
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score))
        );
        assert_eq!(
            expected
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
            counts_only
                .result
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score))
        );
        assert!(profiled.walk_split_sample_phase < profiled.walk_split_sample_period);
        assert!(!counts_only.walk_split_timing_enabled);
        assert!(counts_only.empty_cell_process_sampled_ops > 0);
        assert_eq!(counts_only.empty_cell_process_sampled_ns, 0);
        assert!(profiled.empty_cell_process_sampled_segments > 0);
        assert!(profiled.placed_stack_sampled_ops > 0);
        assert_eq!(
            profiled.walk_split_scaled_sum_ns,
            profiled
                .occupied_child_lookup_scaled_ns
                .saturating_add(profiled.empty_cell_process_scaled_ns)
                .saturating_add(profiled.terminal_callback_scaled_ns)
        );
        assert_eq!(
            profiled
                .walk_split_scaled_sum_ns
                .saturating_add(profiled.traversal_control_residual_ns),
            profiled
                .remaining_traversal_ns
                .saturating_add(profiled.split_overshoot_ns)
        );
        assert_eq!(profiled.walk_split_clock, "instant");
        assert_eq!(profiled.walk_split_unit, "ns");
        assert_eq!(profiled.walk_elapsed_ticks, 0);
    }

    #[test]
    fn tsc_interval_rejects_aux_mismatch_and_accepts_matching_aux() {
        let start = super::TscRead { tsc: 100, aux: 1 };
        let migrated = super::TscRead { tsc: 250, aux: 2 };
        let same_core = super::TscRead { tsc: 250, aux: 1 };
        assert_eq!(super::tsc_interval_ticks(start, migrated), None);
        assert_eq!(super::tsc_interval_ticks(start, same_core), Some(150));
    }

    #[test]
    fn rdtscp_availability_is_explicit_and_never_executes_on_unsupported() {
        #[cfg(not(any(target_arch = "x86", target_arch = "x86_64")))]
        {
            assert!(!super::rdtscp_supported());
            assert_eq!(super::rdtscp_unavailable_reason(), Some("not_x86"));
        }
        #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
        {
            assert_eq!(super::rdtscp_supported(), super::cpuid_rdtscp_edx27());
            if super::rdtscp_supported() {
                assert_eq!(super::rdtscp_unavailable_reason(), None);
                let start = super::tsc_start_ordered();
                let end = super::tsc_end_ordered();
                let ticks = super::tsc_interval_ticks(start, end);
                assert!(ticks.is_some(), "same-core ordered pair must keep TSC_AUX");
            } else {
                assert_eq!(
                    super::rdtscp_unavailable_reason(),
                    Some("rdtscp_cpuid_unsupported")
                );
            }
        }
    }

    struct ForceRdtscpUnavailable;

    impl ForceRdtscpUnavailable {
        fn arm() -> Self {
            super::TEST_FORCE_RDTSCP_UNAVAILABLE.with(|cell| cell.set(true));
            Self
        }
    }

    impl Drop for ForceRdtscpUnavailable {
        fn drop(&mut self) {
            super::TEST_FORCE_RDTSCP_UNAVAILABLE.with(|cell| cell.set(false));
        }
    }

    #[test]
    fn tsc_split_falls_back_without_rdtscp_when_forced_unavailable() {
        let _force = ForceRdtscpUnavailable::arm();
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;
        let expected = generate_plays_best(&board, &rack, &masks, &lexicon);
        let profiled = generate_plays_best_profiled_tsc(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.count, profiled.result.count);
        assert!(!profiled.walk_split_tsc_available);
        assert_eq!(profiled.walk_split_clock, "tsc_unavailable");
        assert!(!profiled.walk_split_tsc_unavailable_reason.is_empty());
        assert_eq!(profiled.walk_split_unit, "ns");
        assert_eq!(profiled.walk_elapsed_ticks, 0);
        assert_eq!(profiled.occupied_child_lookup_sampled_ticks, 0);
        assert!(profiled.walk_split_timing_enabled);
        assert_eq!(profiled.tsc_migration_rejected_intervals, 0);
    }

    #[test]
    fn tsc_split_matches_ordinary_move_and_op_counters_when_available() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;

        let expected = generate_plays_best(&board, &rack, &masks, &lexicon);
        let instant = generate_plays_best_profiled(&board, &rack, &masks, &lexicon);
        let tsc = generate_plays_best_profiled_tsc(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.count, tsc.result.count);
        assert_eq!(
            expected
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
            tsc.result
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score))
        );
        assert_eq!(
            instant.occupied_child_lookup_ops,
            tsc.occupied_child_lookup_ops
        );
        assert_eq!(instant.empty_cell_process_ops, tsc.empty_cell_process_ops);
        assert_eq!(
            instant.terminal_record_prologue_ops,
            tsc.terminal_record_prologue_ops
        );
        if super::rdtscp_supported() {
            assert!(tsc.walk_split_tsc_available);
            assert_eq!(tsc.walk_split_clock, "tsc");
            assert_eq!(tsc.walk_split_unit, "tsc_ticks");
            assert_eq!(tsc.walk_split_sample_period, 1);
            assert_eq!(tsc.walk_split_sample_phase, 0);
            assert_eq!(
                tsc.occupied_child_lookup_sampled_ops,
                tsc.occupied_child_lookup_ops
            );
            assert_eq!(
                tsc.empty_cell_process_sampled_ops,
                tsc.empty_cell_process_ops
            );
            assert_eq!(
                tsc.terminal_record_prologue_sampled_ops,
                tsc.terminal_record_prologue_ops
            );
            assert_eq!(tsc.walk_split_timer_pair_overhead_ns, 0);
            assert_eq!(tsc.dedup_key_construct_lookup_insert_ns, 0);
            assert_eq!(tsc.placement_scored_play_ns, 0);
            assert_eq!(tsc.occupied_child_lookup_sampled_ns, 0);
            assert_eq!(tsc.empty_cell_process_sampled_ns, 0);
            assert_eq!(tsc.terminal_record_prologue_sampled_ns, 0);
            if tsc.tsc_migration_rejected_intervals == 0 {
                assert!(tsc.walk_elapsed_ticks > 0);
            } else {
                assert!(
                    !tsc.split_trustworthy_ticks,
                    "a rejected migrated TSC interval cannot be marked trustworthy"
                );
            }
            assert_eq!(
                tsc.walk_split_scaled_sum_ticks,
                tsc.occupied_child_lookup_scaled_ticks
                    .saturating_add(tsc.empty_cell_process_scaled_ticks)
                    .saturating_add(tsc.terminal_callback_scaled_ticks)
            );
            assert_eq!(
                tsc.walk_split_scaled_sum_ticks
                    .saturating_add(tsc.traversal_control_residual_ticks),
                tsc.walk_elapsed_ticks
                    .saturating_add(tsc.split_overshoot_ticks)
            );
            assert!(
                tsc.walk_split_unit != "ns",
                "tsc ticks are not nanoseconds or core cycles"
            );
        } else {
            assert_eq!(tsc.walk_split_clock, "tsc_unavailable");
            assert_eq!(tsc.walk_elapsed_ticks, 0);
        }
    }

    #[test]
    fn tsc_line_profile_encloses_scan_lines_and_preserves_operation_counts() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * crate::board::BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;

        let expected = generate_plays_best(&board, &rack, &masks, &lexicon);
        let profile = generate_plays_best_profiled_tsc_lines(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.count, profile.result.count);
        assert_eq!(
            expected
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score)),
            profile
                .result
                .best
                .as_ref()
                .map(|play| (&play.placements, play.horizontal, play.score))
        );

        if super::rdtscp_supported() {
            assert_eq!(profile.walk_split_clock, "tsc_lines");
            assert_eq!(profile.walk_split_unit, "tsc_ticks");
            assert_eq!(profile.walk_split_sample_period, 1);
            assert_eq!(profile.walk_split_sample_phase, 0);
            assert!(!profile.walk_split_timing_enabled);
            assert!(!profile.walk_line_profiles.is_empty());
            assert_eq!(
                profile.occupied_child_lookup_sampled_ops,
                profile.occupied_child_lookup_ops
            );
            assert_eq!(
                profile.empty_cell_process_sampled_ops,
                profile.empty_cell_process_ops
            );
            assert_eq!(
                profile.terminal_record_prologue_sampled_ops,
                profile.terminal_record_prologue_ops
            );
            assert!(
                profile.walk_line_profiles.iter().all(|line| {
                    line.occupied_ops + line.empty_ops + line.terminal_ops > 0
                })
            );
            if profile.tsc_migration_rejected_intervals == 0 {
                let line_ticks = profile
                    .walk_line_profiles
                    .iter()
                    .map(|line| line.elapsed_ticks.expect("no migration rejects"))
                    .sum::<u64>();
                assert!(profile.walk_elapsed_ticks > 0);
                assert!(line_ticks <= profile.walk_elapsed_ticks);
            } else {
                assert!(profile.walk_line_profiles.iter().any(|line| line.elapsed_ticks.is_none()));
            }
        } else {
            assert_eq!(profile.walk_split_clock, "tsc_unavailable");
            assert!(profile.walk_line_profiles.is_empty());
        }
    }
}

pub fn set_parallel_inner_best_movegen(enabled: bool) {
    PARALLEL_INNER_BEST_MOVEGEN_ENABLED.with(|flag| flag.set(enabled));
}

pub fn parallel_inner_best_movegen_enabled() -> bool {
    PARALLEL_INNER_BEST_MOVEGEN_ENABLED.with(Cell::get)
}

fn best_play_scan_acc(rack_counts: &[i32; 27]) -> ScanAcc {
    ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    }
}

fn merge_lane_best(into: &mut BestPlayResult, lane: BestPlayResult) {
    into.count = into.count.saturating_add(lane.count);
    match (into.best.take(), lane.best) {
        (None, None) => {}
        (Some(a), None) => into.best = Some(a),
        (None, Some(b)) => into.best = Some(b),
        (Some(a), Some(b)) => {
            if beats_incumbent(&b, &a) {
                into.best = Some(b);
            } else {
                into.best = Some(a);
            }
        }
    }
}

const PARALLEL_INNER_BEST_WORKERS: usize = 4;

pub fn generate_plays_best_with_context_parallel(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> BestPlayResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let mut lanes: Vec<(usize, bool, usize, Vec<usize>)> = Vec::new();
    let mut lane_index = 0usize;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            lanes.push((lane_index, horizontal, fixed, anchor_indexes.to_vec()));
            lane_index += 1;
        }
    }
    let worker_count = PARALLEL_INNER_BEST_WORKERS
        .max(1)
        .min(lanes.len().max(1));
    let deadline = MovegenDeadlineGuard::current_deadline();
    let lane_results = thread::scope(|scope| {
        let mut handles = Vec::with_capacity(worker_count);
        for worker in 0..worker_count {
            let worker_lanes = lanes.clone();
            handles.push(scope.spawn(move || {
                let deadline_guard = MovegenDeadlineGuard::new(deadline);
                let mut local = Vec::new();
                for (lane_index, horizontal, fixed, anchor_indexes) in worker_lanes {
                    if lane_index % worker_count != worker {
                        continue;
                    }
                    if deadline_guard.was_interrupted() {
                        break;
                    }
                    let mut acc = best_play_scan_acc(rack_counts);
                    let mut counts = *rack_counts;
                    scan_line(
                        board,
                        trie,
                        &mut counts,
                        &context.anchor_set,
                        horizontal,
                        fixed,
                        &anchor_indexes,
                        &mut acc,
                        cross_masks,
                        None,
                    );
                    local.push((
                        lane_index,
                        BestPlayResult {
                            best: acc.best,
                            count: acc.running_count,
                        },
                    ));
                }
                (local, deadline_guard.was_interrupted())
            }));
        }
        let mut combined = Vec::new();
        let mut interrupted = false;
        for handle in handles {
            let (results, worker_interrupted) = handle
                .join()
                .expect("parallel inner best movegen worker panicked");
            combined.extend(results);
            interrupted |= worker_interrupted;
        }
        (combined, interrupted)
    });
    let (mut lane_results, interrupted) = lane_results;
    if interrupted {
        MovegenDeadlineGuard::mark_current_interrupted();
    }
    lane_results.sort_by_key(|(lane_index, _)| *lane_index);
    let mut merged = BestPlayResult {
        best: None,
        count: 0,
    };
    for (_, lane_best) in lane_results {
        merge_lane_best(&mut merged, lane_best);
    }
    merged
}

pub fn generate_plays_best(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayResult {
    let parallel_inner = PARALLEL_INNER_BEST_MOVEGEN_ENABLED.with(Cell::get);
    let cached = MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get);
    if cached {
        MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            let context = if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                context
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                cache.get(board).expect("inserted movegen context")
            };
            if parallel_inner {
                generate_plays_best_with_context_parallel(
                    board, rack_counts, cross_masks, trie, context,
                )
            } else {
                generate_plays_best_with_context(board, rack_counts, cross_masks, trie, context)
            }
        })
    } else {
        let context = MovegenBoardContext::new(board);
        if parallel_inner {
            generate_plays_best_with_context_parallel(
                board,
                rack_counts,
                cross_masks,
                trie,
                &context,
            )
        } else {
            generate_plays_best_with_context(board, rack_counts, cross_masks, trie, &context)
        }
    }
}

#[cfg(test)]
mod movegen_context_tests {
    use super::{
        cache_child_context_after_placements, generate_plays_all, generate_plays_all_parallel,
        generate_plays_best, generate_plays_best_static_equity, generate_plays_best_with_context,
        generate_plays_max_score, set_parallel_inner_best_movegen,
        MovegenBoardContext, MovegenContextCacheGuard, MovegenDeadlineGuard,
        MOVEGEN_TEST_VISIT_BUDGET, MOVEGEN_TEST_VISIT_COUNT,
    };
    use crate::board::{pack_cross_masks, BOARD_SIZE, CELLS, CENTER};
    use crate::trie::Trie;
    use std::cell::Cell;
    use std::time::Instant;

    fn trie(words: &[&str]) -> Trie {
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

    fn apply_fixture_placements(
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> [u8; CELLS] {
        let mut child = *board;
        for &(row, col, letter, blank) in placements {
            child[row * BOARD_SIZE + col] = (letter + 1) | if blank { 0x80 } else { 0 };
        }
        child
    }

    fn assert_incremental_context_matches(
        board: &[u8; CELLS],
        placements: &[(usize, usize, u8, bool)],
    ) -> [u8; CELLS] {
        let child = apply_fixture_placements(board, placements);
        let incremental = MovegenBoardContext::new(board).after_placements(&child, placements);
        let rebuilt = MovegenBoardContext::new(&child);
        assert_eq!(incremental.board, rebuilt.board);
        assert_eq!(incremental.anchor_set, rebuilt.anchor_set);
        assert_eq!(incremental.lane_anchor_indexes, rebuilt.lane_anchor_indexes);
        child
    }

    fn assert_same(old: &super::BestPlayResult, cached: &super::BestPlayResult) {
        assert_eq!(old.count, cached.count);
        assert_eq!(
            old.best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score)),
            cached
                .best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score))
        );

    }

    #[test]
    fn cached_board_context_matches_uncached_results_and_reuses_repeated_board() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let uncached_guard = MovegenContextCacheGuard::new(false);
        let old_empty = generate_plays_best(&board, &rack, &masks, &lexicon);
        drop(uncached_guard);
        let guard = MovegenContextCacheGuard::new(true);
        let cached_empty = generate_plays_best(&board, &rack, &masks, &lexicon);
        let cached_empty_again = generate_plays_best(&board, &rack, &masks, &lexicon);
        assert_same(&old_empty, &cached_empty);
        assert_same(&old_empty, &cached_empty_again);

        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let mut rack2 = [0i32; 27];
        rack2[0] = 1;
        rack2[18] = 1;
        rack2[4] = 1;
        rack2[26] = 1;
        let context = MovegenBoardContext::new(&board);
        let old_occupied =
            generate_plays_best_with_context(&board, &rack2, &masks, &lexicon, &context);
        let cached_occupied = generate_plays_best(&board, &rack2, &masks, &lexicon);
        assert_same(&old_occupied, &cached_occupied);
        let (_, reused) = guard.stats();
        assert_eq!(
            reused, 1,
            "repeated lookup of the same board must reuse its context"
        );
    }

    #[test]
    fn incremental_child_context_matches_full_rebuild_on_occupancy_regimes() {
        let empty = [0u8; CELLS];
        let opening = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let opening_board = assert_incremental_context_matches(&empty, &opening);

        let midgame = [
            (CENTER - 1, CENTER, 2, false),
            (CENTER + 1, CENTER, 19, true),
            (CENTER, CENTER - 1, 0, false),
        ];
        let midgame_board = assert_incremental_context_matches(&opening_board, &midgame);

        let mut crowded_board = [0u8; CELLS];
        let crowded_forced_empty = [1 * BOARD_SIZE + 7, 2 * BOARD_SIZE + 7, 3 * BOARD_SIZE + 7];
        for row in 2..BOARD_SIZE - 2 {
            for col in 2..BOARD_SIZE - 2 {
                let cell = row * BOARD_SIZE + col;
                if (row * 17 + col * 13) % 4 == 0 && !crowded_forced_empty.contains(&cell) {
                    crowded_board[cell] = ((row + col) % 26 + 1) as u8;
                }
            }
        }
        let crowded = [(1, 7, 4, false), (2, 7, 19, false), (3, 7, 0, true)];
        assert_incremental_context_matches(&crowded_board, &crowded);

        let mut board = midgame_board;
        let mut state = 0x9e37_79b9_u32;
        for step in 0..64 {
            let mut chosen = None;
            for _ in 0..CELLS * 2 {
                state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
                let cell = (state as usize) % CELLS;
                if board[cell] != 0 {
                    continue;
                }
                let row = cell / BOARD_SIZE;
                let col = cell % BOARD_SIZE;
                let connected = (row > 0 && board[cell - BOARD_SIZE] != 0)
                    || (row + 1 < BOARD_SIZE && board[cell + BOARD_SIZE] != 0)
                    || (col > 0 && board[cell - 1] != 0)
                    || (col + 1 < BOARD_SIZE && board[cell + 1] != 0);
                if connected {
                    chosen = Some((row, col));
                    break;
                }
            }
            let (row, col) = chosen.expect("fixture growth has an adjacent empty cell");
            let placement = [(row, col, (step % 26) as u8, step % 7 == 0)];
            board = assert_incremental_context_matches(&board, &placement);
        }
    }

    #[test]
    fn incremental_context_preserves_cached_move_outputs() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let parent = [0u8; CELLS];
        let placements = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let child = apply_fixture_placements(&parent, &placements);
        let context = MovegenBoardContext::new(&parent).after_placements(&child, &placements);
        let rebuilt = MovegenBoardContext::new(&child);
        let masks = pack_cross_masks(&child, &lexicon);
        let mut rack = [0i32; 27];
        rack[2] = 1;
        rack[4] = 1;
        rack[18] = 1;
        rack[26] = 1;
        let expected = generate_plays_best_with_context(&child, &rack, &masks, &lexicon, &rebuilt);
        let actual = generate_plays_best_with_context(&child, &rack, &masks, &lexicon, &context);
        assert_same(&expected, &actual);
    }

    #[test]
    fn primed_child_context_matches_full_reply_results_and_is_reused() {
        let lexicon = trie(&["AT", "ATE", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let parent = [0u8; CELLS];
        let placements = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let child = apply_fixture_placements(&parent, &placements);
        let masks = pack_cross_masks(&child, &lexicon);
        let mut racks = [[0i32; 27]; 3];
        racks[0][2] = 1;
        racks[0][4] = 1;
        racks[1][18] = 1;
        racks[1][0] = 1;
        racks[2][26] = 1;
        racks[2][19] = 1;
        let expected: Vec<_> = racks
            .iter()
            .map(|rack| generate_plays_max_score(&child, rack, &masks, &lexicon))
            .collect();

        let guard = MovegenContextCacheGuard::new(true);
        cache_child_context_after_placements(&parent, &child, &placements);
        let actual: Vec<_> = racks
            .iter()
            .map(|rack| generate_plays_max_score(&child, rack, &masks, &lexicon))
            .collect();

        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.max_score, plain.max_score);
            assert_eq!(cached.count, plain.count);
        }
        assert_eq!(guard.stats(), (2, 3));
    }

    #[test]
    #[ignore = "bounded release-mode EX-256 timing batch"]
    fn benchmark_incremental_child_context_construction() {
        let empty = [0u8; CELLS];
        let opening = [(CENTER, CENTER, 0, false), (CENTER, CENTER + 1, 19, false)];
        let opening_child = apply_fixture_placements(&empty, &opening);

        let mut midgame_parent = [0u8; CELLS];
        for col in (CENTER - 5)..=(CENTER + 5) {
            midgame_parent[CENTER * BOARD_SIZE + col] = ((col % 26) + 1) as u8;
        }
        let midgame = [(CENTER - 1, CENTER, 2, false), (CENTER + 1, CENTER, 19, true)];
        let midgame_child = apply_fixture_placements(&midgame_parent, &midgame);

        let mut crowded_parent = [0u8; CELLS];
        let forced_empty = [7, BOARD_SIZE + 7, 2 * BOARD_SIZE + 7];
        for row in 1..BOARD_SIZE - 1 {
            for col in 1..BOARD_SIZE - 1 {
                let cell = row * BOARD_SIZE + col;
                if (row * 17 + col * 13) % 3 != 0 && !forced_empty.contains(&cell) {
                    crowded_parent[cell] = ((row + col) % 26 + 1) as u8;
                }
            }
        }
        let crowded = [(0, 7, 4, false), (1, 7, 19, false), (0, 8, 0, true)];
        let crowded_child = apply_fixture_placements(&crowded_parent, &crowded);

        let fixtures = vec![
            ("opening", empty, opening_child, opening.to_vec()),
            ("midgame", midgame_parent, midgame_child, midgame.to_vec()),
            ("crowded", crowded_parent, crowded_child, crowded.to_vec()),
        ];
        let operations = 10_000usize;
        let mut fixture_median_ratios = Vec::new();
        for (name, parent, child, placements) in fixtures {
            let parent_context = MovegenBoardContext::new(&parent);
            let mut full_ns = Vec::new();
            let mut incremental_ns = Vec::new();
            for repetition in 0..3 {
                let full = || {
                    let started = Instant::now();
                    for _ in 0..operations {
                        std::hint::black_box(MovegenBoardContext::new(std::hint::black_box(
                            &child,
                        )));
                    }
                    started.elapsed().as_nanos()
                };
                let incremental = || {
                    let started = Instant::now();
                    for _ in 0..operations {
                        std::hint::black_box(parent_context.after_placements(
                            std::hint::black_box(&child),
                            std::hint::black_box(&placements),
                        ));
                    }
                    started.elapsed().as_nanos()
                };
                let (full_elapsed, incremental_elapsed) = if repetition % 2 == 0 {
                    (full(), incremental())
                } else {
                    let incremental_elapsed = incremental();
                    let full_elapsed = full();
                    (full_elapsed, incremental_elapsed)
                };
                full_ns.push(full_elapsed);
                incremental_ns.push(incremental_elapsed);
            }
            let ratios: Vec<f64> = incremental_ns
                .iter()
                .zip(&full_ns)
                .map(|(incremental, full)| *incremental as f64 / *full as f64)
                .collect();
            let mut sorted_ratios = ratios.clone();
            sorted_ratios.sort_by(f64::total_cmp);
            fixture_median_ratios.push(sorted_ratios[sorted_ratios.len() / 2]);
            println!(
                "EX-256 {name}: full_ns={full_ns:?} incremental_ns={incremental_ns:?} ratios={ratios:?} median_ratio={} operations_per_repeat={operations}",
                sorted_ratios[sorted_ratios.len() / 2]
            );
        }
        let geometric_mean = (fixture_median_ratios
            .iter()
            .map(|ratio| ratio.ln())
            .sum::<f64>()
            / fixture_median_ratios.len() as f64)
            .exp();
        println!("EX-256 aggregate_geometric_mean_ratio={geometric_mean}");
    }

    #[test]
    #[ignore = "bounded release-mode EX-257 synthetic reply-work timing batch"]
    fn benchmark_incremental_context_reply_work() {
        type ChildFixture = (
            [u8; CELLS],
            [u8; CELLS],
            Vec<(usize, usize, u8, bool)>,
            Vec<u32>,
        );

        fn add_fixture(
            fixtures: &mut Vec<ChildFixture>,
            parent: &[u8; CELLS],
            placements: Vec<(usize, usize, u8, bool)>,
            lexicon: &Trie,
        ) {
            let child = apply_fixture_placements(parent, &placements);
            let masks = pack_cross_masks(&child, lexicon);
            fixtures.push((*parent, child, placements, masks));
        }

        fn run_fixture_group(
            fixtures: &[ChildFixture],
            racks: &[[i32; 27]],
            prime: bool,
            lexicon: &Trie,
        ) -> (u128, Vec<Vec<(i32, i32)>>, (u32, u32)) {
            let guard = MovegenContextCacheGuard::new(true);
            let started = Instant::now();
            if prime {
                for (parent, child, placements, _) in fixtures {
                    cache_child_context_after_placements(parent, child, placements);
                }
            }
            let mut outputs = Vec::with_capacity(fixtures.len());
            for (_, child, _, masks) in fixtures {
                let mut child_outputs = Vec::with_capacity(racks.len());
                for rack in racks {
                    let result = generate_plays_max_score(child, rack, masks, lexicon);
                    child_outputs.push((result.max_score, result.count));
                }
                outputs.push(child_outputs);
            }
            let elapsed = started.elapsed().as_nanos();
            (elapsed, outputs, guard.stats())
        }

        fn lexicon_for_bench() -> Trie {
            trie(&[
                "AT", "ATE", "CAT", "CATS", "SAT", "TAS", "SEA", "TEA", "EAT", "ACT",
                "CAST", "SCAT", "EATS", "SEAT", "TACE",
            ])
        }

        let lexicon = lexicon_for_bench();
        let mut fixtures = Vec::new();
        let opening = [0u8; CELLS];
        for i in 0..12u8 {
            add_fixture(
                &mut fixtures,
                &opening,
                vec![
                    (CENTER, CENTER, i, false),
                    (CENTER, CENTER + 1, (i + 1) % 26, false),
                ],
                &lexicon,
            );
        }

        let mut midgame = [0u8; CELLS];
        midgame[CENTER * BOARD_SIZE + CENTER - 1] = 3;
        midgame[CENTER * BOARD_SIZE + CENTER] = 1;
        midgame[CENTER * BOARD_SIZE + CENTER + 1] = 20;
        for i in 0..12u8 {
            let col = CENTER + (i as usize % 3) - 1;
            add_fixture(
                &mut fixtures,
                &midgame,
                vec![
                    (CENTER - 1, col, i, false),
                    (CENTER - 2, col, (i + 1) % 26, i % 7 == 0),
                ],
                &lexicon,
            );
        }

        let mut crowded = [0u8; CELLS];
        for col in 0..BOARD_SIZE {
            crowded[BOARD_SIZE + col] = (col % 26 + 1) as u8;
        }
        for i in 0..12u8 {
            let col = i as usize;
            add_fixture(
                &mut fixtures,
                &crowded,
                vec![
                    (0, col, i, false),
                    (0, col + 1, (i + 1) % 26, i % 7 == 0),
                ],
                &lexicon,
            );
        }

        let mut racks = vec![[0i32; 27]; 32];
        for (rack_idx, rack) in racks.iter_mut().enumerate() {
            for tile_idx in 0..5 {
                let face = [0usize, 2, 4, 18, 19][(rack_idx * 3 + tile_idx * 2) % 5];
                rack[face] += 1;
            }
            if rack_idx % 4 == 0 {
                rack[26] = 1;
                rack[0] = rack[0].saturating_sub(1);
            }
        }

        let mut fixture_ratios = Vec::new();
        for (name, range) in [
            ("opening", 0..12),
            ("midgame", 12..24),
            ("crowded", 24..36),
        ] {
            let mut control_times = Vec::new();
            let mut treatment_times = Vec::new();
            let group = &fixtures[range];
            for repetition in 0..3 {
                let (control, treatment) = if repetition % 2 == 0 {
                    let control = run_fixture_group(group, &racks, false, &lexicon);
                    let treatment = run_fixture_group(group, &racks, true, &lexicon);
                    (control, treatment)
                } else {
                    let treatment = run_fixture_group(group, &racks, true, &lexicon);
                    let control = run_fixture_group(group, &racks, false, &lexicon);
                    (control, treatment)
                };
                assert_eq!(control.1, treatment.1);
                assert_eq!(control.2, (12, 12 * 31));
                assert_eq!(treatment.2, (13, 12 * 32));
                control_times.push(control.0);
                treatment_times.push(treatment.0);
                if repetition == 0 {
                    assert_eq!(control.2.0, 12);
                    assert_eq!(treatment.2.0, 13);
                }
            }
            let ratios = treatment_times
                .iter()
                .zip(&control_times)
                .map(|(treatment, control)| *treatment as f64 / *control as f64)
                .collect::<Vec<_>>();
            let mut sorted = ratios.clone();
            sorted.sort_by(f64::total_cmp);
            let median = sorted[sorted.len() / 2];
            fixture_ratios.push(median);
            println!(
                "EX-257 {name}: control_ns={control_times:?} treatment_ns={treatment_times:?} ratios={ratios:?} median_ratio={median}"
            );
        }
        let geometric_mean = (fixture_ratios.iter().map(|x| x.ln()).sum::<f64>()
            / fixture_ratios.len() as f64)
            .exp();
        println!("EX-257 aggregate_geometric_mean_ratio={geometric_mean}");
    }

    #[test]
    fn cached_max_score_context_matches_uncached_and_reuses_board() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;
        let mut alternate_rack = [0i32; 27];
        alternate_rack[2] = 1;
        alternate_rack[19] = 1;
        alternate_rack[0] = 1;

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let expected = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let expected_alternate =
            generate_plays_max_score(&board, &alternate_rack, &masks, &lexicon);
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let cached = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        let cached_alternate = generate_plays_max_score(&board, &alternate_rack, &masks, &lexicon);
        let cached_again = generate_plays_max_score(&board, &rack, &masks, &lexicon);
        assert_eq!(expected.max_score, cached.max_score);
        assert_eq!(expected.count, cached.count);
        assert_eq!(expected_alternate.max_score, cached_alternate.max_score);
        assert_eq!(expected_alternate.count, cached_alternate.count);
        assert_eq!(expected.max_score, cached_again.max_score);
        assert_eq!(expected.count, cached_again.count);
        assert_eq!(guard.stats(), (1, 2));
    }

    #[test]
    fn cached_max_score_parity_spans_board_crossings_blanks_and_racks() {
        let lexicon = trie(&[
            "AT", "ATE", "ATEA", "CAT", "CATS", "DOG", "SAT", "SEA", "TAS",
        ]);
        let empty = [0u8; CELLS];
        let mut single = [0u8; CELLS];
        single[CENTER * BOARD_SIZE + CENTER] = 19;
        let mut crossing = [0u8; CELLS];
        crossing[(CENTER - 1) * BOARD_SIZE + CENTER] = 3; // C
        crossing[CENTER * BOARD_SIZE + CENTER - 1] = 3; // C
        crossing[CENTER * BOARD_SIZE + CENTER] = 1; // A
        crossing[CENTER * BOARD_SIZE + CENTER + 1] = 20; // T
        crossing[(CENTER + 1) * BOARD_SIZE + CENTER] = 20; // T
        let boards = [empty, single, crossing];
        let mut racks = [[0i32; 27]; 4];
        racks[0][0] = 1;
        racks[0][19] = 1;
        racks[0][4] = 1;
        racks[1][2] = 1;
        racks[1][14] = 1;
        racks[1][6] = 1;
        racks[2][26] = 1;
        racks[2][0] = 1;
        racks[2][19] = 1;
        racks[3][25] = 2; // No lexicon word can be made from ZZ.

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let mut expected = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                expected.push(generate_plays_max_score(board, rack, &masks, &lexicon));
            }
        }
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let mut actual = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                actual.push(generate_plays_max_score(board, rack, &masks, &lexicon));
            }
        }
        assert_eq!(actual.len(), expected.len());
        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.max_score, plain.max_score);
            assert_eq!(cached.count, plain.count);
        }
        assert_eq!(
            guard.stats(),
            (boards.len() as u32, (boards.len() * 3) as u32)
        );
    }

    #[test]
    fn cached_static_equity_context_matches_uncached_and_reuses_board() {
        let lexicon = trie(&[
            "AT", "ATE", "ATEA", "CAT", "CATS", "DOG", "SAT", "SEA", "TAS",
        ]);
        let empty = [0u8; CELLS];
        let mut single = [0u8; CELLS];
        single[CENTER * BOARD_SIZE + CENTER] = 19;
        let mut crossing = [0u8; CELLS];
        crossing[(CENTER - 1) * BOARD_SIZE + CENTER] = 3;
        crossing[CENTER * BOARD_SIZE + CENTER - 1] = 3;
        crossing[CENTER * BOARD_SIZE + CENTER] = 1;
        crossing[CENTER * BOARD_SIZE + CENTER + 1] = 20;
        crossing[(CENTER + 1) * BOARD_SIZE + CENTER] = 20;
        let boards = [empty, single, crossing];
        let mut racks = [[0i32; 27]; 4];
        racks[0][0] = 1;
        racks[0][19] = 1;
        racks[0][4] = 1;
        racks[1][2] = 1;
        racks[1][14] = 1;
        racks[1][6] = 1;
        racks[2][26] = 1;
        racks[2][0] = 1;
        racks[2][19] = 1;
        racks[3][25] = 2;

        let uncached_guard = MovegenContextCacheGuard::new(false);
        let mut expected = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                expected.push(generate_plays_best_static_equity(
                    board, rack, &masks, &lexicon,
                ));
            }
        }
        drop(uncached_guard);

        let guard = MovegenContextCacheGuard::new(true);
        let mut actual = Vec::new();
        for board in &boards {
            let masks = pack_cross_masks(board, &lexicon);
            for rack in &racks {
                actual.push(generate_plays_best_static_equity(
                    board, rack, &masks, &lexicon,
                ));
            }
        }
        assert_eq!(actual.len(), expected.len());
        for (cached, plain) in actual.iter().zip(&expected) {
            assert_eq!(cached.count, plain.count);
            match (&cached.best, &plain.best) {
                (Some(cached), Some(plain)) => {
                    assert_eq!(cached.score, plain.score);
                    assert_eq!(cached.main_word, plain.main_word);
                    assert_eq!(cached.words, plain.words);
                    assert_eq!(cached.placements, plain.placements);
                }
                (None, None) => {}
                _ => panic!("cached static-equity result changed play availability"),
            }
        }
        assert_eq!(guard.stats(), (boards.len() as u32, (boards.len() * 3) as u32));
    }

    #[test]
    fn parallel_inner_best_matches_serial_best_play() {
        let lexicon = trie(&["AT", "ATE", "CAT", "CATS", "SAT", "TAS", "SEA", "TEA"]);
        let mut board = [0u8; CELLS];
        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[4] = 1;
        rack[26] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        set_parallel_inner_best_movegen(false);
        let serial = generate_plays_best(&board, &rack, &masks, &lexicon);
        set_parallel_inner_best_movegen(true);
        let parallel = generate_plays_best(&board, &rack, &masks, &lexicon);
        set_parallel_inner_best_movegen(false);
        assert_eq!(serial.count, parallel.count);
        assert_eq!(
            serial
                .best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score)),
            parallel
                .best
                .as_ref()
                .map(|p| (&p.placements, p.horizontal, p.score))
        );

        let expired = MovegenDeadlineGuard::new(Some(
            Instant::now() - std::time::Duration::from_millis(1),
        ));
        set_parallel_inner_best_movegen(true);
        let interrupted = generate_plays_best(&board, &rack, &masks, &lexicon);
        set_parallel_inner_best_movegen(false);
        assert!(expired.was_interrupted());
        assert!(interrupted.best.is_none());

    }

    #[test]
    fn parallel_lane_generation_matches_serial_ordered_play_list() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let masks = vec![u32::MAX; 2 * CELLS];
        let mut board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let serial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let parallel = generate_plays_all_parallel(&board, &rack, &masks, &lexicon, 4).plays;
        let key = |plays: &[super::ScoredPlacement]| {
            plays
                .iter()
                .map(|play| (play.placements.clone(), play.horizontal, play.score))
                .collect::<Vec<_>>()
        };
        assert_eq!(key(&serial), key(&parallel));

        board[CENTER * BOARD_SIZE + CENTER + 1] = 19;
        let serial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let parallel = generate_plays_all_parallel(&board, &rack, &masks, &lexicon, 4).plays;
        assert_eq!(key(&serial), key(&parallel));
    }

    #[test]
    fn future_deadline_preserves_exhaustive_movegen_results() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let exhaustive = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let deadline_guard =
            MovegenDeadlineGuard::new(Some(Instant::now() + std::time::Duration::from_secs(30)));
        let bounded = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        assert_eq!(exhaustive.len(), bounded.len());
        assert!(!deadline_guard.was_interrupted());
    }

    #[test]
    fn expired_deadline_stops_traversal_and_marks_the_partial_result() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let deadline_guard =
            MovegenDeadlineGuard::new(Some(Instant::now() - std::time::Duration::from_millis(1)));
        let partial = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        assert!(deadline_guard.was_interrupted());
        assert!(partial.is_empty());
    }

    #[test]
    fn deadline_can_return_legal_partial_root_and_reply_results_with_bounded_visits() {
        let lexicon = trie(&["AT", "ATE", "ATEA", "CAT", "CATS", "SAT", "TAS", "SEA"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[18] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];

        let mut partial_root = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let plays = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted() && !plays.is_empty() {
                partial_root = Some((plays, checks, budget));
                break;
            }
        }
        let (partial_root, root_checks, root_budget) =
            partial_root.expect("a deadline after the first legal root must retain it");
        assert!(partial_root.iter().all(|play| play.score > 0));
        assert!(root_checks <= root_budget + 1);

        let mut partial_reply = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let reply = generate_plays_best(&board, &rack, &masks, &lexicon).best;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted() && reply.is_some() {
                partial_reply = Some((reply, checks, budget));
                break;
            }
        }
        let (partial_reply, reply_checks, reply_budget) =
            partial_reply.expect("a deadline after the first legal reply must retain it");
        assert!(partial_reply.unwrap().score > 0);
        assert!(reply_checks <= reply_budget + 1);
    }

    #[test]
    fn interrupted_best_reply_can_underestimate_exhaustive_maximum_m579() {
        let lexicon = trie(&["AT", "ATE", "JAR"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[4] = 1;
        rack[9] = 1;
        rack[17] = 1;
        rack[19] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let exhaustive = generate_plays_best(&board, &rack, &masks, &lexicon)
            .best
            .expect("fixture has a legal reply");

        let mut counterexample = None;
        for budget in 1..128 {
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(Some(budget)));
            MOVEGEN_TEST_VISIT_COUNT.with(|count| count.set(0));
            let deadline_guard = MovegenDeadlineGuard::new(None);
            let partial = generate_plays_best(&board, &rack, &masks, &lexicon).best;
            let checks = MOVEGEN_TEST_VISIT_COUNT.with(Cell::get);
            MOVEGEN_TEST_VISIT_BUDGET.with(|slot| slot.set(None));
            if deadline_guard.was_interrupted()
                && partial
                    .as_ref()
                    .is_some_and(|play| play.score < exhaustive.score)
            {
                counterexample = Some((partial.unwrap(), budget, checks));
                break;
            }
        }
        let (partial, budget, checks) = counterexample
            .expect("bounded-prefix best reply should be below the exhaustive maximum");
        println!(
            "M579 partial_score={} exhaustive_score={} visit_budget={} visited={}",
            partial.score, exhaustive.score, budget, checks
        );
        assert!(partial.score > 0);
        assert!(partial.score < exhaustive.score);
        assert!(checks <= budget + 1);
    }
}

pub fn generate_plays_best_with_context(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> BestPlayResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

/// Same search as `generate_plays_best`, with record/walk clocks on a separate
/// monomorphization. Default `generate_plays_best` does not take this path.
pub fn generate_plays_best_profiled(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayProfile {
    generate_plays_best_profiled_with_timing(board, rack_counts, cross_masks, trie, true, false, false)
}

#[cfg(feature = "maxscore-profile")]
pub fn generate_plays_best_profiled_without_timers(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayProfile {
    generate_plays_best_profiled_with_timing(board, rack_counts, cross_masks, trie, false, false, false)
}

#[cfg(feature = "maxscore-profile")]
pub fn generate_plays_best_profiled_tsc(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayProfile {
    generate_plays_best_profiled_with_timing(board, rack_counts, cross_masks, trie, true, true, false)
}

#[cfg(feature = "maxscore-profile")]
pub fn generate_plays_best_profiled_tsc_lines(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayProfile {
    generate_plays_best_profiled_with_timing(board, rack_counts, cross_masks, trie, true, false, true)
}

fn generate_plays_best_profiled_with_timing(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    enable_split_timing: bool,
    want_tsc: bool,
    want_tsc_lines: bool,
) -> BestPlayProfile {
    let total_started = Instant::now();
    PROFILE_DEDUP_NS.with(|cell| cell.set(0));
    PROFILE_SCORE_NS.with(|cell| cell.set(0));
    #[cfg(feature = "maxscore-profile")]
    let split_guard = BestPlayWalkSplitGuard::new(enable_split_timing, want_tsc, want_tsc_lines);
    #[cfg(not(feature = "maxscore-profile"))]
    let _ = (enable_split_timing, want_tsc, want_tsc_lines);
    let node_guard = MovegenNodeCountGuard::new();
    let cached = MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get);
    let (result, walk_elapsed_ns) = if cached {
        MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            let context = if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                context
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                cache.get(board).expect("inserted movegen context")
            };
            generate_plays_best_with_context_profiled(
                board,
                rack_counts,
                cross_masks,
                trie,
                context,
            )
        })
    } else {
        let context = MovegenBoardContext::new(board);
        generate_plays_best_with_context_profiled(
            board,
            rack_counts,
            cross_masks,
            trie,
            &context,
        )
    };
    let dedup_key_construct_lookup_insert_ns = PROFILE_DEDUP_NS.with(Cell::get);
    let placement_scored_play_ns = PROFILE_SCORE_NS.with(Cell::get);
    let remaining_traversal_ns = walk_elapsed_ns
        .saturating_sub(dedup_key_construct_lookup_insert_ns)
        .saturating_sub(placement_scored_play_ns);
    let walk_node_visits = node_guard.count();
    drop(node_guard);
    #[cfg(feature = "maxscore-profile")]
    let (
        walk_split_sample_phase,
        walk_split_timing_enabled,
        walk_split_timer_pair_overhead_ns,
        occupied_child_lookup_ops,
        occupied_child_lookup_sampled_ops,
        occupied_child_lookup_sampled_ns,
        occupied_child_lookup_scaled_ns,
        empty_cell_process_ops,
        empty_cell_process_sampled_ops,
        empty_cell_process_sampled_ns,
        empty_cell_process_sampled_segments,
        empty_cell_process_scaled_ns,
        placed_stack_sampled_ops,
        terminal_record_prologue_ops,
        terminal_record_prologue_sampled_ops,
        terminal_record_prologue_sampled_ns,
        terminal_callback_scaled_ns,
        walk_split_scaled_sum_ns,
        traversal_control_residual_ns,
        split_overshoot_ns,
        split_trustworthy,
        walk_split_clock,
        walk_split_unit,
        walk_split_tsc_available,
        walk_split_tsc_unavailable_reason,
        walk_elapsed_ticks,
        occupied_child_lookup_sampled_ticks,
        occupied_child_lookup_scaled_ticks,
        empty_cell_process_sampled_ticks,
        empty_cell_process_scaled_ticks,
        terminal_record_prologue_sampled_ticks,
        terminal_callback_scaled_ticks,
        walk_split_scaled_sum_ticks,
        traversal_control_residual_ticks,
        split_overshoot_ticks,
        tsc_migration_rejected_intervals,
        split_trustworthy_ticks,
    ) = {
        let sample_phase = PROFILE_SPLIT_SAMPLE_PHASE.with(Cell::get);
        let timing_enabled = PROFILE_SPLIT_TIMING_ENABLED.with(Cell::get);
        let timer_pair_overhead_ns = PROFILE_SPLIT_TIMER_PAIR_OVERHEAD_NS.with(Cell::get);
        let occupied_ops = PROFILE_SPLIT_OCCUPIED_OPS.with(Cell::get);
        let occupied_sampled_ops = PROFILE_SPLIT_OCCUPIED_SAMPLED.with(Cell::get);
        let occupied_sampled_ns = PROFILE_SPLIT_OCCUPIED_NS.with(Cell::get);
        let occupied_scaled_ns =
            scale_sampled_ns(occupied_sampled_ns, occupied_sampled_ops, occupied_ops);

        let empty_ops = PROFILE_SPLIT_EMPTY_OPS.with(Cell::get);
        let empty_sampled_ops = PROFILE_SPLIT_EMPTY_SAMPLED.with(Cell::get);
        let empty_sampled_ns = PROFILE_SPLIT_EMPTY_NS.with(Cell::get);
        let empty_sampled_segments = PROFILE_SPLIT_EMPTY_SEGMENTS.with(Cell::get);
        let empty_scaled_ns = scale_sampled_ns(empty_sampled_ns, empty_sampled_ops, empty_ops);
        let placed_stack_sampled_ops = PROFILE_SPLIT_PLACED_STACK_SAMPLED.with(Cell::get);

        let terminal_ops = PROFILE_SPLIT_TERMINAL_OPS.with(Cell::get);
        let terminal_sampled_ops = PROFILE_SPLIT_TERMINAL_SAMPLED.with(Cell::get);
        let terminal_sampled_ns = PROFILE_SPLIT_TERMINAL_NS.with(Cell::get);
        let terminal_scaled_ns =
            scale_sampled_ns(terminal_sampled_ns, terminal_sampled_ops, terminal_ops);

        let split_sum_ns = occupied_scaled_ns
            .saturating_add(empty_scaled_ns)
            .saturating_add(terminal_scaled_ns);
        let residual_ns = remaining_traversal_ns.saturating_sub(split_sum_ns);
        let overshoot_ns = split_sum_ns.saturating_sub(remaining_traversal_ns);
        let trustworthy = overshoot_ns == 0
            && timing_enabled
            && occupied_sampled_ops > 0
            && empty_sampled_ops > 0
            && terminal_sampled_ops > 0;

        let tsc_available = rdtscp_supported();
        let tsc_reason = PROFILE_SPLIT_TSC_UNAVAILABLE_REASON.with(Cell::get);
        let used_tsc = PROFILE_SPLIT_CLOCK_TSC.with(Cell::get);
        let used_tsc_lines = PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get);
        let walk_split_clock = if used_tsc_lines {
            "tsc_lines"
        } else if used_tsc {
            "tsc"
        } else if want_tsc || want_tsc_lines {
            "tsc_unavailable"
        } else {
            "instant"
        };
        let walk_split_unit = if used_tsc || used_tsc_lines {
            "tsc_ticks"
        } else if timing_enabled {
            "ns"
        } else {
            "none"
        };
        let walk_ticks = PROFILE_WALK_ELAPSED_TICKS.with(Cell::get);
        let occupied_sampled_ticks = PROFILE_SPLIT_OCCUPIED_TICKS.with(Cell::get);
        let occupied_scaled_ticks =
            scale_sampled_ns(occupied_sampled_ticks, occupied_sampled_ops, occupied_ops);
        let empty_sampled_ticks = PROFILE_SPLIT_EMPTY_TICKS.with(Cell::get);
        let empty_scaled_ticks =
            scale_sampled_ns(empty_sampled_ticks, empty_sampled_ops, empty_ops);
        let terminal_sampled_ticks = PROFILE_SPLIT_TERMINAL_TICKS.with(Cell::get);
        let terminal_scaled_ticks =
            scale_sampled_ns(terminal_sampled_ticks, terminal_sampled_ops, terminal_ops);
        let split_sum_ticks = occupied_scaled_ticks
            .saturating_add(empty_scaled_ticks)
            .saturating_add(terminal_scaled_ticks);
        let residual_ticks = walk_ticks.saturating_sub(split_sum_ticks);
        let overshoot_ticks = split_sum_ticks.saturating_sub(walk_ticks);
        let migration_rejects = PROFILE_SPLIT_TSC_MIGRATION_REJECTS.with(Cell::get);
        let trustworthy_ticks = used_tsc
            && overshoot_ticks == 0
            && walk_ticks > 0
            && migration_rejects == 0
            && occupied_sampled_ops > 0
            && empty_sampled_ops > 0
            && terminal_sampled_ops > 0;

        (
            sample_phase,
            timing_enabled,
            timer_pair_overhead_ns,
            occupied_ops,
            occupied_sampled_ops,
            occupied_sampled_ns,
            occupied_scaled_ns,
            empty_ops,
            empty_sampled_ops,
            empty_sampled_ns,
            empty_sampled_segments,
            empty_scaled_ns,
            placed_stack_sampled_ops,
            terminal_ops,
            terminal_sampled_ops,
            terminal_sampled_ns,
            terminal_scaled_ns,
            split_sum_ns,
            residual_ns,
            overshoot_ns,
            trustworthy,
            walk_split_clock,
            walk_split_unit,
            tsc_available,
            tsc_reason,
            walk_ticks,
            occupied_sampled_ticks,
            occupied_scaled_ticks,
            empty_sampled_ticks,
            empty_scaled_ticks,
            terminal_sampled_ticks,
            terminal_scaled_ticks,
            split_sum_ticks,
            residual_ticks,
            overshoot_ticks,
            migration_rejects,
            trustworthy_ticks,
        )
    };
    #[cfg(feature = "maxscore-profile")]
    let walk_split_sample_period = if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get)
        || PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get)
    {
        1
    } else {
        WALK_SPLIT_SAMPLE_PERIOD
    };
    #[cfg(feature = "maxscore-profile")]
    let walk_line_profiles = PROFILE_WALK_LINE_PROFILES
        .with(|profiles| std::mem::take(&mut *profiles.borrow_mut()));
    #[cfg(feature = "maxscore-profile")]
    drop(split_guard);
    BestPlayProfile {
        result,
        total_elapsed_ns: elapsed_ns(total_started),
        walk_elapsed_ns,
        dedup_key_construct_lookup_insert_ns,
        placement_scored_play_ns,
        remaining_traversal_ns,
        walk_node_visits,
        #[cfg(feature = "maxscore-profile")]
        walk_split_sample_period,
        #[cfg(feature = "maxscore-profile")]
        walk_split_sample_phase,
        #[cfg(feature = "maxscore-profile")]
        walk_line_profiles,
        #[cfg(feature = "maxscore-profile")]
        walk_split_timing_enabled,
        #[cfg(feature = "maxscore-profile")]
        walk_split_timer_pair_overhead_ns,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_ops,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_sampled_ops,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_sampled_ns,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_scaled_ns,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_ops,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_sampled_ops,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_sampled_ns,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_sampled_segments,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_scaled_ns,
        #[cfg(feature = "maxscore-profile")]
        placed_stack_sampled_ops,
        #[cfg(feature = "maxscore-profile")]
        terminal_record_prologue_ops,
        #[cfg(feature = "maxscore-profile")]
        terminal_record_prologue_sampled_ops,
        #[cfg(feature = "maxscore-profile")]
        terminal_record_prologue_sampled_ns,
        #[cfg(feature = "maxscore-profile")]
        terminal_callback_scaled_ns,
        #[cfg(feature = "maxscore-profile")]
        walk_split_scaled_sum_ns,
        #[cfg(feature = "maxscore-profile")]
        traversal_control_residual_ns,
        #[cfg(feature = "maxscore-profile")]
        split_overshoot_ns,
        #[cfg(feature = "maxscore-profile")]
        split_trustworthy,
        #[cfg(feature = "maxscore-profile")]
        walk_split_clock,
        #[cfg(feature = "maxscore-profile")]
        walk_split_unit,
        #[cfg(feature = "maxscore-profile")]
        walk_split_tsc_available,
        #[cfg(feature = "maxscore-profile")]
        walk_split_tsc_unavailable_reason,
        #[cfg(feature = "maxscore-profile")]
        walk_elapsed_ticks,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_sampled_ticks,
        #[cfg(feature = "maxscore-profile")]
        occupied_child_lookup_scaled_ticks,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_sampled_ticks,
        #[cfg(feature = "maxscore-profile")]
        empty_cell_process_scaled_ticks,
        #[cfg(feature = "maxscore-profile")]
        terminal_record_prologue_sampled_ticks,
        #[cfg(feature = "maxscore-profile")]
        terminal_callback_scaled_ticks,
        #[cfg(feature = "maxscore-profile")]
        walk_split_scaled_sum_ticks,
        #[cfg(feature = "maxscore-profile")]
        traversal_control_residual_ticks,
        #[cfg(feature = "maxscore-profile")]
        split_overshoot_ticks,
        #[cfg(feature = "maxscore-profile")]
        tsc_migration_rejected_intervals,
        #[cfg(feature = "maxscore-profile")]
        split_trustworthy_ticks,
    }
}

fn generate_plays_best_with_context_profiled(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> (BestPlayResult, u64) {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return (
            BestPlayResult {
                best: None,
                count: 0,
            },
            0,
        );
    }
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    let walk_started = Instant::now();
    #[cfg(feature = "maxscore-profile")]
    let tsc_walk_start = if PROFILE_SPLIT_CLOCK_TSC.with(Cell::get)
        || PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get)
    {
        Some(tsc_start_ordered())
    } else {
        None
    };
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            #[cfg(feature = "maxscore-profile")]
            let line_tsc_start = if PROFILE_SPLIT_CLOCK_TSC_LINES.with(Cell::get) {
                Some(tsc_start_ordered())
            } else {
                None
            };
            #[cfg(feature = "maxscore-profile")]
            let line_op_starts = line_tsc_start.map(|_| {
                (
                    PROFILE_SPLIT_OCCUPIED_OPS.with(Cell::get),
                    PROFILE_SPLIT_EMPTY_OPS.with(Cell::get),
                    PROFILE_SPLIT_TERMINAL_OPS.with(Cell::get),
                )
            });
            #[cfg(feature = "maxscore-profile")]
            scan_line_inner::<true, true, true>(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
            #[cfg(feature = "maxscore-profile")]
            if let (Some(start), Some((occupied_start, empty_start, terminal_start))) =
                (line_tsc_start, line_op_starts)
            {
                let elapsed_ticks = match tsc_interval_ticks(start, tsc_end_ordered()) {
                    Some(ticks) => Some(ticks),
                    None => {
                        PROFILE_SPLIT_TSC_MIGRATION_REJECTS
                            .with(|cell| cell.set(cell.get().saturating_add(1)));
                        None
                    }
                };
                let occupied_ops = PROFILE_SPLIT_OCCUPIED_OPS
                    .with(|cell| cell.get().saturating_sub(occupied_start));
                let empty_ops = PROFILE_SPLIT_EMPTY_OPS
                    .with(|cell| cell.get().saturating_sub(empty_start));
                let terminal_ops = PROFILE_SPLIT_TERMINAL_OPS
                    .with(|cell| cell.get().saturating_sub(terminal_start));
                PROFILE_WALK_LINE_PROFILES.with(|profiles| {
                    profiles.borrow_mut().push(WalkLineProfile {
                        horizontal,
                        fixed,
                        elapsed_ticks,
                        occupied_ops,
                        empty_ops,
                        terminal_ops,
                    });
                });
            }
            #[cfg(not(feature = "maxscore-profile"))]
            scan_line_inner::<true, false, true>(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    #[cfg(feature = "maxscore-profile")]
    if let Some(start) = tsc_walk_start {
        match tsc_interval_ticks(start, tsc_end_ordered()) {
            Some(ticks) => PROFILE_WALK_ELAPSED_TICKS.with(|cell| cell.set(ticks)),
            None => {
                PROFILE_SPLIT_TSC_MIGRATION_REJECTS
                    .with(|cell| cell.set(cell.get().saturating_add(1)));
                PROFILE_WALK_ELAPSED_TICKS.with(|cell| cell.set(0));
            }
        }
    }
    (
        BestPlayResult {
            best: acc.best,
            count: acc.running_count,
        },
        elapsed_ns(walk_started),
    )
}

struct ShadowLaneTask {
    anchors: std::collections::HashSet<(usize, usize)>,
    anchor_indexes: Vec<usize>,
    horizontal: bool,
    fixed: usize,
    upper_bound: i32,
}

#[derive(Default, Clone)]
pub struct BestPlayAuditStats {
    pub nodes: u64,
    pub anchor_tasks_total: u32,
    pub anchor_tasks_visited: u32,
    pub intervals_screened: u32,
    pub exact_interval_assignments: u32,
    pub anchor_bounds: Vec<(usize, usize, bool, i32)>,
    pub bound_ms: f64,
    pub search_ms: f64,
}

fn premium_multipliers(row: usize, col: usize) -> (i32, i32) {
    match premium_at(row, col) {
        1 => (2, 1), // double letter
        2 => (3, 1), // triple letter
        3 => (1, 2), // double word
        4 => (1, 3), // triple word
        _ => (1, 1),
    }
}

fn max_rack_assignment(
    coefficients: &[i32],
    allowed_masks: &[u32],
    rack_tiles: &[(u8, i32, bool)],
) -> Option<i32> {
    let n = coefficients.len();
    if n == 0 || n > rack_tiles.len() || n > 7 || rack_tiles.len() > 7 {
        return None;
    }
    let states = 1usize << rack_tiles.len();
    const NEG: i32 = i32::MIN / 4;
    let mut dp = [NEG; 128];
    dp[0] = 0;
    for cell in 0..n {
        let mut next = [NEG; 128];
        for used in 0..states {
            if dp[used] == NEG || used.count_ones() as usize != cell {
                continue;
            }
            for (tile_idx, &(letter_idx, value, is_blank)) in rack_tiles.iter().enumerate() {
                let bit = 1usize << tile_idx;
                if used & bit != 0 || (!is_blank && allowed_masks[cell] & (1u32 << letter_idx) == 0)
                {
                    continue;
                }
                let score = dp[used] + value * coefficients[cell];
                let slot = &mut next[used | bit];
                *slot = (*slot).max(score);
            }
        }
        dp = next;
    }
    dp.iter()
        .enumerate()
        .filter(|(mask, score)| mask.count_ones() as usize == n && **score != NEG)
        .map(|(_, score)| *score)
        .max()
}

#[derive(Clone, Copy)]
struct ShadowIntervalData {
    start: usize,
    end: usize,
    base_score: i32,
    quick_bound: i32,
    tile_count: usize,
    coefficients: [i32; 7],
    allowed_masks: [u32; 7],
}

fn shadow_interval_data(
    board: &[u8; CELLS],
    rack_tiles: &[(u8, i32, bool)],
    cross_masks: &[u32],
    horizontal: bool,
    fixed: usize,
    start: usize,
    end: usize,
) -> Option<ShadowIntervalData> {
    let cell_at = |index: usize| {
        let (row, col) = coord(fixed, index, horizontal);
        (row, col, board[row * BOARD_SIZE + col])
    };
    if (start > 0 && cell_at(start - 1).2 != 0) || (end + 1 < BOARD_SIZE && cell_at(end + 1).2 != 0)
    {
        return None;
    }

    let mut main_existing = 0;
    let mut word_multiplier = 1;
    let mut cross_existing = 0;
    let mut tile_count = 0usize;
    let mut letter_multipliers = [0; 7];
    let mut cross_word_multipliers = [0; 7];
    let mut has_cross_words = [false; 7];
    let mut max_values = [0; 7];
    let mut allowed_masks = [0; 7];
    for index in start..=end {
        let (row, col, cell) = cell_at(index);
        if cell != 0 {
            if let Some((letter, blank)) = cell_letter(cell) {
                main_existing += face_value(letter, blank);
            }
            continue;
        }
        if tile_count == 7 || tile_count >= rack_tiles.len() {
            return None;
        }
        let (letter_multiplier, square_word_multiplier) = premium_multipliers(row, col);
        word_multiplier *= square_word_multiplier;

        let (dr, dc) = if horizontal { (1i32, 0i32) } else { (0, 1) };
        let mut adjacent_score = 0;
        let mut has_cross_word = false;
        for sign in [-1i32, 1] {
            let (mut r, mut c) = (row as i32 + sign * dr, col as i32 + sign * dc);
            while r >= 0 && c >= 0 && r < BOARD_SIZE as i32 && c < BOARD_SIZE as i32 {
                let adjacent = board[r as usize * BOARD_SIZE + c as usize];
                if adjacent == 0 {
                    break;
                }
                has_cross_word = true;
                if let Some((letter, blank)) = cell_letter(adjacent) {
                    adjacent_score += face_value(letter, blank);
                }
                r += sign * dr;
                c += sign * dc;
            }
        }
        cross_existing += adjacent_score * square_word_multiplier;
        let mask_index = cross_mask_index(row, col, horizontal);
        let allowed = cross_masks.get(mask_index).copied().unwrap_or(0);
        if allowed == 0 {
            return None;
        }
        let max_compatible_value = rack_tiles
            .iter()
            .filter(|&&(letter, _, is_blank)| is_blank || allowed & (1u32 << letter) != 0)
            .map(|&(_, value, _)| value)
            .max()?;
        letter_multipliers[tile_count] = letter_multiplier;
        cross_word_multipliers[tile_count] = square_word_multiplier;
        has_cross_words[tile_count] = has_cross_word;
        allowed_masks[tile_count] = allowed;
        // This relaxed per-square maximum is a safe, cheap upper bound. It
        // may reuse a physical rack tile and is used only to screen intervals.
        max_values[tile_count] = max_compatible_value;
        tile_count += 1;
    }

    if tile_count == 0 {
        return None;
    }
    let mut coefficients = [0; 7];
    let mut quick_tile_score = 0;
    for index in 0..tile_count {
        let cross_multiplier = if has_cross_words[index] {
            letter_multipliers[index] * cross_word_multipliers[index]
        } else {
            0
        };
        coefficients[index] = letter_multipliers[index] * word_multiplier + cross_multiplier;
        quick_tile_score += max_values[index] * coefficients[index];
    }
    let base_score =
        main_existing * word_multiplier + cross_existing + if tile_count == 7 { 50 } else { 0 };
    Some(ShadowIntervalData {
        start,
        end,
        base_score,
        quick_bound: base_score + quick_tile_score,
        tile_count,
        coefficients,
        allowed_masks,
    })
}

fn shadow_lane_anchor_bounds(
    board: &[u8; CELLS],
    rack_tiles: &[(u8, i32, bool)],
    cross_masks: &[u32],
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
) -> ([i32; BOARD_SIZE], u32, u32) {
    let mut best_by_anchor = [0; BOARD_SIZE];
    let mut anchor_prefix = [0usize; BOARD_SIZE + 1];
    for index in 0..BOARD_SIZE {
        anchor_prefix[index + 1] =
            anchor_prefix[index] + usize::from(anchor_indexes.binary_search(&index).is_ok());
    }
    let mut intervals = Vec::new();
    for start in 0..BOARD_SIZE {
        for end in start..BOARD_SIZE {
            if anchor_prefix[end + 1] == anchor_prefix[start] {
                continue;
            }
            if let Some(data) = shadow_interval_data(
                board,
                rack_tiles,
                cross_masks,
                horizontal,
                fixed,
                start,
                end,
            ) {
                intervals.push(data);
            }
        }
    }
    intervals.sort_by(|a, b| b.quick_bound.cmp(&a.quick_bound));
    let interval_count = intervals.len() as u32;
    let mut exact_assignments = 0u32;
    for interval in intervals {
        if !anchor_indexes.iter().any(|&index| {
            index >= interval.start
                && index <= interval.end
                && interval.quick_bound > best_by_anchor[index]
        }) {
            continue;
        }
        exact_assignments += 1;
        let assigned = max_rack_assignment(
            &interval.coefficients[..interval.tile_count],
            &interval.allowed_masks[..interval.tile_count],
            rack_tiles,
        );
        let Some(assigned) = assigned else { continue };
        let bound = interval.base_score + assigned;
        for &index in anchor_indexes {
            if index >= interval.start && index <= interval.end {
                best_by_anchor[index] = best_by_anchor[index].max(bound);
            }
        }
    }
    (best_by_anchor, interval_count, exact_assignments)
}

fn new_best_scan_acc() -> ScanAcc {
    ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: true,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    }
}

/// Best-play shadow-bound audit path. This is diagnostic-only and leaves the
/// exhaustive generator/default path untouched.
pub fn generate_plays_best_shadow_audit(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> (BestPlayResult, BestPlayAuditStats) {
    let started = Instant::now();
    let anchor_list = anchors(board);
    if anchor_list.is_empty() {
        return (
            BestPlayResult {
                best: None,
                count: 0,
            },
            BestPlayAuditStats::default(),
        );
    }
    let mut rack_tiles = Vec::with_capacity(RACK_SIZE);
    for letter in 0..26 {
        for _ in 0..rack_counts[letter].max(0) {
            rack_tiles.push((letter as u8, face_value(letter as u8, false), false));
        }
    }
    for _ in 0..rack_counts[26].max(0) {
        rack_tiles.push((0, 0, true));
    }
    rack_tiles.truncate(RACK_SIZE);

    let mut tasks = Vec::with_capacity(2 * BOARD_SIZE);
    let mut intervals_screened = 0u32;
    let mut exact_interval_assignments = 0u32;
    let mut all_anchor_bounds = Vec::with_capacity(anchor_list.len() * 2);
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let mut lane_anchors = std::collections::HashSet::new();
            let mut anchor_indexes: Vec<usize> = Vec::new();
            for &(row, col) in &anchor_list {
                if (horizontal && row != fixed) || (!horizontal && col != fixed) {
                    continue;
                }
                let index = if horizontal { col } else { row };
                lane_anchors.insert((row, col));
                anchor_indexes.push(index);
            }
            if !anchor_indexes.is_empty() {
                anchor_indexes.sort_unstable();
                let (bounds, lane_intervals, lane_exact_assignments) = shadow_lane_anchor_bounds(
                    board,
                    &rack_tiles,
                    cross_masks,
                    horizontal,
                    fixed,
                    &anchor_indexes,
                );
                intervals_screened = intervals_screened.saturating_add(lane_intervals);
                exact_interval_assignments =
                    exact_interval_assignments.saturating_add(lane_exact_assignments);
                let upper_bound = anchor_indexes
                    .iter()
                    .map(|&index| bounds[index])
                    .max()
                    .unwrap_or(0);
                for &index in &anchor_indexes {
                    let (row, col) = coord(fixed, index, horizontal);
                    all_anchor_bounds.push((row, col, horizontal, bounds[index]));
                }
                tasks.push(ShadowLaneTask {
                    anchors: lane_anchors,
                    anchor_indexes,
                    horizontal,
                    fixed,
                    upper_bound,
                });
            }
        }
    }
    let bound_ms = started.elapsed().as_secs_f64() * 1000.0;
    tasks.sort_by(|a, b| {
        b.upper_bound
            .cmp(&a.upper_bound)
            .then_with(|| a.horizontal.cmp(&b.horizontal))
            .then_with(|| a.fixed.cmp(&b.fixed))
    });

    let mut acc = new_best_scan_acc();
    let mut counts = *rack_counts;
    let mut tasks_visited = 0u32;
    let search_started = Instant::now();
    for task in &tasks {
        if acc
            .best
            .as_ref()
            .is_some_and(|best| task.upper_bound < best.score)
        {
            break;
        }
        scan_line(
            board,
            trie,
            &mut counts,
            &task.anchors,
            task.horizontal,
            task.fixed,
            &task.anchor_indexes,
            &mut acc,
            cross_masks,
            None,
        );
        tasks_visited += 1;
    }
    let search_ms = search_started.elapsed().as_secs_f64() * 1000.0;
    (
        BestPlayResult {
            best: acc.best,
            count: acc.running_count,
        },
        BestPlayAuditStats {
            nodes: 0,
            anchor_tasks_total: tasks.len() as u32,
            anchor_tasks_visited: tasks_visited,
            intervals_screened,
            exact_interval_assignments,
            anchor_bounds: all_anchor_bounds,
            bound_ms,
            search_ms,
        },
    )
}

/// Run either exact exhaustive or shadow-ordered best-play generation while
/// counting traversal nodes for the local M-346 mechanism audit.
pub fn generate_plays_best_audited(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    shadow: bool,
) -> (BestPlayResult, BestPlayAuditStats) {
    let node_guard = MovegenNodeCountGuard::new();
    let (result, mut stats) = if shadow {
        generate_plays_best_shadow_audit(board, rack_counts, cross_masks, trie)
    } else {
        let started = Instant::now();
        let result = generate_plays_best(board, rack_counts, cross_masks, trie);
        (
            result,
            BestPlayAuditStats {
                search_ms: started.elapsed().as_secs_f64() * 1000.0,
                ..BestPlayAuditStats::default()
            },
        )
    };
    stats.nodes = node_guard.count();
    drop(node_guard);
    (result, stats)
}

/// Best play by static equity: score + leave(remaining rack) (EX-206 inner-eval).
///
/// Mirrors Macondo's truncated-MC inner move model: both simulated sides pick
/// the best static play, not the max-scoring one. Leave scale follows the
/// active leave table (klv2 when loaded, coarse fallback otherwise).
pub fn generate_plays_best_static_equity(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> BestPlayResult {
    if MOVEGEN_CONTEXT_CACHE_ENABLED.with(Cell::get) {
        return MOVEGEN_CONTEXT_CACHE.with(|cache| {
            let mut cache = cache.borrow_mut();
            if let Some(context) = cache.get(board) {
                MOVEGEN_CONTEXTS_REUSED.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_best_static_equity_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    context,
                )
            } else {
                let context = MovegenBoardContext::new(board);
                cache.insert(*board, context);
                MOVEGEN_CONTEXTS_BUILT.with(|count| count.set(count.get().saturating_add(1)));
                generate_plays_best_static_equity_with_context(
                    board,
                    rack_counts,
                    cross_masks,
                    trie,
                    cache.get(board).expect("inserted movegen context"),
                )
            }
        });
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: true,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

fn generate_plays_best_static_equity_with_context(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    context: &MovegenBoardContext,
) -> BestPlayResult {
    debug_assert_eq!(
        &context.board, board,
        "movegen context used with a changed board"
    );
    if context.anchor_set.is_empty() {
        return BestPlayResult {
            best: None,
            count: 0,
        };
    }
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: true,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes = context.lane_anchor_indexes(horizontal, fixed);
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &context.anchor_set,
                horizontal,
                fixed,
                anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    BestPlayResult {
        best: acc.best,
        count: acc.running_count,
    }
}

/// Top-K plays by static equity: score + leave(remaining rack), with their
/// equity values (EX-215 stochastic reply distribution).
pub fn generate_plays_softmax_probability(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    observed_key: &[(usize, usize, u8, bool)],
    temperature: f64,
    compact_dedup: bool,
) -> (f64, usize) {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return (0.0, 0);
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let observed_compact_key = compact_placement_key(observed_key);
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: true,
        softmax_compact_dedup: compact_dedup,
        softmax_temperature: temperature,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: observed_compact_key,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    let probability = acc.softmax_observed_value.map_or(0.0, |value| {
        ((value - acc.softmax_max) / temperature).exp() / acc.softmax_sum
    });
    (probability, acc.running_count as usize)
}

/// Sample one legal play from the full static-equity softmax support in one scan.
/// The online weighted reservoir keeps O(1) reply storage and never ranks the list.
pub fn generate_plays_softmax_sample(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    temperature: f64,
    seed: u64,
) -> (Option<ScoredPlacement>, usize) {
    if !temperature.is_finite() || temperature <= 0.0 {
        return (None, 0);
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return (None, 0);
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: true,
        softmax_compact_dedup: true,
        softmax_temperature: temperature,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: Some(seed),
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    (
        acc.softmax_sampled.map(|(_, play)| play),
        acc.running_count as usize,
    )
}

pub fn generate_plays_topk_static_equity(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    k: usize,
) -> Vec<(f64, ScoredPlacement)> {
    if k == 0 {
        return Vec::new();
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return Vec::new();
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: true,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: k,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;

    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    acc.topk
}

/// Top-K plays by score only (EX-216). No leave lookup.
pub fn generate_plays_topk_score(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    k: usize,
) -> Vec<(f64, ScoredPlacement)> {
    if k == 0 {
        return Vec::new();
    }
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return Vec::new();
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: f64::NEG_INFINITY,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: k,
        topk_by_score: true,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
        }
    }
    acc.topk
}

pub fn generate_plays_all(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> AllPlaysResult {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return AllPlaysResult { plays: Vec::new() };
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let lanes = movegen_lanes(&anchor_set);
    let mut acc = all_plays_acc();
    let mut counts = *rack_counts;
    for (horizontal, fixed, anchor_indexes) in lanes {
        scan_line(
            board,
            trie,
            &mut counts,
            &anchor_set,
            horizontal,
            fixed,
            &anchor_indexes,
            &mut acc,
            cross_masks,
            None,
        );
    }
    AllPlaysResult { plays: acc.all }
}

/// Reusable scratch for compact exact-endgame play generation. Avoids
/// per-node anchor/lane allocations and retains dedup/output capacity.
pub struct CompactWorkspace {
    acc: ScanAcc,
    empty_anchors: std::collections::HashSet<(usize, usize)>,
}

impl CompactWorkspace {
    pub fn new() -> Self {
        let mut acc = all_plays_acc();
        acc.track_all = false;
        acc.track_compact_all = true;
        Self {
            acc,
            empty_anchors: std::collections::HashSet::new(),
        }
    }

    pub fn generate(
        &mut self,
        board: &[u8; CELLS],
        rack_counts: &[i32; 27],
        cross_masks: &[u32],
        trie: &Trie,
    ) -> &[CompactPlay] {
        let empty = board_empty(board);
        self.acc.compact_all.clear();
        self.acc.compact_seen.clear();
        self.acc.running_count = 0;
        self.acc.running_max = 0;
        let mut h_masks = [0u16; BOARD_SIZE];
        let mut v_masks = [0u16; BOARD_SIZE];
        if empty {
            h_masks[CENTER] = 1u16 << CENTER;
            v_masks[CENTER] = 1u16 << CENTER;
        } else {
            for row in 0..BOARD_SIZE {
                for col in 0..BOARD_SIZE {
                    let idx = row * BOARD_SIZE + col;
                    if board[idx] != 0 {
                        continue;
                    }
                    let adjacent = (row > 0 && board[idx - BOARD_SIZE] != 0)
                        || (row + 1 < BOARD_SIZE && board[idx + BOARD_SIZE] != 0)
                        || (col > 0 && board[idx - 1] != 0)
                        || (col + 1 < BOARD_SIZE && board[idx + 1] != 0);
                    if adjacent {
                        h_masks[row] |= 1u16 << col;
                        v_masks[col] |= 1u16 << row;
                    }
                }
            }
        }
        let mut counts = *rack_counts;
        let CompactWorkspace { acc, empty_anchors } = self;
        for horizontal in [true, false] {
            for fixed in 0..BOARD_SIZE {
                let mask = if horizontal {
                    h_masks[fixed]
                } else {
                    v_masks[fixed]
                };
                if mask == 0 {
                    continue;
                }
                let mut indexes = [0usize; BOARD_SIZE];
                let mut count = 0usize;
                for index in 0..BOARD_SIZE {
                    if mask & (1u16 << index) != 0 {
                        indexes[count] = index;
                        count += 1;
                    }
                }
                scan_line_inner::<false, false, false>(
                    board,
                    trie,
                    &mut counts,
                    empty_anchors,
                    horizontal,
                    fixed,
                    &indexes[..count],
                    acc,
                    cross_masks,
                    None,
                );
            }
        }
        &acc.compact_all
    }
}

/// Generate compact legal plays (score, orientation, packed placements) with
/// allocation-free scoring for exact endgame search.
pub fn generate_compact_plays(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
) -> Vec<CompactPlay> {
    let mut workspace = CompactWorkspace::new();
    workspace
        .generate(board, rack_counts, cross_masks, trie)
        .to_vec()
}

/// Stream unique legal plays in normal GADDAG lane order. The callback can
/// stop generation after a proven search cutoff; deadline interruption is
/// reported separately from that intentional stop.
pub fn generate_plays_all_streaming<F>(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    deadline: Option<Instant>,
    mut on_play: F,
) -> StreamingPlaysResult
where
    F: FnMut(&ScoredPlacement) -> bool,
{
    let anchor_set: std::collections::HashSet<(usize, usize)> =
        anchors(board).into_iter().collect();
    if anchor_set.is_empty() {
        return StreamingPlaysResult {
            generation_complete: true,
            deadline_interrupted: false,
            generated: 0,
        };
    }
    let lanes = movegen_lanes(&anchor_set);
    let mut acc = all_plays_acc();
    let mut counts = *rack_counts;
    let mut generated = 0usize;
    let mut callback = |play: &ScoredPlacement| {
        generated += 1;
        on_play(play)
    };
    let guard = MovegenDeadlineGuard::new(deadline);
    let mut generation_complete = true;
    for (horizontal, fixed, anchor_indexes) in lanes {
        if scan_line(
            board,
            trie,
            &mut counts,
            &anchor_set,
            horizontal,
            fixed,
            &anchor_indexes,
            &mut acc,
            cross_masks,
            Some(&mut callback),
        ) {
            generation_complete = false;
            break;
        }
        if guard.was_interrupted() {
            generation_complete = false;
            break;
        }
    }
    let deadline_interrupted = guard.was_interrupted();
    drop(guard);
    StreamingPlaysResult {
        generation_complete,
        deadline_interrupted,
        generated,
    }
}

/// Generate the root play list by independent board lanes. Each lane owns its
/// rack scratch and deduplication set; merging in lane order preserves the
/// serial generator's stable output and removes duplicates shared across lanes.
pub fn generate_plays_all_parallel(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    trie: &Trie,
    workers: usize,
) -> AllPlaysResult {
    let anchor_set: std::collections::HashSet<(usize, usize)> =
        anchors(board).into_iter().collect();
    if anchor_set.is_empty() {
        return AllPlaysResult { plays: Vec::new() };
    }
    let lanes = movegen_lanes(&anchor_set);
    let worker_count = workers.max(1).min(lanes.len());
    let lane_results = thread::scope(|scope| {
        let mut handles = Vec::with_capacity(worker_count);
        for worker in 0..worker_count {
            let lanes_ref = &lanes;
            let anchor_ref = &anchor_set;
            handles.push(scope.spawn(move || {
                let mut local = Vec::new();
                for (lane_index, (horizontal, fixed, anchor_indexes)) in lanes_ref
                    .iter()
                    .enumerate()
                    .filter(|(index, _)| *index % worker_count == worker)
                {
                    let mut acc = all_plays_acc();
                    let mut counts = *rack_counts;
                    scan_line(
                        board,
                        trie,
                        &mut counts,
                        anchor_ref,
                        *horizontal,
                        *fixed,
                        anchor_indexes,
                        &mut acc,
                        cross_masks,
                        None,
                    );
                    local.push((lane_index, acc.all));
                }
                local
            }));
        }
        let mut combined = Vec::with_capacity(lanes.len());
        for handle in handles {
            combined.extend(handle.join().expect("parallel movegen worker panicked"));
        }
        combined
    });
    let mut lane_results = lane_results;
    lane_results.sort_by_key(|(lane_index, _)| *lane_index);
    let mut seen = std::collections::HashSet::new();
    let mut plays = Vec::new();
    for (_, lane_plays) in lane_results {
        for play in lane_plays {
            let mut identity = play.placements.clone();
            identity.sort();
            if seen.insert(identity) {
                plays.push(play);
            }
        }
    }
    AllPlaysResult { plays }
}

fn all_plays_acc() -> ScanAcc {
    ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: true,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: false,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    }
}

fn movegen_lanes(
    anchor_set: &std::collections::HashSet<(usize, usize)>,
) -> Vec<(bool, usize, Vec<usize>)> {
    let mut lanes = Vec::new();
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if !anchor_indexes.is_empty() {
                lanes.push((horizontal, fixed, anchor_indexes));
            }
        }
    }
    lanes
}

/// Collect played-letter multisets for seven-tile plays without scoring or
/// retaining every placement. The caller supplies seven blanks so this
/// enumerates all board-feasible bingo words and expands blank substitutions.
/// Fast existence check for any legal seven-tile bingo placement with a
/// specific rack. Stops after the first legal seven-placed play.
pub fn rack_has_legal_bingo_fast(
    board: &[u8; CELLS],
    cross_masks: &[u32],
    rack_counts: &[i32; 27],
    trie: &Trie,
) -> bool {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return false;
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> =
        anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: *rack_counts,
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: true,
        stop_on_bingo: true,
        bingo_len_7_8_only: true,
        bingo_patterns: std::collections::BTreeSet::new(),
    };
    let mut counts = *rack_counts;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if anchor_indexes.is_empty() {
                continue;
            }
            let stopped = scan_line(
                board,
                trie,
                &mut counts,
                &anchor_set,
                horizontal,
                fixed,
                &anchor_indexes,
                &mut acc,
                cross_masks,
                None,
            );
            if stopped || !acc.bingo_patterns.is_empty() {
                return true;
            }
        }
    }
    false
}

pub fn generate_bingo_letter_patterns(
    board: &[u8; CELLS],
    cross_masks: &[u32],
    trie: &Trie,
) -> std::collections::BTreeSet<[u8; 27]> {
    let anchor_set = anchors(board);
    if anchor_set.is_empty() {
        return std::collections::BTreeSet::new();
    }
    let anchor_set: std::collections::HashSet<(usize, usize)> = anchor_set.into_iter().collect();
    let mut acc = ScanAcc {
        running_max: 0,
        running_count: 0,
        seen: std::collections::HashSet::new(),
        best: None,
        track_best: false,
        track_all: false,
        track_compact_all: false,
        compact_all: Vec::new(),
        compact_seen: std::collections::HashSet::new(),
        track_equity: false,
        track_softmax: false,
        softmax_compact_dedup: false,
        softmax_temperature: 1.0,
        softmax_max: f64::NEG_INFINITY,
        softmax_sum: 0.0,
        softmax_observed_value: None,
        softmax_observed_key: 0,
        softmax_seen: std::collections::HashSet::new(),
        softmax_sample_rng: None,
        softmax_sampled: None,
        best_equity: 0.0,
        orig_counts: [0i32; 27],
        topk: Vec::new(),
        topk_k: 0,
        topk_by_score: false,
        all: Vec::new(),
        track_bingo_patterns: true,
        bingo_patterns: std::collections::BTreeSet::new(),
        stop_on_bingo: false,
        bingo_len_7_8_only: false,
    };
    let mut counts = [0i32; 27];
    counts[BLANK_RACK_IDX] = 7;
    for horizontal in [true, false] {
        for fixed in 0..BOARD_SIZE {
            let anchor_indexes: Vec<usize> = (0..BOARD_SIZE)
                .filter(|&index| {
                    let (row, col) = coord(fixed, index, horizontal);
                    anchor_set.contains(&(row, col))
                })
                .collect();
            if !anchor_indexes.is_empty() {
                scan_line(
                    board,
                    trie,
                    &mut counts,
                    &anchor_set,
                    horizontal,
                    fixed,
                    &anchor_indexes,
                    &mut acc,
                    cross_masks,
                    None,
                );
            }
        }
    }
    acc.bingo_patterns
}

fn compact_placement_key(placed: &[(usize, usize, u8, bool)]) -> u128 {
    let count = placed.len().min(7);
    let mut items = [0u16; 7];
    for (index, &(row, col, letter, blank)) in placed.iter().take(count).enumerate() {
        let cell = row * BOARD_SIZE + col;
        items[index] = ((cell as u16) << 6) | ((letter as u16) << 1) | u16::from(blank);
    }
    items[..count].sort_unstable();
    let mut key = (count as u128) << 98;
    for (index, item) in items[..count].iter().enumerate() {
        key |= (*item as u128) << (index * 14);
    }
    key
}

fn scan_line(
    board: &[u8; CELLS],
    trie: &Trie,
    counts: &mut [i32; 27],
    anchors: &std::collections::HashSet<(usize, usize)>,
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
    acc: &mut ScanAcc,
    cross_masks: &[u32],
    stream_callback: Option<&mut dyn FnMut(&ScoredPlacement) -> bool>,
) -> bool {
    scan_line_inner::<false, false, true>(
        board,
        trie,
        counts,
        anchors,
        horizontal,
        fixed,
        anchor_indexes,
        acc,
        cross_masks,
        stream_callback,
    )
}

fn scan_line_inner<const PROFILE: bool, const WALK_SPLIT: bool, const CHECK_DEADLINE: bool>(
    board: &[u8; CELLS],
    trie: &Trie,
    counts: &mut [i32; 27],
    anchors: &std::collections::HashSet<(usize, usize)>,
    horizontal: bool,
    fixed: usize,
    anchor_indexes: &[usize],
    acc: &mut ScanAcc,
    cross_masks: &[u32],
    stream_callback: Option<&mut dyn FnMut(&ScoredPlacement) -> bool>,
) -> bool {
    if horizontal {
        scan_line_inner_oriented::<PROFILE, WALK_SPLIT, CHECK_DEADLINE, true>(
            board,
            trie,
            counts,
            anchors,
            fixed,
            anchor_indexes,
            acc,
            cross_masks,
            stream_callback,
        )
    } else {
        scan_line_inner_oriented::<PROFILE, WALK_SPLIT, CHECK_DEADLINE, false>(
            board,
            trie,
            counts,
            anchors,
            fixed,
            anchor_indexes,
            acc,
            cross_masks,
            stream_callback,
        )
    }
}

fn scan_line_inner_oriented<
    const PROFILE: bool,
    const WALK_SPLIT: bool,
    const CHECK_DEADLINE: bool,
    const HORIZONTAL: bool,
>(
    board: &[u8; CELLS],
    trie: &Trie,
    counts: &mut [i32; 27],
    #[cfg_attr(not(feature = "maxscore-profile"), allow(unused_variables))]
    anchors: &std::collections::HashSet<(usize, usize)>,
    fixed: usize,
    anchor_indexes: &[usize],
    acc: &mut ScanAcc,
    cross_masks: &[u32],
    mut stream_callback: Option<&mut dyn FnMut(&ScoredPlacement) -> bool>,
) -> bool {
    let horizontal = HORIZONTAL;
    let stopped = Cell::new(false);
    let lane_mask = lane_anchor_mask(anchor_indexes);
    let mut empty_mask = 0u16;
    for index in 0..BOARD_SIZE {
        let (row, col) = coord(fixed, index, horizontal);
        if board[row * BOARD_SIZE + col] == 0 {
            empty_mask |= 1u16 << index;
        }
    }
    let total_rack_tiles: usize = counts.iter().map(|&c| c.max(0) as usize).sum();

    let mask_at = |index: usize| -> u32 {
        let (row, col) = coord(fixed, index, horizontal);
        let idx = cross_mask_index(row, col, horizontal);
        cross_masks.get(idx).copied().unwrap_or(0)
    };

    let mut record = |placed: &[(usize, usize, u8, bool)], covered: bool| {
        #[cfg(feature = "maxscore-profile")]
        bump_record_call();
        #[cfg(feature = "maxscore-profile")]
        bump_covers_eval();
        if placed.is_empty() || !covered {
            #[cfg(feature = "maxscore-profile")]
            if !placed.is_empty() {
                capture_covers_false_if_armed(
                    placed,
                    board,
                    horizontal,
                    fixed,
                    anchor_indexes,
                );
            }
            return;
        }
        #[cfg(feature = "maxscore-profile")]
        capture_covers_origin_if_armed(placed, horizontal, fixed, anchors, board_empty);
        if acc.track_bingo_patterns {
            if placed.len() == 7 {
                let mut accept = true;
                if acc.bingo_len_7_8_only {
                    let mut left = BOARD_SIZE;
                    let mut right = 0usize;
                    for &(row, col, _, _) in placed {
                        let index = if horizontal { col } else { row };
                        left = left.min(index);
                        right = right.max(index);
                    }
                    while left > 0 {
                        let previous = left - 1;
                        let occupied = if horizontal {
                            board[fixed * BOARD_SIZE + previous] != 0
                        } else {
                            board[previous * BOARD_SIZE + fixed] != 0
                        };
                        if !occupied {
                            break;
                        }
                        left = previous;
                    }
                    while right + 1 < BOARD_SIZE {
                        let next = right + 1;
                        let occupied = if horizontal {
                            board[fixed * BOARD_SIZE + next] != 0
                        } else {
                            board[next * BOARD_SIZE + fixed] != 0
                        };
                        if !occupied {
                            break;
                        }
                        right = next;
                    }
                    let word_len = right - left + 1;
                    accept = word_len == 7 || word_len == 8;
                }
                if accept {
                    let mut pattern = [0u8; 27];
                    for &(_, _, letter, _) in placed {
                        pattern[letter as usize] += 1;
                    }
                    acc.bingo_patterns.insert(pattern);
                    if acc.stop_on_bingo {
                        stopped.set(true);
                    }
                }
            }
            return;
        }
        if acc.track_compact_all {
            // Multi-tile plays have a unique orientation/lane and are emitted
            // at most once by the deterministic lane walk. Only single-tile
            // plays can be generated in both orientations, so confine the
            // dedup hash lookup to that case.
            if placed.len() == 1 {
                let (row, col, letter, is_blank) = placed[0];
                let key = (((row * BOARD_SIZE + col) as u128) << 6)
                    | ((letter as u128) << 1)
                    | (is_blank as u128);
                if !acc.compact_seen.insert(key) {
                    return;
                }
            }
            if let Some(score) =
                crate::score::placement_score_generated(board, placed, horizontal)
            {
                acc.running_count += 1;
                acc.compact_all
                    .push(CompactPlay::from_placements(score, horizontal, placed));
            }
            return;
        }
        if acc.track_softmax {
            let compact_key = compact_placement_key(placed);
            if acc.softmax_compact_dedup {
                if !acc.softmax_seen.insert(compact_key) {
                    return;
                }
            } else {
                let mut legacy_key = placed.to_vec();
                legacy_key.sort_unstable();
                if acc.seen.contains(&legacy_key) {
                    return;
                }
                acc.seen.insert(legacy_key);
            }
            if let Some(scored) = placement_scored_play(board, placed, horizontal, trie) {
                acc.running_count += 1;
                let value = crate::evaluate::equity(board, &acc.orig_counts, &scored);
                if compact_key == acc.softmax_observed_key {
                    acc.softmax_observed_value = Some(value);
                }
                if acc.softmax_sum == 0.0 {
                    acc.softmax_max = value;
                    acc.softmax_sum = 1.0;
                } else if value > acc.softmax_max {
                    acc.softmax_sum = acc.softmax_sum
                        * ((acc.softmax_max - value) / acc.softmax_temperature).exp()
                        + 1.0;
                    acc.softmax_max = value;
                } else {
                    acc.softmax_sum += ((value - acc.softmax_max) / acc.softmax_temperature).exp();
                }
                if let Some(state) = acc.softmax_sample_rng.as_mut() {
                    // SplitMix64 supplies a deterministic, independent-looking uniform
                    // for this unique move key without retaining or sorting all replies.
                    let mut z = *state ^ compact_key as u64 ^ (compact_key >> 64) as u64;
                    z = z.wrapping_add(0x9E3779B97F4A7C15);
                    z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
                    z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB);
                    z ^= z >> 31;
                    *state = state.wrapping_add(0x9E3779B97F4A7C15);
                    let uniform = ((z >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
                    let weight = ((value - acc.softmax_max) / acc.softmax_temperature).exp();
                    if uniform * acc.softmax_sum <= weight {
                        acc.softmax_sampled = Some((value, scored));
                    }
                }
            }
            return;
        }
        let Some(key) = profiled_dedup_key::<PROFILE>(placed, &acc.seen) else {
            return;
        };
        if acc.topk_by_score {
            if let Some(scored) =
                profiled_placement_scored_play::<PROFILE>(board, placed, horizontal, trie)
            {
                profiled_seen_insert::<PROFILE>(&mut acc.seen, key);
                acc.running_count += 1;
                acc.topk.push((scored.score as f64, scored));
                acc.topk
                    .sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
                acc.topk.truncate(acc.topk_k);
            }
            return;
        }
        if acc.track_equity {
            if let Some(scored) =
                profiled_placement_scored_play::<PROFILE>(board, placed, horizontal, trie)
            {
                profiled_seen_insert::<PROFILE>(&mut acc.seen, key);
                acc.running_count += 1;
                let (leave_letters, leave_blanks) = remaining_letters(&acc.orig_counts, placed);
                let static_equity = scored.score as f64
                    + crate::evaluate::leave_value(&leave_letters, &leave_blanks);
                if acc.best.is_none() || static_equity > acc.best_equity {
                    acc.best_equity = static_equity;
                    acc.best = Some(scored.clone());
                }
                if acc.topk_k > 0 {
                    acc.topk.push((static_equity, scored));
                    acc.topk
                        .sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
                    acc.topk.truncate(acc.topk_k);
                }
            }
            return;
        }
        if acc.track_best {
            if let Some(scored) =
                profiled_placement_scored_play::<PROFILE>(board, placed, horizontal, trie)
            {
                profiled_seen_insert::<PROFILE>(&mut acc.seen, key);
                acc.running_count += 1;
                if acc.best.is_none() || beats_incumbent(&scored, acc.best.as_ref().unwrap()) {
                    acc.best = Some(scored);
                }
            }
            return;
        }
        if acc.track_all {
            if let Some(scored) =
                profiled_placement_scored_play::<PROFILE>(board, placed, horizontal, trie)
            {
                profiled_seen_insert::<PROFILE>(&mut acc.seen, key);
                acc.running_count += 1;
                if let Some(callback) = stream_callback.as_deref_mut() {
                    stopped.set(callback(&scored));
                    return;
                }
                acc.all.push(scored);
            }
            return;
        }
        if let Some(total) =
            profiled_placement_score_total::<PROFILE>(board, placed, horizontal, trie)
        {
            profiled_seen_insert::<PROFILE>(&mut acc.seen, key);
            acc.running_count += 1;
            if total > acc.running_max {
                acc.running_max = total;
            }
        }
    };

    #[inline(always)]
    fn cell_at(board: &[u8; CELLS], fixed: usize, index: usize, horizontal: bool) -> u8 {
        let (row, col) = coord(fixed, index, horizontal);
        board[row * BOARD_SIZE + col]
    }

    #[derive(Clone, Copy)]
    struct PlacedStack {
        items: [(usize, usize, u8, bool); BOARD_SIZE],
        len: usize,
    }

    impl PlacedStack {
        fn new() -> Self {
            Self {
                items: [(0, 0, 0, false); BOARD_SIZE],
                len: 0,
            }
        }
        #[inline]
        fn clear(&mut self) {
            self.len = 0;
        }
        #[inline]
        fn is_empty(&self) -> bool {
            self.len == 0
        }
        #[inline]
        fn push(&mut self, item: (usize, usize, u8, bool)) {
            if self.len < self.items.len() {
                self.items[self.len] = item;
                self.len += 1;
            }
        }
        #[inline]
        fn pop(&mut self) {
            if self.len > 0 {
                self.len -= 1;
            }
        }
        #[inline]
        fn as_slice(&self) -> &[(usize, usize, u8, bool)] {
            &self.items[..self.len]
        }
    }

    fn walk<
        const SPLIT: bool,
        const CHECK_DEADLINE: bool,
        const HORIZONTAL: bool,
        M: Fn(usize) -> u32,
        R: FnMut(&[(usize, usize, u8, bool)], bool),
    >(
        trie: &Trie,
        board: &[u8; CELLS],
        counts: &mut [i32; 27],
        fixed: usize,
        lane_mask: u16,
        node: u32,
        index: usize,
        placed: &mut PlacedStack,
        mask_at: &M,
        record: &mut R,
        stopped: &Cell<bool>,
        covered: bool,
        empty_mask: u16,
        total_rack_tiles: usize,
    ) {
        let horizontal = HORIZONTAL;
        if CHECK_DEADLINE && MOVEGEN_NODE_COUNT_ENABLED.with(Cell::get) {
            MOVEGEN_NODE_COUNT.with(|count| count.set(count.get().saturating_add(1)));
        }
        if CHECK_DEADLINE && movegen_deadline_expired() {
            return;
        }
        if !covered {
            // Any legal move from this start must eventually place a tile on an
            // anchor. Empty cells between here and the next anchor all need
            // rack tiles, so if that exceeds the remaining rack the branch is
            // dead. Occupied cells are free bridges.
            if index >= BOARD_SIZE {
                return;
            }
            let anchors = lane_mask & (0xffffu16 << index);
            if anchors == 0 {
                return;
            }
            let next_anchor = anchors.trailing_zeros() as usize;
            let span = if next_anchor >= BOARD_SIZE - 1 {
                0xffffu16
            } else {
                (1u16 << (next_anchor + 1)) - 1
            };
            let from = span & !((1u16 << index) - 1);
            let empty_needed = (empty_mask & span & from).count_ones() as usize;
            if empty_needed > total_rack_tiles.saturating_sub(placed.as_slice().len()) {
                return;
            }
        }
        if index > 0 || !placed.is_empty() {
            if SPLIT {
                let terminal_clock = walk_split_terminal_begin::<SPLIT>();
                if trie.is_terminal(node) {
                    let next_empty =
                        index == BOARD_SIZE || cell_at(board, fixed, index, horizontal) == 0;
                    if next_empty {
                        record(placed.as_slice(), covered);
                        if CHECK_DEADLINE && stopped.get() {
                            walk_split_terminal_end::<SPLIT>(terminal_clock);
                            return;
                        }
                    }
                }
                walk_split_terminal_end::<SPLIT>(terminal_clock);
            } else if trie.is_terminal(node) {
                let next_empty =
                    index == BOARD_SIZE || cell_at(board, fixed, index, horizontal) == 0;
                if next_empty {
                    record(placed.as_slice(), covered);
                    if CHECK_DEADLINE && stopped.get() {
                        return;
                    }
                }
            }
        }
        if index >= BOARD_SIZE {
            return;
        }
        let cell = cell_at(board, fixed, index, horizontal);
        if cell != 0 {
            if SPLIT {
                let occupied_clock = walk_split_occupied_begin::<SPLIT>();
                let child = if let Some((letter_idx, _)) = cell_letter(cell) {
                    trie.child(node, letter_idx)
                } else {
                    None
                };
                walk_split_occupied_end::<SPLIT>(occupied_clock);
                if let Some(child) = child {
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        child,
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                }
            } else if let Some((letter_idx, _)) = cell_letter(cell) {
                if let Some(child) = trie.child(node, letter_idx) {
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        child,
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                }
            }
            return;
        }
        if SPLIT {
            let mut empty_timer = walk_split_empty_begin::<SPLIT>();
            let mask = mask_at(index);
            let (row, col) = coord(fixed, index, horizontal);
            let (letters, children) = trie.edges(node);
            let new_covered = covered || (lane_mask & (1u16 << index)) != 0;
            for (pos, &letter_idx) in letters.iter().enumerate() {
                if (mask & (1u32 << letter_idx)) == 0 {
                    continue;
                }
                let on_rack = counts[letter_idx as usize];
                if on_rack > 0 {
                    counts[letter_idx as usize] = on_rack - 1;
                    placed.push((row, col, letter_idx, false));
                    #[cfg(feature = "maxscore-profile")]
                    walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
                    empty_timer.pause();
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        children[pos],
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        new_covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                    empty_timer.resume();
                    placed.pop();
                    counts[letter_idx as usize] = on_rack;
                    #[cfg(feature = "maxscore-profile")]
                    walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
                    if CHECK_DEADLINE && stopped.get() {
                        walk_split_empty_end::<SPLIT>(empty_timer);
                        return;
                    }
                }
            }
            let blanks = counts[BLANK_RACK_IDX];
            if blanks > 0 {
                for (pos, &letter_idx) in letters.iter().enumerate() {
                    if (mask & (1u32 << letter_idx)) == 0 {
                        continue;
                    }
                    counts[BLANK_RACK_IDX] = blanks - 1;
                    placed.push((row, col, letter_idx, true));
                    #[cfg(feature = "maxscore-profile")]
                    walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
                    empty_timer.pause();
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        children[pos],
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        new_covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                    empty_timer.resume();
                    placed.pop();
                    #[cfg(feature = "maxscore-profile")]
                    walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
                    if CHECK_DEADLINE && stopped.get() {
                        counts[BLANK_RACK_IDX] = blanks;
                        #[cfg(feature = "maxscore-profile")]
                        walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
                        walk_split_empty_end::<SPLIT>(empty_timer);
                        return;
                    }
                }
                counts[BLANK_RACK_IDX] = blanks;
                #[cfg(feature = "maxscore-profile")]
                walk_split_placed_stack_mutation::<SPLIT>(&empty_timer);
            }
            walk_split_empty_end::<SPLIT>(empty_timer);
        } else {
            let mask = mask_at(index);
            let (row, col) = coord(fixed, index, horizontal);
            let (letters, children) = trie.edges(node);
            let new_covered = covered || (lane_mask & (1u16 << index)) != 0;
            for (pos, &letter_idx) in letters.iter().enumerate() {
                if (mask & (1u32 << letter_idx)) == 0 {
                    continue;
                }
                let on_rack = counts[letter_idx as usize];
                if on_rack > 0 {
                    counts[letter_idx as usize] = on_rack - 1;
                    placed.push((row, col, letter_idx, false));
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        children[pos],
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        new_covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                    placed.pop();
                    counts[letter_idx as usize] = on_rack;
                    if CHECK_DEADLINE && stopped.get() {
                        return;
                    }
                }
            }
            let blanks = counts[BLANK_RACK_IDX];
            if blanks > 0 {
                for (pos, &letter_idx) in letters.iter().enumerate() {
                    if (mask & (1u32 << letter_idx)) == 0 {
                        continue;
                    }
                    counts[BLANK_RACK_IDX] = blanks - 1;
                    placed.push((row, col, letter_idx, true));
                    walk::<SPLIT, CHECK_DEADLINE, HORIZONTAL, M, R>(
                        trie,
                        board,
                        counts,
                        fixed,
                        lane_mask,
                        children[pos],
                        index + 1,
                        placed,
                        mask_at,
                        record,
                        stopped,
                        new_covered,
                        empty_mask,
                        total_rack_tiles,
                    );
                    placed.pop();
                    if CHECK_DEADLINE && stopped.get() {
                        counts[BLANK_RACK_IDX] = blanks;
                        return;
                    }
                }
                counts[BLANK_RACK_IDX] = blanks;
            }
        }
    }

    let last_anchor = anchor_indexes[anchor_indexes.len() - 1];
    let mut placed = PlacedStack::new();
    for start in 0..=last_anchor {
        if start > 0 && cell_at(board, fixed, start - 1, horizontal) != 0 {
            continue;
        }
        let anchors = lane_mask & (0xffffu16 << start);
        if anchors == 0 {
            continue;
        }
        {
            let next_anchor = anchors.trailing_zeros() as usize;
            let span = if next_anchor >= BOARD_SIZE - 1 {
                0xffffu16
            } else {
                (1u16 << (next_anchor + 1)) - 1
            };
            let from = span & !((1u16 << start) - 1);
            if (empty_mask & span & from).count_ones() as usize > total_rack_tiles {
                continue;
            }
        }
        placed.clear();
        #[cfg(feature = "maxscore-profile")]
        set_covers_origin_walk(horizontal, fixed, start);
        walk::<WALK_SPLIT, CHECK_DEADLINE, HORIZONTAL, _, _>(
            trie,
            board,
            counts,
            fixed,
            lane_mask,
            0,
            start,
            &mut placed,
            &mask_at,
            &mut record,
            &stopped,
            false,
            empty_mask,
            total_rack_tiles,
        );
        if CHECK_DEADLINE && stopped.get() {
            return true;
        }
    }
    false
}

#[cfg(test)]
mod lane_anchor_mask_tests {
    use super::{
        generate_plays_all, generate_plays_max_score, lane_anchor_mask, lane_index,
        MovegenContextCacheGuard,
    };
    use crate::board::{anchors, coord, pack_cross_masks, BOARD_SIZE, CELLS, CENTER};
    use crate::trie::Trie;

    fn trie(words: &[&str]) -> Trie {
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

    fn rack_from_letters(letters: &str) -> [i32; 27] {
        let mut rack = [0i32; 27];
        for byte in letters.bytes() {
            if byte == b'?' {
                rack[26] += 1;
            } else {
                rack[(byte - b'A') as usize] += 1;
            }
        }
        rack
    }

    fn occupy(board: &mut [u8; CELLS], row: usize, col: usize, letter: u8) {
        board[row * BOARD_SIZE + col] = letter + 1;
    }

    fn assert_plays_cover_lane_anchors(
        board: &[u8; CELLS],
        plays: &[crate::score::ScoredPlacement],
    ) {
        let empty = board.iter().all(|cell| *cell == 0);
        let anchor_set: std::collections::HashSet<(usize, usize)> =
            anchors(board).into_iter().collect();
        for play in plays {
            if empty {
                assert!(
                    play.placements
                        .iter()
                        .any(|&(row, col, _, _)| row == CENTER && col == CENTER),
                    "empty-board play must cover center"
                );
                continue;
            }
            let expected_any = play.placements.iter().any(|&(row, col, _, _)| {
                anchor_set.contains(&(row, col))
            });
            let mask = lane_anchor_mask(
                &(0..BOARD_SIZE)
                    .filter(|&index| {
                        let (row, col) = coord(
                            if play.horizontal {
                                play.placements[0].0
                            } else {
                                play.placements[0].1
                            },
                            index,
                            play.horizontal,
                        );
                        anchor_set.contains(&(row, col))
                    })
                    .collect::<Vec<_>>(),
            );
            let mask_any = play.placements.iter().any(|&(row, col, _, _)| {
                (mask & (1u16 << lane_index(row, col, play.horizontal))) != 0
            });
            assert_eq!(mask_any, expected_any);
            assert!(
                expected_any,
                "nonempty-board play must cover a lane anchor"
            );
        }
    }

    #[test]
    fn lane_anchor_mask_matches_anchor_set_membership() {
        let cases: [&[usize]; 5] = [&[0], &[14], &[0, 14], &[0, 3, 7, 14], &[7, 8, 9]];
        for horizontal in [true, false] {
            for &indexes in &cases {
                let mask = lane_anchor_mask(indexes);
                let fixed = 4usize;
                let mut set = std::collections::HashSet::new();
                for &index in indexes {
                    set.insert(coord(fixed, index, horizontal));
                }
                for index in 0..BOARD_SIZE {
                    let (row, col) = coord(fixed, index, horizontal);
                    let bit =
                        (mask & (1u16 << lane_index(row, col, horizontal))) != 0;
                    assert_eq!(bit, set.contains(&(row, col)), "h={horizontal} i={index}");
                }
            }
        }
    }

    #[test]
    fn empty_board_center_and_hook_lane_generator_parity() {
        let lexicon = trie(&[
            "AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT", "SAT", "TAS", "AS",
        ]);
        let empty = [0u8; CELLS];
        let mut rack = rack_from_letters("AEINRST");
        let empty_masks = pack_cross_masks(&empty, &lexicon);

        let uncached = MovegenContextCacheGuard::new(false);
        let empty_all = generate_plays_all(&empty, &rack, &empty_masks, &lexicon);
        let empty_max = generate_plays_max_score(&empty, &rack, &empty_masks, &lexicon);
        drop(uncached);
        assert_eq!(empty_max.count, empty_all.plays.len() as i32);
        assert!(empty_max.count > 0);
        assert_plays_cover_lane_anchors(&empty, &empty_all.plays);

        let cached = MovegenContextCacheGuard::new(true);
        let empty_cached = generate_plays_max_score(&empty, &rack, &empty_masks, &lexicon);
        let empty_cached_again = generate_plays_max_score(&empty, &rack, &empty_masks, &lexicon);
        drop(cached);
        assert_eq!(empty_cached.max_score, empty_max.max_score);
        assert_eq!(empty_cached.count, empty_max.count);
        assert_eq!(empty_cached_again.count, empty_max.count);

        let mut hooked = [0u8; CELLS];
        occupy(&mut hooked, 0, 1, 19);
        occupy(&mut hooked, CENTER, CENTER, 0);
        occupy(&mut hooked, 14, 13, 19);
        let hooked_masks = pack_cross_masks(&hooked, &lexicon);
        rack = rack_from_letters("ATE?");
        let uncached = MovegenContextCacheGuard::new(false);
        let hooked_all = generate_plays_all(&hooked, &rack, &hooked_masks, &lexicon);
        let hooked_max = generate_plays_max_score(&hooked, &rack, &hooked_masks, &lexicon);
        drop(uncached);
        assert_eq!(hooked_max.count, hooked_all.plays.len() as i32);
        assert_plays_cover_lane_anchors(&hooked, &hooked_all.plays);

        let cached = MovegenContextCacheGuard::new(true);
        let hooked_cached = generate_plays_max_score(&hooked, &rack, &hooked_masks, &lexicon);
        drop(cached);
        assert_eq!(hooked_cached.max_score, hooked_max.max_score);
        assert_eq!(hooked_cached.count, hooked_max.count);
    }
}

#[cfg(test)]
mod compact_placement_key_tests {
    use super::compact_placement_key;

    #[test]
    fn compact_keys_are_order_independent_and_distinguish_legal_fields() {
        let a = vec![(7, 7, 0, false), (7, 8, 4, true), (7, 9, 19, false)];
        let mut reversed = a.clone();
        reversed.reverse();
        assert_eq!(compact_placement_key(&a), compact_placement_key(&reversed));
        assert_ne!(
            compact_placement_key(&a),
            compact_placement_key(&[(7, 7, 0, false)])
        );
        assert_ne!(
            compact_placement_key(&[(7, 7, 0, false)]),
            compact_placement_key(&[(7, 7, 0, true)])
        );
        assert_ne!(
            compact_placement_key(&[(0, 0, 0, false)]),
            compact_placement_key(&[(14, 14, 0, false)])
        );
        let seven = (0..7)
            .map(|i| (i, 14 - i, i as u8, i == 6))
            .collect::<Vec<_>>();
        assert_ne!(
            compact_placement_key(&seven),
            compact_placement_key(&seven[..6])
        );
    }
}

#[cfg(test)]
mod softmax_stream_tests {
    use super::{generate_plays_all, generate_plays_softmax_sample, MovegenDeadlineGuard};
    use crate::board::CELLS;
    use crate::trie::Trie;
    use std::time::{Duration, Instant};

    fn trie(words: &[&str]) -> Trie {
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
    fn streaming_softmax_returns_only_unique_legal_full_support_actions() {
        let lexicon = trie(&["A", "AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let all = generate_plays_all(&board, &rack, &masks, &lexicon);
        assert!(!all.plays.is_empty());
        let mut sampled = std::collections::HashSet::new();
        for seed in 0..256u64 {
            let (play, count) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, seed);
            let play = play.expect("playable rack must yield a reply");
            assert_eq!(count, all.plays.len());
            assert!(all.plays.iter().any(|candidate| {
                candidate.placements == play.placements && candidate.horizontal == play.horizontal
            }));
            let (again, _) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, seed);
            assert_eq!(
                play.placements,
                again.expect("same seed is deterministic").placements
            );
            sampled.insert((play.placements, play.horizontal));
        }
        assert!(sampled.len() > 1);
    }

    #[test]
    fn streaming_softmax_preserves_no_play_result() {
        let lexicon = trie(&["AT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[25] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let (play, count) = generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, 4.0, 9);
        assert!(play.is_none());
        assert_eq!(count, 0);
    }

    #[test]
    fn streaming_softmax_matches_full_support_probabilities() {
        let lexicon = trie(&["A", "AT", "TA", "ATE", "EAT", "TEA", "CAT", "ACT"]);
        let board = [0u8; CELLS];
        let mut rack = [0i32; 27];
        rack[0] = 1;
        rack[19] = 1;
        rack[4] = 1;
        let masks = vec![u32::MAX; 2 * CELLS];
        let all = generate_plays_all(&board, &rack, &masks, &lexicon).plays;
        let utilities = all
            .iter()
            .map(|play| crate::evaluate::equity(&board, &rack, play))
            .collect::<Vec<_>>();
        let maximum = utilities.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        const DRAWS: usize = 100_000;
        let conditions = [
            ("fixed_t4", 4.0),
            ("fixed_t6", 6.0),
            (
                "phase_high_bag",
                crate::search::streamed_reply_temperature(-1.0, 13, 3),
            ),
            (
                "phase_low_bag",
                crate::search::streamed_reply_temperature(-1.0, 12, 3),
            ),
        ];
        for (label, temperature) in conditions {
            let weights = utilities
                .iter()
                .map(|value| ((value - maximum) / temperature).exp())
                .collect::<Vec<_>>();
            let total: f64 = weights.iter().sum();
            let expected = weights
                .iter()
                .map(|weight| weight / total)
                .collect::<Vec<_>>();
            let mut observed = vec![0usize; all.len()];
            for seed in 0..DRAWS as u64 {
                let (picked, count) = generate_plays_softmax_sample(
                    &board,
                    &rack,
                    &masks,
                    &lexicon,
                    temperature,
                    seed,
                );
                assert_eq!(count, all.len(), "{label}: legal support count");
                let picked = picked.unwrap();
                let index = all
                    .iter()
                    .position(|candidate| {
                        candidate.placements == picked.placements
                            && candidate.horizontal == picked.horizontal
                    })
                    .expect("sample must belong to the complete legal set");
                observed[index] += 1;
            }
            let (replay, count) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, temperature, 17);
            let (again, _) =
                generate_plays_softmax_sample(&board, &rack, &masks, &lexicon, temperature, 17);
            assert_eq!(count, all.len(), "{label}: deterministic replay support");
            assert_eq!(
                replay.unwrap().placements,
                again.unwrap().placements,
                "{label}: deterministic fixed-seed replay"
            );
            let total_variation = observed
                .iter()
                .zip(expected.iter())
                .map(|(count, probability)| ((*count as f64 / DRAWS as f64) - probability).abs())
                .sum::<f64>()
                / 2.0;
            println!("{label}: tau={temperature} total_variation={total_variation:.8}");
            assert!(
                total_variation <= 0.02,
                "{label}: TV distance {total_variation}"
            );
        }
    }

    #[test]
    fn nested_finite_movegen_deadline_never_extends_or_clears_outer_deadline() {
        let now = Instant::now();
        let outer_deadline = now + Duration::from_millis(500);
        let later_deadline = now + Duration::from_secs(5);
        let outer = MovegenDeadlineGuard::new(Some(outer_deadline));
        assert_eq!(
            MovegenDeadlineGuard::current_deadline(),
            Some(outer_deadline)
        );
        {
            let inner = MovegenDeadlineGuard::new(Some(later_deadline));
            assert_eq!(
                MovegenDeadlineGuard::current_deadline(),
                Some(outer_deadline),
                "nested later deadline must not extend outer deadline"
            );
            assert!(!inner.was_interrupted());
        }
        assert_eq!(
            MovegenDeadlineGuard::current_deadline(),
            Some(outer_deadline)
        );

        let earlier_deadline = now + Duration::from_millis(100);
        {
            let _inner = MovegenDeadlineGuard::new(Some(earlier_deadline));
            assert_eq!(
                MovegenDeadlineGuard::current_deadline(),
                Some(earlier_deadline),
                "nested earlier deadline may tighten outer deadline"
            );
        }
        assert_eq!(
            MovegenDeadlineGuard::current_deadline(),
            Some(outer_deadline)
        );
        drop(outer);
        assert_eq!(MovegenDeadlineGuard::current_deadline(), None);

        let outer = MovegenDeadlineGuard::new(Some(Instant::now() - Duration::from_millis(1)));
        assert!(MovegenDeadlineGuard::deadline_expired_current());
        {
            let inner = MovegenDeadlineGuard::new(Some(later_deadline));
            assert!(
                inner.was_interrupted(),
                "expired outer interruption must remain visible inside nested guard"
            );
        }
        assert!(outer.was_interrupted());
    }

    #[test]
    fn boundary_nested_movegen_cache_restores_entries_and_counters() {
        let outer = super::MovegenContextCacheGuard::new(true);
        let mut board = [0; super::CELLS];
        board[112] = 1;
        super::cache_child_context_after_placements(&[0; super::CELLS], &board, &[(7, 7, 0, false)]);
        assert_eq!(outer.stats(), (2, 0));
        {
            let inner = super::MovegenContextCacheGuard::new(false);
            assert_eq!(inner.stats(), (0, 0));
        }
        assert_eq!(outer.stats(), (2, 0));
        {
            let _worker = super::WorkerMovegenCacheScope::enable();
            assert!(super::MOVEGEN_CONTEXT_CACHE.with(|cache| cache.borrow().is_empty()));
        }
        super::cache_child_context_after_placements(&[0; super::CELLS], &board, &[(7, 7, 0, false)]);
        assert_eq!(outer.stats(), (2, 1));
    }

}
