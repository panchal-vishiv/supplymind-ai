const key = "supplymind.threads.v1";
let chats = [];
try {
  chats = JSON.parse(localStorage.getItem(key) || "[]");
} catch {}
if (!chats.length) chats = [[]];
const selector = document.querySelector("#threads");
const view = document.querySelector("#history");
const warning = document.querySelector("#storage");
export function save() {
  try {
    localStorage.setItem(key, JSON.stringify(chats));
  } catch {
    warning.textContent =
      "Browser storage full or unavailable. New turns may be lost on reload.";
  }
  selector.replaceChildren(
    ...chats.map(
      (turns, i) =>
        new Option(turns[0]?.question.slice(0, 60) || "New conversation", i),
    ),
  );
}
export function init(show) {
  function draw() {
    view.replaceChildren();
    for (const turn of chats[0]) {
      const q = document.createElement("article"),
        card = document.createElement("article");
      q.className = "user";
      q.textContent = turn.question;
      view.append(q, card);
      show(
        card,
        turn.result || { error: "Interrupted request. Please ask again." },
        turn,
      );
    }
    save();
  }
  selector.onchange = () => {
    chats.unshift(...chats.splice(Number(selector.value), 1));
    draw();
  };
  document.querySelector("#fresh").onclick = () => {
    if (chats[0].length) chats.unshift([]);
    draw();
  };
  document.querySelector("#remove").onclick = () => {
    if (confirm("Remove this conversation from this browser?")) {
      chats.shift();
      if (!chats.length) chats.push([]);
      draw();
    }
  };
  draw();
}
export function begin(question) {
  const context = chats[0]
    .filter((t) => t.result?.success && !t.result.approval_id)
    .slice(-3)
    .map(({ question, result }) => ({
      question: question.slice(0, 350),
      reply: String(
        result.answer || result.report?.executive_summary || result.sql || "",
      ).slice(0, 500),
    }));
  const turn = { question };
  chats[0].push(turn);
  save();
  return {
    turn,
    context: context.length ? JSON.stringify(context).slice(0, 3000) : "",
  };
}
export async function stream(body, card) {
  const response = await fetch("/query/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok)
    throw Error((await response.json()).detail || "Query failed");
  let partial = "",
    text = "";
  for await (const bytes of response.body.pipeThrough(
    new TextDecoderStream(),
  )) {
    const lines = (partial + bytes).split("\n");
    partial = lines.pop();
    for (const line of lines) {
      const event = JSON.parse(line);
      if (event.token) {
        text += event.token;
        card.textContent = text;
      }
      if (event.step && !text)
        card.textContent = "Completed " + event.step + "…";
      if (event.result) return event.result;
    }
  }
  throw Error("Response interrupted. Try again.");
}
export function csv(rows) {
  const keys = Object.keys(rows[0]);
  function field(value) {
    let s = String(value ?? "");
    if (typeof value === "string" && /^\s*[=+@-]/.test(s)) s = "'" + s;
    return '"' + s.replaceAll('"', '""') + '"';
  }
  const data = [keys, ...rows.map((r) => keys.map((k) => r[k]))]
    .map((r) => r.map(field).join(","))
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob(["\ufeff", data], { type: "text/csv;charset=utf-8" }),
  );
  a.download = "supplymind-results.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
