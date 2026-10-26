//! Cross-language parity tests (Python oracle vs Rust) — expanded in R1-2+.

#[cfg(test)]
mod tests {
    #[test]
    fn workspace_smoke() {
        assert_eq!(2 + 2, 4);
    }
}
