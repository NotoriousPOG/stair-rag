const state = {
  bootstrap: null,
  tab: "method",
};

const $ = (id) => document.getElementById(id);

function setStatus(id, message) {
  const el = $(id);
  if (el) el.textContent = message;
}

function switchTab(tab) {
  state.tab = tab;
  document.querySelectorAll(".tabs button").forEach((btn) => {
    const on = btn.dataset.tab === tab;
    btn.setAttribute("aria-selected", on ? "true" : "false");
  });
  document.querySelectorAll("main .panel").forEach((panel) => {
    panel.hidden = panel.id !== `panel-${tab}`;
  });
  if (location.hash !== `#${tab}`) {
    history.replaceState(null, "", `#${tab}`);
  }
}

function renderTree(nodes, path, selectedId) {
  const pathSet = new Set(path || []);
  const walk = (items) => {
    const ul = document.createElement("ul");
    for (const node of items) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.leaf = node.is_leaf ? "true" : "false";
      btn.textContent = `${node.id} ${node.title}`;
      if (pathSet.has(node.id) || pathSet.has(node.title)) btn.classList.add("on-path");
      if (selectedId && (node.id === selectedId || btn.textContent.startsWith(selectedId))) {
        btn.classList.add("selected");
      }
      li.appendChild(btn);
      if (node.children && node.children.length) li.appendChild(walk(node.children));
      ul.appendChild(li);
    }
    return ul;
  };
  const root = document.createElement("div");
  root.appendChild(walk(nodes || []));
  return root;
}

function fillPlaybooks() {
  const select = $("doc-select");
  select.innerHTML = "";
  for (const doc of state.bootstrap.documents) {
    const opt = document.createElement("option");
    opt.value = doc.id;
    opt.textContent = `${doc.title} (${doc.leaf_count} leaves)`;
    select.appendChild(opt);
  }
  onDocChange();
}

function currentDoc() {
  const id = $("doc-select").value;
  return state.bootstrap.documents.find((d) => d.id === id);
}

function onDocChange() {
  const doc = currentDoc();
  if (!doc) return;
  $("doc-summary").textContent = `${doc.summary} ${doc.gold_count} gold queries for local eval.`;
  const tree = $("tree");
  tree.innerHTML = "";
  tree.appendChild(renderTree(doc.tree, [], null));
  const chips = $("query-chips");
  chips.innerHTML = "";
  for (const q of doc.sample_queries) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = q;
    btn.addEventListener("click", () => {
      $("query-input").value = q;
      runLab();
    });
    chips.appendChild(btn);
  }
  if (doc.sample_queries[0]) {
    $("query-input").value = doc.sample_queries[0];
  }
}

function stairPath(result) {
  const stair = result.results.find((r) => r.method === "stair");
  if (!stair || !stair.selected) return [];
  return stair.selected.path || [];
}

