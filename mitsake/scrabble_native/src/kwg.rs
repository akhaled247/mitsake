//! Macondo KWG (Kurnia Word Graph) reader — mirrors ``scrabble_engine/kwg_reader.py``.

pub const ARC_MASK: u32 = 0x3fffff;
pub const IS_END: u32 = 0x400000;
pub const ACCEPTS: u32 = 0x800000;

pub struct Kwg {
    pub nodes: Vec<u32>,
    gaddag_root: usize,
}

/// Experimental in-memory automaton for GADDAGs whose pointers exceed the
/// 22-bit Macondo KWG serialization limit. It is never serialized as a KWG.
pub struct WideKwg {
    pub nodes: Vec<u64>,
    gaddag_root: usize,
}

const WIDE_IS_END: u64 = 1 << 32;
const WIDE_ACCEPTS: u64 = 1 << 33;
const WIDE_TILE_SHIFT: u32 = 40;

#[derive(Default)]
struct BuildNode {
    terminal: bool,
    first_edge: u32,
    last_edge: u32,
}

struct BuildEdge {
    symbol: u8,
    child: u32,
    next: u32,
}

impl WideKwg {
    /// Build a minimized GADDAG automaton from an uppercase word list.
    /// Symbols 0 are the split separator; letters are encoded as A=1..Z=26.
    pub fn from_words(words: &[String]) -> Result<Self, String> {
        use std::collections::HashMap;

        const NONE: u32 = u32::MAX;
        let mut patterns: Vec<Vec<u8>> = Vec::new();
        for word in words {
            let letters: Vec<u8> = word
                .bytes()
                .filter(|b| b.is_ascii_uppercase())
                .map(|b| b - b'A' + 1)
                .collect();
            if letters.len() < 2 || letters.len() > 15 {
                continue;
            }
            for split in 0..letters.len() {
                let mut pattern = Vec::with_capacity(letters.len() + 1);
                pattern.extend(letters[..=split].iter().rev().copied());
                if split + 1 < letters.len() {
                    pattern.push(0);
                    pattern.extend_from_slice(&letters[split + 1..]);
                }
                patterns.push(pattern);
            }
        }
        patterns.sort_unstable();
        patterns.dedup();
        if patterns.is_empty() {
            return Err("GADDAG input has no usable words".into());
        }

        let mut nodes = vec![BuildNode {
            terminal: false,
            first_edge: NONE,
            last_edge: NONE,
        }];
        let mut edges: Vec<BuildEdge> = Vec::new();
        let mut registry: HashMap<(bool, Vec<(u8, u32)>), u32> = HashMap::new();
        let mut previous: Vec<u8> = Vec::new();
        let mut path: Vec<u32> = vec![0];

        for pattern in patterns.iter() {
            let lcp = previous
                .iter()
                .zip(pattern)
                .take_while(|(a, b)| a == b)
                .count();
            for depth in (lcp + 1..=previous.len()).rev() {
                let node_id = path[depth];
                let parent_id = path[depth - 1];
                let mut signature_edges = Vec::new();
                let mut edge_id = nodes[node_id as usize].first_edge;
                while edge_id != NONE {
                    let edge = &edges[edge_id as usize];
                    signature_edges.push((edge.symbol, edge.child));
                    edge_id = edge.next;
                }
                let signature = (nodes[node_id as usize].terminal, signature_edges);
                let canonical = if let Some(&existing) = registry.get(&signature) {
                    existing
                } else {
                    registry.insert(signature, node_id);
                    node_id
                };
                let parent_edge = nodes[parent_id as usize].last_edge;
                if parent_edge == NONE {
                    return Err("GADDAG incremental minimizer lost parent edge".into());
                }
                edges[parent_edge as usize].child = canonical;
            }
            path.truncate(lcp + 1);
            let mut parent = *path.last().unwrap();
            for &symbol in &pattern[lcp..] {
                let child = u32::try_from(nodes.len()).map_err(|_| "too many build nodes")?;
                nodes.push(BuildNode {
                    terminal: false,
                    first_edge: NONE,
                    last_edge: NONE,
                });
                let edge_id = u32::try_from(edges.len()).map_err(|_| "too many build edges")?;
                edges.push(BuildEdge {
                    symbol,
                    child,
                    next: NONE,
                });
                let parent_node = &mut nodes[parent as usize];
                if parent_node.first_edge == NONE {
                    parent_node.first_edge = edge_id;
                } else {
                    edges[parent_node.last_edge as usize].next = edge_id;
                }
                parent_node.last_edge = edge_id;
                parent = child;
                path.push(child);
            }
            nodes[parent as usize].terminal = true;
            previous.clone_from(pattern);
        }

        for depth in (1..=previous.len()).rev() {
            let node_id = path[depth];
            let parent_id = path[depth - 1];
            let mut signature_edges = Vec::new();
            let mut edge_id = nodes[node_id as usize].first_edge;
            while edge_id != NONE {
                let edge = &edges[edge_id as usize];
                signature_edges.push((edge.symbol, edge.child));
                edge_id = edge.next;
            }
            let signature = (nodes[node_id as usize].terminal, signature_edges);
            let canonical = if let Some(&existing) = registry.get(&signature) {
                existing
            } else {
                registry.insert(signature, node_id);
                node_id
            };
            let parent_edge = nodes[parent_id as usize].last_edge;
            if parent_edge == NONE {
                return Err("GADDAG root minimization lost parent edge".into());
            }
            edges[parent_edge as usize].child = canonical;
        }

        let mut offsets = vec![0usize; nodes.len()];
        let mut total = 2usize;
        for (i, node) in nodes.iter().enumerate() {
            let mut count = 0usize;
            let mut edge_id = node.first_edge;
            while edge_id != NONE {
                count += 1;
                edge_id = edges[edge_id as usize].next;
            }
            if count > 0 {
                offsets[i] = total;
                total = total.checked_add(count).ok_or("GADDAG size overflow")?;
            }
        }
        let root_offset = offsets[0];
        let mut packed = vec![0u64; total];
        packed[0] = root_offset as u64;
        packed[1] = (root_offset as u64) | WIDE_IS_END;
        for (node_index, node) in nodes.iter().enumerate() {
            if offsets[node_index] == 0 {
                continue;
            }
            let mut edge_id = node.first_edge;
            let mut slot = offsets[node_index];
            while edge_id != NONE {
                let edge = &edges[edge_id as usize];
                let child = edge.child as usize;
                let arc = offsets[child] as u64;
                let mut value = ((edge.symbol as u64) << WIDE_TILE_SHIFT) | arc;
                if nodes[child].terminal {
                    value |= WIDE_ACCEPTS;
                }
                if edges[edge_id as usize].next == NONE {
                    value |= WIDE_IS_END;
                }
                packed[slot] = value;
                slot += 1;
                edge_id = edge.next;
            }
        }
        WideKwg::from_packed(packed)
    }
}

