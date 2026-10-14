/** Interactive hero board. Classes live in index.html so Tailwind can see them. */

const POINTS = {
  A: 1, B: 3, C: 3, D: 2, E: 1, F: 4, G: 2, H: 4, I: 1, J: 8, K: 5, L: 1, M: 3,
  N: 1, O: 1, P: 3, Q: 10, R: 1, S: 1, T: 1, U: 1, V: 4, W: 4, X: 8, Y: 4, Z: 10,
};

/** Center 9×9 of a standard board, rows 4–12. */
const PATTERN = [
  "D...2...D",
  ".D.....D.",
  "..3...3..",
  "..2.2...2",
  "2...D...2",
  "..2.2...2",
  "..3...3..",
  ".D.....D.",
  "D...2...D",
];

const WORD = "MITSAKE";
const WORD_ROW = 4;
const WORD_COL = 1;

const DEFINITIONS = {
  mitsake: {
    word: "mitsake",
    pos: "noun",
    text: "A counted win with one letter you would not put in a dictionary. The score is correct. The spelling is the point.",
  },
  loose: {
    word: "loose tile",
    pos: "noun",
    text: "A letter you set down yourself. It is not a word yet. On the real board, mitsake would already know the score.",
  },
};

const boardEl = document.getElementById("mock-board");
const colEl = document.getElementById("mock-cols");
const rowEl = document.getElementById("mock-rows");
const rackEl = document.getElementById("mock-rack");
const defWord = document.getElementById("def-word");
const defPos = document.getElementById("def-pos");
const defText = document.getElementById("def-text");
const liftBtn = document.getElementById("lift-tiles");
const cellTemplate = document.getElementById("cell-template");
const rackTemplate = document.getElementById("rack-template");

/** @type {Map<string, {letter: string, fixed: boolean}>} */
const placed = new Map();
/** @type {{id: number, letter: string}[]} */
let rack = "ROUND".split("").map((letter, id) => ({ id, letter }));
let selectedId = null;
let nextId = rack.length;

function key(row, col) {
  return `${row},${col}`;
}

function showDefinition(entry) {
  defWord.textContent = entry.word;
  defPos.textContent = entry.pos;
  defText.textContent = entry.text;
}

function paintCell(button, row, col) {
  const tile = placed.get(key(row, col));
  const face = button.querySelector(".tile-face");
  const label = button.querySelector(".prem-label");
  button.classList.toggle("is-hot", selectedId !== null && !tile);
  if (!tile) {
    face.classList.add("hidden");
    face.classList.remove("is-on", "tile-in");
    label.classList.remove("hidden");
    button.setAttribute("aria-label", `Empty square, row ${row + 1}, column ${col + 1}`);
    return;
  }
  label.classList.add("hidden");
  face.classList.remove("hidden");
  face.classList.add("is-on");
  face.querySelector(".face-letter").textContent = tile.letter;
  face.querySelector(".face-pts").textContent = String(POINTS[tile.letter] ?? 0);
  button.setAttribute("aria-label", `${tile.letter}, ${POINTS[tile.letter] ?? 0} points`);
}

function renderBoard() {
  boardEl.replaceChildren();
  PATTERN.forEach((line, row) => {
    line.split("").forEach((code, col) => {
      const button = cellTemplate.content.firstElementChild.cloneNode(true);
      button.dataset.prem = code;
      button.dataset.row = String(row);
      button.dataset.col = String(col);
      const label = button.querySelector(".prem-label");
      label.textContent = { 2: "DL", 3: "TL", D: "DW", T: "TW" }[code] || "";
      paintCell(button, row, col);
      button.addEventListener("click", () => onCell(row, col));
      boardEl.appendChild(button);
    });
  });
}

function renderRack() {
  rackEl.replaceChildren();
  rack.forEach((tile) => {
    const button = rackTemplate.content.firstElementChild.cloneNode(true);
    button.querySelector(".face-letter").textContent = tile.letter;
    button.querySelector(".face-pts").textContent = String(POINTS[tile.letter]);
    button.classList.toggle("is-selected", tile.id === selectedId);
    button.setAttribute("aria-pressed", tile.id === selectedId ? "true" : "false");
    button.setAttribute("aria-label", `Rack tile ${tile.letter}`);
    button.addEventListener("click", () => {
      selectedId = selectedId === tile.id ? null : tile.id;
      renderBoard();
      renderRack();
    });
    rackEl.appendChild(button);
  });
  if (rack.length === 0) {
    const empty = document.createElement("p");
    empty.className = "font-sans text-sm text-burgundy/70";
    empty.textContent = "Rack clear. Lift the loose tiles to deal them again.";
    rackEl.appendChild(empty);
  }
}

function onCell(row, col) {
  const here = key(row, col);
  const existing = placed.get(here);
  if (existing) {
    if (!existing.fixed) {
      rack.push({ id: nextId, letter: existing.letter });
      nextId += 1;
      placed.delete(here);
      showDefinition(DEFINITIONS.loose);
    } else {
      showDefinition(DEFINITIONS.mitsake);
    }
    renderBoard();
    renderRack();
    return;
  }
  if (selectedId === null) {
    showDefinition(DEFINITIONS.mitsake);
    return;
  }
  const index = rack.findIndex((tile) => tile.id === selectedId);
  if (index < 0) return;
  const [tile] = rack.splice(index, 1);
  placed.set(here, { letter: tile.letter, fixed: false });
  selectedId = null;
  showDefinition(DEFINITIONS.loose);
  renderBoard();
  renderRack();
  const face = boardEl.querySelector(`[data-row="${row}"][data-col="${col}"] .tile-face`);
  if (face) face.classList.add("tile-in");
}

function liftLoose() {
  for (const [spot, tile] of placed) {
    if (tile.fixed) continue;
    rack.push({ id: nextId, letter: tile.letter });
    nextId += 1;
    placed.delete(spot);
  }
  selectedId = null;
  showDefinition(DEFINITIONS.mitsake);
  renderBoard();
  renderRack();
}

WORD.split("").forEach((letter, index) => {
  placed.set(key(WORD_ROW, WORD_COL + index), { letter, fixed: true });
});

function paintDemoCoords() {
  colEl.replaceChildren();
  rowEl.replaceChildren();
  for (let index = 0; index < 9; index += 1) {
    const letter = document.createElement("span");
    letter.textContent = String.fromCharCode(65 + index);
    colEl.appendChild(letter);
    const number = document.createElement("span");
    number.textContent = String(index + 1);
    rowEl.appendChild(number);
  }
}

paintDemoCoords();
showDefinition(DEFINITIONS.mitsake);
renderBoard();
renderRack();
liftBtn.addEventListener("click", liftLoose);
