//! Availability-aware action statistics for the EX-242 information-set MCTS.
//!
//! The traversal and game model live in search.rs; this module contains the
//! subset-armed bandit score used when a response is legal only in some racks.

#[derive(Clone, Copy, Debug, Default)]
pub struct ActionStats {
    pub visits: u32,
    pub availability: u32,
    pub reward_sum: f64,
}

pub fn mark_available(stats: &mut [ActionStats], legal: &[bool]) {
    for (entry, &is_legal) in stats.iter_mut().zip(legal) {
        if is_legal {
            entry.availability = entry.availability.saturating_add(1);
        }
    }
}

impl ActionStats {
    pub fn mean(self) -> f64 {
        if self.visits == 0 {
            0.0
        } else {
            self.reward_sum / self.visits as f64
        }
    }
}

/// UCB1 for a subset-armed information-set node. The logarithm uses the
/// number of determinizations in which this action was available.
pub fn ucb_score(stats: ActionStats, exploration: f64) -> f64 {
    if stats.visits == 0 || stats.availability == 0 {
        return f64::INFINITY;
    }
    let parent = stats.availability.max(1) as f64;
    let visits = stats.visits as f64;
    stats.mean() + exploration * (parent.ln() / visits).sqrt()
}

#[cfg(test)]
mod tests {
    use super::{mark_available, ucb_score, ActionStats};

    #[test]
    fn unseen_legal_action_is_explored_but_illegal_worlds_do_not_add_availability() {
        let unseen = ActionStats {
            visits: 0,
            availability: 3,
            reward_sum: 0.0,
        };
        assert!(ucb_score(unseen, 0.7).is_infinite());
        let common = ActionStats {
            visits: 30,
            availability: 30,
            reward_sum: 6.0,
        };
        let rare = ActionStats {
            visits: 3,
            availability: 3,
            reward_sum: 0.6,
        };
        let rare_score = ucb_score(rare, 0.7);
        let common_score = ucb_score(common, 0.7);
        let incorrect_rare_score = rare.mean() + 0.7 * (30.0f64.ln() / rare.visits as f64).sqrt();
        assert!(rare_score < incorrect_rare_score);
        assert!(rare_score > common_score);
        let mut availability = vec![ActionStats::default(); 3];
        mark_available(&mut availability, &[true, false, true]);
        assert_eq!(
            availability
                .iter()
                .map(|a| a.availability)
                .collect::<Vec<_>>(),
            vec![1, 0, 1]
        );
    }

    #[test]
    fn value_and_count_are_finite_for_visited_actions() {
        let score = ucb_score(
            ActionStats {
                visits: 4,
                availability: 10,
                reward_sum: 2.0,
            },
            0.7,
        );
        assert!(score.is_finite());
        assert!(score > 0.5);
    }
}
