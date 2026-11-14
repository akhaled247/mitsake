//! GADDAG move generation (Gordon algorithm) using Macondo KWG.

use crate::board::{
    board_empty, cell_letter, coord, cross_mask_index, BLANK_RACK_IDX, BOARD_SIZE, CELLS, CENTER,
};
use crate::kwg::{Kwg, WideKwg};
use crate::movegen::{AllPlaysResult, BestPlayResult};
use crate::score::{beats_incumbent, placement_scored_play, ScoredPlacement};
use crate::trie::Trie;
use std::collections::HashSet;

const TRIVIAL_CROSS_MASK: u32 = (1u32 << 26) - 1;

type StripCell = Option<(u8, bool)>;

trait GaddagAutomaton {
    type Node: Copy;
    fn node(&self, index: usize) -> Self::Node;
    fn node_count(&self) -> usize;
    fn tile(node: Self::Node) -> u64;
    fn arc(node: Self::Node) -> usize;
    fn is_end(node: Self::Node) -> bool;
    fn accepts(node: Self::Node) -> bool;
    fn root(&self) -> usize;
    fn next(&self, node_idx: usize, machine: u64) -> usize;
}

impl GaddagAutomaton for WideKwg {
    type Node = u64;
    fn node(&self, index: usize) -> u64 {
        self.nodes[index]
    }
    fn node_count(&self) -> usize {
        self.nodes.len()
    }
    fn tile(node: u64) -> u64 {
        WideKwg::tile(node)
    }
    fn arc(node: u64) -> usize {
        WideKwg::arc(node)
    }
    fn is_end(node: u64) -> bool {
        WideKwg::is_end(node)
    }
    fn accepts(node: u64) -> bool {
        WideKwg::accepts(node)
    }
    fn root(&self) -> usize {
        self.gaddag_root()
    }
    fn next(&self, node_idx: usize, machine: u64) -> usize {
        self.next_node_idx(node_idx, machine)
    }
}

impl GaddagAutomaton for Kwg {
    type Node = u32;
    fn node(&self, index: usize) -> u32 {
        self.nodes[index]
    }
    fn node_count(&self) -> usize {
        self.nodes.len()
    }
    fn tile(node: u32) -> u64 {
        u64::from(Kwg::tile(node))
    }
    fn arc(node: u32) -> usize {
        Kwg::arc(node)
    }
    fn is_end(node: u32) -> bool {
        Kwg::is_end(node)
    }
    fn accepts(node: u32) -> bool {
        Kwg::accepts(node)
    }
    fn root(&self) -> usize {
        self.gaddag_root()
    }
    fn next(&self, node_idx: usize, machine: u64) -> usize {
        u32::try_from(machine).map_or(0, |machine| self.next_node_idx(node_idx, machine))
    }
}

struct GordonCtx<'a, K: GaddagAutomaton> {
    board: &'a [u8; CELLS],
    kwg: &'a K,
    trie: &'a Trie,
    cross_masks: &'a [u32],
    horizontal: bool,
    fixed: usize,
    cur_anchor_col: usize,
    last_anchor_col: usize,
    strip: [StripCell; BOARD_SIZE],
    seen: &'a mut HashSet<Vec<(usize, usize, u8, bool)>>,
    plays: &'a mut Vec<ScoredPlacement>,
    best: &'a mut Option<ScoredPlacement>,
    count: &'a mut i32,
    best_only: bool,
    tiles_played: i32,
}

fn gordon_anchors(board: &[u8; CELLS]) -> ([bool; CELLS], [bool; CELLS]) {
    let mut h = [false; CELLS];
    let mut v = [false; CELLS];
    if board_empty(board) {
        let center = CENTER * BOARD_SIZE + CENTER;
        h[center] = true;
        v[center] = true;
        return (h, v);
    }
    for row in 0..BOARD_SIZE {
        for col in 0..BOARD_SIZE {
            let pos = row * BOARD_SIZE + col;
            let tile_here = board[pos] != 0;
            let tile_above = row > 0 && board[(row - 1) * BOARD_SIZE + col] != 0;
            let tile_below = row + 1 < BOARD_SIZE && board[(row + 1) * BOARD_SIZE + col] != 0;
            let tile_left = col > 0 && board[row * BOARD_SIZE + (col - 1)] != 0;
            let tile_right = col + 1 < BOARD_SIZE && board[row * BOARD_SIZE + (col + 1)] != 0;
            if tile_here {
                if !tile_right {
                    h[pos] = true;
                }
                if !tile_below {
                    v[pos] = true;
                }
            } else if !tile_left && !tile_right && (tile_above || tile_below) {
                h[pos] = true;
            } else if !tile_above && !tile_below && (tile_left || tile_right) {
                v[pos] = true;
            }
        }
    }
    (h, v)
}

