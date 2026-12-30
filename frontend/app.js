import { begin, init, save, stream, csv } from "./chat.js";
import { answer, cell } from "./render.js";
const $ = (s) => document.querySelector(s);
function add(parent, tag, text = "", cls = "") {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text;
  parent.append(el);
  return el;
}
async function api(url, options = {}) {
  const res = await fetch(url, options),
    data = await res.json();
  if (!res.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check your request and try again.",
    );
  return data;
}
function navigate() {
  const page = ["overview", "copilot", "library", "evaluation"].includes(
    location.hash.slice(1),
  )
    ? location.hash.slice(1)
    : "overview";
  document
    .querySelectorAll("section")
    .forEach((s) => (s.hidden = s.id !== page));
  for (const a of document.querySelectorAll("nav a")) {
    a.classList.toggle("active", a.hash === "#" + page);
    if (a.classList.contains("active")) $("#crumb").textContent = a.textContent;
  }
  if (page === "library") catalog();
  if (page === "evaluation") metrics();
}
window.onhashchange = navigate;
navigate();
const money = (n) =>
  "$" + Number(n).toLocaleString("en-US", { maximumFractionDigits: 0 });
function chart(series) {
  const rows = series
    .filter(
      (row) =>
        /^\d{4}-\d{2}$/.test(row.month) && Number.isFinite(Number(row.sales)),
    )
    .slice(-Number($("#months").value));
  if (!rows.length) return;
  $("#range").textContent = rows[0].month + " — " + rows.at(-1).month;
  const max = Math.max(...rows.map((r) => r.sales), 1);
  const points = rows.map((r, i) => [
    78 + (i * 496) / Math.max(1, rows.length - 1),
    274 - (246 * r.sales) / max,
  ]);
  const grid = Array.from(
    { length: 5 },
    (_, i) =>
      '<path stroke="#e2eaf0" d="M78 ' +
      (274 - i * 61.5) +
      'h496"/><text y="' +
      (279 - i * 61.5) +
      '" x="0">$' +
      Math.round((max * i) / 4000) +
      "k</text>",
  ).join("");
  const marks = points
    .map(
      ([x, y], i) =>
        '<circle stroke="#138b71" stroke-width="3" fill="white" r="5" cx="' +
        x +
        '" cy="' +
        y +
        '"><title>' +
        rows[i].month +
        " · " +
        money(rows[i].sales) +
        '</title></circle><text x="' +
        x +
        '" y="306" text-anchor="middle">' +
        new Date(rows[i].month + "-01T12:00:00").toLocaleString("en", {
          month: "short",
        }) +
        "</text>",
    )
    .join("");
  $("#trend").innerHTML =
    '<svg viewBox="0 0 604 325" role="img" aria-label="Monthly sales"><defs><linearGradient id="shade" x2="0" y2="1"><stop stop-color="#7bdcc2" stop-opacity=".55"/><stop offset="1" stop-color="#7bdcc2" stop-opacity="0"/></linearGradient></defs>' +
    grid +
    '<polygon fill="url(#shade)" points="78,274 ' +
    points.join(" ") +
    ' 574,274"/><polyline fill="none" stroke="#138b71" stroke-width="4" points="' +
    points.join(" ") +
    '"/>' +
    marks +
    "</svg>";
}
async function dashboard() {
  const data = await api("/dashboard");
  $("#source").textContent = data.source;
  $("#stats").replaceChildren();
  for (const [label, key] of [
    ["Net sales", "revenue"],
    ["Profit", "profit"],
    ["Orders", "orders"],
    ["Units sold", "units"],
  ]) {
    const card = add($("#stats"), "article", label),
      n = data.totals[key] ?? 0;
    add(
      card,
      "strong",
      ["orders", "units"].includes(key) ? n.toLocaleString("en-US") : money(n),
    );
  }
  for (const row of data.categories) {
    const line = add($("#bars"), "div", row.category, "line");
    add(line, "strong", money(row.sales));
    add(add($("#bars"), "div", "", "track"), "div").style.width =
      (100 * row.sales) / data.categories[0].sales + "%";
  }
  $("#months").onchange = () => chart(data.months);
  chart(data.months);
}
dashboard().catch((e) => {
  $("#stats").textContent = e.message;
  $("#source").textContent = "Data unavailable";
});
for (const question of [
  "Show the top 5 products by revenue",
  "Show sales by region",
  "Generate a sales report",
  "What is safety stock?",
]) {
  add($("#ideas"), "button", question).onclick = () => {
    location.hash = "copilot";
    $("textarea").value = question;
  };
}
function show(card, data, turn) {
  card.replaceChildren();
  if (data.error) {
    card.textContent = data.error;
    return;
  }
  if (data.approval_id) {
    add(card, "h2", data.attempt === 1 ? "Review SQL" : "Review corrected SQL");
    add(card, "pre", data.sql);
    for (const approve of [true, false]) {
      const button = add(
        card,
        "button",
        approve ? "Approve & run" : "Reject",
        approve ? "primary" : "",
      );
      button.onclick = () =>
        submit(
          "/approval",
          { approve, approval_id: data.approval_id, run_id: data.run_id },
          card,
          turn,
        );
    }
  } else if (data.report) {
    for (const [key, value] of Object.entries(data.report)) {
      add(card, "h2", key[0].toUpperCase() + key.slice(1).replaceAll("_", " "));
      if (Array.isArray(value)) {
        const list = add(card, "ul");
        for (const line of value) add(list, "li", line);
      } else add(card, "p", value);
    }
    add(card, "button", "Print / Save PDF").onclick = () => {
      card.classList.add("printing");
      try {
        window.print();
      } finally {
        card.classList.remove("printing");
      }
    };
  } else if (data.results) {
    if (data.results.length)
      add(card, "button", "Download CSV").onclick = () => csv(data.results);
    add(card, "pre", data.sql);
    add(card, "p", data.row_count + " rows returned");
    const table = add(card, "table"),
      head = add(table, "tr");
    for (const key of Object.keys(data.results[0] || {})) add(head, "th", key);
    for (const row of data.results) {
      const tr = add(table, "tr");
      for (const [key, v] of Object.entries(row)) add(tr, "td", cell(key, v));
    }
  } else {
    answer(add(card, "div"), data.answer);
    const cited = new Set(
      [...data.answer.matchAll(/[【\[](\d+)[】\]]/g)].map((m) => Number(m[1])),
    );
    const others = data.sources
      .map((s, i) => ({ s, n: i + 1 }))
      .filter(({ s, n }) => {
        if (!cited.has(n)) return true;
        add(card, "p", `[${n}] ${s.source} · page ${s.page}`, "citation");
        return false;
      });
    if (others.length) {
      const details = add(card, "details");
      add(
        details,
        "summary",
        "Other retrieved passages (" + others.length + ")",
      );
      for (const { s, n } of others)
        add(details, "p", `[${n}] ${s.source} · page ${s.page}`);
    }
  }
}
init(show);
let busy = false;
async function submit(url, body, card, turn) {
  if (busy) return;
  busy = true;
  const buttons = [...document.querySelectorAll("#copilot button,#threads")];
  buttons.forEach((b) => (b.disabled = true));
  card.textContent = "Working…";
  card.scrollIntoView({ block: "nearest" });
  try {
    const data =
      url === "/query"
        ? await stream(body, card)
        : await api(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
          });
    turn.result = data;
    save();
    show(card, data, turn);
  } catch (e) {
    card.textContent = e.message;
  } finally {
    busy = false;
    buttons.forEach((b) => (b.disabled = false));
  }
}
$("#chat").onsubmit = (e) => {
  e.preventDefault();
  const question = $("textarea").value.trim();
  if (!question || busy) return;
  const { turn, context } = begin(question);
  add($("#history"), "article", question, "user");
  $("textarea").value = "";
  submit("/query", { question, context }, add($("#history"), "article"), turn);
};
async function catalog() {
  try {
    const files = await api("/documents");
    $("#files").replaceChildren();
    for (const f of files) {
      const line = add($("#files"), "div", f.name, "line");
      add(line, "strong", Math.ceil(f.bytes / 1024) + " KB");
      if (f.editable)
        add(line, "button", "Delete").onclick = async () => {
          if (confirm("Delete " + f.name + "?")) {
            try {
              await api("/documents/" + encodeURIComponent(f.name), {
                method: "DELETE",
              });
              await catalog();
            } catch (e) {
              $("#notice").textContent = e.message;
            }
          }
        };
    }
  } catch (e) {
    $("#notice").textContent = e.message;
  }
}
$("#upload").onsubmit = async (e) => {
  e.preventDefault();
  const data = new FormData();
  data.append("file", $("input").files[0]);
  try {
    await api("/documents", { method: "POST", body: data });
    $("#notice").textContent = "PDF added.";
    $("#upload").reset();
    await catalog();
  } catch (e) {
    $("#notice").textContent = e.message;
  }
};

