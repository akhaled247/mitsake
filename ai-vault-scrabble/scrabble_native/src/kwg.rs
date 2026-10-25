//! Macondo KWG (Kurnia Word Graph) reader — mirrors ``scrabble_engine/kwg_reader.py``.

pub const ARC_MASK: u32 = 0x3fffff;
pub const IS_END: u32 = 0x400000;
pub const ACCEPTS: u32 = 0x800000;

pub struct Kwg {
    pub nodes: Vec<u32>,
    gaddag_root: usize,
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
            f(
                Self::tile(node),
                Self::arc(node),
                Self::accepts(node),
            );
            if Self::is_end(node) {
                break;
            }
            node_idx += 1;
        }
    }
}
