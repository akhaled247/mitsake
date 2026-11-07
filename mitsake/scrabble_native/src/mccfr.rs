//! Small local CFR+ solver used by the EX-241 hidden-rack response search.
//!
//! This is an independent implementation of regret matching+ for a finite
//! two-player zero-sum abstraction. It makes no convergence claim about the
//! abstracted Scrabble decision.

#[derive(Clone, Debug)]
pub struct MccfrPlus {
    root_regret: Vec<f64>,
    root_strategy_sum: Vec<f64>,
    response_regret: Vec<Vec<Vec<f64>>>,
    iterations: u32,
    response_visits: u64,
}

impl MccfrPlus {
    pub fn new(root_actions: usize, response_buckets: usize, max_responses: usize) -> Self {
        Self {
            root_regret: vec![0.0; root_actions],
            root_strategy_sum: vec![0.0; root_actions],
            response_regret: vec![vec![vec![0.0; max_responses]; response_buckets]; root_actions],
            iterations: 0,
            response_visits: 0,
        }
    }

    pub fn strategy(regret: &[f64], actions: usize) -> Vec<f64> {
        if actions == 0 {
            return Vec::new();
        }
        let mut result: Vec<f64> = regret.iter().take(actions).map(|v| v.max(0.0)).collect();
        let total: f64 = result.iter().sum();
        if total > 0.0 {
            for value in &mut result {
                *value /= total;
            }
        } else {
            result.fill(1.0 / actions as f64);
        }
        result
    }

    /// Incorporate one chance-sampled rack. Rows correspond to root actions;
    /// each row carries its rack-band response information set and utilities.
    pub fn update(&mut self, response_bands: &[usize], utilities: &[Vec<f64>]) {
        assert_eq!(response_bands.len(), self.root_regret.len());
        assert_eq!(utilities.len(), self.root_regret.len());
        let root_strategy = Self::strategy(&self.root_regret, self.root_regret.len());
        let mut row_values = vec![0.0; utilities.len()];
        let mut expected = 0.0;
        for (root, row) in utilities.iter().enumerate() {
            let band = response_bands[root];
            let response_strategy = Self::strategy(&self.response_regret[root][band], row.len());
            let value: f64 = response_strategy.iter().zip(row).map(|(p, u)| p * u).sum();
            row_values[root] = value;
            expected += root_strategy[root] * value;
            self.response_visits += row.len() as u64;
        }
        for root in 0..self.root_regret.len() {
            self.root_regret[root] =
                (self.root_regret[root] + row_values[root] - expected).max(0.0);
            self.root_strategy_sum[root] += (self.iterations + 1) as f64 * root_strategy[root];
            let band = response_bands[root];
            let regret = &mut self.response_regret[root][band];
            let row = &utilities[root];
            for action in 0..row.len() {
                regret[action] = (regret[action]
                    + root_strategy[root] * (row_values[root] - row[action]))
                    .max(0.0);
            }
        }
        self.iterations += 1;
    }

    pub fn iterations(&self) -> u32 {
        self.iterations
    }

    pub fn average_root_strategy(&self) -> Vec<f64> {
        let total: f64 = self.root_strategy_sum.iter().sum();
        if total > 0.0 {
            self.root_strategy_sum.iter().map(|v| v / total).collect()
        } else {
            Self::strategy(&self.root_regret, self.root_regret.len())
        }
    }

    pub fn response_visits(&self) -> u64 {
        self.response_visits
    }
}

#[cfg(test)]
mod tests {
    use super::MccfrPlus;

    #[test]
    fn regret_matching_normalizes_and_falls_back_to_uniform() {
        assert_eq!(
            MccfrPlus::strategy(&[0.0, -1.0, 0.0], 3),
            vec![1.0 / 3.0; 3]
        );
        let strategy = MccfrPlus::strategy(&[1.0, 3.0, -2.0], 3);
        assert!((strategy.iter().sum::<f64>() - 1.0).abs() < 1e-12);
        assert_eq!(strategy, vec![0.25, 0.75, 0.0]);
    }

    #[test]
    fn cfr_plus_learns_matching_pennies() {
        let mut solver = MccfrPlus::new(2, 1, 2);
        let utilities = vec![vec![1.0, -1.0], vec![-1.0, 1.0]];
        for _ in 0..20_000 {
            solver.update(&[0, 0], &utilities);
        }
        let strategy = solver.average_root_strategy();
        assert!((strategy[0] - 0.5).abs() < 0.03, "{strategy:?}");
        assert!((strategy[1] - 0.5).abs() < 0.03, "{strategy:?}");
    }

    #[test]
    fn updates_keep_regrets_nonnegative_and_strategy_finite() {
        let mut solver = MccfrPlus::new(3, 4, 5);
        solver.update(
            &[0, 1, 2],
            &[vec![3.0, -1.0], vec![4.0], vec![2.0, 0.0, -3.0]],
        );
        let strategy = solver.average_root_strategy();
        assert!(strategy.iter().all(|p| p.is_finite() && *p >= 0.0));
        assert!((strategy.iter().sum::<f64>() - 1.0).abs() < 1e-12);
    }
}
