/** Human vs engine — talks to /api on same origin. */

const PREMIUM_LABELS = { TW: "TW", DW: "DW", TL: "TL", DL: "DL", "": "" };

let gameId = null;
let state = null;
/** @type {Map<string, {rackIndex: number, letter: string, isBlank: boolean, value: number}>} */
let drafts = new Map();
let selectedRackIndex = null;
let exchangeMode = false;
/** @type {Set<number>} */
let exchangePicks = new Set();
let pendingBlankRackIndex = null;

const el = {
  board: document.getElementById("board"),
  rack: document.getElementById("rack"),
  status: document.getElementById("status-line"),
  aiLine: document.getElementById("ai-line"),
  error: document.getElementById("error-line"),
  history: document.getElementById("history"),
  preview: document.getElementById("preview-line"),
  playBtn: document.getElementById("play-btn"),
  undoBtn: document.getElementById("undo-btn"),
  passBtn: document.getElementById("pass-btn"),
  exchangeBtn: document.getElementById("exchange-btn"),
  newGameBtn: document.getElementById("new-game-btn"),
  agentSelect: document.getElementById("agent-select"),
  seedInput: document.getElementById("seed-input"),
  scoreYou: document.getElementById("score-you"),
  scoreAi: document.getElementById("score-ai"),
  bagCount: document.getElementById("bag-count"),
  blankDialog: document.getElementById("blank-dialog"),
  letterPicker: document.getElementById("letter-picker"),
  blankCancel: document.getElementById("blank-cancel"),
};

function cellKey(row, col) {
  return `${row},${col}`;
}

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
  let body = null;
  const text = await res.text();
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = { error: text };
    }
  }
  if (!res.ok) {
    throw new Error(body?.error || `HTTP ${res.status}`);
  }
  return body;
}

function clearDrafts() {
  drafts.clear();
  selectedRackIndex = null;
  exchangeMode = false;
  exchangePicks.clear();
  el.preview.textContent = "";
}

function rackTilesInUse() {
  const used = new Set();
  for (const d of drafts.values()) {
    used.add(d.rackIndex);
  }
  return used;
}

function buildPlacementsPayload() {
  const placements = [];
  for (const [key, d] of drafts) {
    const [row, col] = key.split(",").map(Number);
    placements.push({
      row,
      col,
      letter: d.letter,
      is_blank: d.isBlank,
    });
  }
  return { placements };
}

async function refreshPreview() {
  if (!gameId || drafts.size === 0 || !state?.your_turn) {
    el.preview.textContent = "";
    return;
  }
  try {
    const { preview } = await api(`/api/game/${gameId}/preview`, {
      method: "POST",
      body: JSON.stringify(buildPlacementsPayload()),
    });
    el.preview.textContent = `Preview: ${preview.score} pts — ${preview.words.join(", ")}`;
    showError("");
  } catch (err) {
    el.preview.textContent = "";
    showError(err.message);
  }
}

function renderBoard() {
  el.board.innerHTML = "";
  const premiums = state?.premiums || [];
  for (let row = 0; row < 15; row += 1) {
    for (let col = 0; col < 15; col += 1) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      const prem = premiums[row]?.[col] || "";
      if (prem) cell.classList.add(`premium-${prem}`);
      if (row === 7 && col === 7 && !state?.board[row][col]) {
        cell.classList.add("premium-center");
      }
      const key = cellKey(row, col);
      const draft = drafts.get(key);
      const onBoard = state?.board[row][col];
      if (!onBoard && !draft && (prem || (row === 7 && col === 7))) {
        const label = document.createElement("span");
        label.className = "prem-label";
        label.textContent = row === 7 && col === 7 ? "★" : (PREMIUM_LABELS[prem] || prem);
        cell.appendChild(label);
      }
      if (onBoard) {
        cell.appendChild(tileElement(onBoard, false));
      } else if (draft) {
        cell.classList.add("draft");
        cell.appendChild(
          tileElement(
            { letter: draft.letter, is_blank: draft.isBlank, value: draft.value, token: draft.isBlank ? draft.letter.toLowerCase() : draft.letter },
            true
          )
        );
      }
      cell.addEventListener("click", () => onBoardClick(row, col));
      el.board.appendChild(cell);
    }
  }
}