function renderCompare(comparison) {
  const host = $("compare");
  host.innerHTML = "";
  const stair = comparison.results.find((r) => r.method === "stair");
  const goldish = stair && stair.selected ? stair.selected.unit_id : null;
  for (const result of comparison.results) {
    const article = document.createElement("article");
    if (result.method === "stair") article.classList.add("tile-accent");
    const h = document.createElement("h3");
    h.textContent = result.label;
    article.appendChild(h);
    const note = document.createElement("p");
    note.className = "hint";
    note.textContent = (result.notes && result.notes[0]) || "";
    article.appendChild(note);
    if (!result.selected) {
      const miss = document.createElement("p");
      miss.className = "miss";
      miss.textContent = "No hit.";
      article.appendChild(miss);
    } else {
      const winner = document.createElement("p");
      winner.className = "winner";
      winner.textContent = result.selected.title;
      article.appendChild(winner);
      const meta = document.createElement("p");
      meta.className = "hint";
      const same = goldish && result.method !== "stair" && result.selected.title.startsWith(goldish);
      meta.textContent = `score ${result.selected.score}${same ? " (same leaf as STAIR-lite)" : ""}`;
      article.appendChild(meta);
    }
    host.appendChild(article);
  }
  const retrieved = $("retrieved");
  if (stair && stair.selected) {
    retrieved.innerHTML = `<p class="leaf-id">${escapeHtml(stair.selected.title)}</p><p>${escapeHtml(stair.selected.text)}</p>`;
  } else {
    retrieved.textContent = "STAIR-lite did not select a leaf.";
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function runLab(event) {
  if (event) event.preventDefault();
  const documentId = $("doc-select").value;
  const query = $("query-input").value.trim();
  if (!query) return;
  setStatus("lab-status", "Running retrieval.");
  const response = await fetch("/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ document_id: documentId, query }),
  });
  if (!response.ok) {
    setStatus("lab-status", "Query failed.");
    return;
  }
  const body = await response.json();
  const stair = body.comparison.results.find((r) => r.method === "stair");
  const selectedId = stair && stair.selected ? stair.selected.unit_id : null;
  const path = stairPath(body.comparison);
  const tree = $("tree");
  tree.innerHTML = "";
  tree.appendChild(renderTree(body.tree, path, selectedId));
  const selectedBtn = tree.querySelector(".selected");
  if (selectedBtn && selectedBtn.scrollIntoView) {
    selectedBtn.scrollIntoView({ block: "nearest" });
  }
  renderCompare(body.comparison);
  setStatus("lab-status", body.disclaimer);
}

function renderMetrics(paper) {
  const host = $("metrics");
  host.innerHTML = "";
  const r1 = paper.results.recall_at_1;
  const max = 100;
  for (const [name, value] of Object.entries(r1)) {
    const row = document.createElement("div");
    row.className = "metric-row";
    const label = document.createElement("div");
    label.textContent = name;
    const bar = document.createElement("div");
    bar.className = name === "STAIR" ? "bar stair" : "bar";
    const fill = document.createElement("span");
    fill.style.width = `${(value / max) * 100}%`;
    bar.appendChild(fill);
    const num = document.createElement("div");
    num.textContent = value.toFixed(1);
    row.appendChild(label);
    row.appendChild(bar);
    row.appendChild(num);
    host.appendChild(row);
  }
}

function renderPaper(paper) {
  const authors = paper.citation.authors.join(", ");
  $("citation-block").innerHTML = `${escapeHtml(authors)} (${paper.citation.year}). <em>${escapeHtml(paper.citation.title)}</em>. arXiv:${escapeHtml(paper.citation.arxiv)}. <a href="${escapeHtml(paper.citation.url)}">${escapeHtml(paper.citation.url)}</a>. DOI ${escapeHtml(paper.citation.doi)}.`;
  $("limitation-text").textContent = paper.limitation;
  renderMetrics(paper);
  const host = $("qualitative");
  host.innerHTML = "";
  for (const example of paper.qualitative) {
    const card = document.createElement("article");
    card.className = "qual-card";
    card.innerHTML = `<h3>${escapeHtml(example.book)}</h3><p>${escapeHtml(example.query)}</p><p class="hint">Gold leaf: ${escapeHtml(example.gold)}</p>`;
    const dl = document.createElement("dl");
    for (const [system, pred] of Object.entries(example.predictions)) {
      const dt = document.createElement("dt");
      dt.textContent = system;
      const dd = document.createElement("dd");
      dd.textContent = pred;
      dl.appendChild(dt);
      dl.appendChild(dd);
    }
    card.appendChild(dl);
    host.appendChild(card);
  }
}

function renderTocReport(payload) {
  const host = $("toc-report");
  host.innerHTML = "";
  const report = payload.report;
  const summary = document.createElement("p");
  summary.textContent = report.ok
    ? `ToC is usable. ${report.leaf_count} leaves, ${report.node_count} nodes, ${report.coverage_chars} characters of leaf body.`
    : `ToC is not ready to index. ${report.empty_leaf_count} empty leaf${report.empty_leaf_count === 1 ? "" : "s"}. Fix errors before retrieval.`;
  host.appendChild(summary);
  for (const issue of report.issues) {
    const div = document.createElement("div");
    div.className = `issue ${issue.severity === "error" ? "error" : ""}`;
    div.textContent = `${issue.severity} ${issue.code}: ${issue.message}`;
    host.appendChild(div);
  }
  if (payload.document && payload.document.tree) {
    const treeWrap = document.createElement("div");
    treeWrap.className = "tree";
    treeWrap.appendChild(renderTree(payload.document.tree, [], null));
    host.appendChild(treeWrap);
  }
  if (payload.comparison) {
    const pre = document.createElement("pre");
    const stair = payload.comparison.results.find((r) => r.method === "stair");
    pre.textContent = stair && stair.selected
      ? `STAIR-lite: ${stair.selected.title}`
      : "STAIR-lite produced no leaf (ToC may have failed validation).";
    host.appendChild(pre);
  }
}

async function runToc(event) {
  event.preventDefault();
  setStatus("toc-status", "Validating.");
  const response = await fetch("/api/toc/parse", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: $("toc-title").value,
      markdown: $("toc-markdown").value,
      query: $("toc-query").value.trim() || null,
    }),
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    setStatus("toc-status", body.detail || "Validate failed.");
    return;
  }
  renderTocReport(body);
  setStatus("toc-status", body.report.ok ? "Validation passed." : "Validation found errors.");
}

async function loadSample(kind) {
  const path = kind === "broken" ? "/static/samples/broken-playbook.md" : "/static/samples/valid-playbook.md";
  // samples live in data/; expose via API bootstrap instead
  const response = await fetch(`/api/samples/${kind}`);
  if (!response.ok) {
    setStatus("toc-status", "Could not load sample.");
    return;
  }
  const body = await response.json();
  $("toc-markdown").value = body.markdown;
  $("toc-title").value = body.title;
}

async function init() {
  const boot = await fetch("/api/bootstrap");
  if (!boot.ok) {
    setStatus("lab-status", "Could not load the lab.");
    return;
  }
  state.bootstrap = await boot.json();
  fillPlaybooks();
  renderPaper(state.bootstrap.paper);
  const tab = (location.hash || "#method").slice(1);
  switchTab(["method", "lab", "workflow", "toc", "paper"].includes(tab) ? tab : "method");
}

document.querySelectorAll(".tabs button").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});
window.addEventListener("hashchange", () => {
  const tab = location.hash.slice(1);
  if (["method", "lab", "workflow", "toc", "paper"].includes(tab)) switchTab(tab);
});
$("lab-form").addEventListener("submit", runLab);
$("doc-select").addEventListener("change", onDocChange);
$("toc-form").addEventListener("submit", runToc);
$("load-valid").addEventListener("click", () => loadSample("valid"));
$("load-broken").addEventListener("click", () => loadSample("broken"));
$("toc-file").addEventListener("change", async (event) => {
  const file = event.target.files && event.target.files[0];
  if (!file) return;
  $("toc-markdown").value = await file.text();
  $("toc-title").value = file.name.replace(/\.(md|txt)$/i, "");
});

init();
