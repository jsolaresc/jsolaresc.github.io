// Turns a published Framer page into an ordered list of content blocks.
// Only the desktop breakpoint is kept. Pure function: no I/O.

const VOID = new Set(["img", "br", "hr", "meta", "link", "input", "source", "wbr", "path", "circle", "rect", "line", "polyline", "polygon", "use", "stop", "ellipse"]);
const TEXT = /^(h[1-6]|p)$/;

function dec(s) {
  return s
    .replace(/&nbsp;/g, " ")
    .replace(/&#x27;|&#39;/g, "'")
    .replace(/&quot;/g, '"')
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&");
}
function esc(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function attr(attrs, name) {
  const m = attrs.match(new RegExp("\\s" + name + '="([^"]*)"'));
  return m ? dec(m[1]) : null;
}
function clean(src) {
  return src ? src.split("?")[0] : src;
}

export function extract(html) {
  // Desktop breakpoint hashes: an element with class hidden-<hash> is hidden on desktop.
  const desktop = new Set();
  const hyd = html.match(/data-framer-hydrate-v2="([^"]+)"/);
  if (hyd) {
    try {
      const data = JSON.parse(dec(hyd[1]));
      for (const bp of data.breakpoints || []) if (/^\(min-width: \d+px\)$/.test(bp.mediaQuery)) desktop.add(bp.hash);
    } catch {}
  }
  let b = html.slice(html.indexOf("<body"));
  b = b
    .replace(/<script[\s\S]*?<\/script>/g, "")
    .replace(/<style[\s\S]*?<\/style>/g, "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<svg[\s\S]*?<\/svg>/g, "");

  const blocks = [];
  const stack = []; // {tag, kind}
  let skipDepth = -1;
  let text = null; // {tag, html}
  let list = null; // {items:[], imgs:[], depth}
  let link = null; // {href, text, depth}
  let loose = "";

  const flushLoose = () => {
    const s = loose.replace(/\s+/g, " ").trim();
    if (s) blocks.push({ t: "text", text: s });
    loose = "";
  };
  const pushMedia = (blk) => {
    if (list) list.imgs.push(blk);
    else blocks.push(blk);
  };

  const re = /<(\/?)([a-zA-Z][a-zA-Z0-9]*)((?:[^>"']|"[^"]*"|'[^']*')*?)(\/?)>|([^<]+)/g;
  let m;
  while ((m = re.exec(b))) {
    if (m[5] !== undefined) {
      if (skipDepth >= 0) continue;
      const s = dec(m[5]);
      if (text) text.html += esc(s);
      else if (link) link.text += s;
      else loose += s;
      continue;
    }
    const closing = m[1] === "/";
    const tag = m[2].toLowerCase();
    const attrs = m[3] || "";

    if (closing) {
      const i = stack.map((x) => x.tag).lastIndexOf(tag);
      if (i < 0) continue;
      const popped = stack.splice(i);
      if (skipDepth >= 0) {
        if (stack.length <= skipDepth) skipDepth = -1;
        continue;
      }
      for (const e of popped.reverse()) {
        if (e.close && text) text.html += e.close;
        if (e.kind === "text" && text) {
          const h = text.html.replace(/\s+/g, " ").trim();
          if (list && list.liOpen) list.items[list.items.length - 1] += (list.items[list.items.length - 1] ? " " : "") + h;
          else if (h) blocks.push(text.tag === "p" ? { t: "p", html: h } : { t: "h", level: +text.tag[1], html: h });
          text = null;
        } else if (e.kind === "li" && list) {
          list.liOpen = false;
        } else if (e.kind === "list" && list && e.ref === list) {
          if (list.imgs.length) {
            const seen = new Set();
            const images = list.imgs.filter((x) => x.src && !seen.has(x.src) && seen.add(x.src));
            blocks.push({ t: "carousel", images });
          } else {
            const items = list.items.map((x) => x.trim()).filter(Boolean);
            if (items.length) blocks.push({ t: "list", items });
          }
          list = list.parent;
        } else if (e.kind === "link" && link && e.ref === link) {
          const s = link.text.replace(/\s+/g, " ").trim();
          blocks.push({ t: "link", href: link.href, text: s });
          link = link.parent;
        } else if (e.kind === "button") {
          flushLoose();
        }
      }
      continue;
    }

    const selfClose = VOID.has(tag) || m[4] === "/";
    const cls = attr(attrs, "class") || "";
    if (skipDepth < 0 && tag === "div" && /ssr-variant/.test(cls)) {
      const hidden = [...cls.matchAll(/hidden-([a-z0-9]+)/g)].some((x) => desktop.has(x[1]));
      if (hidden) skipDepth = stack.length;
    }
    const entry = { tag };
    if (!selfClose) stack.push(entry);
    if (skipDepth >= 0) continue;

    if (TEXT.test(tag)) {
      flushLoose();
      if (text) continue; // nested text container: keep the outer one
      text = { tag, html: "" };
      entry.kind = "text";
    } else if (text) {
      // inline formatting inside a text container
      if (tag === "strong" || tag === "b") { text.html += "<strong>"; entry.close = "</strong>"; }
      else if (tag === "em" || tag === "i") { text.html += "<em>"; entry.close = "</em>"; }
      else if (tag === "br") text.html += "<br>";
      else if (tag === "a") { const h = attr(attrs, "href"); text.html += `<a href="${esc(h || "#")}">`; entry.close = "</a>"; }
      else if (tag === "span") {
        const st = attr(attrs, "style") || "";
        if (/token-0f5cb0bc/.test(st)) { text.html += '<span class="accent">'; entry.close = "</span>"; }
        else if (/--framer-text-color:[^;]*rgb\(0, 0, 0\)|token-be079bad/.test(st)) { text.html += '<span class="ink">'; entry.close = "</span>"; }
      }
      else if (tag === "img") {
        // image inside text: emit it after the text
      }
    } else if (tag === "ul" || tag === "ol") {
      flushLoose();
      list = { items: [], imgs: [], parent: list, liOpen: false };
      entry.kind = "list";
      entry.ref = list;
    } else if (tag === "li" && list) {
      list.items.push("");
      list.liOpen = true;
      entry.kind = "li";
    } else if (tag === "a") {
      flushLoose();
      link = { href: attr(attrs, "href") || "", text: "", parent: link };
      entry.kind = "link";
      entry.ref = link;
    } else if (tag === "button") {
      flushLoose();
      entry.kind = "button";
    } else if (tag === "img") {
      flushLoose();
      pushMedia({ t: "img", src: clean(attr(attrs, "src")), alt: attr(attrs, "alt") || "" });
    } else if (tag === "video") {
      flushLoose();
      const src = attr(attrs, "src");
      if (src) pushMedia({ t: "video", src: clean(src) });
      else entry.kind = "video";
    } else if (tag === "source") {
      const src = attr(attrs, "src");
      if (src) pushMedia({ t: "video", src: clean(src) });
    } else if (tag === "iframe") {
      flushLoose();
      blocks.push({ t: "iframe", src: attr(attrs, "src") });
    } else if (tag === "div") {
      const st = attr(attrs, "style") || "";
      const bg = st.match(/background-image:\s*url\(([^)]+)\)/);
      if (bg) { flushLoose(); pushMedia({ t: "bg", src: clean(bg[1].replace(/["']/g, "")) }); }
    }
  }
  flushLoose();

  // collapse identical consecutive blocks (Framer repeats content per variant)
  const out = [];
  for (const x of blocks) {
    const k = JSON.stringify(x);
    if (out.length && JSON.stringify(out[out.length - 1]) === k) continue;
    out.push(x);
  }
  return out;
}

// Project page: slice the content between the two "Back to Projects" links.
export function projectBlocks(html) {
  const all = extract(html);
  const idx = all.map((x, i) => (x.t === "link" && /Back to Projects/i.test(x.text) ? i : -1)).filter((i) => i >= 0);
  const body = idx.length >= 2 ? all.slice(idx[0] + 1, idx[idx.length - 1]) : all;
  return body;
}
