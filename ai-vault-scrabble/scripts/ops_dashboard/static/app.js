(function () {
  const $ = (sel, root = document) => root.querySelector(sel);

  let lastState = null;
  let eventSource = null;
  let selectedPath = null;
  let selectedKind = null;

  function fmtSpread(v) {
    if (v == null || Number.isNaN(v)) return "n/a";
    return (v >= 0 ? "+" : "") + v.toFixed(1);
  }

  function fmtCi(ci) {
    if (!ci || ci.length < 2) return "";
    return ` (${fmtSpread(ci[0])} to ${fmtSpread(ci[1])})`;
  }

  function setLive(online) {
    const pill = $("#live-pill");
    if (!pill) return;
    pill.classList.toggle("offline", !online);
    pill.textContent = online ? "Live" : "Reconnecting";
  }

  function renderRoadmapLink(s) {
    const path = s.ladder_supremacy_spec || "docs/spec/SPEC-mitsake-ladder-supremacy.md";
    for (const id of ["btn-ladder-spec", "btn-ladder-spec-panel"]) {
      const btn = document.getElementById(id);
      if (btn) btn.dataset.path = path;
    }
  }

  function bindRoadmapButtons() {
    for (const id of ["btn-ladder-spec", "btn-ladder-spec-panel"]) {
      document.getElementById(id)?.addEventListener("click", () => {
        const btn = document.getElementById(id);
        const path = btn?.dataset.path;
        if (path) loadPreview(path, "spec");
      });
    }
  }

  function renderHeader(s) {
    const loop = s.loop?.fields || {};
    $("#title-phase").textContent = loop.phase || s.phase_title || "NWL23 initiative";
    $("#subtitle-init").textContent = loop.initiative || "Read tasks/todo.md for LOOP line";
    const chips = $("#header-chips");
    chips.innerHTML = "";
    const items = [
      ["Next", loop.next],
      ["Blocked", loop.blocked],
      ["Open tasks", loop.open_tasks],
      ["Last slice", loop.last_slice],
      ["Gate", loop.last_gate],
      ["Git", s.git?.short ? s.git.short + (s.git.dirty ? " (dirty)" : "") : "?"],
    ];
    for (const [label, val] of items) {
      if (!val && label !== "Git") continue;
      const el = document.createElement("span");
      el.className = "chip" + (label === "Blocked" && val && val !== "na" ? " warn" : "");
      el.innerHTML = `<strong>${label}:</strong> ${val ?? "n/a"}`;
      chips.appendChild(el);
    }
    $("#updated-at").textContent = s.generated_at
      ? "Updated " + new Date(s.generated_at).toLocaleString()
      : "";
  }

  function renderCourt(s) {
    const el = $("#court-body");
    const ops = s.ops_status || {};
    let html = "";
    if (ops.experiment) {
      const ex = ops.experiment;
      html += `<p><strong>${escapeHtml(ex.id || "Experiment")}</strong></p>`;
      if (ex.knobs) {
        html += "<ul>";
        for (const [k, v] of Object.entries(ex.knobs)) {
          html += `<li><code>${escapeHtml(k)}</code>: ${escapeHtml(String(v))}</li>`;
        }
        html += "</ul>";
      }
      if (ex.opponent) html += `<p class="muted">Opponent: ${escapeHtml(ex.opponent)}</p>`;
    } else if (ops.inferred) {
      html += `<p class="muted">Inferred from terminal:</p><pre class="tail">${escapeHtml(
        ops.inferred.command || ""
      )}</pre>`;
    }
    if (s.lead_court) {
      html += `<h3>Lead court (plan)</h3><p>${escapeHtml(s.lead_court)}</p>`;
    }
    if (!html) {
      html = `<div class="empty">No active experiment in status.json. Lead court from plan is shown when available.</div>`;
    }
    el.innerHTML = html;

    const run = ops.run;
    const runEl = $("#run-progress");
    if (run && run.games_scheduled) {
      const pct = Math.round((run.games_completed / run.games_scheduled) * 100);
      runEl.hidden = false;
      $("#run-label").textContent = `${run.games_completed} / ${run.games_scheduled} games`;
      $("#run-bar").style.width = pct + "%";
      if (run.running_mean_spread != null) {
        $("#run-spread").textContent = "Running mean spread: " + fmtSpread(run.running_mean_spread);
      }
    } else {
      runEl.hidden = true;
    }
  }

  function renderTasks(s) {
    const tasks = s.tasks || [];
    const done = tasks.filter((t) => t.is_done).length;
    const total = tasks.length;
    $("#phase-label").textContent = s.phase_title || "Active phase";
    $("#task-progress-label").textContent = total ? `${done} / ${total} tasks complete` : "No tasks parsed";
    $("#task-progress-bar").style.width = total ? (done / total) * 100 + "%" : "0%";

    const now = tasks.find((t) => t.is_next) || tasks.find((t) => !t.is_done);
    const nowEl = $("#now-task");
    if (now) {
      nowEl.innerHTML = `
        <div class="now-card">
          <div class="task-id">${escapeHtml(now.id)}</div>
          <strong>${escapeHtml(now.title)}</strong>
          <p class="muted">${escapeHtml(now.description)}</p>
          <p class="muted">Acceptance: ${now.acceptance_done} / ${now.acceptance_total}${
        now.scope ? " · scope " + escapeHtml(now.scope) : ""
      }</p>
        </div>`;
    } else {
      nowEl.innerHTML = `<div class="empty">No current task. Check tasks/todo.md LOOP line.</div>`;
    }

    const list = $("#task-queue");
    list.innerHTML = "";
    for (const t of tasks) {
      const li = document.createElement("li");
      li.className = (t.is_done ? "done " : "") + (t.is_next ? "now" : "");
      li.innerHTML = `
        <span class="state">${t.is_done ? "done" : t.is_next ? "now" : "todo"}</span>
        <span><strong>${escapeHtml(t.id)}</strong> ${escapeHtml(t.title)}</span>
        <span class="muted">${t.acceptance_done}/${t.acceptance_total}</span>`;
      list.appendChild(li);
    }
  }

  function renderTerminals(s) {
    const root = $("#terminals");
    const terms = s.terminals || [];
    if (!terms.length) {
      root.innerHTML = `<div class="empty">No terminal logs found. Set OPS_DASHBOARD_TERMINALS to your Cursor terminals folder.</div>`;
      return;
    }
    root.innerHTML = "";
    for (const t of terms) {
      const div = document.createElement("div");
      div.className = "term-block" + (t.running ? " running" : "");
      const runningTag = t.running ? ' <span class="muted">(running)</span>' : "";
      div.innerHTML = `
        <strong>Terminal ${escapeHtml(t.id)}</strong>${runningTag}
        <div class="muted">${escapeHtml(t.cwd || "")}</div>
        <div><code>${escapeHtml(t.active_command || t.last_command || "idle")}</code></div>
        <pre class="tail">${escapeHtml((t.tail || []).join("\n"))}</pre>`;
      root.appendChild(div);
    }
  }

  function renderBenches(s) {
    const tbody = $("#bench-rows");
    tbody.innerHTML = "";
    const rows = s.latest_benches || [];
    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="muted">No bench JSON in vault yet.</td></tr>`;
      return;
    }
    for (const b of rows) {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><button type="button" class="linkish" data-path="${escapeAttr(b.path)}">${escapeHtml(
        b.experiment_id || b.path.split("/").pop()
      )}</button></td>
        <td>${b.games_done}/${b.games_scheduled || "?"}</td>
        <td>${fmtSpread(b.mean_spread)}${fmtCi(b.spread_ci95)}</td>
        <td class="muted">${escapeHtml(b.mtime_iso?.slice(0, 16) || "")}</td>`;
      tbody.appendChild(tr);
    }
    tbody.querySelectorAll(".linkish").forEach((btn) => {
      btn.addEventListener("click", () => loadPreview(btn.dataset.path, "panel"));
      if (btn.dataset.path === selectedPath) btn.setAttribute("aria-current", "true");
    });
  }

  function renderBlog(s) {
    const list = $("#blog-list");
    if (!list) return;
    list.innerHTML = "";
    const posts = s.blog_posts || [];
    if (!posts.length) {
      list.innerHTML = `<li class="empty">No posts in blog/manifest.json yet.</li>`;
      return;
    }
    for (const post of posts) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      const dateLine = post.date ? `<span class="muted">${escapeHtml(post.date)}</span> · ` : "";
      btn.innerHTML = `${dateLine}<strong>${escapeHtml(post.title)}</strong><br><span class="muted blog-teaser">${escapeHtml(
        post.summary || ""
      )}</span>`;
      btn.addEventListener("click", () => loadPreview(post.path, "blog"));
      if (post.path === selectedPath) btn.setAttribute("aria-current", "true");
      li.appendChild(btn);
      list.appendChild(li);
    }
  }

  function renderNotes(s) {
    const list = $("#note-list");
    list.innerHTML = "";
    const items = [];
    if (s.latest_checkpoint) items.push(s.latest_checkpoint);
    for (const n of s.recent_notes || []) {
      if (s.latest_checkpoint && n.path === s.latest_checkpoint.path) continue;
      items.push(n);
    }
    if (!items.length) {
      list.innerHTML = `<li class="empty">No vault notes indexed.</li>`;
      return;
    }
    for (const n of items.slice(0, 14)) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.innerHTML = `<span class="kind">${escapeHtml(n.kind)}</span> ${escapeHtml(
        n.title
      )}<br><span class="muted">${escapeHtml(n.path)}</span>`;
      btn.addEventListener("click", () => loadPreview(n.path, n.kind));
      if (n.path === selectedPath) btn.setAttribute("aria-current", "true");
      li.appendChild(btn);
      list.appendChild(li);
    }
  }

  function renderErrors(s) {
    const el = $("#errors");
    if (!s.errors?.length) {
      el.hidden = true;
      return;
    }
    el.hidden = false;
    el.textContent = s.errors.join(" ");
  }

  function renderAll(s) {
    lastState = s;
    document.body.classList.remove("loading");
    renderHeader(s);
    renderRoadmapLink(s);
    renderCourt(s);
    renderTasks(s);
    renderTerminals(s);
    renderBenches(s);
    renderBlog(s);
    renderNotes(s);
    renderErrors(s);
  }

  function kindLabel(kind) {
    const labels = {
      checkpoint: "Session checkpoint (agent handoff at end of a Cursor session)",
      panel: "Strength panel artifact (games vs Macondo)",
      prereg: "Experiment preregistration",
      results: "Experiment results write-up",
      memo: "Vault memo",
      note: "Vault note",
      spec: "Initiative spec (roadmap / capability map)",
      blog: "Dashboard blog post",
    };
    return labels[kind] || "File preview";
  }

  function inlineMd(escaped) {
    return escaped
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>");
  }

  function renderMarkdown(text) {
    const lines = text.split("\n");
    let html = "";
    let inCode = false;
    let codeBuf = [];
    let tableRows = [];

    function flushTable() {
      if (!tableRows.length) return;
      let t = "<table><tbody>";
      tableRows.forEach((row, i) => {
        const cells = row.split("|").filter((c) => c.trim() !== "");
        if (cells.every((c) => /^[-:\s]+$/.test(c))) return;
        const tag = i === 0 ? "th" : "td";
        t += "<tr>" + cells.map((c) => `<${tag}>${inlineMd(escapeHtml(c.trim()))}</${tag}>`).join("") + "</tr>";
      });
      t += "</tbody></table>";
      html += t;
      tableRows = [];
    }

    for (const line of lines) {
      if (line.startsWith("```")) {
        flushTable();
        if (inCode) {
          html += `<pre class="md-pre">${escapeHtml(codeBuf.join("\n"))}</pre>`;
          codeBuf = [];
          inCode = false;
        } else {
          inCode = true;
        }
        continue;
      }
      if (inCode) {
        codeBuf.push(line);
        continue;
      }
      if (line.startsWith("|")) {
        tableRows.push(line);
        continue;
      }
      flushTable();
      if (line.startsWith("# ")) {
        html += `<h1>${inlineMd(escapeHtml(line.slice(2)))}</h1>`;
      } else if (line.startsWith("## ")) {
        html += `<h2>${inlineMd(escapeHtml(line.slice(3)))}</h2>`;
      } else if (line.startsWith("### ")) {
        html += `<h3>${inlineMd(escapeHtml(line.slice(4)))}</h3>`;
      } else if (!line.trim()) {
        html += "<br>";
      } else if (line.startsWith("- ")) {
        html += `<p>• ${inlineMd(escapeHtml(line.slice(2)))}</p>`;
      } else {
        html += `<p>${inlineMd(escapeHtml(line))}</p>`;
      }
    }
    flushTable();
    return html;
  }

  function renderBenchJson(text) {
    const data = JSON.parse(text);
    let summary = '<div class="bench-summary">';
    summary += `<p><strong>${escapeHtml(data.experiment_id || "Panel")}</strong> · ${escapeHtml(
      data.agent_b || "opponent"
    )} · ${data.games || data.scheduled_games || "?"} games</p>`;
    summary += `<p>Mean spread: <strong>${fmtSpread(data.mean_spread)}</strong>${fmtCi(data.spread_ci95)}</p>`;
    if (data.git_revision) {
      summary += `<p class="muted">Git at run: <code>${escapeHtml(String(data.git_revision).slice(0, 12))}</code></p>`;
    }
    const games = data.games_detail || [];
    if (games.length) {
      summary += "<table><thead><tr><th>#</th><th>Spread</th><th>Cap-hit %</th><th>Wall (s)</th></tr></thead><tbody>";
      for (const g of games) {
        const cap = g.depth2_cap_hit_fraction != null ? (g.depth2_cap_hit_fraction * 100).toFixed(1) : "n/a";
        summary += `<tr><td>${g.index + 1}</td><td>${fmtSpread(g.spread_a ?? g.spread_search)}</td><td>${cap}</td><td>${(g.wall_seconds || 0).toFixed(0)}</td></tr>`;
      }
      summary += "</tbody></table>";
    }
    summary += "</div>";
    summary += `<details><summary class="muted">Raw JSON</summary><pre class="md-pre">${escapeHtml(
      JSON.stringify(data, null, 2)
    )}</pre></details>`;
    return summary;
  }

  async function loadPreview(path, kind) {
    if (!path) return;
    selectedPath = path;
    selectedKind = kind || null;
    const panel = $("#preview-panel");
    const reader = $("#reader");
    const title = $("#reader-title");
    const kindEl = $("#preview-kind");
    panel.hidden = false;
    title.textContent = path;
    kindEl.textContent = kindLabel(selectedKind);
    reader.innerHTML = `<p class="muted">Loading…</p>`;
    reader.dataset.loadedPath = path;
    panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    try {
      const res = await fetch("/api/file?path=" + encodeURIComponent(path));
      if (!res.ok) throw new Error("HTTP " + res.status);
      const text = await res.text();
      if (path.endsWith(".json")) {
        reader.innerHTML = renderBenchJson(text);
      } else if (path.endsWith(".md")) {
        reader.innerHTML = renderMarkdown(text);
      } else {
        reader.innerHTML = `<pre class="md-pre">${escapeHtml(text)}</pre>`;
      }
    } catch (e) {
      reader.innerHTML = `<p class="muted">Could not load file. Is the dashboard server running from the repo? (${escapeHtml(
        String(e)
      )})</p>`;
    }
  }

  function closePreview() {
    selectedPath = null;
    selectedKind = null;
    $("#preview-panel").hidden = true;
    document.querySelectorAll("[aria-current=true]").forEach((el) => el.removeAttribute("aria-current"));
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function escapeAttr(s) {
    return escapeHtml(s).replace(/'/g, "&#39;");
  }

  function connect() {
    if (eventSource) eventSource.close();
    eventSource = new EventSource("/api/events");
    eventSource.addEventListener("state", (ev) => {
      try {
        renderAll(JSON.parse(ev.data));
        setLive(true);
      } catch (e) {
        console.error(e);
      }
    });
    eventSource.onerror = () => {
      setLive(false);
    };
  }

  $("#btn-refresh")?.addEventListener("click", async () => {
    const res = await fetch("/api/state");
    if (res.ok) renderAll(await res.json());
  });

  $("#btn-catalog")?.addEventListener("click", (e) => {
    e.preventDefault();
    window.open("/api/catalog", "_blank", "noopener");
  });

  bindRoadmapButtons();

  $("#btn-close-preview")?.addEventListener("click", closePreview);

  $("#btn-latest-checkpoint")?.addEventListener("click", () => {
    const ck = lastState?.latest_checkpoint;
    if (ck?.path) loadPreview(ck.path, "checkpoint");
    else $("#reader").innerHTML = `<p class="muted">No checkpoint file found under AI_Vault/session_checkpoints/.</p>`;
  });

  $("#btn-blog")?.addEventListener("click", () => {
    document.getElementById("blog-section")?.scrollIntoView({ behavior: "smooth", block: "start" });
    const first = lastState?.blog_posts?.[0];
    if (first?.path) loadPreview(first.path, "blog");
  });

  connect();
})();
