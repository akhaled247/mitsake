use std::env;
use std::hint::spin_loop;
use std::time::{Duration, Instant};

fn main() {
    let millis = env::args()
        .nth(1)
        .and_then(|arg| arg.parse::<u64>().ok())
        .expect("expected a nonnegative duration in milliseconds");
    let deadline = Instant::now() + Duration::from_millis(millis);
    while Instant::now() < deadline {
        spin_loop();
    }
}
