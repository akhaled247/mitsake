//! Macondo NWL23.klv2 leave lookup (mirrors ``klv2_reader`` / ``kwg_reader``).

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

fn count_words_at(word_counts: &mut [u32], nodes: &[u32], p: usize) -> u32 {
    if word_counts[p] == 0xffff_ffff {
        return 0;
    }
    if word_counts[p] != 0 {
        return word_counts[p];
    }
    word_counts[p] = 0xffff_ffff;
    let node = nodes[p];
    let mut total = if accepts(node) { 1u32 } else { 0 };
    let a = arc(node);
    if a != 0 {
        total += count_words_at(word_counts, nodes, a);
    }
    if !is_end(node) {
        total += count_words_at(word_counts, nodes, p + 1);
    }
    word_counts[p] = total;
    total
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

fn machine_letters_sorted(letters: &[u8], blanks: &[bool]) -> Vec<u32> {
    let mut mapped: Vec<(u8, u32)> = Vec::new();
    for (i, &letter_idx) in letters.iter().enumerate() {
        if blanks[i] {
            mapped.push((0, 0));
        } else {
            mapped.push((1, letter_idx as u32 + 1));
        }
    }
    mapped.sort_unstable();
    mapped.into_iter().map(|(_, t)| t).collect()
}

pub fn init_klv2(nodes: Vec<u32>, leave_values: Vec<f32>) -> Result<(), String> {
    if nodes.len() < 2 {
        return Err("KWG too small".into());
    }
    let dawg_root = arc(nodes[0]);
    let mut word_counts = vec![0u32; nodes.len()];
    for p in (0..nodes.len()).rev() {
        count_words_at(&mut word_counts, &nodes, p);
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
            return Some(0.0);
        }
    }
    leave_value_macondo(&letters, &blanks)
}

pub fn leave_value_macondo(letters: &[u8], blanks: &[bool]) -> Option<f64> {
    let guard = KLV2.lock().ok()?;
    let state = guard.as_ref()?;
    let machine = machine_letters_sorted(letters, blanks);
    let idx = word_index_of(state, &machine);
    if idx < 0 {
        return Some(0.0);
    }
    let idx = idx as usize;
    if idx >= state.leave_values.len() {
        return Some(0.0);
    }
    Some(state.leave_values[idx] as f64)
}
