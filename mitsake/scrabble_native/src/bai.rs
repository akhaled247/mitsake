//! Independent serial best-arm identification (BAI) helpers.
//!
//! Behavioral sources (GPL-3.0 engines are **not** copied):
//! - Garivier & Kaufmann, “Optimal Best Arm Identification with Fixed
//!   Confidence,” COLT 2016 (arXiv:1602.04589): Chernoff/GLR stopping
//!   `β(N,δ) = ln((ln N + 1)/δ)`. δ here is a configured threshold, not a
//!   guaranteed real-world error rate.
//! - Jourdan, Degenne & Kaufmann, “Dealing with Unknown Variances in Best-Arm
//!   Identification,” ALT 2023 (arXiv:2210.00974): Gaussian GLR with a
//!   variance floor on the **unpaired** statistic only.
//! - You, Qin, Wang & Yang, “Information-Directed Selection for Top-Two
//!   Algorithms,” COLT 2023 (arXiv:2205.12086): top-two challenger plus IDS
//!   allocation between leader and challenger.
//!
//! Macondo v0.14.0 (`38d54a2`, PR #574) and MAGPIE pin
//! `39ac9b1bb0818aa910f2323bdcfbead1b8607223` use this family as the sim
//! allocator (`DefaultBAIMinSamples = 128`). This module reimplements the
//! published statistics for **serial** Mitsake depth-two spread trials only.

pub const ROUND_SIZE: usize = 32;
pub const SAMPLE_MINIMUM: usize = 128;
pub const GK16_DELTA: f64 = 0.01;
pub const MIN_VARIANCE: f64 = 1e-10;
pub const PAIRED_MAX_ORDINALS: usize = 1024;

/// Conservative play-score bound from `score.rs`: at most 15 main-word squares
/// and 7 crosses, face ≤ 10, letter premium ≤ 3, word premium ≤ 3³ on three
/// TWS, plus bingo 50.
pub const MAX_PLAY_SCORE: f64 = 100_000.0;
const MAX_PLIES: f64 = 3.0;
const MAX_TERMINAL_RACK: f64 = 2.0 * 7.0 * 10.0;

#[derive(Clone, Debug)]
pub struct ArmStats {
    pub n: u64,
    pub sum: f64,
    pub sum_sq: f64,
    pub values: Vec<f64>,
}

impl ArmStats {
    pub fn new() -> Self {
        Self {
            n: 0,
            sum: 0.0,
            sum_sq: 0.0,
            values: Vec::new(),
        }
    }

    pub fn mean(&self) -> f64 {
        if self.n == 0 {
            f64::NEG_INFINITY
        } else {
            self.sum / self.n as f64
        }
    }

    pub fn variance(&self) -> f64 {
        if self.n == 0 {
            MIN_VARIANCE
        } else {
            let mean = self.mean();
            (self.sum_sq / self.n as f64 - mean * mean).max(MIN_VARIANCE)
        }
    }

    pub fn push(&mut self, mapped: f64) {
        self.n += 1;
        self.sum += mapped;
        self.sum_sq += mapped * mapped;
        if self.values.len() < PAIRED_MAX_ORDINALS {
            self.values.push(mapped);
        }
    }
}

pub fn heuristic_leave_abs_bound() -> f64 {
    // evaluate.rs TILE_LEAVE abs-max is 3.0 (Q); two blanks * 18; five tiles.
    2.0 * 18.0 + 5.0 * 3.0
}

pub fn spread_abs_bound(leave_abs: f64) -> f64 {
    MAX_PLIES * MAX_PLAY_SCORE + MAX_TERMINAL_RACK + 2.0 * leave_abs
}

/// Affine map into (0, 1) that preserves mean ranking and leaves the Gaussian
/// GLR invariant. Does **not** clip: values outside the proven interval are
/// rejected by the caller.
pub fn map_spread(value: f64, bound: f64) -> Option<f64> {
    if !value.is_finite() || bound <= 0.0 || value.abs() > bound {
        return None;
    }
    Some((value + bound) / (2.0 * bound))
}

pub fn gk16_threshold(total_samples: u64, delta: f64) -> f64 {
    let n = (total_samples as f64).max(1.0);
    ((n.ln() + 1.0) / delta).ln()
}