function tileElement(tile, isDraft) {
  const div = document.createElement("div");
  div.className = "tile";
  if (tile.is_blank && tile.letter !== "?") div.classList.add("blank-on-board");
  const display = tile.is_blank && tile.letter === "?" ? "?" : tile.letter;
  div.textContent = display;
  if (!isDraft && tile.value !== undefined) {
    const pts = document.createElement("span");
    pts.className = "pts";
    pts.textContent = String(tile.value);
    div.appendChild(pts);
  }
  return div;
}

function renderRack() {
  el.rack.innerHTML = "";
  if (!state?.rack) return;
  const used = rackTilesInUse();
  state.rack.forEach((tile, index) => {
    if (used.has(index)) return;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "rack-tile";
    if (tile.is_blank) btn.classList.add("blank");
    if (selectedRackIndex === index) btn.classList.add("selected");
    if (exchangePicks.has(index)) btn.classList.add("exchange-pick");
    const letter = tile.is_blank && tile.letter === "?" ? "?" : tile.letter;
    const face = document.createElement("span");
    face.textContent = letter;
    btn.appendChild(face);
    const pts = document.createElement("span");
    pts.className = "pts";
    pts.textContent = String(tile.value);
    btn.appendChild(pts);
    btn.addEventListener("click", () => onRackClick(index, tile));
    el.rack.appendChild(btn);
  });
}

function updateChrome() {
  if (!state) return;
  el.scoreYou.textContent = `You: ${state.your_score}`;
  el.scoreAi.textContent = `AI: ${state.ai_score}`;
  el.bagCount.textContent = `Bag: ${state.bag_count}`;
  if (state.over) {
    el.status.textContent = `Game over (${state.end_reason}). Final — You ${state.your_score}, AI ${state.ai_score}.`;
  } else if (state.your_turn) {
    el.status.textContent = "Your turn — place tiles and play, or pass / exchange.";
  } else if (state.ai_turn) {
    el.status.textContent = "AI is thinking…";
  } else {
    el.status.textContent = `Turn: player ${state.turn}`;
  }
  if (state.last_ai_move?.notation) {
    el.aiLine.hidden = false;
    el.aiLine.textContent = `AI played ${state.last_ai_move.notation} for ${state.last_ai_move.score} (+${state.last_ai_move.delta} on board).`;
  } else {
    el.aiLine.hidden = true;
  }
  el.history.innerHTML = "";
  (state.history || []).forEach((ev) => {
    const li = document.createElement("li");
    const who = ev.player === 0 ? "You" : "AI";
    li.textContent = `${who}: ${ev.notation} (${ev.score}) → ${ev.scores[0]}–${ev.scores[1]}`;
    el.history.appendChild(li);
  });
  const canAct = state.your_turn && !state.over;
  el.playBtn.disabled = !canAct || drafts.size === 0;
  el.undoBtn.disabled = !canAct || drafts.size === 0;
  el.passBtn.disabled = !canAct;
  el.exchangeBtn.disabled = !canAct || !state.can_exchange;
  el.exchangeBtn.textContent = exchangeMode ? "Confirm exchange" : "Exchange";
}

function applyState(next) {
  state = next;
  clearDrafts();
  renderBoard();
  renderRack();
  updateChrome();
}

function onRackClick(index, tile) {
  if (!state?.your_turn || state.over) return;
  showError("");
  if (exchangeMode) {
    if (exchangePicks.has(index)) exchangePicks.delete(index);
    else exchangePicks.add(index);
    renderRack();
    return;
  }
  if (tile.is_blank && tile.letter === "?") {
    pendingBlankRackIndex = index;
    openBlankPicker();
    return;
  }
  selectedRackIndex = index;
  renderRack();
}

