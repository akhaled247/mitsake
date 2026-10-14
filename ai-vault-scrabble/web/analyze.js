/** Board editor + one-position engine. */

const PREMIUM_LABELS = { TW: "TW", DW: "DW", TL: "TL", DL: "DL", "": "" };
const PREMIUM_ROWS = [
  "T..2...T...2..T",
  ".D...3...3...D.",
  "..D...2.2...D..",
  "2..D...2...D..2",
  "....D.....D....",
  ".3...3...3...3.",
  "..2...2.2...2..",
  "T..2...D...2..T",
  "..2...2.2...2..",
  ".3...3...3...3.",
  "....D.....D....",
  "2..D...2...D..2",
  "..D...2.2...D..",
  ".D...3...3...D.",
  "T..2...T...2..T",
];
const PREMIUM_CODE = { T: "TW", D: "DW", "3": "TL", "2": "DL", ".": "" };
const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

/** @type {{letter: string, is_blank: boolean} | null} */
let squares = Array.from({ length: 15 }, () => Array(15).fill(null));
let premiums = PREMIUM_ROWS.map((line) => line.split("").map((code) => PREMIUM_CODE[code] || ""));
let letterValues = {};
let selected = { row: 7, col: 7 };
/** @type {object | null} */
let lastResult = null;

const el = {
  board: document.getElementById("board"),
  status: document.getElementById("status-line"),
  error: document.getElementById("error-line"),
  mode: document.getElementById("mode-select"),
  agent: document.getElementById("agent-select"),
  agentWrap: document.getElementById("agent-wrap"),
  rack: document.getElementById("rack-input"),
  oppRack: document.getElementById("opp-rack-input"),
  turn: document.getElementById("turn-select"),
  oppSize: document.getElementById("opp-size-input"),
  scoreA: document.getElementById("score-a"),
  scoreB: document.getElementById("score-b"),
  scoreALabel: document.getElementById("score-a-label"),
  scoreBLabel: document.getElementById("score-b-label"),
  rackLabel: document.getElementById("rack-label"),
  neutral: document.getElementById("neutral-fields"),
  mine: document.getElementById("mine-fields"),
  analyze: document.getElementById("analyze-btn"),
  clear: document.getElementById("clear-btn"),
  evalFill: document.getElementById("eval-fill"),
  evalTop: document.getElementById("eval-top"),
  evalBottom: document.getElementById("eval-bottom"),
  evalLabel: document.getElementById("eval-label"),
  evalDetail: document.getElementById("eval-detail"),
  best: document.getElementById("best-line"),
  reply: document.getElementById("reply-line"),
  moves: document.getElementById("move-list"),
};

function showError(message) {
  if (!message) {
    el.error.hidden = true;
    el.error.textContent = "";
    return;
  }
  el.error.hidden = false;
  el.error.textContent = message;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const text = await res.text();
  let body = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = { error: text };
    }
  }
  if (!res.ok) throw new Error(body?.error || `HTTP ${res.status}`);
  return body;
}

function syncMode() {
  const neutral = el.mode.value === "neutral";
  el.neutral.hidden = !neutral;
  el.mine.hidden = neutral;
  el.agentWrap.hidden = neutral;
  el.rackLabel.textContent = neutral ? "Rack A" : "Your rack";
  el.scoreALabel.textContent = neutral ? "Rack A score" : "Your score";
  el.scoreBLabel.textContent = neutral ? "Rack B score" : "Opponent";
  if (!lastResult) {
    el.evalTop.textContent = neutral ? "To move" : "You";
    el.evalBottom.textContent = neutral ? "Waiting" : "Opponent";
  }
}

function boardCells() {
  const cells = [];
  for (let row = 0; row < 15; row += 1) {
    for (let col = 0; col < 15; col += 1) {
      const tile = squares[row][col];
      if (!tile) continue;
      cells.push({ row, col, letter: tile.letter, is_blank: tile.is_blank });
    }
  }
  return cells;
}

function suggestionAt(row, col) {
  const placements = lastResult?.suggestion?.placements || [];
  return placements.find((item) => item.row === row && item.col === col) || null;
}