fn cell_at(board: &[u8; CELLS], fixed: usize, index: usize, horizontal: bool) -> u8 {
    let (row, col) = coord(fixed, index, horizontal);
    board[row * BOARD_SIZE + col]
}

fn cross_mask_at<K: GaddagAutomaton>(ctx: &GordonCtx<'_, K>, index: usize) -> u32 {
    let (row, col) = coord(ctx.fixed, index, ctx.horizontal);
    let idx = cross_mask_index(row, col, ctx.horizontal);
    ctx.cross_masks.get(idx).copied().unwrap_or(0)
}

fn record_play<K: GaddagAutomaton>(
    ctx: &mut GordonCtx<'_, K>,
    leftstrip: usize,
    rightstrip: usize,
    unique_play: bool,
) {
    if ctx.tiles_played <= 0 {
        return;
    }
    if !(unique_play || ctx.tiles_played > 1) {
        return;
    }
    if rightstrip < leftstrip + 1 {
        return;
    }
    let mut placed = Vec::new();
    for idx in leftstrip..=rightstrip {
        if let Some((letter_idx, is_blank)) = ctx.strip[idx] {
            let (row, col) = coord(ctx.fixed, idx, ctx.horizontal);
            placed.push((row, col, letter_idx, is_blank));
        }
    }
    if placed.is_empty() {
        return;
    }
    if let Some(scored) = placement_scored_play(ctx.board, &placed, ctx.horizontal, ctx.trie) {
        let mut key = placed.clone();
        key.sort_by(|a, b| (a.0, a.1, a.2, a.3).cmp(&(b.0, b.1, b.2, b.3)));
        if ctx.seen.insert(key) {
            *ctx.count += 1;
            if ctx.best_only {
                if ctx
                    .best
                    .as_ref()
                    .is_none_or(|incumbent| beats_incumbent(&scored, incumbent))
                {
                    *ctx.best = Some(scored);
                }
            } else {
                ctx.plays.push(scored);
            }
        }
    }
}

fn go_on<K: GaddagAutomaton>(
    ctx: &mut GordonCtx<'_, K>,
    cur_col: usize,
    letter_idx: u8,
    is_blank: bool,
    rack: &mut [i32; 27],
    new_node_idx: usize,
    accepts: bool,
    leftstrip: usize,
    rightstrip: usize,
    unique_play: bool,
) {
    let cur_sq_letter = cell_at(ctx.board, ctx.fixed, cur_col, ctx.horizontal);
    if cur_col <= ctx.cur_anchor_col {
        if cur_sq_letter != 0 {
            ctx.strip[cur_col] = None;
        } else {
            ctx.strip[cur_col] = Some((letter_idx, is_blank));
            if !ctx.horizontal && cross_mask_at(ctx, cur_col) == TRIVIAL_CROSS_MASK {
                // unique play through empty cross (vertical gen path uses transposed logic)
            }
        }
        let leftstrip = cur_col;

        let no_letter_directly_left =
            cur_col == 0 || cell_at(ctx.board, ctx.fixed, cur_col - 1, ctx.horizontal) == 0;

        if accepts && no_letter_directly_left {
            record_play(ctx, leftstrip, rightstrip, unique_play);
        }
        if new_node_idx == 0 {
            return;
        }
        if cur_col > 0 && cur_col - 1 != ctx.last_anchor_col {
            recursive_gen(
                ctx,
                cur_col - 1,
                rack,
                new_node_idx,
                leftstrip,
                rightstrip,
                unique_play,
            );
        }
        let separation = ctx.kwg.next(new_node_idx, 0);
        if separation != 0 && no_letter_directly_left && ctx.cur_anchor_col < BOARD_SIZE - 1 {
            recursive_gen(
                ctx,
                ctx.cur_anchor_col + 1,
                rack,
                separation,
                leftstrip,
                rightstrip,
                unique_play,
            );
        }
    } else {
        if cur_sq_letter != 0 {
            ctx.strip[cur_col] = None;
        } else {
            ctx.strip[cur_col] = Some((letter_idx, is_blank));
        }
        let rightstrip = cur_col;

        let no_letter_directly_right = cur_col == BOARD_SIZE - 1
            || cell_at(ctx.board, ctx.fixed, cur_col + 1, ctx.horizontal) == 0;

        if accepts && no_letter_directly_right {
            record_play(ctx, leftstrip, rightstrip, unique_play);
        }
        if new_node_idx != 0 && cur_col < BOARD_SIZE - 1 {
            recursive_gen(
                ctx,
                cur_col + 1,
                rack,
                new_node_idx,
                leftstrip,
                rightstrip,
                unique_play,
            );
        }
    }
}