/// Fill `worlds` through `ordinal` so slot `n` is the unique sampled world for
/// that sample index. Existing slots are never resampled.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum SampleOutcome {
    Complete(f64),
    Incomplete,
    Error,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum FoldResult {
    Folded { spread: f64 },
    StopDeadline,
    StopTrialError,
}

/// Fold a complete in-bound sample into `arm`. Incomplete and error never
/// mutate `ArmStats`. Out-of-bound/nonfinite mapped rewards reject without
/// folding. Stop codes stay distinct: deadline = 3, trial_error = 4.
pub fn apply_sample_outcome(
    arm: &mut ArmStats,
    bound: f64,
    outcome: SampleOutcome,
) -> Result<FoldResult, String> {
    match outcome {
        SampleOutcome::Incomplete => Ok(FoldResult::StopDeadline),
        SampleOutcome::Error => Ok(FoldResult::StopTrialError),
        SampleOutcome::Complete(spread) => {
            let Some(mapped) = map_spread(spread, bound) else {
                return Err(format!(
                    "serial BAI spread {spread} outside proven bound {bound}"
                ));
            };
            arm.push(mapped);
            Ok(FoldResult::Folded { spread })
        }
    }
}

/// After the BAI loop, an elapsed clock must not reclassify a completed GK16
/// stop (1) or trial_error (4) as a deadline, and must not set `cap_hit` for
/// those stops. True deadline (3) still records cap hit.
pub fn apply_post_loop_clock(stop_code: u8, cap_hit: bool, clock_elapsed: bool) -> (u8, bool) {
    if clock_elapsed && stop_code != 1 && stop_code != 4 {
        (3, true)
    } else {
        (stop_code, cap_hit)
    }
}

pub fn fill_through_ordinal<T, E>(
    worlds: &mut Vec<T>,
    ordinal: usize,
    mut sample: impl FnMut() -> Result<T, E>,
) -> Result<(), E> {
    while worlds.len() <= ordinal {
        worlds.push(sample()?);
    }
    Ok(())
}

fn alt_lambda(mu1: f64, var1: f64, w1: f64, mua: f64, vara: f64, wa: f64) -> f64 {
    if w1 == 0.0 {
        return mua;
    }
    if wa == 0.0 || mu1 == mua {
        return mu1;
    }
    let x = wa / w1;
    (vara * mu1 + x * var1 * mua) / (vara + x * var1)
}

fn gaussian_d(mu: f64, var: f64, lambda: f64) -> f64 {
    let diff = mu - lambda;
    0.5 * diff * diff / var.max(MIN_VARIANCE)
}

pub fn unpaired_z(leader: &ArmStats, other: &ArmStats) -> f64 {
    if leader.n == 0 || other.n == 0 {
        return 0.0;
    }
    let w1 = leader.n as f64;
    let wa = other.n as f64;
    let lambda = alt_lambda(
        leader.mean(),
        leader.variance(),
        w1,
        other.mean(),
        other.variance(),
        wa,
    );
    w1 * gaussian_d(leader.mean(), leader.variance(), lambda)
        + wa * gaussian_d(other.mean(), other.variance(), lambda)
}

/// Gaussian GLR on the paired mean difference.
///
/// Prefix means, variances, and covariance use the first
/// `m = min(n_a, n_b, 1024)` common ordinals. The variance of the overall mean
/// difference is `v_a/n_a + v_b/n_b - 2*cov*m/(n_a*n_b)`. The numerator uses
/// full `leader.mean() - other.mean()`. If that variance is not strictly
/// positive or is nonfinite, fall back to [`unpaired_z`]. Never floors a
/// paired variance to manufacture evidence.
pub fn paired_z(leader: &ArmStats, other: &ArmStats) -> f64 {
    if leader.n == 0 || other.n == 0 {
        return unpaired_z(leader, other);
    }
    let n_a = leader.n as f64;
    let n_b = other.n as f64;
    let m = leader
        .values
        .len()
        .min(other.values.len())
        .min(leader.n as usize)
        .min(other.n as usize)
        .min(PAIRED_MAX_ORDINALS);
    if m == 0 {
        return unpaired_z(leader, other);
    }
    let mut sum_a = 0.0;
    let mut sum_b = 0.0;
    let mut sum_sq_a = 0.0;
    let mut sum_sq_b = 0.0;
    let mut cross = 0.0;
    for i in 0..m {
        let a = leader.values[i];
        let b = other.values[i];
        sum_a += a;
        sum_b += b;
        sum_sq_a += a * a;
        sum_sq_b += b * b;
        cross += a * b;
    }
    let mf = m as f64;
    let prefix_mean_a = sum_a / mf;
    let prefix_mean_b = sum_b / mf;
    let v_a = sum_sq_a / mf - prefix_mean_a * prefix_mean_a;
    let v_b = sum_sq_b / mf - prefix_mean_b * prefix_mean_b;
    let cov = cross / mf - prefix_mean_a * prefix_mean_b;
    let variance = v_a / n_a + v_b / n_b - 2.0 * cov * mf / (n_a * n_b);
    if !(variance > 0.0) || !variance.is_finite() {
        return unpaired_z(leader, other);
    }
    let gap = leader.mean() - other.mean();
    if !gap.is_finite() {
        return unpaired_z(leader, other);
    }
    gap * gap / (2.0 * variance)
}

