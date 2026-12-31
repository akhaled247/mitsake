//! Macondo NWL23.klv2 leave lookup (mirrors ``klv2_reader`` / ``kwg_reader``).

#[cfg(feature = "klv2-lookup-profile")]
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Mutex;

const ARC_MASK: u32 = 0x3fffff;
const IS_END: u32 = 0x400000;
const ACCEPTS: u32 = 0x800000;

struct Klv2State {
    nodes: Vec<u32>,
    word_counts: Vec<u32>,
    leave_values: Vec<f32>,
    dawg_root: usize,
}

static KLV2: Mutex<Option<Klv2State>> = Mutex::new(None);
#[cfg(feature = "klv2-lookup-profile")]
static STACK_LOOKUP_ENABLED: AtomicBool = AtomicBool::new(true);

fn tile(node: u32) -> u32 {
    node >> 24
}

fn arc(node: u32) -> usize {
    (node & ARC_MASK) as usize
}

fn is_end(node: u32) -> bool {
    node & IS_END != 0
}

fn accepts(node: u32) -> bool {
    node & ACCEPTS != 0
}

// Only the DAWG under node zero is a retained-leave table. Mark a run
// checked after all children succeed. The six-tile limit bounds the stack
// even on cyclic input. Sibling order is significant for the parallel array.
fn leave_counts(nodes: &[u32]) -> Result<Vec<u32>, String> {
    use std::collections::HashSet;
    fn visit(
        nodes: &[u32], counts: &mut [u32], checked: &mut HashSet<(usize, u32, u8)>,
        start: usize, minimum: u32, remaining: u8,
    ) -> Result<(), String> {
        if remaining == 0 {
            return Err("KLV2 path too long or cyclic".into());
        }
        if checked.contains(&(start, minimum, remaining)) {
            return Ok(());
        }
        let mut labels = 0u32;
        let mut p = start;
        loop {
            let node = nodes[p];
            let face = tile(node);
            if !(minimum..=26).contains(&face) || labels & (1 << face) != 0 {
                return Err("invalid KLV2 machine letters".into());
            }
            labels |= 1 << face;
            let child = arc(node);
            if child != 0 {
                visit(nodes, counts, checked, child, face, remaining - 1)?;
            }
            if is_end(node) {
                break;
            }
            p += 1;
        }
        // Even ignoring multiplicities, at most sum C(26+k,k), k=1..6.
        let mut total = 0;
        for i in (start..=p).rev() {
            total += u32::from(accepts(nodes[i])) + counts[arc(nodes[i])];
            counts[i] = total;
        }
        checked.insert((start, minimum, remaining));
        Ok(())
    }
    if nodes.len() < 2 || arc(nodes[0]) == 0 || !is_end(nodes[nodes.len() - 1])
        || nodes.iter().any(|&node| arc(node) >= nodes.len())
    {
        return Err("invalid KLV2 graph".into());
    }
    let mut counts = vec![0; nodes.len()];
    visit(nodes, &mut counts, &mut HashSet::new(), arc(nodes[0]), 0, 6)?;
    Ok(counts)
}

fn word_index_of(state: &Klv2State, letters: &[u32]) -> i32 {
    if letters.is_empty() {
        return -1;
    }
    let nodes = &state.nodes;
    let word_counts = &state.word_counts;
    let mut p = state.dawg_root;
    let mut idx: u32 = 0;
    let mut lidx = 0usize;
    while p != 0 {
        idx += word_counts[p];
        while tile(nodes[p]) != letters[lidx] as u32 {
            if is_end(nodes[p]) {
                return -1;
            }
            p += 1;
        }
        idx -= word_counts[p];
        lidx += 1;
        if lidx > letters.len() - 1 {
            if accepts(nodes[p]) {
                return idx as i32;
            }
            return -1;
        }
        if accepts(nodes[p]) {
            idx += 1;
        }
        p = arc(nodes[p]);
    }
    -1
}

fn leave_for_sorted_machine(state: &Klv2State, machine: &[u32]) -> Option<f64> {
    if machine.is_empty() {
        return Some(0.0);
    }
    let idx = word_index_of(state, machine);
    if idx < 0 || idx as usize >= state.leave_values.len() {
        return None;
    }
    Some(state.leave_values[idx as usize] as f64)
}

fn leave_for_letters(state: &Klv2State, letters: &[u8], blanks: &[bool]) -> Option<f64> {
    if letters.len() != blanks.len() {
        return None;
    }
    if letters.len() <= 7 {
        let mut machine = [0u32; 7];
        for (i, &letter_idx) in letters.iter().enumerate() {
            machine[i] = if blanks[i] { 0 } else { letter_idx as u32 + 1 };
        }
        machine[..letters.len()].sort_unstable();
        leave_for_sorted_machine(state, &machine[..letters.len()])
    } else {
        let mut machine: Vec<u32> = letters
            .iter()
            .zip(blanks)
            .map(
                |(&letter_idx, &is_blank)| {
                    if is_blank {
                        0
                    } else {
                        letter_idx as u32 + 1
                    }
                },
            )
            .collect();
        machine.sort_unstable();
        leave_for_sorted_machine(state, &machine)
    }
}

