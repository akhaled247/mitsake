use std::collections::BTreeSet;
use std::io::{Cursor, Read};

#[derive(Clone)]
pub struct Trie {
    terminal: Vec<bool>,
    // CSR adjacency: node n owns ranges edge_offsets[n]..edge_offsets[n+1] in
    // the flat edge arrays. This keeps traversal cache-friendly and avoids one
    // heap allocation per trie node.
    edge_offsets: Vec<u32>,
    edges_letter: Vec<u8>,
    edges_child: Vec<u32>,
}

impl Trie {
    pub fn bingo_rack_patterns(&self) -> BTreeSet<[u8; 27]> {
        fn visit(
            trie: &Trie,
            node: u32,
            depth: usize,
            letters: &mut Vec<u8>,
            out: &mut BTreeSet<[u8; 27]>,
        ) {
            if depth == 7 {
                if trie.is_terminal(node) {
                    let mut counts = [0u8; 27];
                    for &letter in letters.iter() {
                        counts[letter as usize] += 1;
                    }
                    out.insert(counts);
                    for &letter in letters.iter() {
                        let i = letter as usize;
                        counts[i] -= 1;
                        counts[26] = 1;
                        out.insert(counts);
                        counts[26] = 0;
                        counts[i] += 1;
                    }
                }
                return;
            }
            let (edge_letters, children) = trie.edges(node);
            for (&letter, &child) in edge_letters.iter().zip(children.iter()) {
                letters.push(letter);
                visit(trie, child, depth + 1, letters, out);
                letters.pop();
            }
        }
        let mut out = BTreeSet::new();
        visit(self, 0, 0, &mut Vec::with_capacity(7), &mut out);
        out
    }

    pub fn from_bytes(data: &[u8]) -> Result<Self, String> {
        let mut cur = Cursor::new(data);
        let mut count_buf = [0u8; 4];
        cur.read_exact(&mut count_buf)
            .map_err(|e| format!("trie header: {e}"))?;
        let n = u32::from_le_bytes(count_buf) as usize;
        if n == 0 {
            return Err("trie has zero nodes".into());
        }
        let mut terminal = Vec::with_capacity(n);
        let mut edge_offsets = Vec::with_capacity(n + 1);
        let mut edges_letter = Vec::new();
        let mut edges_child = Vec::new();
        for _ in 0..n {
            let mut tb = [0u8; 1];
            cur.read_exact(&mut tb)
                .map_err(|e| format!("trie node: {e}"))?;
            terminal.push(tb[0] != 0);
            edge_offsets.push(edges_letter.len() as u32);
            let mut eb = [0u8; 1];
            cur.read_exact(&mut eb)
                .map_err(|e| format!("trie edges: {e}"))?;
            let ec = eb[0] as usize;
            for _ in 0..ec {
                let mut lb = [0u8; 1];
                cur.read_exact(&mut lb)
                    .map_err(|e| format!("trie letter: {e}"))?;
                let mut cb = [0u8; 4];
                cur.read_exact(&mut cb)
                    .map_err(|e| format!("trie child: {e}"))?;
                edges_letter.push(lb[0]);
                edges_child.push(u32::from_le_bytes(cb));
            }
        }
        edge_offsets.push(edges_letter.len() as u32);
        Ok(Trie {
            terminal,
            edge_offsets,
            edges_letter,
            edges_child,
        })
    }

    #[inline]
    pub fn is_terminal(&self, node: u32) -> bool {
        self.terminal[node as usize]
    }

    #[inline]
    pub fn edges(&self, node: u32) -> (&[u8], &[u32]) {
        let i = node as usize;
        let start = self.edge_offsets[i] as usize;
        let end = self.edge_offsets[i + 1] as usize;
        (
            &self.edges_letter[start..end],
            &self.edges_child[start..end],
        )
    }

    #[inline]
    pub fn child(&self, node: u32, letter_idx: u8) -> Option<u32> {
        let (letters, children) = self.edges(node);
        for (pos, &l) in letters.iter().enumerate() {
            if l == letter_idx {
                return Some(children[pos]);
            }
        }
        None
    }

    pub fn cross_letter_mask(&self, prefix: &[u8], suffix: &[u8]) -> u32 {
        const ALL: u32 = (1u32 << 26) - 1;
        if prefix.is_empty() && suffix.is_empty() {
            return ALL;
        }
        let mut node = 0u32;
        for &ch in prefix {
            if ch < b'A' || ch > b'Z' {
                return 0;
            }
            node = match self.child(node, ch - b'A') {
                Some(n) => n,
                None => return 0,
            };
        }
        let length = prefix.len() + suffix.len();
        let mut mask = 0u32;
        for letter_idx in 0..26u8 {
            let child = match self.child(node, letter_idx) {
                Some(n) => n,
                None => continue,
            };
            let mut cursor = child;
            let mut ok = true;
            for &ch in suffix {
                if ch < b'A' || ch > b'Z' {
                    ok = false;
                    break;
                }
                cursor = match self.child(cursor, ch - b'A') {
                    Some(n) => n,
                    None => {
                        ok = false;
                        break;
                    }
                };
            }
            if ok && self.is_terminal(cursor) && length + 1 >= 2 {
                mask |= 1u32 << letter_idx;
            }
        }
        mask
    }

    pub fn contains_word(&self, word: &[u8]) -> bool {
        let mut node = 0u32;
        for &ch in word {
            if ch < b'A' || ch > b'Z' {
                return false;
            }
            let idx = (ch - b'A') as u8;
            node = match self.child(node, idx) {
                Some(n) => n,
                None => return false,
            };
        }
        self.is_terminal(node)
    }
}

#[cfg(test)]
mod tests {
    use super::Trie;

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
    fn seven_letter_words_generate_canonical_racks_with_blank_substitutions() {
        let patterns = trie(&["ABCDEFG", "AAAAAAA"]).bingo_rack_patterns();
        let mut base = [0u8; 27];
        for i in 0..7 {
            base[i] = 1;
        }
        assert!(patterns.contains(&base));
        for i in 0..7 {
            let mut with_blank = base;
            with_blank[i] -= 1;
            with_blank[26] = 1;
            assert!(patterns.contains(&with_blank));
        }
        let mut repeated = [0u8; 27];
        repeated[0] = 7;
        assert!(patterns.contains(&repeated));
        repeated[0] = 6;
        repeated[26] = 1;
        assert!(patterns.contains(&repeated));
    }
}
