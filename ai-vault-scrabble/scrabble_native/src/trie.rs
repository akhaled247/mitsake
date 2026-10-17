use std::io::{Cursor, Read};

#[derive(Clone)]
pub struct Trie {
    terminal: Vec<bool>,
    edges_letter: Vec<Vec<u8>>,
    edges_child: Vec<Vec<u32>>,
}

impl Trie {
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
        let mut edges_letter = Vec::with_capacity(n);
        let mut edges_child = Vec::with_capacity(n);
        for _ in 0..n {
            let mut tb = [0u8; 1];
            cur.read_exact(&mut tb).map_err(|e| format!("trie node: {e}"))?;
            terminal.push(tb[0] != 0);
            let mut eb = [0u8; 1];
            cur.read_exact(&mut eb).map_err(|e| format!("trie edges: {e}"))?;
            let ec = eb[0] as usize;
            let mut letters = Vec::with_capacity(ec);
            let mut children = Vec::with_capacity(ec);
            for _ in 0..ec {
                let mut lb = [0u8; 1];
                cur.read_exact(&mut lb).map_err(|e| format!("trie letter: {e}"))?;
                let mut cb = [0u8; 4];
                cur.read_exact(&mut cb).map_err(|e| format!("trie child: {e}"))?;
                letters.push(lb[0]);
                children.push(u32::from_le_bytes(cb));
            }
            edges_letter.push(letters);
            edges_child.push(children);
        }
        Ok(Trie {
            terminal,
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
        (&self.edges_letter[i], &self.edges_child[i])
    }

    #[inline]
    pub fn child(&self, node: u32, letter_idx: u8) -> Option<u32> {
        let i = node as usize;
        let letters = &self.edges_letter[i];
        let children = &self.edges_child[i];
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