pub fn astar_index(arms: &[ArmStats]) -> usize {
    let mut best = 0usize;
    for (index, arm) in arms.iter().enumerate().skip(1) {
        if arm.n == 0 {
            continue;
        }
        if arms[best].n == 0 || arm.mean() > arms[best].mean() {
            best = index;
        }
    }
    best
}

/// Challenger: arm minimizing Z + ln(n) versus the leader (top-two sequential
/// rule). Ties keep the lower index.
pub fn challenger_index(arms: &[ArmStats], astar: usize) -> usize {
    let mut best: Option<(usize, f64)> = None;
    for (index, arm) in arms.iter().enumerate() {
        if index == astar || arm.n == 0 {
            continue;
        }
        let value = unpaired_z(&arms[astar], arm) + (arm.n as f64).ln().max(0.0);
        match best {
            None => best = Some((index, value)),
            Some((_, current)) if value < current => best = Some((index, value)),
            _ => {}
        }
    }
    best.map(|(index, _)| index).unwrap_or(astar)
}

/// Deterministic IDS share of a round given to the leader. Degenerate equal
/// means allocate the whole round to the challenger.
pub fn ids_astar_share(leader: &ArmStats, challenger: &ArmStats) -> f64 {
    if leader.n == 0 || challenger.n == 0 || std::ptr::eq(leader, challenger) {
        return 0.0;
    }
    let w1 = leader.n as f64;
    let wa = challenger.n as f64;
    let theta = (w1 * leader.mean() + wa * challenger.mean()) / (w1 + wa);
    let num = w1 * gaussian_d(leader.mean(), leader.variance(), theta);
    let den = num + wa * gaussian_d(challenger.mean(), challenger.variance(), theta);
    if den <= 0.0 {
        0.0
    } else {
        (num / den).clamp(0.0, 1.0)
    }
}

pub fn schedule_top_two_round(astar: usize, challenger: usize, share: f64, n: usize) -> Vec<usize> {
    let astar_count = if astar == challenger {
        n
    } else {
        ((share * n as f64).round() as isize).clamp(0, n as isize) as usize
    };
    (0..n)
        .map(|slot| if slot < astar_count { astar } else { challenger })
        .collect()
}