function renderBoard() {
  el.board.innerHTML = "";
  for (let row = 0; row < 15; row += 1) {
    for (let col = 0; col < 15; col += 1) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      const prem = premiums[row]?.[col] || "";
      if (prem) cell.classList.add(`premium-${prem}`);
      if (row === 7 && col === 7 && !squares[row][col]) cell.classList.add("premium-center");
      if (row === selected.row && col === selected.col) cell.classList.add("is-selected");
      const tile = squares[row][col];
      const hint = suggestionAt(row, col);
      if (!tile && !hint && (prem || (row === 7 && col === 7))) {
        const label = document.createElement("span");
        label.className = "prem-label";
        label.textContent = row === 7 && col === 7 ? "★" : (PREMIUM_LABELS[prem] || prem);
        cell.appendChild(label);
      }
      if (tile) {
        cell.appendChild(tileFace(tile.letter, tile.is_blank, false));
      } else if (hint) {
        cell.classList.add("suggest");
        cell.appendChild(tileFace(hint.letter, hint.is_blank, true));
      }
      cell.addEventListener("click", () => {
        selected = { row, col };
        renderBoard();
      });
      el.board.appendChild(cell);
    }
  }
}

function tileFace(letter, isBlank, ghost) {
  const div = document.createElement("div");
  div.className = "tile";
  if (ghost) div.classList.add("ghost");
  if (isBlank) div.classList.add("blank-on-board");
  div.textContent = letter;
  const pts = document.createElement("span");
  pts.className = "pts";
  pts.textContent = isBlank ? "0" : String(letterValues[letter] ?? "");
  div.appendChild(pts);
  return div;
}

function placeLetter(raw, asBlank) {
  const letter = raw.toUpperCase();
  if (!LETTERS.includes(letter)) return;
  squares[selected.row][selected.col] = { letter, is_blank: asBlank };
  if (selected.col < 14) selected.col += 1;
  else if (selected.row < 14) {
    selected.row += 1;
    selected.col = 0;
  }
  lastResult = null;
  clearSuggestionText();
  renderBoard();
}

function clearSuggestionText() {
  el.best.textContent = "Nothing suggested yet.";
  el.reply.textContent = "";
  el.moves.innerHTML = "";
  el.evalDetail.textContent = "";
}

function consumeRack(text, placements) {
  const chars = Array.from(text);
  for (const tile of placements) {
    const want = tile.is_blank ? "?" : tile.letter.toUpperCase();
    const index = chars.findIndex((ch) => ch.toUpperCase() === want);
    if (index >= 0) chars.splice(index, 1);
  }
  return chars.join("");
}

function acceptSuggestion() {
  const move = lastResult?.suggestion;
  if (!move || move.kind !== "play" || !move.placements?.length) return false;
  for (const tile of move.placements) {
    squares[tile.row][tile.col] = { letter: tile.letter, is_blank: !!tile.is_blank };
  }
  const rackBMoves = el.mode.value === "neutral" && el.turn.value === "1";
  const rackEl = rackBMoves ? el.oppRack : el.rack;
  const scoreEl = rackBMoves ? el.scoreB : el.scoreA;
  rackEl.value = consumeRack(rackEl.value, move.placements);
  scoreEl.value = String(Number(scoreEl.value || 0) + Number(move.score || 0));
  if (el.mode.value === "neutral") {
    el.turn.value = el.turn.value === "1" ? "0" : "1";
  }
  const notation = move.notation;
  lastResult = null;
  clearSuggestionText();
  paintEval(null);
  el.status.textContent = `Played ${notation}. Tiles left the rack. Search again, then Tab plays the next word.`;
  renderBoard();
  return true;
}

function onKey(event) {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.key === "Tab" && !event.shiftKey) {
    if (acceptSuggestion()) event.preventDefault();
    return;
  }
  const tag = document.activeElement?.tagName;
  if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
  if (event.key === "Backspace" || event.key === "Delete") {
    squares[selected.row][selected.col] = null;
    lastResult = null;
    clearSuggestionText();
    renderBoard();
    event.preventDefault();
    return;
  }
  if (event.key === "ArrowLeft") selected.col = Math.max(0, selected.col - 1);
  else if (event.key === "ArrowRight") selected.col = Math.min(14, selected.col + 1);
  else if (event.key === "ArrowUp") selected.row = Math.max(0, selected.row - 1);
  else if (event.key === "ArrowDown") selected.row = Math.min(14, selected.row + 1);
  else if (/^[a-zA-Z]$/.test(event.key)) {
    placeLetter(event.key, event.key === event.key.toUpperCase());
    event.preventDefault();
    return;
  } else {
    return;
  }
  renderBoard();
  event.preventDefault();
}