api("/mode").then(({ demo }) => {
  if (!demo) return;
  const note = document.createElement("div");
  note.className = "mode";
  note.textContent =
    "Local demo · Preset SQL, calculated reports and keyword search. No external AI calls.";
  $("main").insertBefore(note, $("main section"));
  const options = add($("#copilot"), "div", "", "samples");
  $("#chat").before(options);
  for (const q of [
    "Top 5 products by revenue",
    "Generate a sales report",
    "Explain EOQ",
    "What is safety stock?",
  ]) {
    add(options, "button", q).onclick = () => {
      $("textarea").value = q;
      $("#chat").requestSubmit();
    };
  }
});

async function metrics() {
  const el = $("#measure");
  el.textContent = "Loading measurements…";
  try {
    const data = await api("/metrics");
    el.replaceChildren();
    const grid = add(el, "div", "", "metric-grid");
    for (const [label, value, unit] of [
      ["Workflow steps", data.count, ""],
      ["P50 latency", data.timing[0], " ms"],
      ["P95 latency", data.timing[1], " ms"],
      ["Reported tokens", data.demo ? null : data.tokens, ""],
    ]) {
      const item = add(grid, "article", label);
      add(item, "strong", value == null ? "—" : value.toLocaleString() + unit);
    }
    function panel(heading, labels, rows) {
      const wrap = add(el, "article");
      add(wrap, "h2", heading);
      if (!rows.length) {
        add(
          wrap,
          "p",
          "No workflow steps yet. Run a question in AI Copilot and refresh.",
        );
        return;
      }
      const table = add(wrap, "table"),
        head = add(table, "tr");
      for (const k of labels) add(head, "th", k);
      for (const values of rows) {
        const tr = add(table, "tr");
        for (const value of values) add(tr, "td", value);
      }
    }
    const score = (mode, key) => {
      const r = data.runs.find((r) => r.mode === mode);
      const n = r?.scores[key];
      return n == null ? "—" : (n * 100).toFixed(1) + "%";
    };
    const meta = (mode) => data.runs.find((r) => r.mode === mode);
    const suite = [
      ["demo-routing", "Preset routing", "correct"],
      ["demo-search", "BM25 top page", "hit"],
      ["routing", "LLM routing", "correct"],
      ["sql", "SQL result match", "correct"],
      ["sql", "SQL execution", "executed"],
    ];
    panel(
      "Benchmark results",
      ["Check", "Source", "Cases", "Score", "Last run"],
      suite.map(([mode, label, key]) => {
        const r = meta(mode);
        return [
          label,
          mode.startsWith("demo") ? "Demo only" : r?.model || "Live model",
          r?.n ?? "—",
          score(mode, key),
          r ? new Date(r.at).toLocaleString() : "Not run",
        ];
      }),
    );
    panel(
      "Local retrieval · starter guide",
      ["Method", "Cases", "Recall@3", "MRR@3", "nDCG@3"],
      ["bm25", "dense", "hybrid", "rerank"].map((m, i) => {
        const name = "local-" + m;
        return [
          ["BM25", "FAISS", "FAISS + BM25", "Hybrid + reranking"][i],
          meta(name)?.n ?? "—",
          score(name, "recall"),
          score(name, "mrr"),
          score(name, "ndcg"),
        ];
      }),
    );
    panel(
      "RAGAS comparison",
      ["Retrieval", "Cases", "Precision", "Recall", "Faithfulness"],
      [
        ["dense", "FAISS"],
        ["hybrid", "FAISS + BM25"],
        ["rerank", "Hybrid + reranking"],
      ].map(([mode, name]) => [
        name,
        meta(mode)?.n ?? "—",
        score(mode, "ContextPrecision"),
        score(mode, "ContextRecall"),
        score(mode, "Faithfulness"),
      ]),
    );
    add(
      el,
      "p",
      "Demo checks use fixed examples and the starter guide. Live scores appear after running the corresponding benchmark. A dash means no measurement.",
    );
    panel(
      "Latest activity",
      ["Time", "Route", "Status", "Latency", "Tokens"],
      data.recent.map((r) => [
        new Date(r.at).toLocaleTimeString(),
        r.route,
        r.status,
        r.ms + " ms",
        data.demo ? "—" : (r.tokens ?? "—"),
      ]),
    );
  } catch (e) {
    el.textContent = e.message;
  }
}
$("#refresh").onclick = metrics;