impl Kwg {
    pub fn from_bytes(data: &[u8]) -> Result<Self, String> {
        if data.len() % 4 != 0 {
            return Err(format!("KWG size {} is not a multiple of 4", data.len()));
        }
        let count = data.len() / 4;
        let mut nodes = Vec::with_capacity(count);
        for chunk in data.chunks_exact(4) {
            nodes.push(u32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]));
        }
        if nodes.len() < 2 {
            return Err("KWG too small".into());
        }
        let max_arc = nodes.iter().map(|n| Self::arc(*n)).max().unwrap_or(0);
        if max_arc >= nodes.len() {
            return Err(format!(
                "KWG arc {max_arc} out of range ({} nodes)",
                nodes.len()
            ));
        }
        if !Self::is_end(*nodes.last().unwrap()) {
            return Err("KWG last node must end its run".into());
        }
        let gaddag_root = Self::arc(nodes[1]);
        Ok(Self { nodes, gaddag_root })
    }

    #[inline]
    pub fn tile(node: u32) -> u32 {
        node >> 24
    }

    #[inline]
    pub fn arc(node: u32) -> usize {
        (node & ARC_MASK) as usize
    }

    #[inline]
    pub fn is_end(node: u32) -> bool {
        node & IS_END != 0
    }

    #[inline]
    pub fn accepts(node: u32) -> bool {
        node & ACCEPTS != 0
    }

    pub fn gaddag_root(&self) -> usize {
        self.gaddag_root
    }

    pub fn dawg_root(&self) -> usize {
        Self::arc(self.nodes[0])
    }

    /// Follow sibling chain from ``node_idx`` for ``machine`` tile (0 = separator).
    pub fn next_node_idx(&self, mut node_idx: usize, machine: u32) -> usize {
        let nodes = &self.nodes;
        loop {
            if node_idx >= nodes.len() {
                return 0;
            }
            let node = nodes[node_idx];
            if Self::tile(node) == machine {
                return Self::arc(node);
            }
            if Self::is_end(node) {
                return 0;
            }
            node_idx += 1;
        }
    }

    /// Iterate sibling arcs at ``node_idx`` (for rack letter trials).
    pub fn for_each_sibling<F>(&self, mut node_idx: usize, mut f: F)
    where
        F: FnMut(u32, usize, bool),
    {
        let nodes = &self.nodes;
        loop {
            if node_idx >= nodes.len() {
                break;
            }
            let node = nodes[node_idx];
            f(Self::tile(node), Self::arc(node), Self::accepts(node));
            if Self::is_end(node) {
                break;
            }
            node_idx += 1;
        }
    }
}

impl WideKwg {
    fn from_packed(nodes: Vec<u64>) -> Result<Self, String> {
        if nodes.len() < 2 {
            return Err("wide GADDAG too small".into());
        }
        let root = nodes[1] as u32 as usize;
        if root >= nodes.len()
            || nodes
                .iter()
                .any(|node| (u64::from(*node as u32) as usize) >= nodes.len())
        {
            return Err("wide GADDAG child pointer out of range".into());
        }
        if nodes.last().copied().unwrap_or_default() & WIDE_IS_END == 0 {
            return Err("wide GADDAG final node must end its sibling run".into());
        }
        Ok(Self {
            nodes,
            gaddag_root: root,
        })
    }

    #[inline]
    pub fn tile(node: u64) -> u64 {
        node >> WIDE_TILE_SHIFT
    }

    #[inline]
    pub fn arc(node: u64) -> usize {
        node as u32 as usize
    }

    #[inline]
    pub fn is_end(node: u64) -> bool {
        node & WIDE_IS_END != 0
    }

    #[inline]
    pub fn accepts(node: u64) -> bool {
        node & WIDE_ACCEPTS != 0
    }

    pub fn gaddag_root(&self) -> usize {
        self.gaddag_root
    }

    pub fn next_node_idx(&self, mut node_idx: usize, machine: u64) -> usize {
        loop {
            if node_idx >= self.nodes.len() {
                return 0;
            }
            let node = self.nodes[node_idx];
            if Self::tile(node) == machine {
                return Self::arc(node);
            }
            if Self::is_end(node) {
                return 0;
            }
            node_idx += 1;
        }
    }
}
