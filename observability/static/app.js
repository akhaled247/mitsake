/* Mitsake Research Observatory frontend — vanilla JS, read-only, no external resources. */
(() => {
  'use strict';
  const S = {
    snapshot: null, connected: false, error: null, lastFetchAt: 0, inFlight: false,
    tab: 'overview', view: 'home', expanded: new Set(), openDetails: new Set(), search: '', outcomeFilter: 'all',
    modalOpen: false, loading: true, controlBusy: false, controlMessage: '', controlOverride: null,
    modalText: '', modalPath: '', modalFind: '', modalFindIdx: -1, modalWrap: true,
    trends: { context: [], allowance: [] },
    tree: null, treeAt: 0, treeLoading: false, treeError: null, treeSelected: null,
    treeMode: 'tree', treeExpanded: new Set(['ROOT']), treeSearch: '', treeStatusFilter: '', treeAreaFilter: '',
    treeSortKey: 'updated_at', treeSortDir: -1, treeListLimit: 200, treeTransform: { k: 1, tx: 0, ty: 0 },
  };
  const TREE_STATUS_COLORS = {
    proposed: '#6ea8ff', running: '#e6b450', success: '#4fd18b', fail: '#ff6b6b',
    inconclusive: '#c084fc', stopped: '#6b7280', blocked: '#ff9f43', excluded: '#4c1d95',
    unknown: '#9aa4b2',
  };
  const PALETTE = ['#5aa9ff', '#42d392', '#f2c14e', '#c084fc', '#ff8f6b', '#6bd5e1', '#f472b6', '#a3e635'];
  const $ = (sel, root = document) => root.querySelector(sel);

  function h(tag, attrs, ...children) {
    const el = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v === null || v === undefined || v === false) continue;
        if (k === 'class') el.className = v;
        else if (k === 'text') el.textContent = v;
        else if (k === 'title') el.title = v;
        else if (k === 'dataset') Object.assign(el.dataset, v);
        else if (k === 'onclick' || k === 'oninput' || k === 'onchange' || k === 'onkeydown') el[k] = v;
        else if (k === 'style') el.style.cssText = v;
        else if (k === 'href') el.setAttribute('href', v);
        else el.setAttribute(k, v);
      }
    }
    for (const ch of children.flat()) {
      if (ch === null || ch === undefined || ch === false) continue;
      el.appendChild(ch instanceof Node ? ch : document.createTextNode(String(ch)));
    }
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
  function detailsBox(key, label, ...children) {
    const d = h('details', { dataset: { persistKey: key }, open: S.openDetails.has(key) ? '' : null },
      h('summary', null, label), ...children);
    d.addEventListener('toggle', () => {
      if (d.open) S.openDetails.add(key); else S.openDetails.delete(key);
    });
    return d;
  }
  function fmtNum(n, digits = null) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return '—';
    const x = Number(n);
    if (digits !== null) return x.toLocaleString(undefined, { maximumFractionDigits: digits, minimumFractionDigits: 0 });
    if (Math.abs(x) >= 1e9) return (x / 1e9).toFixed(2) + 'B';
    if (Math.abs(x) >= 1e6) return (x / 1e6).toFixed(2) + 'M';
    if (Math.abs(x) >= 1e3) return x.toLocaleString(undefined, { maximumFractionDigits: 0 });
    return String(Number.isInteger(x) ? x : x.toFixed(3));
  }
  function fmtDuration(sec) {
    if (sec === null || sec === undefined || !Number.isFinite(Number(sec))) return '—';
    let s = Math.max(0, Math.round(Number(sec)));
    const d = Math.floor(s / 86400); s %= 86400;
    const hh = Math.floor(s / 3600); s %= 3600;
    const mm = Math.floor(s / 60); s %= 60;
    if (d > 0) return `${d}d ${hh}h ${mm}m`;
    if (hh > 0) return `${hh}h ${mm}m`;
    if (mm > 0) return `${mm}m ${s}s`;
    return `${s}s`;
  }
  function fmtBytes(b) {
    if (b === null || b === undefined) return '—';
    const n = Number(b);
    if (!Number.isFinite(n) || n < 0) return '—';
    if (n >= 1024 ** 3) return (n / 1024 ** 3).toFixed(2) + ' GB';
    if (n >= 1024 ** 2) return (n / 1024 ** 2).toFixed(1) + ' MB';
    if (n >= 1024) return (n / 1024).toFixed(1) + ' KB';
    return n + ' B';
  }
  function fmtTime(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    return d.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }
  function fmtDateTime(ms) {
    if (ms === null || ms === undefined || !Number.isFinite(Number(ms))) return '—';
    const d = new Date(Number(ms));
    if (Number.isNaN(d.getTime())) return '—';
    return d.toLocaleString([], { month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit' });
  }
  function fmtRel(iso) {
    if (!iso) return '—';
    const t = new Date(iso).getTime();
    if (Number.isNaN(t)) return '—';
    const s = Math.max(0, (Date.now() - t) / 1000);
    return fmtDuration(s) + ' ago';
  }
  function pct(n) { return n === null || n === undefined ? '—' : `${Number(n).toFixed(1)}%`; }
  function badge(text, cls = 'neutral') { return h('span', { class: `badge ${cls}` }, text); }
  function outcomeClass(o) { return String(o || '').toLowerCase().replace(/\s+/g, '_'); }
  function toneFor(tone) { return tone || 'neutral'; }
  function progressBar(value, max, cls = '') {
    const pctVal = max && max > 0 ? Math.max(0, Math.min(100, 100 * value / max)) : 0;
    return h('div', { class: `bar ${cls}` }, h('i', { style: `width:${pctVal.toFixed(1)}%` }));
  }
  function allowanceBar(percent, cls, meter, proj) {
    const p = Math.max(0, Math.min(100, Number(percent) || 0));
    const bar = h('div', { class: `bar allowance-bar ${cls || ''}` },
      h('i', { style: `width:${p.toFixed(1)}%` }));
    const rate = proj && typeof proj.rate_pct_per_hour === 'number' ? proj.rate_pct_per_hour : null;
    const eta = proj && typeof proj.eta_hours_to_100 === 'number' ? proj.eta_hours_to_100 : null;
    const resetHours = meter && typeof meter.resets_in_seconds === 'number' ? meter.resets_in_seconds / 3600 : null;
    let label = 'rate unavailable';
    let tone = 'neutral';
    let marker = null;
    let runoutText = '';
    if (rate !== null) {
      if (eta !== null && Number.isFinite(eta)) {
        const runoutMs = (S.snapshot?.generated_ms || Date.now()) + eta * 3600000;
        runoutText = `runs out ${fmtDateTime(runoutMs)}`;
        label = runoutText;
        tone = 'runout';
        marker = 100;
      } else if (rate <= 0) {
        label = 'no runout';
        tone = 'safe';
      } else {
        label = 'resets first';
        tone = 'reset';
        if (resetHours !== null) marker = Math.max(0, Math.min(100, p + rate * resetHours));
      }
    }
    const title = proj
      ? `local snapshot rate ${rate ?? '?'} %/h; ETA to 100%: ${eta !== null ? `${eta} h${runoutText ? '; ' + runoutText : ''}` : (rate !== null && rate <= 0 ? 'none (rate <= 0)' : 'not reached before reset')}; samples ${proj.samples ?? '?'} over ${proj.sample_window_hours ?? '?'} h`
      : 'projection unavailable (needs accumulated snapshots)';
    bar.title = title;
    if (marker !== null) bar.appendChild(h('span', { class: `bar-marker ${tone}`, style: `left:${marker.toFixed(1)}%`, title }));
    bar.appendChild(h('span', { class: `bar-indicator ${tone}`, title }, label));
    return bar;
  }

  function kv(pairs, compact = false) {
    const dl = h('dl', { class: 'kv' + (compact ? ' compact' : '') });
    for (const [k, v] of pairs) {
      if (v === null || v === undefined || v === '') continue;
      dl.appendChild(h('dt', null, k));
      dl.appendChild(v instanceof Node ? h('dd', null, v) : h('dd', null, String(v)));
    }
    return dl;
  }
  function quote(text) { return text ? h('div', { class: 'quote prose' }, text) : h('span', { class: 'muted' }, 'Not recorded'); }
  function evidenceButton(path, label = 'View evidence') {
    return h('button', { class: 'btn', onclick: () => openArtifact(path), title: path }, label);
  }
  function linkRow(links) {
    const row = h('div', { class: 'link-row' });
    let any = false;
    for (const l of (links || [])) {
      if (!l) continue;
      if (typeof l === 'string') {
        const p = l.split(';')[0].trim();
        if (p) { row.appendChild(evidenceButton(p, p.length > 46 ? p.slice(0, 44) + '…' : p)); any = true; }
      } else if (l.path) {
        row.appendChild(evidenceButton(l.path, l.label || l.path));
        any = true;
      } else if (l.text) {
        row.appendChild(h('span', { class: 'tiny' }, l.text));
      }
    }
    return any ? row : null;
  }

  function modalMarks() { return Array.from($('#modal-body').querySelectorAll('mark.artifact-hit')); }

  function refreshModalFindUI() {
    const marks = modalMarks();
    for (const m of marks) m.classList.remove('current');
    const countEl = $('#modal-find-count');
    if (!S.modalFind.trim()) { countEl.textContent = ''; return; }
    if (S.modalFindIdx >= marks.length) S.modalFindIdx = marks.length ? 0 : -1;
    if (S.modalFindIdx >= 0 && marks[S.modalFindIdx]) marks[S.modalFindIdx].classList.add('current');
    countEl.textContent = marks.length ? `${S.modalFindIdx + 1} of ${marks.length} matches` : '0 matches';
  }

  function appendInline(parent, text) {
    const re = /(\*\*[^*\n]+\*\*|`[^`\n]+`|\[[^\]\n]+\]\([^)\s]+\)|\*[^*\n]+\*|_[^_\n]+_|<https?:\/\/[^>\s]+>)/g;
    let last = 0;
    let m;
    while ((m = re.exec(text)) !== null) {
      if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
      const tok = m[0];
      if (tok.startsWith('**')) {
        const el = h('strong'); appendInline(el, tok.slice(2, -2)); parent.appendChild(el);
      } else if (tok.startsWith('`')) {
        parent.appendChild(h('code', null, tok.slice(1, -1)));
      } else if (tok.startsWith('[')) {
        const close = tok.indexOf(']');
        const label = tok.slice(1, close);
        const url = tok.slice(close + 2, -1);
        if (/^https?:\/\//i.test(url)) {
          const a = h('a', { href: url, target: '_blank', rel: 'noopener noreferrer', title: url });
          appendInline(a, label); parent.appendChild(a);
        } else {
          const sp = h('span', { title: url }); appendInline(sp, label); parent.appendChild(sp);
        }
      } else if (tok.startsWith('<')) {
        const url = tok.slice(1, -1);
        parent.appendChild(h('a', { href: url, target: '_blank', rel: 'noopener noreferrer', title: url }, url));
      } else {
        const el = h('em'); appendInline(el, tok.slice(1, -1)); parent.appendChild(el);
      }
      last = m.index + tok.length;
    }
    if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
  }

  function renderMarkdownInto(container, text) {
    const lines = String(text || '').split(/\r?\n/);
    let para = [];
    let listStack = [];
    let lastLi = null;
    let inFence = false;
    let fenceBuf = [];
    const flushPara = () => {
      if (!para.length) return;
      const p = h('p');
      appendInline(p, para.join(' '));
      container.appendChild(p);
      para = [];
    };
    const closeLists = () => { listStack = []; lastLi = null; };
    function getList(level, type) {
      while (listStack.length && listStack[listStack.length - 1].level > level) listStack.pop();
      const top = listStack[listStack.length - 1];
      if (top && top.level === level && top.type === type) return top.el;
      if (top && top.level === level) listStack.pop();
      const parent = listStack[listStack.length - 1];
      const listEl = h(type === 'ol' ? 'ol' : 'ul');
      const anchor = parent ? parent.el.lastElementChild : null;
      if (anchor) anchor.appendChild(listEl); else container.appendChild(listEl);
      listStack.push({ level, type, el: listEl });
      return listEl;
    }
    const splitRow = (line) => line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());
    const isRow = (line) => /^\s*\|.*\|\s*$/.test(line);
    const isSep = (line) => /^\s*\|[\s:|-]+\|\s*$/.test(line);
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      if (inFence) {
        if (/^\s*```/.test(line)) {
          const pre = h('pre', null, h('code', null, fenceBuf.join('\n')));
          container.appendChild(pre);
          fenceBuf = []; inFence = false;
        } else fenceBuf.push(line);
        continue;
      }
      if (/^\s*```/.test(line)) { flushPara(); closeLists(); inFence = true; fenceBuf = []; continue; }
      if (!line.trim()) { flushPara(); closeLists(); continue; }
      const heading = line.match(/^(#{1,6})\s+(.*)$/);
      if (heading) {
        flushPara(); closeLists();
        const el = h('h' + Math.min(6, heading[1].length), { class: 'md-h' });
        appendInline(el, heading[2].trim());
        container.appendChild(el);
        continue;
      }
      if (/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(line)) { flushPara(); closeLists(); container.appendChild(h('hr')); continue; }
      if (/^>\s?/.test(line)) {
        flushPara(); closeLists();
        const parts = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) { parts.push(lines[i].replace(/^>\s?/, '').trim()); i++; }
        i--;
        const bq = h('blockquote');
        const p = h('p'); appendInline(p, parts.join(' ')); bq.appendChild(p);
        container.appendChild(bq);
        continue;
      }
      if (isRow(line) && i + 1 < lines.length && isSep(lines[i + 1])) {
        flushPara(); closeLists();
        const headCells = splitRow(line);
        const table = h('table', { class: 'md-table' });
        const thead = h('thead', null, h('tr', null, headCells.map(c => { const th = h('th'); appendInline(th, c); return th; })));
        table.appendChild(thead);
        const tbody = h('tbody');
        i += 2;
        while (i < lines.length && isRow(lines[i]) && lines[i].trim()) {
          const cells = splitRow(lines[i]);
          tbody.appendChild(h('tr', null, cells.map(c => { const td = h('td'); appendInline(td, c); return td; })));
          i++;
        }
        i--;
        table.appendChild(tbody);
        container.appendChild(table);
        continue;
      }
      const item = line.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/);
      if (item) {
        flushPara();
        const indent = item[1].replace(/\t/g, '    ').length;
        const level = Math.floor(indent / 2);
        const ordered = /\d/.test(item[2]);
        let content = item[3];
        let taskMark = null;
        const task = content.match(/^\[([ xX])\]\s+(.*)$/);
        if (task) { taskMark = task[1].toLowerCase() === 'x' ? '☑ ' : '☐ '; content = task[2]; }
        const listEl = getList(level, ordered ? 'ol' : 'ul');
        const li = h('li');
        if (taskMark) li.appendChild(document.createTextNode(taskMark));
        appendInline(li, content);
        listEl.appendChild(li);
        lastLi = li;
        continue;
      }
      if (listStack.length && lastLi && /^\s+\S/.test(line)) {
        lastLi.appendChild(document.createTextNode(' '));
        appendInline(lastLi, line.trim());
        continue;
      }
      para.push(line.trim());
    }
    flushPara();
    if (inFence && fenceBuf.length) container.appendChild(h('pre', null, h('code', null, fenceBuf.join('\n'))));
  }

  function highlightTextNodes(root, query, cls) {
    const needle = String(query || '').trim().toLowerCase();
    if (!needle) return 0;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        return node.nodeValue && node.nodeValue.toLowerCase().includes(needle) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      },
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let count = 0;
    for (const node of nodes) {
      const text = node.nodeValue;
      const lower = text.toLowerCase();
      const frag = document.createDocumentFragment();
      let i = 0;
      for (;;) {
        const idx = lower.indexOf(needle, i);
        if (idx < 0) { if (i < text.length) frag.appendChild(document.createTextNode(text.slice(i))); break; }
        if (idx > i) frag.appendChild(document.createTextNode(text.slice(i, idx)));
        frag.appendChild(h('mark', { class: cls }, text.slice(idx, idx + needle.length)));
        count++;
        i = idx + needle.length;
      }
      if (node.parentNode) node.parentNode.replaceChild(frag, node);
    }
    return count;
  }

  function renderModalBody() {
    const body = $('#modal-body');
    clear(body);
    body.classList.remove('md-formatted');
    if (/\.md$/i.test(S.modalPath || '') && S.modalText && S.modalText !== 'Loading…') {
      renderMarkdownInto(body, S.modalText);
      body.classList.add('md-formatted');
    } else {
      body.appendChild(document.createTextNode(S.modalText));
    }
    const q = S.modalFind.trim();
    if (q) highlightTextNodes(body, q, 'artifact-hit');
    refreshModalFindUI();
  }

  function stepModalFind(dir) {
    const marks = modalMarks();
    if (!marks.length) return;
    S.modalFindIdx = (((S.modalFindIdx + dir) % marks.length) + marks.length) % marks.length;
    refreshModalFindUI();
    if (marks[S.modalFindIdx]) marks[S.modalFindIdx].scrollIntoView({ block: 'nearest' });
  }

  async function openArtifact(path) {
    if (!path) return;
    const modal = $('#modal');
    S.modalPath = path;
    $('#modal-title').textContent = 'Evidence';
    $('#modal-path').textContent = path;
    S.modalFind = ''; S.modalFindIdx = -1;
    const findInput = $('#modal-find');
    if (findInput) findInput.value = '';
    S.modalText = 'Loading…';
    renderModalBody();
    modal.classList.remove('hidden');
    S.modalOpen = true;
    try {
      const r = await fetch('/api/artifact?path=' + encodeURIComponent(path), { cache: 'no-store' });
      const j = await r.json();
      if (!r.ok) { S.modalText = `Unavailable: ${j.error || r.status} ${j.message || ''}`; renderModalBody(); return; }
      const head = `${j.path} (${fmtBytes(j.size_bytes)}${j.truncated ? ', truncated to 64KB' : ''})\n${'-'.repeat(70)}\n`;
      S.modalText = head + j.content;
      renderModalBody();
    } catch (e) {
      S.modalText = 'Failed to load artifact: ' + e;
      renderModalBody();
    }
  }
  function closeModal() { $('#modal').classList.add('hidden'); S.modalOpen = false; }
  $('#modal-close').onclick = closeModal;
  $('#modal').addEventListener('click', (e) => { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && S.modalOpen) closeModal(); });
  const modalFindEl = $('#modal-find');
  if (modalFindEl) modalFindEl.addEventListener('input', (e) => {
    S.modalFind = e.target.value; S.modalFindIdx = -1; renderModalBody();
    if (modalMarks().length) stepModalFind(1);
  });
  const modalPrevEl = $('#modal-find-prev');
  if (modalPrevEl) modalPrevEl.onclick = () => stepModalFind(-1);
  const modalNextEl = $('#modal-find-next');
  if (modalNextEl) modalNextEl.onclick = () => stepModalFind(1);
  const modalWrapEl = $('#modal-wrap');
  if (modalWrapEl) modalWrapEl.onclick = (e) => {
    S.modalWrap = !S.modalWrap;
    $('#modal-body').classList.toggle('nowrap', !S.modalWrap);
    e.currentTarget.setAttribute('aria-pressed', String(S.modalWrap));
    e.currentTarget.classList.toggle('active', S.modalWrap);
  };

  function collectorBadge(name) {
    const hc = (S.snapshot?.collectors || {})[name];
    if (!hc) return h('span', { class: 'health-dot stale', title: 'no collector state' });
    const cls = hc.healthy ? '' : (hc.error ? 'bad' : 'stale');
    return h('span', { class: `health-dot ${cls}`, title: `${name}: ${hc.healthy ? 'healthy' : (hc.error || 'stale')} · age ${hc.age_seconds ?? '?'}s` });
  }

  function renderHeader() {
    const snap = S.snapshot;
    const el = $('#session-line');
    if (!snap) { el.textContent = S.error ? 'Connection error: ' + S.error : 'Loading snapshot…'; return; }
    const m = snap.main || {};
    const model = m.model || {};
    const modelStr = typeof model === 'object' ? `${model.providerID || ''}/${model.id || ''}${model.variant ? '#' + model.variant : ''}` : String(model || 'unknown model');
    clear(el).appendChild(h('span', { title: m.session_id || '' },
      `${m.title || 'Research session'} · ${m.session_id || 'session ?'} · ${modelStr} · reasoning ${m.reasoning || '—'}`));
    const state = m.operational_state || 'UNKNOWN';
    const stateTone = ({ ACTIVE_RESEARCH: 'active', WAITING_FOR_COMPUTATION: 'active', READY_TO_CONTINUE: 'good', COMPACTING: 'warn', RECOVERING: 'warn', WAITING_FOR_PROVIDER: 'warn', WAITING_FOR_QUOTA_RESET: 'warn', PAUSED_BY_USER: 'warn', BLOCKED_REQUIRING_USER: 'bad', STOPPED: 'bad' })[state] || 'neutral';
    const sp = clear($('#state-pill')); sp.className = `badge ${stateTone}`; sp.textContent = state;
    const gp = clear($('#goal-pill'));
    const gs = m.goal_status || 'unknown';
    const goalText = `goal ${gs}${m.goal_rounds != null ? ` ${m.goal_rounds}/${m.goal_max_rounds ?? '?'}` : ''}`;
    const tier2 = snap.processes?.tier2_chunks;
    if (tier2 && tier2.running && tier2.completed_chunks != null && tier2.total_chunks) {
      gp.className = 'badge active';
      gp.textContent = `tier2 chunks ${tier2.completed_chunks}/${tier2.total_chunks}`;
      gp.title = `Tier 2 chunked panel running (${tier2.clusters} clusters, ${tier2.chunk_clusters}/chunk, both arms): ${tier2.completed_chunks} of ${tier2.total_chunks} chunks completed. ${goalText} while Tier 2 runs.`;
    } else {
      gp.className = `badge ${gs === 'active' ? 'good' : gs === 'paused' ? 'warn' : gs === 'complete' ? 'active' : 'neutral'}`;
      gp.textContent = goalText;
      gp.title = '';
    }
    const sup = clear($('#supervisor-pill'));
    const sh = m.supervisor_health || {};
    sup.className = `badge ${sh.healthy ? 'good' : 'bad'}`;
    sup.textContent = `supervisor ${sh.healthy ? 'healthy' : 'stale'}${sh.state_file_age_seconds != null ? ` (${sh.state_file_age_seconds}s)` : ''}`;
    const stamp = new Date(snap.generated_ms || Date.now()).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', second: '2-digit' });
    $('#updated-line').textContent = `updated ${stamp} · data ${fmtRel(snap.generated_at)}`;
  }

  function renderAlerts() {
    const box = clear($('#alerts'));
    if (S.error) box.appendChild(h('div', { class: 'alert bad' }, 'Dashboard API connection error: ' + S.error + ' - showing last known snapshot if available.'));
    if (!S.snapshot) return;
    const alerts = S.snapshot.alerts || [];
    for (const a of alerts) {
      box.appendChild(h('div', { class: `alert ${a.severity === 'bad' ? 'bad' : a.severity === 'warn' ? 'warn' : 'info'}` }, a.message));
    }
  }

  function kpiItem(label, value, attention = false, extra = null, title = null) {
    return h('div', { class: 'kpi' + (attention ? ' attention' : ''), title },
      h('span', { class: 'kpi-label' }, label),
      h('span', { class: 'kpi-value' }, (attention ? 'ATTENTION: ' : '') + value),
      extra);
  }

  function sparkline(values, label) {
    if (!values || values.length < 2) return h('span', { class: 'tiny muted' }, 'trend pending');
    const w = 96, hh = 28, pad = 3;
    let min = Math.min(...values), max = Math.max(...values);
    if (max - min < 1e-9) { min -= 0.5; max += 0.5; }
    else { const p = (max - min) * 0.15; min -= p; max += p; }
    const pts = values.map((v, i) => `${(pad + i * (w - 2 * pad) / (values.length - 1)).toFixed(1)},${(hh - pad - (v - min) / (max - min) * (hh - 2 * pad)).toFixed(1)}`).join(' ');
    const svg = svgEl('svg', { viewBox: `0 0 ${w} ${hh}`, width: w, height: hh, class: 'sparkline', role: 'img', 'aria-label': label });
    svg.appendChild(svgEl('polyline', { points: pts, fill: 'none', stroke: '#6ea8ff', 'stroke-width': '1.5' }));
    return svg;
  }

  function kpiSpark(values, label) {
    return h('span', { class: 'kpi-spark' }, sparkline(values, label), h('span', { class: 'tiny muted' }, 'since load'));
  }

  function recordTrends(snap) {
    const ctxPct = snap?.efficiency?.context?.utilization_pct;
    if (typeof ctxPct === 'number' && Number.isFinite(ctxPct)) {
      S.trends.context.push(ctxPct);
      if (S.trends.context.length > 120) S.trends.context.shift();
    }
    const rolling = snap?.efficiency?.allowance?.meters?.rolling?.percent;
    if (typeof rolling === 'number' && Number.isFinite(rolling)) {
      S.trends.allowance.push(rolling);
      if (S.trends.allowance.length > 120) S.trends.allowance.shift();
    }
  }

  function renderActiveProject() {
    const ap = S.snapshot?.active_project;
    const card = h('section', { class: 'card active-project' });
    if (!ap || (!ap.label && !ap.name)) {
      card.appendChild(h('h2', null, 'Active project'));
      card.appendChild(h('div', { class: 'muted small' }, 'Active project information unavailable (TASK.md not parsed).'));
      return card;
    }
    card.appendChild(h('div', { class: 'card-head' },
      h('div', null,
        h('h2', { class: 'card-title' }, ap.label || ap.name),
        h('div', { class: 'card-sub' }, `active project · sourced read-only from ${ap.source || 'TASK.md'}`)),
      ap.whitepaper_path ? evidenceButton(ap.whitepaper_path, 'View whitepaper') : null));
    card.appendChild(kv([
      ['Branch', ap.branch],
      ['Authorized stage', ap.authorized_stage],
      ['Held', ap.held],
      ['Whitepaper', ap.whitepaper_path ? evidenceButton(ap.whitepaper_path, 'View whitepaper') : null],
    ], true));
    return card;
  }

  function renderStatusStrip() {
    const snap = S.snapshot;
    if (!snap) return h('div', { class: 'status-strip' }, h('span', { class: 'muted small' }, 'Loading status…'));
    const m = snap.main || {};
    const sup = m.supervisor_health || {};
    const ctx = snap.efficiency?.context || {};
    const meters = snap.efficiency?.allowance?.meters || {};
    const meterEntries = Object.entries(meters);
    const topMeter = meterEntries.length ? meterEntries.reduce((a, b) => ((Number(b[1].percent) || 0) > (Number(a[1].percent) || 0) ? b : a)) : null;
    const anyLimited = meterEntries.some(([, v]) => v.limited);
    const g = snap.git_sync || {};
    const gitAttention = !g.available || g.halted || g.overdue || ['blocked', 'error'].includes(g.effective_status || g.status);
    const collectors = snap.collectors || {};
    const unhealthy = Object.entries(collectors).filter(([, v]) => !v.healthy).map(([k]) => k);
    const totalCollectors = Object.keys(collectors).length;
    const baseMs = snap.generated_ms || Date.now();
    const projMap = snap.efficiency?.allowance?.projection || {};
    const runouts = meterEntries
      .map(([name]) => ({ name, eta: projMap[name]?.eta_hours_to_100 }))
      .filter(x => Number.isFinite(x.eta))
      .sort((a, b) => a.eta - b.eta);
    const monthlyRunout = runouts.find(x => x.name === 'monthly') || null;
    const monthlyMeter = meters.monthly || null;
    const monthlyRate = typeof projMap.monthly?.rate_pct_per_hour === 'number' ? projMap.monthly.rate_pct_per_hour : null;
    const allowanceValue = monthlyRunout
      ? `monthly runs out ${fmtDateTime(baseMs + monthlyRunout.eta * 3600000)}`
      : (monthlyMeter
        ? (monthlyRate !== null && monthlyRate <= 0
          ? 'monthly: no runout predicted'
          : `monthly resets ${monthlyMeter.resets_at ? fmtRel(monthlyMeter.resets_at) : 'first'}`)
        : (topMeter ? `${topMeter[0]} ${topMeter[1].percent ?? '?'}% · resets ${topMeter[1].resets_at ? fmtRel(topMeter[1].resets_at) : '?'}` : 'unavailable'));
    const allowanceTitle = runouts.length
      ? 'Predicted allowance run-out by meter (local snapshot projection): ' + runouts.map(x => `${x.name} ${fmtDateTime(baseMs + x.eta * 3600000)} (ETA ${x.eta.toFixed(1)} h)`).join('; ')
      : '';
    return h('section', { class: 'status-strip', 'aria-label': 'At a glance' },
      kpiItem('Supervisor', sup.healthy ? 'healthy' : 'stale/unavailable', !sup.healthy),
      kpiItem('Context', ctx.utilization_pct != null ? `${pct(ctx.utilization_pct)} utilized` : 'unavailable', (ctx.utilization_pct || 0) >= 90,
        kpiSpark(S.trends.context, `Context utilization percent since page load (latest ${ctx.utilization_pct ?? '?'}%)`)),
      kpiItem('Allowance', allowanceValue,
        anyLimited || (topMeter && (Number(topMeter[1].percent) || 0) >= 90),
        kpiSpark(S.trends.allowance, 'Rolling allowance percent since page load'), allowanceTitle || null),
      kpiItem('Git sync', g.available ? (g.effective_status || g.status || 'unknown') : 'unavailable', gitAttention),
      kpiItem('Collectors', totalCollectors ? `${totalCollectors - unhealthy.length}/${totalCollectors} healthy${unhealthy.length ? ' — unhealthy: ' + unhealthy.join(', ') : ''}` : 'no data', unhealthy.length > 0));
  }

  function renderSectionNav() {
    const links = [['section-overview', 'Overview'], ['section-efficiency', 'Context & allowance'], ['section-system', 'Git synchronization']];
    return h('nav', { class: 'section-nav', 'aria-label': 'Home sections' },
      links.map(([id, label]) => h('a', { class: 'section-link', href: '#' + id }, label)));
  }

  async function submitControl(action, label) {
    if (S.controlBusy) return;
    if (action === 'stop_all' && !window.confirm('Stop everything now? This interrupts the session and cancels running research jobs.')) return;
    S.controlBusy = true;
    S.controlMessage = `Applying ${label}...`;
    render();
    try {
      const r = await fetch('/api/control', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action }),
      });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status));
      S.controlOverride = j.control || null;
      const fx = j.effects || {};
      const notes = [];
      if (fx.goal_command) notes.push(`goal ${fx.goal_command.action} HTTP ${fx.goal_command.status}`);
      if (fx.interrupt) notes.push(`interrupt HTTP ${fx.interrupt.status}`);
      if ((fx.jobs_cancelled || []).length) notes.push(`cancelled jobs ${fx.jobs_cancelled.length}`);
      if ((fx.inbox_cancelled || []).length) notes.push(`cancelled inbox ${fx.inbox_cancelled.length}`);
      S.controlMessage = `${label} applied${notes.length ? ' · ' + notes.join(' · ') : ''}`;
    } catch (e) {
      S.controlMessage = 'Control failed: ' + String((e && e.message) || e);
    } finally {
      S.controlBusy = false;
      render();
      setTimeout(() => { refresh(); }, 300);
    }
  }

  function renderControlBar() {
    const serverControl = S.snapshot?.main?.supervisor_health?.control || {};
    let control = serverControl;
    if (S.controlOverride) {
      const so = Date.parse(serverControl.updated_at || 0) || 0;
      const oo = Date.parse(S.controlOverride.updated_at || 0) || 0;
      if (oo >= so) control = S.controlOverride;
    }
    const current = control.status || 'active';
    const modes = [
      ['all_go', 'active', 'All go', 'Let the research loop and supervisor continue automatically'],
      ['finish_current', 'finish_current', 'Stop after current finishes', 'Wait for the current background process/experiment to finish, then stop without looping'],
      ['stop_all', 'stopped', 'Stop everything', 'Interrupt the session, cancel running background jobs, pause the goal, and stop the loop'],
    ];
    const buttons = h('div', { class: 'control-buttons' });
    for (const [action, targetStatus, label, title] of modes) {
      buttons.appendChild(h('button', {
        class: `control-btn${current === targetStatus ? ' active' : ''}${action === 'stop_all' ? ' danger' : ''}`,
        title,
        disabled: S.controlBusy ? 'disabled' : null,
        onclick: () => submitControl(action, label),
      }, label));
    }
    const card = h('section', { class: 'control-bar', id: 'dev-control' },
      h('div', { class: 'control-head' },
        h('strong', null, 'Development process control'),
        h('span', { class: 'muted small' }, `current: ${current}${control.updated_at ? ' · updated ' + fmtRel(control.updated_at) : ''}`)),
      buttons,
      control.reason ? h('div', { class: 'tiny', style: 'margin-top:5px' }, control.reason) : null,
      S.controlMessage ? h('div', { class: 'control-message' }, S.controlMessage) : null);
    return card;
  }

  function renderProgressArm(arm) {
    const p = arm.progress || {};
    const exp = p.expected;
    const comp = p.completed ?? 0;
    const indet = !exp || exp <= 0;
    const pctv = indet ? null : Math.min(100, 100 * comp / exp);
    const cls = arm.status === 'complete' ? 'good' : arm.status === 'error' ? 'bad' : arm.status === 'pending' ? 'warn' : '';
    const wrap = h('div', { class: 'arm' });
    wrap.appendChild(h('div', { class: 'progress-top' },
      h('span', null, h('strong', null, arm.arm), ' ', h('span', { class: 'muted' }, `(${arm.status})`)),
      h('span', { class: 'mono' }, `${fmtNum(comp)} / ${indet ? '?' : fmtNum(exp)}${indet ? '' : ` (${pctv.toFixed(1)}%)`}`)));
    if (!indet) wrap.appendChild(progressBar(comp, exp, cls));
    const eta = arm.eta || {};
    const etaText = eta.available ? `ETA ${fmtDuration(eta.eta_seconds)}${eta.eta_low_seconds != null ? ` (range ${fmtDuration(eta.eta_low_seconds)} – ${fmtDuration(eta.eta_high_seconds)})` : ''} · confidence ${eta.confidence} · ${eta.method || ''}` : `ETA unavailable (${eta.reason || eta.status || 'indeterminate'})`;
    wrap.appendChild(h('div', { class: 'tiny' }, etaText));
    if (p.errors) wrap.appendChild(h('div', { class: 'tiny', style: 'color:var(--bad)' }, `${p.errors} error record(s)${p.error_messages?.length ? ': ' + p.error_messages[0] : ''}`));
    if (p.malformed_lines) wrap.appendChild(h('div', { class: 'tiny stale' }, `${p.malformed_lines} malformed line(s) ignored`));
    return wrap;
  }

  function renderCurrentExperiment(exp) {
    const card = h('section', { class: 'card' });
    const head = h('div', { class: 'card-head' });
    const left = h('div');
    left.appendChild(h('div', { class: 'pill-row' }, h('span', { class: 'badge active' }, 'CURRENT EXPERIMENT'), exp.id ? h('span', { class: 'badge neutral' }, exp.id) : null, h('span', { class: 'badge neutral' }, exp.stage || 'running')));
    left.appendChild(h('h2', { class: 'card-title' }, exp.title || exp.id || 'Active research job'));
    head.appendChild(left);
    const links = h('div', { class: 'link-row' });
    if (exp.links) for (const l of exp.links.filter(x => x.path).slice(0, 20)) links.appendChild(evidenceButton(l.path, l.label || 'evidence'));
    head.appendChild(links);
    card.appendChild(head);

    card.appendChild(h('div', { class: 'section-label' }, 'Hypothesis under test'));
    card.appendChild(quote(exp.hypothesis || 'Hypothesis not available in active record/preregistration yet'));
    const mech = exp.mechanism || exp.candidate;
    if (mech) card.appendChild(kv([['Candidate / mechanism', mech]], true));

    const metaPairs = [
      ['Start time', exp.start_time ? `${fmtTime(exp.start_time)} (${fmtRel(exp.start_time)})` : 'unknown'],
      ['Elapsed', h('span', { class: 'live-elapsed', dataset: { startMs: exp.start_time_ms || 0 } }, fmtDuration(exp.elapsed_seconds))],
      ['Research phase', (S.snapshot.current_checkpoint || {}).last_verified || exp.phase || 'from live session/checkpoint'],
      ['Code revision', exp.code_revision || 'not recorded'],
      ['Computational budget', exp.computational_budget && Object.keys(exp.computational_budget).length ? JSON.stringify(exp.computational_budget) : 'not recorded'],
      ['Baseline config', exp.baseline || 'not recorded'],
      ['Candidate config', exp.candidate || 'not recorded'],
      ['Acceptance criteria', exp.acceptance_criteria || 'not recorded'],
      ['Verification', exp.correctness?.status || 'unknown'],
    ];
    card.appendChild(kv(metaPairs, true));

    card.appendChild(h('div', { class: 'section-label' }, 'Progress by arm'));
    const p = exp.progress || {};
    card.appendChild(h('div', { class: 'progress-top' },
      h('span', null, h('strong', null, 'Overall'), h('span', { class: 'muted' }, ` — ${p.method || 'derived workload units'}`)),
      h('span', { class: 'mono' }, p.indeterminate ? 'indeterminate total' : `${fmtNum(p.completed_units)} / ${fmtNum(p.expected_units)} ${p.unit || 'units'} (${pct(p.percent)})`)));
    if (!p.indeterminate) card.appendChild(progressBar(p.completed_units, p.expected_units, p.percent >= 100 ? 'good' : ''));
    else card.appendChild(h('div', { class: 'eta' }, 'Indeterminate: no measurable total workload found for this job.'));
    for (const arm of (exp.arms || [])) card.appendChild(renderProgressArm(arm));

    const eta = exp.eta || {};
    const etaBox = h('div', { class: 'eta' });
    etaBox.appendChild(h('strong', null, 'Estimated completion: '));
    if (eta.available) {
      etaBox.appendChild(document.createTextNode(`${fmtDuration(eta.eta_seconds)}${eta.eta_low_seconds != null ? ` (range ${fmtDuration(eta.eta_low_seconds)} – ${fmtDuration(eta.eta_high_seconds)})` : ''} · confidence ${eta.confidence} · ${eta.remaining_units ?? '?'} units remaining · throughput ${eta.throughput_units_per_min ?? '?'}/min`));
      etaBox.appendChild(h('div', { class: 'tiny' }, `Method: ${eta.method || '—'}; samples n=${eta.sample_n ?? 0}; median interval ${eta.interval_median_s ?? '—'}s; CV ${eta.interval_cv ?? '—'}. Deterministic estimate, not a statistical-significance prediction.`));
    } else {
      etaBox.appendChild(document.createTextNode(`indeterminate (${eta.reason || eta.status || 'insufficient data'})`));
    }
    card.appendChild(etaBox);

    if (exp.processes && exp.processes.length) {
      card.appendChild(h('div', { class: 'section-label' }, 'Associated OS processes'));
      card.appendChild(processTable(exp.processes.map(p => ({
        pid: p.pid, name: p.name, category: p.category, cpu_percent: p.cpu_percent,
        working_set_bytes: p.memory_bytes, associated_experiment: exp.id, status: 'running', command: '',
      })), true));
    }
    if (exp.jobs && exp.jobs.length) {
      card.appendChild(h('div', { class: 'section-label' }, 'OpenCode managed job'));
      card.appendChild(kv(exp.jobs.map(j => [`job ${j.id}`, `${j.status} · created ${fmtTime(j.created)} · updated ${fmtTime(j.updated)}${j.error_preview ? ' · error: ' + j.error_preview : ''}`]), true));
    }
    return card;
  }

  function renderLatestCompleted(latest) {
    const card = h('section', { class: 'card' });
    card.appendChild(h('div', { class: 'pill-row' }, h('span', { class: 'badge neutral' }, 'LATEST COMPLETED EXPERIMENT')));
    if (!latest) {
      card.appendChild(h('h2', { class: 'card-title' }, 'No completed experiment record found'));
      card.appendChild(h('div', { class: 'muted prose' }, 'Records unavailable or no completed closeout/experiment record has been parsed yet.'));
      return card;
    }
    card.appendChild(h('div', { class: 'card-head' },
      h('div', null,
        h('h2', { class: 'card-title' }, `${latest.id || '?'} · ${latest.title || 'Untitled'}`),
        h('div', { class: 'card-sub' }, `completed ${fmtTime(latest.completed_at)} (${fmtRel(latest.completed_at)}) · ${latest.completed_at_source || ''}`)),
      badge(latest.outcome_class || 'Recorded', toneFor(latest.tone))));
    card.appendChild(h('div', { class: 'section-label' }, 'Original hypothesis'));
    card.appendChild(quote(latest.hypothesis || 'Hypothesis not found in closeout/preregistration parser'));
    card.appendChild(h('div', { class: 'section-label' }, 'Recorded outcome'));
    card.appendChild(h('div', { class: 'alert ' + (latest.tone === 'bad' ? 'bad' : latest.tone === 'warn' ? 'warn' : '') }, latest.outcome || 'Not recorded'));
    const m = latest.metrics || {};
    const metricItems = [
      ['Primary metric', latest.primary_metric],
      ['Delta MP', m.delta_mp],
      ['MP 95% CI', m.mp_ci95 ? JSON.stringify(m.mp_ci95) : null],
      ['Delta spread', m.delta_spread],
      ['Spread 95% CI', m.spread_ci95 ? JSON.stringify(m.spread_ci95) : null],
      ['W-D-L control', m.wdl_control],
      ['W-D-L candidate', m.wdl_candidate],
      ['Sample', m.sample_size],
      ['Uncertainty method', latest.uncertainty],
      ['Acceptance status', latest.acceptance_status],
      ['Analysis status', latest.analysis_status],
    ];
    const mg = h('div', { class: 'metrics-grid' });
    for (const [label, rawValue] of metricItems) {
      let value = rawValue;
      if (value === null || value === undefined || value === '') value = 'not recorded';
      mg.appendChild(h('div', { class: 'metric' }, h('div', { class: 'label' }, label), h('div', { class: 'value' }, typeof value === 'object' ? JSON.stringify(value) : String(value))));
    }
    card.appendChild(mg);
    if (latest.conclusion && latest.conclusion !== latest.outcome) {
      card.appendChild(h('div', { class: 'section-label' }, 'Recorded conclusion excerpt'));
      card.appendChild(quote(latest.conclusion));
    }
    if (latest.next_action) card.appendChild(kv([['Recorded next action', latest.next_action]], true));
    if (latest.links?.length) card.appendChild(linkRow(latest.links));
    return card;
  }

  function processTable(procs, compact = false) {
    if (!procs || !procs.length) return h('div', { class: 'muted small' }, 'No processes matched.');
    const cols = compact
      ? ['PID', 'Name', 'Experiment', 'Category', 'CPU', 'Memory']
      : ['PID', 'PPID', 'Name', 'Experiment', 'Category', 'Elapsed', 'CPU %', 'Memory', 'Status', 'Command'];
    const table = h('table');
    const thead = h('thead', null, h('tr', null, cols.map(c => h('th', null, c))));
    const tbody = h('tbody');
    for (const p of procs) {
      const a = p.attribution || {};
      const exp = p.associated_experiment || '—';
      const status = p.status || (a.group === 'main_job' ? 'running (main job)' : a.group || 'observed');
      const row = h('tr', null,
        h('td', { class: 'mono' }, p.pid),
        compact ? null : h('td', { class: 'mono' }, p.ppid ?? '—'),
        h('td', null, p.name),
        h('td', null, exp),
        h('td', null, p.category || '—'),
        compact ? null : h('td', null, h('span', { class: 'live-elapsed', dataset: { startMs: p.creation_ms || 0 } }, fmtDuration(p.elapsed_seconds))),
        h('td', { class: 'mono' }, p.cpu_percent === null || p.cpu_percent === undefined ? '—' : Number(p.cpu_percent).toFixed(1)),
        h('td', { class: 'mono' }, fmtBytes(p.working_set_bytes)),
        compact ? null : h('td', null, status, p.attribution?.confidence ? h('span', { class: 'tiny' }, ` (${p.attribution.confidence})`) : null),
        compact ? null : h('td', { class: 'mono', title: p.command || '' }, (p.command || '—').slice(0, 120)));
      tbody.appendChild(row);
    }
    table.append(thead, tbody);
    return h('div', { class: 'table-wrap' }, table);
  }

  function renderProcesses() {
    const snap = S.snapshot;
    const p = snap.processes || {};
    const ps = snap.process_summary || {};
    const card = h('section', { class: 'card' });
    card.appendChild(h('div', { class: 'card-head' },
      h('div', null, h('h2', null, 'Live background processes'), h('div', { class: 'card-sub' }, `Main research ${ps.main_research || 0} · uncertain ${ps.uncertain || 0} · harness ${ps.harness || 0} · OpenCode runtime ${ps.opencode_service || 0} · updated ${fmtTime(ps.collected_at)}`)),
      h('div', { class: 'pill-row' }, h('span', { class: 'badge ' + (ps.main_research ? 'active' : 'neutral') }, `${ps.main_research || 0} research worker(s)`), h('span', { class: 'badge neutral' }, ps.gpu?.available ? 'GPU available' : 'GPU unavailable'))));
    card.appendChild(h('div', { class: 'section-label' }, 'Main research workloads'));
    card.appendChild(processTable(p.main_research || []));
    if ((p.uncertain || []).length) {
      card.appendChild(h('div', { class: 'section-label' }, 'Uncertain attribution (repository-related but not matched to active job)'));
      card.appendChild(processTable(p.uncertain || []));
    }
    card.appendChild(detailsBox('processes-harness', `Harness / infrastructure processes (${(p.harness || []).length})`,
      processTable(p.harness || [])));
    card.appendChild(detailsBox('processes-opencode', `OpenCode runtime / service processes (${(p.opencode_service || []).length})`,
      processTable(p.opencode_service || [])));
    if ((p.recent_ended || []).length) {
      card.appendChild(detailsBox('processes-ended', `Recently disappeared processes (${p.recent_ended.length})`,
        h('div', { class: 'tiny prose' }, p.recent_ended.map(x => `${x.last_seen} — ${x.observed}`).join('\n'))));
    }
    if (ps.gpu && !ps.gpu.available) card.appendChild(h('div', { class: 'tiny' }, `GPU telemetry: unavailable (${ps.gpu.reason || 'not configured'})`));
    return card;
  }

  function renderAgentStatus() {
    const m = S.snapshot.main || {};
    const st = S.snapshot.efficiency?.context || {};
    const al = S.snapshot.efficiency?.allowance || {};
    const card = h('section', { class: 'card' });
    card.appendChild(h('div', { class: 'card-head' },
      h('div', null, h('h2', null, 'Agent operational status'), h('div', { class: 'card-sub' }, `authoritative supervisor state machine · ${m.state_reason || ''}`)),
      badge(m.operational_state || 'UNKNOWN', m.operational_state === 'ACTIVE_RESEARCH' || m.operational_state === 'WAITING_FOR_COMPUTATION' ? 'active' : (m.operational_state === 'READY_TO_CONTINUE' ? 'good' : (['STOPPED', 'BLOCKED_REQUIRING_USER'].includes(m.operational_state) ? 'bad' : 'warn')))));
    card.appendChild(kv([
      ['Session', `${m.session_id || '—'} (source: ${m.session_id_source || '—'})`],
      ['Model / reasoning', (typeof m.model === 'object' ? `${m.model.providerID || ''}/${m.model.id || ''}` : (m.model || '—')) + ` · ${m.reasoning || '—'}`],
      ['Active turn', m.active === true ? 'running' : m.active === false ? 'idle' : 'unknown (API unavailable)'],
      ['Native goal', `${m.goal_status || 'unknown'}${m.goal_rounds != null ? ` · rounds ${m.goal_rounds}/${m.goal_max_rounds ?? '?'}` : ''}${m.goal_reason ? ' · ' + m.goal_reason : ''}`],
      ['Supervisor health', `${m.supervisor_health?.healthy ? 'healthy' : 'stale/unavailable'} · age ${m.supervisor_health?.state_file_age_seconds ?? '?'}s · controls: ${JSON.stringify(m.supervisor_health?.control || {})}`],
      ['Last assistant activity', m.last_activity?.assistant ? `${fmtTime(m.last_activity.assistant.time)} (${fmtRel(m.last_activity.assistant.time)}) · finish=${m.last_activity.assistant.finish ?? '?'}${(m.last_activity.assistant.tool_names || []).length ? ' · tools: ' + m.last_activity.assistant.tool_names.join(', ') : ''}` : 'not observed'],
      ['Last user/directive', m.last_activity?.user ? `user ${fmtRel(m.last_activity.user.time)}` : (m.last_activity?.synthetic ? `synthetic ${fmtRel(m.last_activity.synthetic.time)}: ${(m.last_activity.synthetic.text_preview || '').slice(0, 100)}` : 'not observed')],
      ['Checkpoint', `${m.checkpoint?.last_verified || 'unknown'} · file updated ${fmtRel(m.last_checkpoint_mtime)}`],
      ['Next action', m.checkpoint?.next_action || 'not extracted'],
      ['Last automatic continuation', m.last_automatic_continuation ? `${m.last_automatic_continuation.kind || 'continuation'} @ ${m.last_automatic_continuation.timestamp || '?'}` : 'none recorded'],
      ['Last recovery event', m.last_recovery_event ? JSON.stringify(m.last_recovery_event) : 'none recorded'],
      ['Pending directives', `${m.pending_directives?.count ?? '?'} pending`],
      ['Compaction', `${m.last_compaction_count ?? '?'} count${st.compacted ? ' · compacted' : ''}`],
      ['Context utilization', `${fmtNum(st.measured)} / ${fmtNum(st.limit)} (${pct(st.utilization_pct)})`],
      ['Subscription', al.meters ? Object.entries(al.meters).map(([k, v]) => `${k} ${v.percent}%${v.limited ? ' LIMITED' : ''}`).join(' · ') : 'unavailable'],
    ], true));
    return card;
  }

  function renderOverview() {
    const root = document.createDocumentFragment();
    root.appendChild(renderAgentStatus());
    root.appendChild(renderProcesses());
    return root;
  }

  function svgEl(tag, attrs = {}) {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined) e.setAttribute(k, v);
    return e;
  }
  function renderDeltaChart(records) {
    const pts = records.filter(r => typeof r.metrics?.delta_mp === 'number' && r.metrics?.mp_ci95 && r.metrics.mp_ci95.length === 2);
    if (!pts.length) return h('div', { class: 'muted small' }, 'No comparable delta-MP records with confidence intervals in the experiment register.');
    const W = Math.max(760, pts.length * 65 + 90), H = 270, padL = 56, padR = 20, padT = 18, padB = 48;
    const all = pts.flatMap(r => [r.metrics.delta_mp, r.metrics.mp_ci95[0], r.metrics.mp_ci95[1], 0]);
    let min = Math.min(...all), max = Math.max(...all);
    const span = Math.max(0.05, max - min); min -= span * 0.1; max += span * 0.1;
    const y = v => padT + (max - v) / (max - min) * (H - padT - padB);
    const x = i => padL + (i + 0.5) * ((W - padL - padR) / pts.length);
    const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': 'Delta match-point effect with 95% confidence intervals by experiment' });
    for (let g = 0; g <= 4; g++) {
      const val = min + (max - min) * g / 4;
      svg.appendChild(svgEl('line', { x1: padL, x2: W - padR, y1: y(val), y2: y(val), stroke: '#263141', 'stroke-width': 1 }));
      const t = svgEl('text', { x: padL - 7, y: y(val) + 4, fill: '#8b98aa', 'font-size': 10, 'text-anchor': 'end' });
      t.textContent = val.toFixed(2); svg.appendChild(t);
    }
    svg.appendChild(svgEl('line', { x1: padL, x2: W - padR, y1: y(0), y2: y(0), stroke: '#6b7a8f', 'stroke-width': 1.4, 'stroke-dasharray': '4 3' }));
    const groups = [...new Set(pts.map(r => r.config_group?.key || 'none'))];
    const color = g => PALETTE[groups.indexOf(g) % PALETTE.length];
    pts.forEach((r, i) => {
      const xc = x(i), c = r.metrics.mp_ci95;
      const col = color(r.config_group?.key || 'none');
      const g = svgEl('g');
      const tip = svgEl('title'); tip.textContent = `${r.id}: ΔMP ${r.metrics.delta_mp} CI [${c[0]}, ${c[1]}] · ${r.outcome_class}`;
      g.appendChild(tip);
      g.appendChild(svgEl('line', { x1: xc, x2: xc, y1: y(c[1]), y2: y(c[0]), stroke: col, 'stroke-width': 2, opacity: .85 }));
      g.appendChild(svgEl('line', { x1: xc - 4, x2: xc + 4, y1: y(c[1]), y2: y(c[1]), stroke: col, 'stroke-width': 2 }));
      g.appendChild(svgEl('line', { x1: xc - 4, x2: xc + 4, y1: y(c[0]), y2: y(c[0]), stroke: col, 'stroke-width': 2 }));
      g.appendChild(svgEl('circle', { cx: xc, cy: y(r.metrics.delta_mp), r: 4, fill: col, stroke: '#0c0f14', 'stroke-width': 1 }));
      const lab = svgEl('text', { x: xc, y: H - 20, fill: '#aebdce', 'font-size': 10, 'text-anchor': 'middle' });
      lab.textContent = r.id; g.appendChild(lab);
      svg.appendChild(g);
    });
    const box = h('div', { class: 'chart-box' }, svg);
    const leg = h('div', { class: 'chart-legend' });
    for (const gk of groups) {
      const grp = pts.find(r => (r.config_group?.key || 'none') === gk);
      leg.appendChild(h('span', null, h('i', { class: 'dot', style: `background:${color(gk)}` }), (grp.config_group?.label || 'unspecified').slice(0, 100)));
    }
    leg.appendChild(h('span', null, 'CI error bars; zero line dashed. Different colors = different benchmark-condition signatures; do not combine into one curve.'));
    box.appendChild(leg);
    return box;
  }

  function renderOutcomeSummary(records) {
    const counts = {};
    for (const r of records) counts[r.outcome_class || 'Recorded'] = (counts[r.outcome_class || 'Recorded'] || 0) + 1;
    const total = Math.max(1, records.length);
    const box = h('div');
    for (const [k, v] of Object.entries(counts).sort((a, b) => b[1] - a[1])) {
      const row = h('div', { class: 'progress-wrap' });
      row.appendChild(h('div', { class: 'progress-top' }, h('span', null, k), h('span', { class: 'mono' }, `${v} (${(100 * v / total).toFixed(1)}%)`)));
      const cls = ({ Accepted: 'good', Rejected: 'bad', Failed: 'bad', Aborted: 'bad', 'Pending validation': 'warn', Inconclusive: 'warn' })[k] || '';
      row.appendChild(progressBar(v, total, cls));
      box.appendChild(row);
    }
    return box;
  }

  function renderHistory() {
    const snap = S.snapshot;
    const hist = snap.history || {};
    const root = document.createDocumentFragment();
    const records = hist.experiments || [];
    const top = h('div', { class: 'grid two' });
    const c1 = h('section', { class: 'card' });
    c1.appendChild(h('h2', null, 'Effect size by experiment (delta match points, 95% CI)'));
    c1.appendChild(h('div', { class: 'tiny' }, 'Only records with numeric delta_mp and CI are plotted. Condition signatures are derived from recorded config text; records with different signatures are not combined.'));
    c1.appendChild(renderDeltaChart(records));
    const c2 = h('section', { class: 'card' });
    c2.appendChild(h('h2', null, 'Outcome classification counts'));
    c2.appendChild(renderOutcomeSummary(records));
    c2.appendChild(h('div', { class: 'section-label' }, 'Compatible condition groups'));
    c2.appendChild(h('div', { class: 'tiny prose' }, (hist.config_groups || []).map(g => `${g.key}: ${g.n} record(s) [${g.experiment_ids.join(', ')}] — ${g.label}`).join('\n') || 'No condition groups parsed.'));
    const c3 = h('section', { class: 'card' });
    c3.appendChild(h('h2', null, 'Hypothesis backlog / recent negative results'));
    c3.appendChild(h('div', { class: 'section-label' }, 'Backlog headings'));
    c3.appendChild(h('div', { class: 'tiny' }, (hist.backlog_headings || []).join(' · ') || 'No backlog headings parsed'));
    if (hist.backlog_excerpt) c3.appendChild(detailsBox('history-backlog', 'Backlog excerpt (source: HYPOTHESIS_BACKLOG.md)', h('div', { class: 'quote prose' }, hist.backlog_excerpt)));
    if (hist.negative_results_excerpt) c3.appendChild(detailsBox('history-negative', 'NEGATIVE_RESULTS.md excerpt', h('div', { class: 'quote prose' }, hist.negative_results_excerpt)));
    const c4 = h('section', { class: 'card' });
    c4.appendChild(h('h2', null, 'Cumulative validated baseline'));
    c4.appendChild(h('div', { class: 'tiny' }, 'No new validated improvement is inferred by this dashboard. Baseline excerpt from checkpoint / CHAMPION_REGISTRY:'));
    c4.appendChild(quote(snap.baseline_champion || 'not available'));
    if (snap.champion_registry_excerpt) c4.appendChild(detailsBox('history-champion', 'CHAMPION_REGISTRY.md excerpt', h('div', { class: 'quote prose' }, snap.champion_registry_excerpt)));
    top.append(c1, c2);
    root.appendChild(top);
    const mid = h('div', { class: 'grid equal' }); mid.append(c3, c4); root.appendChild(mid);

    const tableCard = h('section', { class: 'card' });
    tableCard.appendChild(h('div', { class: 'card-head' },
      h('div', null, h('h2', null, `Experiment history (${records.length} records)`), h('div', { class: 'card-sub' }, `${hist.record_count || 0} records parsed from docs/research/EXPERIMENTS.jsonl; parse issues: ${(hist.parse_issues || []).length}`)),
      h('div', { class: 'toolbar' },
        h('input', { id: 'history-search', type: 'search', placeholder: 'Search id, hypothesis, outcome, config…', value: S.search, oninput: e => { S.search = e.target.value; renderHistoryTable(); } }),
        (() => {
          const sel = h('select', { onchange: e => { S.outcomeFilter = e.target.value; renderHistoryTable(); } });
          for (const o of ['all', 'Accepted', 'Pending validation', 'Inconclusive', 'Rejected', 'Failed', 'Aborted', 'Recorded']) sel.appendChild(h('option', { value: o }, o === 'all' ? 'All outcomes' : o));
          sel.value = S.outcomeFilter; return sel;
        })())));
    const tw = h('div', { id: 'history-table-mount' });
    tableCard.appendChild(tw);
    root.appendChild(tableCard);
    setTimeout(() => renderHistoryTable(), 0);
    return root;
  }

  function renderHistoryTable() {
    const mount = $('#history-table-mount');
    if (!mount) return;
    const hist = S.snapshot?.history || {};
    const q = S.search.trim().toLowerCase();
    const records = (hist.experiments || []).filter(r => {
      if (S.outcomeFilter !== 'all' && r.outcome_class !== S.outcomeFilter) return false;
      if (!q) return true;
      return [r.id, r.hypothesis, r.outcome, r.config, r.primary_metric, r.date, r.next_action].join(' ').toLowerCase().includes(q);
    }).reverse();
    clear(mount);
    if (!records.length) { mount.appendChild(h('div', { class: 'muted' }, 'No matching experiment records.')); return; }
    const table = h('table');
    table.appendChild(h('thead', null, h('tr', null, ['ID', 'Date', 'Outcome', 'ΔMP (95% CI)', 'W-D-L control / candidate', 'Config signature', 'Recorded next action'].map(c => h('th', null, c)))));
    const tb = h('tbody');
    for (const r of records) {
      const m = r.metrics || {};
      const ci = m.mp_ci95 ? ` [${m.mp_ci95[0]}, ${m.mp_ci95[1]}]` : '';
      const delta = typeof m.delta_mp === 'number' ? `${m.delta_mp}${ci}` : '—';
      const row = h('tr', { class: 'expandable', onclick: () => { if (S.expanded.has(r.id)) S.expanded.delete(r.id); else S.expanded.add(r.id); renderHistoryTable(); } },
        h('td', { class: 'mono' }, r.id || '—'),
        h('td', null, r.date || '—'),
        h('td', null, badge(r.outcome_class || 'Recorded', toneFor(r.tone))),
        h('td', { class: 'mono' }, delta),
        h('td', null, `${m.wdl_control || '—'} / ${m.wdl_candidate || '—'}`),
        h('td', { class: 'tiny' }, (r.config_group?.key || '—')),
        h('td', { class: 'tiny' }, (r.next_action || '—').slice(0, 110)));
      tb.appendChild(row);
      if (S.expanded.has(r.id)) {
        const detail = h('tr', { class: 'detail-row' }, h('td', { colspan: 7 },
          h('div', { class: 'section-label' }, 'Hypothesis'),
          quote(r.hypothesis),
          kv([['Mechanism', r.mechanism], ['Config', r.config], ['Seeds', r.seeds], ['Primary metric', r.primary_metric], ['Uncertainty', r.uncertainty], ['Outcome', r.outcome], ['Artifact', r.artifact], ['Metrics JSON', r.metrics?.raw_metrics ? JSON.stringify(r.metrics.raw_metrics) : 'not recorded']], true),
          r.artifact ? linkRow([r.artifact]) : null));
        tb.appendChild(detail);
      }
    }
    table.appendChild(tb);
    mount.appendChild(h('div', { class: 'table-wrap' }, table));
  }

  function renderEfficiency() {
    const snap = S.snapshot;
    const ef = snap.efficiency || {};
    const ctx = ef.context || {};
    const al = ef.allowance || {};
    const tok = ef.tokens || {};
    const root = document.createDocumentFragment();
    const grid = h('div', { class: 'grid two' });
    const c1 = h('section', { class: 'card' });
    c1.appendChild(h('h2', null, 'Context window & cache'));
    const util = ctx.utilization_pct;
    const clim = util >= 90 ? 'bad' : util >= 75 ? 'warn' : '';
    c1.appendChild(h('div', { class: 'progress-top' }, h('span', null, 'Context utilization', h('span', { class: 'muted' }, ` (${ctx.collected_at ? fmtRel(ctx.collected_at) : 'unavailable'})`)), h('span', { class: 'mono' }, `${fmtNum(ctx.measured)} / ${fmtNum(ctx.limit)} (${pct(util)})`)));
    c1.appendChild(progressBar(ctx.estimated_total || 0, ctx.limit || 1, clim));
    c1.appendChild(kv([
      ['Estimated total', fmtNum(ctx.estimated_total)],
      ['Auto-compaction trigger', `${fmtNum(ctx.compaction_trigger)} · reserve ${fmtNum(ctx.reserve)}`],
      ['Compactions', `${ctx.compaction_count ?? '?'} (compacted=${ctx.compacted ?? '?'})`],
      ['Weighted cache hit (session)', pct(ctx.cache?.session?.hit_pct)],
      ['Session cache reads', fmtNum(ctx.cache?.session?.cache_read)],
      ['Session uncached input', fmtNum(ctx.cache?.session?.input)],
      ['Session cache writes', fmtNum(ctx.cache?.session?.cache_write)],
      ['Last request hit', pct(ctx.cache?.last?.hit_pct)],
      ['Cache misses', ctx.cache?.session?.misses ?? '—'],
      ['Last output / reasoning', `${ctx.last_output ?? '—'} / ${ctx.last_reasoning ?? '—'}`],
    ], true));
    c1.appendChild(h('div', { class: 'section-label' }, 'Active prompt bucket tokens'));
    const buckets = ctx.prompt?.buckets || [];
    c1.appendChild(h('div', { class: 'tiny prose' }, buckets.length ? buckets.map(b => `${b.id}: ${fmtNum(b.tokens)} tok (${b.count} items)`).join(' · ') : 'not available'));
    const c2 = h('section', { class: 'card' });
    c2.appendChild(h('h2', null, 'Subscription allowance (OpenCode Go)'));
    if (al.meters && Object.keys(al.meters).length) {
      for (const [name, m] of Object.entries(al.meters)) {
        const p = m.percent ?? 0;
        const proj = al.projection?.[name];
        c2.appendChild(h('div', { class: 'progress-top' }, h('span', null, name, m.limited ? ' ' + badge('LIMITED', 'bad') : ''), h('span', { class: 'mono' }, `${p}% · resets ${m.resets_at ? fmtTime(m.resets_at) : '?'} (${m.resets_in_seconds != null ? fmtDuration(m.resets_in_seconds) : '?'})`)));
        c2.appendChild(allowanceBar(p, m.limited ? 'bad' : p >= 80 ? 'warn' : '', m, proj));
        const eta = proj?.eta_hours_to_100;
        const rate = proj?.rate_pct_per_hour;
        const etaText = eta != null ? `ETA to 100% ${Number(eta).toFixed(1)} h` : (rate != null && rate <= 0 ? 'ETA to 100% none (rate <= 0; resets first)' : (proj ? 'ETA to 100% not reached before reset' : 'projection unavailable (needs accumulated snapshots)'));
        c2.appendChild(h('div', { class: 'tiny' }, proj ? `local snapshot rate ${rate ?? '?'} %/h · ${etaText} (${proj.samples} samples over ${proj.sample_window_hours} h)` : etaText));
      }
      c2.appendChild(h('div', { class: 'tiny' }, al.semantics || ''));
    } else c2.appendChild(h('div', { class: 'muted' }, 'Subscription telemetry unavailable or stale.'));
    c2.appendChild(h('div', { class: 'section-label' }, 'Compaction history'));
    c2.appendChild(h('div', { class: 'tiny' }, ef.compaction_history?.note || 'event history unavailable'));
    grid.append(c1, c2);
    root.appendChild(grid);
    const c3 = h('section', { class: 'card' });
    c3.appendChild(h('h2', null, 'Token consumption by session (local OpenCode DB)'));
    const rows = [];
    if (tok.main_session) rows.push({ ...tok.main_session, roleLabel: 'Main research' });
    if (tok.harness_session) rows.push({ ...tok.harness_session, roleLabel: 'Harness (configured)' });
    for (const s of (tok.other_sessions || []).slice(0, 8)) rows.push({ ...s, roleLabel: 'Other session' });
    const table = h('table');
    table.appendChild(h('thead', null, h('tr', null, ['Role', 'Session', 'Title', 'Input (uncached)', 'Cache read', 'Cache write', 'Output', 'Reasoning', 'Weighted cache hit', 'Updated'].map(x => h('th', null, x)))));
    const tb = h('tbody');
    for (const r of rows) {
      tb.appendChild(h('tr', null, h('td', null, r.roleLabel), h('td', { class: 'mono' }, r.id), h('td', null, r.title || '—'), h('td', { class: 'mono' }, fmtNum(r.input)), h('td', { class: 'mono' }, fmtNum(r.cache_read)), h('td', { class: 'mono' }, fmtNum(r.cache_write)), h('td', { class: 'mono' }, fmtNum(r.output)), h('td', { class: 'mono' }, fmtNum(r.reasoning)), h('td', { class: 'mono' }, pct(r.cache_hit_pct)), h('td', null, fmtRel(r.time_updated))));
    }
    table.appendChild(tb);
    const tokenDetails = [h('div', { class: 'table-wrap' }, table)];
    if (!tok.harness_session) tokenDetails.push(h('div', { class: 'tiny' }, `Harness session attribution: ${tok.harness_session_id_source || 'not configured (other sessions shown individually)'}`));
    tokenDetails.push(h('div', { class: 'tiny' }, 'Token fields are cumulative local session counters; cache hit = cacheRead / (uncached input + cacheRead + cacheWrite). Cost is not used as allowance proxy.'));
    c3.appendChild(detailsBox('efficiency-tokens', 'Session token table', ...tokenDetails));
    root.appendChild(c3);
    return root;
  }

  function foundationTone(status) {
    return ({ verified: 'good', failed: 'bad', stale: 'warn', unknown: 'neutral', not_applicable: 'neutral' })[status] || 'neutral';
  }

  function renderFoundation() {
    const snap = S.snapshot;
    const f = snap.foundation || {};
    const root = document.createDocumentFragment();
    if (!f.available) {
      const c = h('section', { class: 'card' });
      c.appendChild(h('h2', null, 'Foundation health unavailable'));
      c.appendChild(h('div', { class: 'muted prose' }, f.reason || 'Foundation collector has no data yet.'));
      root.appendChild(c);
      return root;
    }
    const counts = f.counts || {};
    const idn = f.production_identity || {};
    const grid = h('div', { class: 'grid two' });
    const c1 = h('section', { class: 'card' });
    c1.appendChild(h('h2', null, 'Production identity'));
    c1.appendChild(h('div', { class: 'pill-row' },
      badge(idn.current_status || 'unknown', /unverified|stale|dirty/.test(idn.current_status || '') ? 'warn' : 'good'),
      idn.fingerprint_sha256 ? h('span', { class: 'mono' }, `fp ${idn.fingerprint_sha256.slice(0, 12)}`) : null,
      badge(`worktree ${idn.worktree_status || '?'}`, idn.worktree_status === 'clean' ? 'good' : 'warn')));
    c1.appendChild(kv([
      ['Current production', idn.current_production_id || 'unknown'],
      ['Historical champion', idn.historical_champion || '—'],
      ['External comparator', idn.external_match_comparator || '—'],
      ['Experimental baseline', idn.experimental_baseline || '—'],
      ['Best unpromoted', idn.best_unpromoted_candidate || '—'],
      ['Source revision', idn.source_revision || '—'],
      ['Manifest generated', idn.manifest_generated_at || '—'],
      ['Identity drift', f.identity_drift ? `${f.identity_drift.status}${(f.identity_drift.changed_components || []).length ? ' · ' + f.identity_drift.changed_components.join(',') : ''}` : 'not checked'],
    ], true));
    if ((idn.known_divergences || []).length) {
      c1.appendChild(h('div', { class: 'section-label' }, 'Declared configuration divergences'));
      for (const d of idn.known_divergences) {
        c1.appendChild(h('div', { class: 'tiny prose' }, `${d.field}: champion=${JSON.stringify(d.historical_champion)} comparator=${JSON.stringify(d.m1425_comparator)} — ${d.reason}`));
      }
    }
    if (f.identity_drift && (f.identity_drift.file_differences || []).length) {
      c1.appendChild(h('div', { class: 'section-label' }, 'Identity file differences'));
      c1.appendChild(h('div', { class: 'tiny prose' }, f.identity_drift.file_differences.slice(0, 12).map(x => `${x.status} ${x.path}`).join('\n')));
    }

    const c2 = h('section', { class: 'card' });
    c2.appendChild(h('h2', null, 'Foundational health (no composite score)'));
    c2.appendChild(h('div', { class: 'pill-row' },
      ...['verified', 'failed', 'unknown', 'stale', 'not_applicable'].map(k => badge(`${k}: ${counts[k] ?? 0}`, foundationTone(k)))));
    const blockers = f.production_release_blockers || [];
    c2.appendChild(kv([
      ['Register validation', (f.register_validation?.ok ? 'ok' : 'errors: ' + (f.register_validation?.errors || []).slice(0, 3).join('; '))],
      ['Release blockers', blockers.length ? blockers.join(', ') : 'none'],
      ['Outstanding remediation', `${(f.outstanding_remediation || []).length} item(s)`],
      ['Basis', f.basis || '—'],
    ], true));
    if ((f.active_experiment_restrictions || []).length) {
      c2.appendChild(h('div', { class: 'section-label' }, 'Active experiment restrictions'));
      for (const r of f.active_experiment_restrictions) {
        c2.appendChild(h('div', { class: 'tiny prose' }, `${r.restriction} — ${r.why || ''} (removal: ${r.removal_condition || '?'})`));
      }
    }
    const roi = f.roi || {};
    c2.appendChild(h('div', { class: 'section-label' }, 'Research ROI indicators (descriptive)'));
    c2.appendChild(h('div', { class: 'tiny prose' },
      `registered experiments: ${roi.registered_experiments ?? '?'}\noutcomes: ${JSON.stringify(roi.outcome_counts || {})}\n` +
      `verification records: ${roi.verification_records ?? '?'} ${JSON.stringify(roi.verification_statuses || {})}\n` +
      `recorded game-total search ms sum: ${roi.recorded_game_total_search_ms_sum ?? '?'} (${roi.records_with_search_time ?? 0} records)\n` +
      (roi.cautions || []).join('\n')));
    grid.append(c1, c2);
    root.appendChild(grid);

    const tableCard = h('section', { class: 'card' });
    tableCard.appendChild(h('h2', null, `Remediation items (${(f.items || []).length})`));
    const table = h('table');
    table.appendChild(h('thead', null, h('tr', null, ['ID', 'Title', 'Register', 'Health', 'Severity', 'Blocker', 'Verification records'].map(x => h('th', null, x)))));
    const tb = h('tbody');
    for (const it of (f.items || [])) {
      const recs = (it.verification_records || []).map(r => `${r.check_id}:${r.status}/${r.freshness}`).join(' · ') || '—';
      tb.appendChild(h('tr', null,
        h('td', { class: 'mono' }, it.id),
        h('td', null, it.title),
        h('td', null, it.register_status),
        h('td', null, badge(it.foundation_status, foundationTone(it.foundation_status))),
        h('td', null, it.severity || '—'),
        h('td', null, it.release_blocker ? badge('BLOCKER', 'bad') : '—'),
        h('td', { class: 'tiny' }, recs)));
    }
    table.appendChild(tb);
    tableCard.appendChild(h('div', { class: 'table-wrap' }, table));
    root.appendChild(tableCard);

    const subCard = h('section', { class: 'card' });
    subCard.appendChild(detailsBox('foundation-subsystems', `Subsystem coverage (${(f.subsystems || []).length})`,
      (() => {
        const st = h('table');
        st.appendChild(h('thead', null, h('tr', null, ['Subsystem', 'Name', 'Health', 'Related items', 'Coverage'].map(x => h('th', null, x)))));
        const sb = h('tbody');
        for (const s of (f.subsystems || [])) {
          sb.appendChild(h('tr', null,
            h('td', { class: 'mono' }, s.id),
            h('td', null, s.name),
            h('td', null, badge(s.foundation_status, foundationTone(s.foundation_status))),
            h('td', { class: 'mono' }, (s.related_items || []).join(', ')),
            h('td', { class: 'tiny' }, s.verification_coverage || '—')));
        }
        st.appendChild(sb);
        return h('div', { class: 'table-wrap' }, st);
      })()));
    root.appendChild(subCard);
    return root;
  }

  function renderSystem() {
    return renderGitSync();
  }

  function gitSyncTone(g) {
    if (!g.available) return 'neutral';
    const st = g.effective_status || g.status || 'unknown';
    if (g.halted || st === 'blocked') return 'bad';
    if (st === 'error' || g.consecutive_failures) return 'warn';
    if (g.overdue) return 'warn';
    if (st === 'pending_next_sync' || st === 'branch_changed_since_sync') return 'warn';
    if (st === 'pushed' || st === 'up_to_date') return 'good';
    return 'neutral';
  }

  function renderGitSync() {
    const g = S.snapshot.git_sync || {};
    const card = h('section', { class: 'card' });
    card.appendChild(h('h2', null, 'Git synchronization (existing scheduler, 30-min throttle)'));
    if (!g.available) {
      card.appendChild(h('div', { class: 'pill-row' }, badge('unavailable', 'warn')));
      card.appendChild(h('div', { class: 'muted prose' }, 'Git sync state unavailable: ' + (g.reason || 'state file not yet written')));
      return card;
    }
    card.appendChild(h('div', { class: 'pill-row' },
      badge(g.effective_status || g.status || 'unknown', gitSyncTone(g)),
      g.halted ? badge('HALTED', 'bad') : null,
      g.overdue ? badge('OVERDUE', 'warn') : null,
      g.branch ? h('span', { class: 'mono' }, g.branch) : null));
    card.appendChild(kv([
      ['Remote', g.remote || '-'],
      ['Branch role', g.branch_role || '-'],
      ['Protected integration branches', (g.protected_branches || []).join(', ') || 'main'],
      ['State snapshot branch/HEAD', `${g.branch || '-'} @ ${(g.local_head || '-').slice(0, 12)}`],
      ['Current local branch/HEAD', `${g.current_branch || g.branch || '-'} @ ${(g.current_local_head || g.local_head || '-').slice(0, 12)}`],
      ['Branch changed since last sync', g.branch_changed_since_sync ? 'yes (next sync refreshes state)' : 'no'],
      ['Remote HEAD', (g.remote_head || '-').slice(0, 12)],
      ['Ahead at last sync', g.ahead_count ?? '-'],
      ['Unpushed commits since last sync', g.unpushed_since_last_sync ?? (g.local_head_changed_since_sync ? 'yes (pending)' : '0')],
      ['Last attempt', g.last_attempt_at ? `${fmtTime(g.last_attempt_at)} (${fmtRel(g.last_attempt_at)})` : '-'],
      ['Last success', g.last_success_at ? `${fmtTime(g.last_success_at)} (${fmtRel(g.last_success_at)})` : '-'],
      ['Last push', g.last_push_at ? `${fmtTime(g.last_push_at)} (${fmtRel(g.last_push_at)})` : '-'],
      ['Stop reason', g.stop_reason || 'none'],
      ['Consecutive failures', g.consecutive_failures ?? 0],
      ['Last error', g.last_error || 'none'],
      ['Policy violations', (g.policy_violations || []).slice(0, 5).join('; ') || 'none'],
      ['Auto-push policy', 'never main; allow develop, harness/*, explicitly designated research/*'],
      ['State path', g.state_path || '-'],
    ], true));
    if ((g.last_pushed_commits || []).length) {
      card.appendChild(h('div', { class: 'section-label' }, `Last pushed commits (${g.last_pushed_commits.length})`));
      card.appendChild(h('div', { class: 'tiny mono' }, g.last_pushed_commits.slice(0, 10).join('\n')));
    }
    return card;
  }

  async function fetchTree() {
    if (S.treeLoading) return;
    S.treeLoading = true;
    try {
      const r = await fetch('/api/tree', { cache: 'no-store' });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status));
      S.tree = j;
      S.treeAt = Date.now();
      S.treeError = null;
    } catch (e) {
      S.treeError = String((e && e.message) || e);
    } finally {
      S.treeLoading = false;
      if (S.view === 'tree') render();
    }
  }

  function layoutRadialTree(tree) {
    const nodes = tree.nodes || {};
    const root = tree.root || 'ROOT';
    const children = new Map();
    for (const [id, n] of Object.entries(nodes)) {
      children.set(id, (n.children || []).filter(c => nodes[c]));
    }
    const leaves = [];
    const intervals = new Map();
    function collect(id) {
      const ch = children.get(id) || [];
      if (!ch.length) {
        const idx = leaves.length;
        leaves.push(id);
        intervals.set(id, [idx, idx]);
        return [idx, idx];
      }
      let start = null;
      let end = null;
      for (const c of ch) {
        const r = collect(c);
        if (start === null) start = r[0];
        end = r[1];
      }
      intervals.set(id, [start, end]);
      return [start, end];
    }
    collect(root);
    const totalLeaves = Math.max(1, leaves.length);
    const pos = new Map();
    function place(id, depth) {
      const [start, end] = intervals.get(id) || [0, 0];
      const mid = (start + end) / 2;
      const angle = -Math.PI / 2 + (mid + 0.5) * 2 * Math.PI / totalLeaves;
      const radius = depth === 0 ? 0 : 120 + depth * 130;
      pos.set(id, { angle, depth, radius, x: Math.cos(angle) * radius, y: Math.sin(angle) * radius });
    }
    place(root, 0);
    for (const id of Object.keys(nodes)) {
      if (!pos.has(id)) place(id, 2);
    }
    return { nodes, root, children, pos, leaves: totalLeaves };
  }

  function treeNodeRadius(node, depth) {
    if (node && node.kind === 'root') return 9;
    if (depth != null) return depth <= 1 ? 5 : (depth <= 3 ? 4 : 3.2);
    return 4;
  }

  function treeStatusLabel(n) {
    const status = n.status || 'unknown';
    const summary = n.summary || '';
    // Blocked because the Tier 0 feasibility census itself failed its frozen
    // trigger (e.g. decision token blocked_tier0_*_infeasible) — not a
    // parent-gate block, so register the Tier 0 failure alongside blocked.
    if (status === 'blocked' && /blocked_tier0|tier_?0_[a-z_]*infeasible/i.test(summary)) {
      return 'blocked (fail @ T0)';
    }
    if (status === 'fail') {
      if (n.tier != null) return `fail @ T${n.tier}`;
      if (/tier\s*1/i.test(summary)) return 'fail @ T1';
      if (/tier\s*2/i.test(summary)) return 'fail @ T2';
      if (/tier\s*0/i.test(summary)) return 'fail @ T0';
    }
    if (status === 'stopped') {
      if (n.tier != null) return `fail @ T${n.tier}`;
      if (/prune_tier1|failed.*tier\s*1/i.test(summary)) return 'fail @ T1';
      return 'stopped (pre-run)';
    }
    return status;
  }

  function treeDependencyChain(nodes, id) {
    const chain = [];
    const seen = new Set();
    let cur = id;
    while (cur && nodes[cur] && !seen.has(cur)) {
      seen.add(cur);
      chain.unshift(cur);
      cur = nodes[cur].parent;
    }
    return chain;
  }

  function selectTreeNode(id) {
    const nodes = S.tree?.nodes || {};
    for (const cid of treeDependencyChain(nodes, id)) S.treeExpanded.add(cid);
    S.treeSelected = id;
    render();
  }

  function renderTreeNodeDetail(nodes, id) {
    const detail = h('aside', { class: 'tree-detail card' });
    const selected = id && nodes[id];
    if (!selected) {
      detail.appendChild(h('h2', null, 'Select a node'));
      detail.appendChild(h('div', { class: 'muted small' }, 'Click a circle or a list row to inspect its status, area, parent, dependency chain, children, and evidence. Graph: scroll to zoom, drag to pan.'));
      return detail;
    }
    const n = selected;
    detail.appendChild(h('h2', null, n.title || n.id));
    const statusLabel = treeStatusLabel(n);
    detail.appendChild(h('div', { class: 'pill-row' },
      badge(statusLabel, n.status === 'success' ? 'good' : ((n.status === 'fail' || statusLabel.includes('fail @')) ? 'bad' : (n.status === 'running' ? 'warn' : 'neutral'))),
      n.kind === 'root' ? badge('root', 'neutral') : badge(n.area || 'area', 'neutral'),
      (n.tier != null && n.status !== 'fail' && n.status !== 'stopped') ? badge('tier ' + n.tier, 'neutral') : null));
    detail.appendChild(kv([
      ['ID', n.id],
      ['Parent', n.parent || '?'],
      ['Children', String((n.children || []).filter(c => nodes[c]).length)],
      ['Updated', n.updated_at ? `${fmtTime(n.updated_at)} (${fmtRel(n.updated_at)})` : '?'],
      ['Artifacts', String((n.artifacts || []).length)],
    ], true));
    const chain = treeDependencyChain(nodes, n.id);
    detail.appendChild(h('div', { class: 'section-label' }, 'Dependency chain (root ? node)'));
    const chainRow = h('div', { class: 'dependency-chain' });
    chain.forEach((cid, i) => {
      if (i) chainRow.appendChild(h('span', { class: 'muted' }, ' ? '));
      chainRow.appendChild(h('button', { class: 'link-btn' + (cid === n.id ? ' current' : ''), onclick: () => selectTreeNode(cid) }, cid));
    });
    detail.appendChild(chainRow);
    const kids = (n.children || []).filter(c => nodes[c]);
    if (kids.length) {
      detail.appendChild(h('div', { class: 'section-label' }, `Direct children (${kids.length})`));
      const kr = h('div', { class: 'child-links' });
      for (const cid of kids) {
        const cn = nodes[cid];
        kr.appendChild(h('button', { class: 'link-btn', onclick: () => selectTreeNode(cid), title: cn.title || cid },
          `${cid} [${cn.status}]`));
      }
      detail.appendChild(kr);
    }
    if (n.summary) detail.appendChild(h('div', { class: 'section-label' }, 'Evidence / notes'));
    if (n.summary) detail.appendChild(h('div', { class: 'tiny prose' }, n.summary));
    if (n.artifacts?.length) {
      detail.appendChild(h('div', { class: 'section-label' }, 'Artifacts'));
      detail.appendChild(linkRow(n.artifacts));
    }
    return detail;
  }

  function highlightedText(text, query, cls = 'search-hit') {
    const str = String(text ?? '');
    const needle = String(query || '').trim().toLowerCase();
    if (!needle) return str;
    const lower = str.toLowerCase();
    const parts = [];
    let i = 0;
    for (;;) {
      const idx = lower.indexOf(needle, i);
      if (idx < 0) { if (i < str.length) parts.push(document.createTextNode(str.slice(i))); break; }
      if (idx > i) parts.push(document.createTextNode(str.slice(i, idx)));
      parts.push(h('mark', { class: cls }, str.slice(idx, idx + needle.length)));
      i = idx + needle.length;
    }
    return parts;
  }

  function resetTreeListScroll() {
    const el = document.getElementById('tree-list-scroll');
    if (el) el.scrollTop = 0;
  }

  function renderTreeList(tree) {
    const nodes = tree.nodes || {};
    const allNodes = Object.values(nodes);
    const qRaw = (S.treeSearch || '').trim();
    const q = qRaw.toLowerCase();
    const statusFilter = S.treeStatusFilter || '';
    const areaFilter = S.treeAreaFilter || '';
    const statusCounts = new Map();
    const areaCounts = new Map();
    for (const n of allNodes) {
      const label = treeStatusLabel(n);
      statusCounts.set(label, (statusCounts.get(label) || 0) + 1);
      const area = n.area || '—';
      areaCounts.set(area, (areaCounts.get(area) || 0) + 1);
    }
    const statusOrder = ['proposed', 'running', 'success', 'fail @ T0', 'blocked (fail @ T0)', 'fail @ T1', 'fail @ T2', 'fail', 'inconclusive', 'stopped (pre-run)', 'blocked', 'excluded'];
    const statusEntries = [...statusCounts.entries()].sort((a, b) => {
      const ia = statusOrder.indexOf(a[0]), ib = statusOrder.indexOf(b[0]);
      return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib) || a[0].localeCompare(b[0]);
    });
    const areaEntries = [...areaCounts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
    function facetRow(label, entries, activeValue, onPick) {
      return h('div', { class: 'facet-row' },
        h('span', { class: 'facet-label' }, label),
        entries.map(([value, count]) => h('button', {
          class: 'btn facet-chip' + (value === activeValue ? ' active' : ''),
          'aria-pressed': String(value === activeValue),
          onclick: () => onPick(value === activeValue ? '' : value),
        }, `${value} (${count})`)));
    }
    const rows = allNodes.filter(n => {
      if (statusFilter && treeStatusLabel(n) !== statusFilter) return false;
      if (areaFilter && (n.area || '—') !== areaFilter) return false;
      if (!q) return true;
      return [n.id, n.title, n.status, treeStatusLabel(n), n.area, n.parent, n.tier, n.summary].join(' ').toLowerCase().includes(q);
    }).sort((a, b) => {
      const key = S.treeSortKey || 'updated_at';
      const dir = S.treeSortDir || -1;
      const val = (n) => key === 'updated_at' ? (n.updated_at || '') : key === 'status' ? treeStatusLabel(n) : String(n[key] || '');
      const c = String(val(a)).localeCompare(String(val(b)));
      if (c !== 0) return c * dir;
      return String(a.id).localeCompare(String(b.id));
    });
    const sortDefault = (S.treeSortKey || 'updated_at') === 'updated_at' && (S.treeSortDir || -1) < 0;
    const toolbar = h('div', { class: 'tree-list-toolbar' },
      h('input', { id: 'tree-list-search', type: 'search', placeholder: 'Search id, title, status, area, parent, summary...', value: S.treeSearch, oninput: (e) => { S.treeSearch = e.target.value; S.treeListLimit = 200; render(); resetTreeListScroll(); } }),
      h('span', { class: 'tiny' }, `${rows.length} of ${allNodes.length} nodes · ${sortDefault ? 'most recently updated first' : `sorted by ${(S.treeSortKey || 'updated_at')} ${(S.treeSortDir || -1) > 0 ? 'ascending' : 'descending'}`}`),
      (qRaw || statusFilter || areaFilter) ? h('button', { class: 'btn', onclick: () => { S.treeSearch = ''; S.treeStatusFilter = ''; S.treeAreaFilter = ''; S.treeListLimit = 200; render(); resetTreeListScroll(); } }, 'Clear filters') : null);
    const facets = h('div', null,
      facetRow('Status', statusEntries, statusFilter, (v) => { S.treeStatusFilter = v; S.treeListLimit = 200; render(); resetTreeListScroll(); }),
      facetRow('Area', areaEntries, areaFilter, (v) => { S.treeAreaFilter = v; S.treeListLimit = 200; render(); resetTreeListScroll(); }));
    const sortableCols = [['updated_at', 'Updated'], ['id', 'ID'], ['status', 'Status'], ['area', 'Area'], ['parent', 'Parent']];
    const thead = h('thead', null, h('tr', null,
      sortableCols.map(([key, label]) => {
        const active = (S.treeSortKey || 'updated_at') === key;
        return h('th', active ? { 'aria-sort': (S.treeSortDir || -1) > 0 ? 'ascending' : 'descending' } : null,
          h('button', {
            class: 'sort-btn',
            onclick: () => {
              if (active) S.treeSortDir = -((S.treeSortDir || -1));
              else { S.treeSortKey = key; S.treeSortDir = key === 'updated_at' ? -1 : 1; }
              S.treeListLimit = 200; render(); resetTreeListScroll();
            },
          }, label + (active ? ((S.treeSortDir || -1) > 0 ? ' ▲' : ' ▼') : '')));
      }),
      h('th', null, 'Title'), h('th', null, 'Summary')));
    const table = h('table');
    table.appendChild(thead);
    const tb = h('tbody');
    const visible = rows.slice(0, S.treeListLimit || 200);
    for (const n of visible) {
      const color = TREE_STATUS_COLORS[n.status] || TREE_STATUS_COLORS.unknown;
      const row = h('tr', {
        class: 'expandable' + (S.treeSelected === n.id ? ' selected' : ''), tabindex: '0',
        onclick: () => selectTreeNode(n.id),
        onkeydown: (e) => {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectTreeNode(n.id); }
          else if (['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(e.key)) {
            e.preventDefault();
            const sibs = Array.from(e.currentTarget.parentNode.querySelectorAll('tr[tabindex="0"]'));
            const idx = sibs.indexOf(e.currentTarget);
            const next = e.key === 'ArrowDown' ? sibs[idx + 1] : e.key === 'ArrowUp' ? sibs[idx - 1] : e.key === 'Home' ? sibs[0] : sibs[sibs.length - 1];
            if (next) next.focus();
          }
        },
      },
        h('td', { class: 'tiny' }, n.updated_at ? `${fmtTime(n.updated_at)} · ${fmtRel(n.updated_at)}` : '—'),
        h('td', { class: 'mono' }, highlightedText(n.id, qRaw)),
        h('td', null, h('span', { class: 'legend-dot', style: `background:${color};display:inline-block;margin-right:4px` }), treeStatusLabel(n)),
        h('td', { class: 'tiny' }, highlightedText(n.area || '—', qRaw)),
        h('td', { class: 'mono' }, highlightedText(n.parent || '—', qRaw)),
        h('td', null, highlightedText(n.title || '', qRaw)),
        h('td', { class: 'tiny' }, highlightedText(String(n.summary || '').slice(0, 160), qRaw)));
      tb.appendChild(row);
    }
    if (!visible.length) tb.appendChild(h('tr', null, h('td', { colspan: 7 }, 'No matching nodes. Try clearing search or facet filters.')));
    table.appendChild(tb);
    const listMain = h('div', { class: 'tree-list-main' }, toolbar, facets, h('div', { id: 'tree-list-scroll', class: 'table-wrap tree-list-table' }, table));
    if (rows.length > visible.length) {
      listMain.appendChild(h('div', { class: 'tree-list-more' },
        h('button', { class: 'btn', onclick: () => { S.treeListLimit = (S.treeListLimit || 200) + 200; render(); } }, `Show more (${rows.length - visible.length} remaining)`)));
    }
    return h('div', { class: 'tree-list-layout' }, listMain, renderTreeNodeDetail(nodes, S.treeSelected));
  }

  function focusTreeRowById(id) {
    const el = Array.from(document.querySelectorAll('.tree-row')).find(r => r.dataset.treeId === id);
    if (el) el.focus({ preventScroll: true });
    return el;
  }

  function renderTreeOutline(tree) {
    const nodes = tree.nodes || {};
    const root = tree.root || 'ROOT';
    const chainSet = new Set(S.treeSelected ? treeDependencyChain(nodes, S.treeSelected) : []);
    const wrap = h('div', { class: 'tree-outline', id: 'tree-outline-scroll', role: 'tree' });
    function addNode(id, depth, container) {
      const n = nodes[id];
      if (!n) return;
      const kids = (n.children || []).filter(c => nodes[c]);
      const hasKids = kids.length > 0;
      const open = S.treeExpanded.has(id);
      const color = n.kind === 'root' ? '#9aa4b2' : (TREE_STATUS_COLORS[n.status] || TREE_STATUS_COLORS.unknown);
      const row = h('div', {
        class: 'tree-row' + (S.treeSelected === id ? ' selected' : '') + (chainSet.has(id) ? ' on-chain' : ''),
        style: `padding-left:${8 + depth * 16}px`,
        role: 'treeitem',
        'aria-level': String(depth + 1),
        'aria-expanded': hasKids ? String(open) : undefined,
        'aria-selected': String(S.treeSelected === id),
        tabindex: '0',
        dataset: { treeId: id },
        onclick: (e) => { if (e.target.closest('button.tree-toggle')) return; selectTreeNode(id); },
        onkeydown: (e) => {
          if (e.target.closest && e.target.closest('button.tree-toggle') && e.key !== 'Tab') return;
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectTreeNode(id); focusTreeRowById(id); }
          else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
            e.preventDefault();
            const rowsAll = Array.from(document.querySelectorAll('#tree-outline-scroll .tree-row'));
            const idx = rowsAll.indexOf(e.currentTarget);
            const next = e.key === 'ArrowDown' ? rowsAll[idx + 1] : rowsAll[idx - 1];
            if (next) next.focus();
          } else if (e.key === 'ArrowRight') {
            if (hasKids && !open) { e.preventDefault(); S.treeExpanded.add(id); render(); focusTreeRowById(id); }
          } else if (e.key === 'ArrowLeft') {
            if (hasKids && open) { e.preventDefault(); S.treeExpanded.delete(id); render(); focusTreeRowById(id); }
            else if (n.parent) { e.preventDefault(); focusTreeRowById(n.parent); }
          }
        },
      },
        hasKids ? h('button', {
          class: 'tree-toggle',
          title: open ? 'Collapse branch' : 'Expand branch',
          onclick: (e) => {
            e.stopPropagation();
            if (open) S.treeExpanded.delete(id); else S.treeExpanded.add(id);
            render();
            const rowEl = focusTreeRowById(id);
            const t = rowEl && rowEl.querySelector('button.tree-toggle');
            if (t) t.focus({ preventScroll: true });
          },
        }, open ? '?' : '?') : h('span', { class: 'tree-toggle-spacer' }, '?'),
        h('span', { class: 'legend-dot tree-row-dot', style: `background:${color}` }),
        h('span', { class: 'mono tree-row-id' }, id),
        h('span', { class: 'tree-row-status' }, treeStatusLabel(n)),
        h('span', { class: 'tree-row-area' }, n.area || ''),
        h('span', { class: 'tree-row-title' }, n.title || ''),
        h('span', { class: 'tree-row-updated tiny' }, n.updated_at ? fmtRel(n.updated_at) : ''));
      container.appendChild(row);
      if (hasKids && open) {
        const childWrap = h('div', { class: 'tree-children' });
        for (const cid of kids) addNode(cid, depth + 1, childWrap);
        container.appendChild(childWrap);
      }
    }
    addNode(root, 0, wrap);
    return wrap;
  }

  function renderTreeView() {
    const root = h('div', { class: 'tree-view' });
    const head = h('div', { class: 'tree-toolbar' },
      h('div', null,
        h('h2', { class: 'page-title', style: 'margin-bottom:4px' }, 'Experiment tree'),
        h('div', { class: 'tiny' }, S.tree ? `${Object.keys(S.tree.nodes || {}).length} nodes · updated ${S.tree.tree_updated_at || 'unknown'} · fetched ${fmtRel(new Date(S.treeAt).toISOString())}` : 'Loading experiment tree...')));
    if (!S.tree && !S.treeError) {
      root.appendChild(head);
      root.appendChild(h('div', { class: 'card muted' }, 'Loading experiment tree...'));
      return root;
    }
    if (!S.tree) {
      root.appendChild(head);
      root.appendChild(h('div', { class: 'card alert bad' }, 'Unable to load experiment tree: ' + S.treeError));
      root.appendChild(h('button', { class: 'btn', onclick: () => fetchTree() }, 'Retry'));
      return root;
    }
    const counts = new Map();
    for (const n of Object.values(S.tree.nodes || {})) {
      const label = treeStatusLabel(n);
      const color = n.status === 'root' ? '#9aa4b2' : (TREE_STATUS_COLORS[n.status] || TREE_STATUS_COLORS.unknown);
      const cur = counts.get(label) || { count: 0, color };
      cur.count += 1;
      counts.set(label, cur);
    }
    const legend = h('div', { class: 'tree-legend' });
    const statusOrder = ['proposed', 'running', 'success', 'fail @ T0', 'blocked (fail @ T0)', 'fail @ T1', 'fail @ T2', 'fail', 'inconclusive', 'stopped (pre-run)', 'blocked', 'excluded'];
    const allLabels = [...new Set([...statusOrder, ...counts.keys()])].filter(l => counts.has(l));
    for (const label of allLabels) {
      const entry = counts.get(label);
      legend.appendChild(h('span', { class: 'legend-item' },
        h('span', { class: 'legend-dot', style: `background:${entry.color}` }),
        `${label} (${entry.count})`));
    }
    const viewToggle = h('div', { class: 'tree-controls' },
      h('button', { class: 'btn' + (S.treeMode !== 'list' ? ' active' : ''), onclick: () => { S.treeMode = 'tree'; render(); } }, 'Tree'),
      h('button', { class: 'btn' + (S.treeMode === 'list' ? ' active' : ''), onclick: () => { S.treeMode = 'list'; render(); } }, 'List'));
    head.appendChild(viewToggle);
    if (S.treeMode !== 'list') {
      const allWithChildren = Object.values(S.tree.nodes || {}).filter(n => (n.children || []).length).map(n => n.id);
      head.appendChild(h('div', { class: 'tree-controls' },
        h('button', { class: 'btn', onclick: () => { S.treeExpanded = new Set(allWithChildren); render(); } }, 'Expand all'),
        h('button', { class: 'btn', onclick: () => { S.treeExpanded = new Set([S.tree.root || 'ROOT']); render(); } }, 'Collapse all')));
    }
    head.appendChild(legend);
    root.appendChild(head);
    if (S.treeMode === 'list') {
      root.appendChild(renderTreeList(S.tree));
      return root;
    }
    root.appendChild(h('div', { class: 'tree-layout' }, renderTreeOutline(S.tree), renderTreeNodeDetail(S.tree.nodes, S.treeSelected)));
    return root;
  }

  function updateTreeTransform() {
    const g = document.querySelector('.tree-svg > g');
    if (!g) return;
    const t = S.treeTransform;
    g.setAttribute('transform', `translate(${t.tx.toFixed(2)} ${t.ty.toFixed(2)}) scale(${t.k.toFixed(4)})`);
  }

  const PRESERVED_SCROLL_SELECTORS = ['#tree-outline-scroll', '#tree-list-scroll', '.tree-detail'];

  function captureScrollPositions(contentNode) {
    const saved = { x: window.scrollX || 0, y: window.scrollY || 0, panes: {} };
    for (const sel of PRESERVED_SCROLL_SELECTORS) {
      const el = contentNode.querySelector(sel);
      if (el) saved.panes[sel] = { top: el.scrollTop || 0, left: el.scrollLeft || 0 };
    }
    return saved;
  }

  function restoreScrollPositions(contentNode, saved) {
    if (!saved) return;
    for (const [sel, pos] of Object.entries(saved.panes || {})) {
      const el = contentNode.querySelector(sel);
      if (el) { el.scrollTop = pos.top; el.scrollLeft = pos.left; }
    }
    window.scrollTo(saved.x || 0, saved.y || 0);
  }

  function render() {
    const contentNode = $('#content');
    const savedScroll = captureScrollPositions(contentNode);
    renderHeader();
    renderAlerts();
    const active = document.activeElement;
    let focusState = null;
    if (active && active.id && contentNode.contains(active)) {
      focusState = { id: active.id, start: null, end: null };
      try {
        if (typeof active.selectionStart === 'number') {
          focusState.start = active.selectionStart;
          focusState.end = active.selectionEnd;
        }
      } catch (_) {}
    }
    clear(contentNode);
    if (!S.snapshot) {
      contentNode.appendChild(renderStatusStrip());
      contentNode.appendChild(h('div', { class: 'card' },
        h('div', { class: 'muted' }, S.error ? 'Unable to load snapshot: ' + S.error : 'Loading live snapshot…'),
        h('div', { class: 'skeleton-lines', 'aria-hidden': 'true' },
          h('div', { class: 'skeleton-line' }), h('div', { class: 'skeleton-line' }), h('div', { class: 'skeleton-line short' }))));
      restoreScrollPositions(contentNode, savedScroll);
      return;
    }
    if (S.view === 'tree') {
      contentNode.appendChild(renderTreeView());
      updateTreeTransform();
    } else {
      contentNode.appendChild(renderActiveProject());
      contentNode.appendChild(renderStatusStrip());
      contentNode.appendChild(renderSectionNav());
      const sections = [
        ['overview', 'Overview', renderOverview()],
        ['efficiency', 'Context & allowance', renderEfficiency()],
        ['system', 'Git synchronization', renderSystem()],
      ];
      for (const [id, title, view] of sections) {
        const block = h('section', { class: 'page-block', id: `section-${id}`, dataset: { section: id } },
          id === 'overview' ? renderControlBar() : null,
          h('h2', { class: 'page-title' }, title),
          view);
        contentNode.appendChild(block);
      }
    }
    contentNode.appendChild(h('div', { class: 'footer-note' }, 'Localhost observability · control endpoint localhost-only · auto-refresh 3s · values derive from listed sources; stale/unavailable values are labeled.'));
    if (focusState) {
      const el = document.getElementById(focusState.id);
      if (el && el.focus) {
        try { el.focus({ preventScroll: true }); } catch (_) { try { el.focus(); } catch (_) {} }
        if (focusState.start != null && typeof el.setSelectionRange === 'function') {
          try { el.setSelectionRange(focusState.start, focusState.end); } catch (_) {}
        }
      }
    }
    restoreScrollPositions(contentNode, savedScroll);
  }

  async function refresh() {
    if (S.inFlight) return;
    S.inFlight = true;
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 8000);
    let nextSnap;
    try {
      const r = await fetch('/api/snapshot', { cache: 'no-store', signal: ctrl.signal });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      nextSnap = await r.json();
    } catch (e) {
      clearTimeout(timer);
      S.inFlight = false;
      S.connected = false;
      S.error = (e && e.name === 'AbortError') ? 'request timed out' : String((e && e.message) || e);
      S.loading = false;
      try { render(); } catch (_) {}
      return;
    }
    clearTimeout(timer);
    S.inFlight = false;
    const prev = S.snapshot;
    try {
      S.snapshot = nextSnap; S.connected = true; S.error = null; S.lastFetchAt = Date.now(); S.loading = false;
      if (S.view === 'tree' && (!S.tree || Date.now() - S.treeAt > 30000)) void fetchTree();
      render();
      recordTrends(nextSnap);
    } catch (e) {
      S.snapshot = prev; S.connected = false;
      S.error = 'render error: ' + String((e && e.message) || e);
      try { render(); } catch (_) {}
    }
  }

  function tickLive() {
    const now = Date.now();
    document.querySelectorAll('.live-elapsed').forEach(el => {
      const start = Number(el.dataset.startMs || 0);
      if (start > 0) el.textContent = fmtDuration((now - start) / 1000);
    });
  }

  const tabsEl = document.getElementById('tabs');
  if (tabsEl) {
    tabsEl.addEventListener('click', (e) => {
      const btn = e.target.closest('button.tab');
      if (!btn) return;
      S.view = btn.dataset.view || 'home';
      document.querySelectorAll('#tabs button.tab').forEach(b => {
        const on = b === btn;
        b.classList.toggle('active', on);
        b.setAttribute('aria-selected', String(on));
        b.tabIndex = on ? 0 : -1;
      });
      if (S.view === 'tree' && (!S.tree || Date.now() - S.treeAt > 30000)) void fetchTree();
      render();
      window.scrollTo(0, 0);
    });
    tabsEl.addEventListener('keydown', (e) => {
      if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return;
      const btns = Array.from(document.querySelectorAll('#tabs button.tab'));
      const cur = btns.indexOf(document.activeElement);
      if (cur < 0) return;
      e.preventDefault();
      const next = e.key === 'Home' ? 0 : e.key === 'End' ? btns.length - 1 : (cur + (e.key === 'ArrowRight' ? 1 : -1) + btns.length) % btns.length;
      btns[next].focus();
      btns[next].click();
    });
  }
  refresh();
  setInterval(refresh, 3000);
  setInterval(tickLive, 1000);
})();