fn recursive_gen<K: GaddagAutomaton>(
    ctx: &mut GordonCtx<'_, K>,
    col: usize,
    rack: &mut [i32; 27],
    node_idx: usize,
    leftstrip: usize,
    rightstrip: usize,
    unique_play: bool,
) {
    let cell = cell_at(ctx.board, ctx.fixed, col, ctx.horizontal);
    let cross_set = cross_mask_at(ctx, col);

    if cell != 0 {
        let (letter_idx, _blank_on_board) = match cell_letter(cell) {
            Some(v) => v,
            None => return,
        };
        let machine = (letter_idx + 1) as u64;
        let nn_idx = ctx.kwg.next(node_idx, machine);
        let mut accepts = false;
        let mut i = node_idx;
        loop {
            if i >= ctx.kwg.node_count() {
                break;
            }
            let node = ctx.kwg.node(i);
            if K::tile(node) == machine {
                accepts = K::accepts(node);
                break;
            }
            if K::is_end(node) {
                break;
            }
            i += 1;
        }
        go_on(
            ctx,
            col,
            letter_idx,
            false,
            rack,
            nn_idx,
            accepts,
            leftstrip,
            rightstrip,
            unique_play,
        );
        return;
    }

    if rack.iter().sum::<i32>() == 0 {
        return;
    }

    let empty_adjacent = cross_set == TRIVIAL_CROSS_MASK;
    let n_blank = rack[BLANK_RACK_IDX];

    let mut i = node_idx;
    loop {
        if i >= ctx.kwg.node_count() {
            break;
        }
        let node = ctx.kwg.node(i);
        let tile = K::tile(node);
        if tile != 0 {
            let letter_idx = (tile - 1) as usize;
            if letter_idx < 26 && (cross_set & (1u32 << letter_idx)) != 0 {
                let arc = K::arc(node);
                let accepts = K::accepts(node);
                let on_rack = rack[letter_idx];
                if on_rack > 0 {
                    rack[letter_idx] = on_rack - 1;
                    ctx.tiles_played += 1;
                    let mut uplay = unique_play;
                    if !ctx.horizontal && empty_adjacent {
                        uplay = true;
                    }
                    go_on(
                        ctx,
                        col,
                        letter_idx as u8,
                        false,
                        rack,
                        arc,
                        accepts,
                        leftstrip,
                        rightstrip,
                        uplay,
                    );
                    ctx.tiles_played -= 1;
                    rack[letter_idx] = on_rack;
                }
                if n_blank > 0 {
                    rack[BLANK_RACK_IDX] = n_blank - 1;
                    ctx.tiles_played += 1;
                    let mut uplay = unique_play;
                    if !ctx.horizontal && empty_adjacent {
                        uplay = true;
                    }
                    go_on(
                        ctx,
                        col,
                        letter_idx as u8,
                        true,
                        rack,
                        arc,
                        accepts,
                        leftstrip,
                        rightstrip,
                        uplay,
                    );
                    ctx.tiles_played -= 1;
                    rack[BLANK_RACK_IDX] = n_blank;
                }
            }
        }
        if K::is_end(node) {
            break;
        }
        i += 1;
    }
}