function openBlankPicker() {
  el.letterPicker.innerHTML = "";
  for (let i = 0; i < 26; i += 1) {
    const letter = String.fromCharCode(65 + i);
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = letter;
    b.addEventListener("click", () => {
      selectedRackIndex = pendingBlankRackIndex;
      pendingBlankDesignation = letter;
      el.blankDialog.close();
      renderRack();
    });
    el.letterPicker.appendChild(b);
  }
  el.blankDialog.showModal();
}

let pendingBlankDesignation = null;

el.blankCancel.addEventListener("click", () => {
  pendingBlankRackIndex = null;
  el.blankDialog.close();
});

function onBoardClick(row, col) {
  if (!state?.your_turn || state.over || exchangeMode) return;
  showError("");
  const key = cellKey(row, col);
  if (state.board[row][col]) return;
  if (drafts.has(key)) {
    drafts.delete(key);
    renderBoard();
    renderRack();
    updateChrome();
    refreshPreview();
    return;
  }
  if (selectedRackIndex === null) return;
  const tile = state.rack[selectedRackIndex];
  if (!tile) return;
  let letter = tile.letter;
  let isBlank = tile.is_blank;
  if (isBlank && letter === "?") {
    if (!pendingBlankDesignation) {
      pendingBlankRackIndex = selectedRackIndex;
      openBlankPicker();
      return;
    }
    letter = pendingBlankDesignation;
    isBlank = true;
    pendingBlankDesignation = null;
  }
  drafts.set(key, {
    rackIndex: selectedRackIndex,
    letter,
    isBlank,
    value: tile.value,
  });
  selectedRackIndex = null;
  renderBoard();
  renderRack();
  updateChrome();
  refreshPreview();
}

el.undoBtn.addEventListener("click", () => {
  clearDrafts();
  renderBoard();
  renderRack();
  updateChrome();
});

el.playBtn.addEventListener("click", async () => {
  if (!gameId || drafts.size === 0) return;
  try {
    showError("");
    const { state: next } = await api(`/api/game/${gameId}/play`, {
      method: "POST",
      body: JSON.stringify(buildPlacementsPayload()),
    });
    applyState(next);
    await maybeRunAi();
  } catch (err) {
    showError(err.message);
  }
});

el.passBtn.addEventListener("click", async () => {
  if (!gameId) return;
  try {
    showError("");
    clearDrafts();
    const { state: next } = await api(`/api/game/${gameId}/pass`, { method: "POST", body: "{}" });
    applyState(next);
    await maybeRunAi();
  } catch (err) {
    showError(err.message);
  }
});

el.exchangeBtn.addEventListener("click", async () => {
  if (!gameId) return;
  showError("");
  if (!exchangeMode) {
    exchangeMode = true;
    exchangePicks.clear();
    clearDrafts();
    renderRack();
    el.exchangeBtn.textContent = "Confirm exchange";
    return;
  }
  if (exchangePicks.size === 0) {
    exchangeMode = false;
    renderRack();
    updateChrome();
    return;
  }
  const tiles = [];
  for (const idx of exchangePicks) {
    const t = state.rack[idx];
    tiles.push(t.is_blank ? "?" : t.letter);
  }
  try {
    const { state: next } = await api(`/api/game/${gameId}/exchange`, {
      method: "POST",
      body: JSON.stringify({ tiles }),
    });
    applyState(next);
    await maybeRunAi();
  } catch (err) {
    showError(err.message);
  }
});

async function maybeRunAi() {
  if (!gameId || !state || state.over || !state.ai_turn) return;
  try {
    const body = await api(`/api/game/${gameId}/ai-turn`, { method: "POST", body: "{}" });
    applyState(body.state);
  } catch (err) {
    showError(err.message);
  }
}

async function startNewGame() {
  showError("");
  clearDrafts();
  const agent = el.agentSelect.value;
  const seed = Number(el.seedInput.value) || 0;
  try {
    const body = await api("/api/game/new", {
      method: "POST",
      body: JSON.stringify({ seed, agent }),
    });
    gameId = body.game_id;
    applyState(body.state);
    if (state.ai_turn) await maybeRunAi();
  } catch (err) {
    showError(err.message);
  }
}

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

el.newGameBtn.addEventListener("click", startNewGame);

startNewGame();
