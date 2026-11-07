//! Tournament rule helpers (R1-3).

pub const RACK_SIZE: usize = 7;
pub const EXCHANGE_MIN_BAG: usize = 7;
pub const ZERO_TURNS_TO_END: u32 = 6;
pub const TILE_COUNT: usize = 100;
pub const ENDGAME_DOUBLE: &str = "wespa_double";
pub const ENDGAME_TRANSFER: &str = "transfer";

pub const LETTER_VALUES: [i32; 26] = [
    1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3, 1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10,
];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Tile {
    pub letter_idx: u8,
    pub is_blank: bool,
    pub rack_blank: bool,
}

impl Tile {
    pub fn from_token(token: &str) -> Option<Self> {
        if token == "?" {
            return Some(Tile {
                letter_idx: 0,
                is_blank: true,
                rack_blank: true,
            });
        }
        if token.len() != 1 {
            return None;
        }
        let ch = token.chars().next().unwrap();
        if ch.is_ascii_lowercase() {
            let idx = (ch as u8 - b'a') as u8;
            if idx > 25 {
                return None;
            }
            return Some(Tile {
                letter_idx: idx,
                is_blank: true,
                rack_blank: false,
            });
        }
        if ch.is_ascii_uppercase() {
            let idx = (ch as u8 - b'A') as u8;
            return Some(Tile {
                letter_idx: idx,
                is_blank: false,
                rack_blank: false,
            });
        }
        None
    }

    pub fn token(&self) -> String {
        if self.rack_blank {
            return "?".to_string();
        }
        let letter = (b'A' + self.letter_idx) as char;
        if self.is_blank {
            return letter.to_ascii_lowercase().to_string();
        }
        letter.to_string()
    }

    pub fn face_value(&self) -> i32 {
        if self.is_blank {
            0
        } else {
            LETTER_VALUES[self.letter_idx as usize]
        }
    }

    pub fn to_board_cell(&self) -> u8 {
        let idx = self.letter_idx + 1;
        if self.is_blank {
            idx | 0x80
        } else {
            idx
        }
    }
}

pub fn rack_value(rack: &[Tile]) -> i32 {
    rack.iter().map(|t| t.face_value()).sum()
}