fn gen_for_anchor<K: GaddagAutomaton>(ctx: &mut GordonCtx<'_, K>, rack: &mut [i32; 27]) {
    let col = ctx.cur_anchor_col;
    // Single-tile plays can be found in either orientation when the
    // perpendicular word is constrained by existing tiles. Deduplication in
    // `record_play` makes allowing both traversals safe and avoids dropping
    // cross-word-only plays.
    let unique_play = true;
    recursive_gen(ctx, col, rack, ctx.kwg.root(), col, col, unique_play);
}

fn gen_by_orientation<K: GaddagAutomaton>(
    board: &[u8; CELLS],
    kwg: &K,
    trie: &Trie,
    cross_masks: &[u32],
    rack: &mut [i32; 27],
    horizontal: bool,
    anchors: &[bool; CELLS],
    plays: &mut Vec<ScoredPlacement>,
    best: &mut Option<ScoredPlacement>,
    count: &mut i32,
    best_only: bool,
    seen: &mut HashSet<Vec<(usize, usize, u8, bool)>>,
) {
    for fixed in 0..BOARD_SIZE {
        let mut last_anchor_col = 100usize;
        for index in 0..BOARD_SIZE {
            let (row, col) = coord(fixed, index, horizontal);
            let pos = row * BOARD_SIZE + col;
            if !anchors[pos] {
                continue;
            }
            let mut ctx = GordonCtx {
                board,
                kwg,
                trie,
                cross_masks,
                horizontal,
                fixed,
                cur_anchor_col: index,
                last_anchor_col,
                strip: [None; BOARD_SIZE],
                seen: &mut *seen,
                plays: &mut *plays,
                best: &mut *best,
                count: &mut *count,
                best_only,
                tiles_played: 0,
            };
            gen_for_anchor(&mut ctx, rack);
            last_anchor_col = index;
        }
    }
}

fn generate_plays_all<K: GaddagAutomaton>(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    kwg: &K,
    trie: &Trie,
) -> AllPlaysResult {
    let (h_anchors, v_anchors) = gordon_anchors(board);
    let mut rack = *rack_counts;
    let mut seen = HashSet::new();
    let mut plays = Vec::new();
    let mut best = None;
    let mut count = 0;
    gen_by_orientation(
        board,
        kwg,
        trie,
        cross_masks,
        &mut rack,
        true,
        &h_anchors,
        &mut plays,
        &mut best,
        &mut count,
        false,
        &mut seen,
    );
    gen_by_orientation(
        board,
        kwg,
        trie,
        cross_masks,
        &mut rack,
        false,
        &v_anchors,
        &mut plays,
        &mut best,
        &mut count,
        false,
        &mut seen,
    );
    AllPlaysResult { plays }
}

pub fn generate_plays_all_wide_gaddag(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    kwg: &WideKwg,
    trie: &Trie,
) -> AllPlaysResult {
    generate_plays_all(board, rack_counts, cross_masks, kwg, trie)
}

pub fn generate_plays_best_wide_gaddag(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    kwg: &WideKwg,
    trie: &Trie,
) -> BestPlayResult {
    let (h_anchors, v_anchors) = gordon_anchors(board);
    let mut rack = *rack_counts;
    let mut seen = HashSet::new();
    let mut plays = Vec::new();
    let mut best = None;
    let mut count = 0;
    gen_by_orientation(
        board,
        kwg,
        trie,
        cross_masks,
        &mut rack,
        true,
        &h_anchors,
        &mut plays,
        &mut best,
        &mut count,
        true,
        &mut seen,
    );
    gen_by_orientation(
        board,
        kwg,
        trie,
        cross_masks,
        &mut rack,
        false,
        &v_anchors,
        &mut plays,
        &mut best,
        &mut count,
        true,
        &mut seen,
    );
    BestPlayResult { best, count }
}

pub fn generate_plays_all_kwg(
    board: &[u8; CELLS],
    rack_counts: &[i32; 27],
    cross_masks: &[u32],
    kwg: &Kwg,
    trie: &Trie,
) -> AllPlaysResult {
    generate_plays_all(board, rack_counts, cross_masks, kwg, trie)
}