function paintEval(result) {
  const bar = result?.eval;
  if (!bar) {
    el.evalFill.style.height = "50%";
    el.evalLabel.textContent = "Even";
    el.evalTop.textContent = el.mode.value === "neutral" ? "To move" : "You";
    el.evalBottom.textContent = el.mode.value === "neutral" ? "Waiting" : "Opponent";
    el.evalDetail.textContent = "";
    return;
  }
  const share = Math.max(0, Math.min(1, bar.you_share));
  el.evalFill.style.height = `${share * 100}%`;
  el.evalTop.textContent = bar.top;
  el.evalBottom.textContent = bar.bottom;
  el.evalLabel.textContent = bar.label;
  el.evalDetail.textContent = bar.detail;
  el.evalFill.parentElement.setAttribute("aria-label", `${bar.label}. ${bar.detail}`);
}

function showResult(result) {
  lastResult = result;
  const move = result.suggestion;
  if (move.kind === "play") {
    const words = (move.words || []).join(", ");
    el.best.textContent = `${move.notation}  ·  equity ${move.equity}  ·  leave ${move.leave || "—"}`;
    if (words) el.best.textContent += `  ·  ${words}`;
  } else if (move.kind === "exchange") {
    el.best.textContent = `Exchange ${move.exchange.join("") || "tiles"}`;
  } else {
    el.best.textContent = "Pass";
  }
  if (result.reply) {
    el.reply.textContent = `Known reply: ${result.reply.notation} · equity ${result.reply.equity}`;
  } else if (result.mode === "neutral") {
    el.reply.textContent = "No reply play on the other rack.";
  } else {
    el.reply.textContent = "Other rack stays hidden. Suggestion uses only your tiles.";
  }
  el.moves.innerHTML = "";
  (result.moves || []).forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.notation} · eq ${item.equity} · leave ${item.leave || "—"}`;
    el.moves.appendChild(li);
  });
  paintEval(result);
  el.status.textContent = `Engine: ${result.engine}. Bag left ${result.bag_count}. Ghost tiles are the suggestion. Tab plays that word.`;
  renderBoard();
}

async function analyze() {
  showError("");
  el.analyze.disabled = true;
  el.status.textContent = "Searching…";
  const mode = el.mode.value;
  const payload = {
    mode,
    board: boardCells(),
    rack: el.rack.value,
    your_score: Number(el.scoreA.value || 0),
    opponent_score: Number(el.scoreB.value || 0),
    agent: mode === "neutral" ? "heuristic" : el.agent.value,
    top: 8,
  };
  if (mode === "neutral") {
    payload.opponent_rack = el.oppRack.value;
    payload.turn = Number(el.turn.value);
  } else {
    payload.opponent_rack_size = Number(el.oppSize.value);
  }
  try {
    const result = await api("/api/analyze", { method: "POST", body: JSON.stringify(payload) });
    showResult(result);
  } catch (error) {
    el.status.textContent = "No suggestion.";
    showError(error.message);
  } finally {
    el.analyze.disabled = false;
  }
}

function clearBoard() {
  squares = Array.from({ length: 15 }, () => Array(15).fill(null));
  selected = { row: 7, col: 7 };
  lastResult = null;
  clearSuggestionText();
  paintEval(null);
  el.status.textContent = "Board cleared.";
  renderBoard();
}

el.mode.addEventListener("change", () => {
  syncMode();
  lastResult = null;
  clearSuggestionText();
  paintEval(null);
  renderBoard();
});
el.analyze.addEventListener("click", analyze);
el.clear.addEventListener("click", clearBoard);
document.addEventListener("keydown", onKey);

function paintCoords(frame) {
  const cols = frame.querySelector(".coord-cols");
  const rows = frame.querySelector(".coord-rows");
  const size = Number(frame.dataset.size || 15);
  cols.replaceChildren();
  rows.replaceChildren();
  for (let index = 0; index < size; index += 1) {
    const letter = document.createElement("span");
    letter.textContent = String.fromCharCode(65 + index);
    cols.appendChild(letter);
    const number = document.createElement("span");
    number.textContent = String(index + 1);
    rows.appendChild(number);
  }
}

document.querySelectorAll(".board-frame").forEach(paintCoords);

syncMode();
paintEval(null);

api("/api/board")
  .then((meta) => {
    premiums = meta.premiums || [];
    letterValues = meta.letter_values || {};
    renderBoard();
  })
  .catch((error) => {
    showError(error.message);
    renderBoard();
  });