#[cfg(feature = "klv2-lookup-profile")]
fn leave_for_letters_vector(state: &Klv2State, letters: &[u8], blanks: &[bool]) -> Option<f64> {
    if letters.len() != blanks.len() {
        return None;
    }
    let mut mapped: Vec<(u8, u32)> = Vec::new();
    for (i, &letter_idx) in letters.iter().enumerate() {
        if blanks[i] {
            mapped.push((0, 0));
        } else {
            mapped.push((1, letter_idx as u32 + 1));
        }
    }
    mapped.sort_unstable();
    let machine: Vec<u32> = mapped.into_iter().map(|(_, tile)| tile).collect();
    leave_for_sorted_machine(state, &machine)
}

#[cfg(feature = "klv2-lookup-profile")]
pub fn set_stack_lookup_enabled(enabled: bool) {
    STACK_LOOKUP_ENABLED.store(enabled, Ordering::Relaxed);
}

pub fn init_klv2(nodes: Vec<u32>, leave_values: Vec<f32>) -> Result<(), String> {
    let word_counts = leave_counts(&nodes)?;
    let dawg_root = arc(nodes[0]);
    if leave_values.is_empty() || leave_values.len() != word_counts[dawg_root] as usize {
        return Err("KLV2 leave count does not match graph".into());
    }
    if leave_values.iter().any(|value| !value.is_finite()) {
        return Err("KLV2 contains a non-finite value".into());
    }
    let state = Klv2State {
        nodes,
        word_counts,
        leave_values,
        dawg_root,
    };
    let mut guard = KLV2.lock().map_err(|_| "klv2 lock poisoned")?;
    *guard = Some(state);
    Ok(())
}

pub fn clear_klv2() {
    if let Ok(mut guard) = KLV2.lock() {
        *guard = None;
    }
}

pub fn is_loaded() -> bool {
    KLV2.lock().map(|g| g.is_some()).unwrap_or(false)
}

/// Maximum absolute leave in the loaded KLV2 table, or 0 if unloaded/nonfinite.
pub fn leave_abs_bound() -> f64 {
    let Ok(guard) = KLV2.lock() else {
        return 0.0;
    };
    let Some(state) = guard.as_ref() else {
        return 0.0;
    };
    state.leave_values.iter().fold(0.0f64, |max_abs, &value| {
        if value.is_finite() {
            max_abs.max(value.abs() as f64)
        } else {
            max_abs
        }
    })
}

pub fn leave_for_machine_tiles(machine: &[u32]) -> Option<f64> {
    let mut letters: Vec<u8> = Vec::new();
    let mut blanks: Vec<bool> = Vec::new();
    for &tile in machine {
        if tile == 0 {
            letters.push(0);
            blanks.push(true);
        } else if tile >= 1 && tile <= 26 {
            letters.push((tile - 1) as u8);
            blanks.push(false);
        } else {
            return None;
        }
    }
    leave_value_macondo(&letters, &blanks)
}