pub fn gk16_stop(arms: &[ArmStats], astar: usize, delta: f64) -> bool {
    if arms.is_empty() {
        return true;
    }
    if arms.iter().any(|arm| arm.n < SAMPLE_MINIMUM as u64) {
        return false;
    }
    let total: u64 = arms.iter().map(|arm| arm.n).sum();
    if total == 0 || arms.len() <= 1 {
        return arms.len() <= 1;
    }
    let threshold = gk16_threshold(total, delta);
    for (index, arm) in arms.iter().enumerate() {
        if index == astar {
            continue;
        }
        if arms[astar].mean() < arm.mean() {
            return false;
        }
        let z = paired_z(&arms[astar], arm);
        if !(z > threshold) {
            return false;
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    fn arm_from(values: &[f64]) -> ArmStats {
        let mut arm = ArmStats::new();
        for value in values {
            arm.push(*value);
        }
        arm
    }

    #[test]
    fn affine_map_preserves_mean_ranking_and_rejects_out_of_bound() {
        let bound = 10.0;
        let a = map_spread(4.0, bound).unwrap();
        let b = map_spread(-1.0, bound).unwrap();
        assert!(a > b);
        assert!(map_spread(10.0, bound).is_some());
        assert!(map_spread(10.01, bound).is_none());
        assert!(map_spread(f64::NAN, bound).is_none());
        assert!(map_spread(f64::INFINITY, bound).is_none());
    }

    #[test]
    fn gk16_threshold_matches_published_log_form() {
        let n = 3072u64;
        let expected = (((n as f64).ln() + 1.0) / GK16_DELTA).ln();
        assert!((gk16_threshold(n, GK16_DELTA) - expected).abs() < 1e-12);
    }

    #[test]
    fn ids_share_is_deterministic_and_degenerate_goes_to_challenger() {
        let mut leader = ArmStats::new();
        let mut other = ArmStats::new();
        for _ in 0..8 {
            leader.push(0.8);
            other.push(0.2);
        }
        let share = ids_astar_share(&leader, &other);
        assert!(share.is_finite());
        assert!(share > 0.0);
        assert_eq!(
            schedule_top_two_round(0, 1, share, ROUND_SIZE),
            schedule_top_two_round(0, 1, share, ROUND_SIZE)
        );
        let mut equal_a = ArmStats::new();
        let mut equal_b = ArmStats::new();
        for _ in 0..4 {
            equal_a.push(0.5);
            equal_b.push(0.5);
        }
        assert_eq!(ids_astar_share(&equal_a, &equal_b), 0.0);
        assert_eq!(schedule_top_two_round(0, 1, 0.0, 4), vec![1, 1, 1, 1]);
    }

    #[test]
    fn paired_z_equal_counts_uses_full_means_and_prefix_moments() {
        let leader = arm_from(&[0.8, 0.7, 0.9]);
        let other = arm_from(&[0.2, 0.3, 0.1]);
        let m = 3.0;
        let n = 3.0;
        let prefix_mean_a = 2.4 / m;
        let prefix_mean_b = 0.6 / m;
        let v_a = (0.64 + 0.49 + 0.81) / m - prefix_mean_a * prefix_mean_a;
        let v_b = (0.04 + 0.09 + 0.01) / m - prefix_mean_b * prefix_mean_b;
        let cov = (0.16 + 0.21 + 0.09) / m - prefix_mean_a * prefix_mean_b;
        let variance = v_a / n + v_b / n - 2.0 * cov * m / (n * n);
        let gap = leader.mean() - other.mean();
        let expected = gap * gap / (2.0 * variance);
        assert!(variance > 0.0);
        assert!((paired_z(&leader, &other) - expected).abs() < 1e-12);
        assert_ne!(paired_z(&leader, &other), unpaired_z(&leader, &other));
    }

    #[test]
    fn paired_z_unequal_counts_uses_full_leader_mean_not_extra_prefix() {
        let mut leader = arm_from(&[0.8, 0.7, 0.9]);
        let other = arm_from(&[0.2, 0.3, 0.1]);
        let z_equal = paired_z(&leader, &other);
        leader.push(0.99);
        leader.push(0.55);
        let m = 3.0;
        let n_a = 5.0;
        let n_b = 3.0;
        let prefix_mean_a = 2.4 / m;
        let prefix_mean_b = 0.6 / m;
        let v_a = (0.64 + 0.49 + 0.81) / m - prefix_mean_a * prefix_mean_a;
        let v_b = (0.04 + 0.09 + 0.01) / m - prefix_mean_b * prefix_mean_b;
        let cov = (0.16 + 0.21 + 0.09) / m - prefix_mean_a * prefix_mean_b;
        let variance = v_a / n_a + v_b / n_b - 2.0 * cov * m / (n_a * n_b);
        let gap = leader.mean() - other.mean();
        let expected = gap * gap / (2.0 * variance);
        assert!(variance > 0.0);
        let z_unequal = paired_z(&leader, &other);
        assert!((z_unequal - expected).abs() < 1e-12);
        assert!((z_unequal - z_equal).abs() > 1e-12);
        assert!((leader.mean() - 2.4 / 3.0).abs() > 1e-12);
    }

    #[test]
    fn paired_z_falls_back_when_covariance_makes_variance_nonpositive() {
        let leader = arm_from(&[0.6, 0.7, 0.8, 0.9]);
        let other = arm_from(&[0.5, 0.6, 0.7, 0.8]);
        let z = paired_z(&leader, &other);
        assert_eq!(z, unpaired_z(&leader, &other));
        assert!(z.is_finite());
        assert!(z > 0.0);
    }

    #[test]
    fn paired_z_falls_back_on_zero_prefix_variance() {
        let leader = arm_from(&[0.9, 0.9, 0.9, 0.9]);
        let other = arm_from(&[0.1, 0.1, 0.1, 0.1]);
        let z = paired_z(&leader, &other);
        assert_eq!(z, unpaired_z(&leader, &other));
        assert!(z > 0.0);
    }

    #[test]
    fn gk16_cannot_stop_before_sample_minimum_even_if_glr_is_large() {
        let mut arms = vec![ArmStats::new(), ArmStats::new()];
        for _ in 0..2 {
            arms[0].push(0.9);
            arms[1].push(0.1);
        }
        assert!(!gk16_stop(&arms, 0, GK16_DELTA));
        for _ in 2..SAMPLE_MINIMUM {
            arms[0].push(0.9);
            arms[1].push(0.1);
        }
        assert_eq!(arms[0].n, SAMPLE_MINIMUM as u64);
        assert!(gk16_stop(&arms, 0, GK16_DELTA));
        assert!(!gk16_stop(&arms, 1, GK16_DELTA));
    }

    #[test]
    fn incomplete_and_error_do_not_fold_and_stay_distinct_from_each_other() {
        let mut arm = ArmStats::new();
        arm.push(0.4);
        let n = arm.n;
        let sum = arm.sum;
        assert_eq!(
            apply_sample_outcome(&mut arm, 10.0, SampleOutcome::Incomplete).unwrap(),
            FoldResult::StopDeadline
        );
        assert_eq!(arm.n, n);
        assert_eq!(arm.sum, sum);
        assert_eq!(
            apply_sample_outcome(&mut arm, 10.0, SampleOutcome::Error).unwrap(),
            FoldResult::StopTrialError
        );
        assert_eq!(arm.n, n);
        assert_eq!(arm.sum, sum);
        assert_ne!(FoldResult::StopDeadline, FoldResult::StopTrialError);
    }

    #[test]
    fn out_of_bound_complete_rejects_without_folding() {
        let mut arm = ArmStats::new();
        assert!(apply_sample_outcome(&mut arm, 10.0, SampleOutcome::Complete(10.01)).is_err());
        assert!(apply_sample_outcome(&mut arm, 10.0, SampleOutcome::Complete(f64::NAN)).is_err());
        assert_eq!(arm.n, 0);
        assert_eq!(
            apply_sample_outcome(&mut arm, 10.0, SampleOutcome::Complete(4.0)).unwrap(),
            FoldResult::Folded { spread: 4.0 }
        );
        assert_eq!(arm.n, 1);
    }

    #[test]
    fn post_loop_clock_does_not_cap_hit_after_gk16_or_trial_error() {
        assert_eq!(apply_post_loop_clock(1, false, true), (1, false));
        assert_eq!(apply_post_loop_clock(4, false, true), (4, false));
        assert_eq!(apply_post_loop_clock(3, false, true), (3, true));
        assert_eq!(apply_post_loop_clock(2, false, true), (3, true));
        assert_eq!(apply_post_loop_clock(2, false, false), (2, false));
        assert_eq!(apply_post_loop_clock(1, true, true), (1, true));
    }

    #[test]
    fn ordinal_worlds_are_identical_at_n_and_not_reused_across_ordinals() {
        let mut worlds = Vec::new();
        let mut draws = 0u64;
        let mut sample = || {
            draws += 1;
            Ok::<u64, ()>(draws)
        };
        fill_through_ordinal(&mut worlds, 0, &mut sample).unwrap();
        fill_through_ordinal(&mut worlds, 1, &mut sample).unwrap();
        fill_through_ordinal(&mut worlds, 0, &mut sample).unwrap();
        fill_through_ordinal(&mut worlds, 1, &mut sample).unwrap();
        assert_eq!(worlds[0], 1);
        assert_eq!(worlds[1], 2);
        assert_ne!(worlds[0], worlds[1]);
        assert_eq!(draws, 2);
        assert_eq!(worlds.len(), 2);
    }
}
