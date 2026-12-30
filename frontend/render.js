import { marked } from "./vendor/marked.esm.js";
export function answer(el, text) {
  const math = [];
  const source = text.replace(
    /\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|\$\$([\s\S]*?)\$\$/g,
    (_, a, b, c) => {
      math.push([a ?? b ?? c, b === undefined]);
      return "SMFORMULA" + math.length + "END";
    },
  );
  el.className = "prose";
  el.innerHTML = DOMPurify.sanitize(marked.parse(source), {
    ALLOWED_TAGS: [
      "p",
      "strong",
      "em",
      "ul",
      "ol",
      "li",
      "br",
      "h1",
      "h2",
      "h3",
      "code",
      "pre",
      "blockquote",
      "table",
      "tr",
      "td",
      "th",
      "thead",
      "tbody",
    ],
    ALLOWED_ATTR: [],
  });
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const node of nodes) {
    const parts = node.data.split(/(SMFORMULA\d+END)/g);
    if (parts.length < 2) continue;
    node.replaceWith(
      ...parts.map((part) => {
        const formula =
          math[Number(part.match(/^SMFORMULA(\d+)END$/)?.[1]) - 1];
        if (!formula) return part;
        const box = document.createElement("span");
        katex.render(formula[0], box, {
          throwOnError: false,
          displayMode: formula[1],
          trust: false,
          maxSize: 10,
        });
        return box;
      }),
    );
  }
}
export function cell(key, value) {
  if (typeof value !== "number") return String(value ?? "—");
  if (
    /revenue|profit|sale_price|order_value|amount|price|total_sales/i.test(
      key,
    ) &&
    !/percent|margin|ratio|rate/i.test(key)
  )
    return value.toLocaleString("en-US", {
      style: "currency",
      currency: "USD",
    });
  return /_id$/.test(key)
    ? String(value)
    : value.toLocaleString("en-US", { maximumFractionDigits: 3 });
}