pub fn leave_value_macondo(letters: &[u8], blanks: &[bool]) -> Option<f64> {
    let guard = KLV2.lock().ok()?;
    let state = guard.as_ref()?;
    #[cfg(feature = "klv2-lookup-profile")]
    if STACK_LOOKUP_ENABLED.load(Ordering::Relaxed) {
        leave_for_letters(state, letters, blanks)
    } else {
        leave_for_letters_vector(state, letters, blanks)
    }
    #[cfg(not(feature = "klv2-lookup-profile"))]
    leave_for_letters(state, letters, blanks)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;
    use std::time::Instant;

    fn state() -> Klv2State {
        Klv2State {
            nodes: vec![2, IS_END, (1 << 24) | ACCEPTS | IS_END],
            word_counts: vec![0, 0, 1],
            leave_values: vec![42.25],
            dawg_root: 2,
        }
    }

    fn allocating_reference(state: &Klv2State, letters: &[u8], blanks: &[bool]) -> Option<f64> {
        if letters.len() != blanks.len() {
            return None;
        }
        let mut mapped: Vec<(u8, u32)> = Vec::new();
        for (i, &letter_idx) in letters.iter().enumerate() {
            if blanks[i] {
                mapped.push((0, 0));
            } else {
                mapped.push((1, letter_idx as u32 + 1));
            }
        }
        mapped.sort_unstable();
        let machine: Vec<u32> = mapped.into_iter().map(|(_, tile)| tile).collect();
        leave_for_sorted_machine(state, &machine)
    }

    fn local_nwl23_state() -> Klv2State {
        let path = std::env::var_os("MITSAKE_NWL23_KLV2_PATH")
            .map(PathBuf::from)
            .unwrap_or_else(|| {
                PathBuf::from(env!("CARGO_MANIFEST_DIR"))
                    .parent()
                    .expect("crate parent")
                    .parent()
                    .expect("repository root")
                    .join(".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2")
            });
        let data = std::fs::read(&path)
            .unwrap_or_else(|error| panic!("cannot read local KLV2 file {path:?}: {error}"));
        let mut offset = 0;
        let kwg_size = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
        offset += 4;
        let mut nodes = Vec::with_capacity(kwg_size);
        for chunk in data[offset..offset + kwg_size * 4].chunks_exact(4) {
            nodes.push(u32::from_le_bytes(chunk.try_into().unwrap()));
        }
        offset += kwg_size * 4;
        let leave_count = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
        offset += 4;
        let leave_values = data[offset..offset + leave_count * 4]
            .chunks_exact(4)
            .map(|chunk| f32::from_le_bytes(chunk.try_into().unwrap()))
            .collect();

        let word_counts = leave_counts(&nodes).unwrap();
        Klv2State {
            dawg_root: arc(nodes[0]),
            nodes,
            word_counts,
            leave_values,
        }
    }

    fn synthetic_rack(rack: &str) -> (Vec<u8>, Vec<bool>) {
        let mut letters = Vec::with_capacity(rack.len());
        let mut blanks = Vec::with_capacity(rack.len());
        for tile in rack.chars() {
            if tile == '?' {
                letters.push(0);
                blanks.push(true);
            } else {
                letters.push((tile as u8) - b'A');
                blanks.push(false);
            }
        }
        (letters, blanks)
    }

    #[test]
    fn stack_lookup_matches_vector_reference_for_rack_lengths_and_blanks() {
        let state = state();
        for len in 0..=10 {
            let letters: Vec<u8> = (0..len).map(|i| (i % 5) as u8).collect();
            let blanks: Vec<bool> = (0..len).map(|i| i % 3 == 0).collect();
            assert_eq!(
                leave_for_letters(&state, &letters, &blanks),
                allocating_reference(&state, &letters, &blanks),
                "rack length {len}"
            );
        }
        assert_eq!(leave_for_letters(&state, &[], &[]), Some(0.0));
        assert_eq!(leave_for_letters(&state, &[0], &[]), None);
    }

    #[test]
    #[ignore = "focused allocation microbenchmark; run explicitly with --ignored --nocapture"]
    fn benchmark_stack_lookup_against_vector_reference() {
        let state = state();
        let letters = [0, 4, 8, 13, 17, 18, 19];
        let blanks = [false, false, true, false, false, false, false];
        let iterations = 500_000;
        let mut allocating_times = Vec::new();
        let mut stack_times = Vec::new();

        for trial in 0..9 {
            let run_allocating = || {
                let start = Instant::now();
                for _ in 0..iterations {
                    std::hint::black_box(allocating_reference(&state, &letters, &blanks));
                }
                start.elapsed()
            };
            let run_stack = || {
                let start = Instant::now();
                for _ in 0..iterations {
                    std::hint::black_box(leave_for_letters(&state, &letters, &blanks));
                }
                start.elapsed()
            };

            if trial % 2 == 0 {
                allocating_times.push(run_allocating());
                stack_times.push(run_stack());
            } else {
                stack_times.push(run_stack());
                allocating_times.push(run_allocating());
            }
        }
        allocating_times.sort_unstable();
        stack_times.sort_unstable();
        let allocating = allocating_times[allocating_times.len() / 2];
        let stack = stack_times[stack_times.len() / 2];
        eprintln!("iterations={iterations} trials=9 allocating={allocating:?} stack={stack:?}");
    }

    #[test]
    #[ignore = "local NWL23 allocation microbenchmark; run explicitly with --ignored --nocapture"]
    fn benchmark_stack_lookup_against_local_nwl23_table() {
        let state = local_nwl23_state();
        let racks: Vec<_> = [
            "AEINRST", "?AEINRS", "HMRRSS?", "QAAEIN?", "EEEEIRS", "BCDFGHI", "?QUAIES", "LNORST?",
        ]
        .into_iter()
        .map(synthetic_rack)
        .collect();
        for (letters, blanks) in &racks {
            assert_eq!(
                leave_for_letters(&state, letters, blanks),
                allocating_reference(&state, letters, blanks)
            );
        }

        let iterations = 50_000;
        let mut allocating_times = Vec::new();
        let mut stack_times = Vec::new();
        for trial in 0..9 {
            let run_allocating = || {
                let start = Instant::now();
                for index in 0..iterations {
                    let (letters, blanks) = &racks[index % racks.len()];
                    std::hint::black_box(allocating_reference(&state, letters, blanks));
                }
                start.elapsed()
            };
            let run_stack = || {
                let start = Instant::now();
                for index in 0..iterations {
                    let (letters, blanks) = &racks[index % racks.len()];
                    std::hint::black_box(leave_for_letters(&state, letters, blanks));
                }
                start.elapsed()
            };
            if trial % 2 == 0 {
                allocating_times.push(run_allocating());
                stack_times.push(run_stack());
            } else {
                stack_times.push(run_stack());
                allocating_times.push(run_allocating());
            }
        }
        allocating_times.sort_unstable();
        stack_times.sort_unstable();
        eprintln!(
            "iterations={iterations} racks={} trials=9 local_nwl23_allocating={:?} local_nwl23_stack={:?}",
            racks.len(),
            allocating_times[allocating_times.len() / 2],
            stack_times[stack_times.len() / 2]
        );
    }
}
