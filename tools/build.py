#!/usr/bin/env python3
"""Builds the static site from data/home.json and content/*.json.

    python3 tools/build.py

Media: files referenced as /assets/media/<file> are optimized once into assets/img/
(WebP for photos, MP4 for videos). If the source in assets/media is gone, the optimized
copy is used as is.
"""
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://jsolaresc.github.io"
ORDER = ["banking-platform", "jarvis", "artume", "up", "workflow-app-features", "yeti", "cui-cronos", "lineartec", "goicoechea", "tatuajes-neuron"]
MAX_W = 2400

esc = lambda s: html.escape(s or "", quote=True)
strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()


# ---------- media ----------
_dims = {}


def media(src):
    """Return (url, width, height, kind) for a referenced file, optimizing it once."""
    if not src or not src.startswith("/assets/media/"):
        return src, None, None, "img"
    name = src.rsplit("/", 1)[1]
    stem, ext = name.rsplit(".", 1)
    ext = ext.lower()
    source = ROOT / "assets/media" / name
    out_dir = ROOT / "assets/img"
    out_dir.mkdir(parents=True, exist_ok=True)
    if ext in ("mp4", "mov", "webm", "gif"):
        out = out_dir / f"{stem}.mp4"
        if not out.exists() and source.exists():
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(source), "-vf", "scale='min(1600,iw)':-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(out)], check=True)
        return f"/assets/img/{out.name}", None, None, "video"
    if ext == "svg":
        out = out_dir / name
        if not out.exists() and source.exists():
            shutil.copy(source, out)
        return f"/assets/img/{out.name}", None, None, "img"
    out = out_dir / f"{stem}.webp"
    if not out.exists() and source.exists():
        with Image.open(source) as im:
            im.load()
            if im.mode in ("P", "LA", "PA"):
                im = im.convert("RGBA")
            elif im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGB")
            if im.width > MAX_W:
                im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
            im.save(out, "WEBP", quality=84, method=5)
    if out.name not in _dims and out.exists():
        with Image.open(out) as im:
            _dims[out.name] = im.size
    w, h = _dims.get(out.name, (None, None))
    return f"/assets/img/{out.name}", w, h, "img"


def img_tag(src, alt="", lazy=True, cls=""):
    url, w, h, kind = media(src)
    if kind == "video":
        return f'<video src="{url}" autoplay muted loop playsinline preload="metadata"></video>'
    size = f' width="{w}" height="{h}"' if w else ""
    load = ' loading="lazy" decoding="async"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{url}" alt="{esc(alt)}"{size}{load}{c}>'


# ---------- shared chrome ----------
ARROW_UP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'
ARROW_LEFT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>'
CHEV = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'


def page(title, description, path, body, home, og_image=None, extra_head="", extra_js=""):
    site = json.loads((ROOT / "content/site.json").read_text()) if (ROOT / "content/site.json").exists() else {}
    og = og_image or site.get("ogImage") or home["portrait"]
    og_url = media(og)[0] if og else ""
    fav = site.get("favicon")
    fav_tag = f'<link rel="icon" href="{media(fav)[0]}">' if fav else ""
    nav = "".join(f'<a href="/#{k}">{k.title()}</a>' for k in ("projects", "experience", "contact"))
    links = "".join(f'<li><a href="{esc(l["href"])}"{" target=\"_blank\" rel=\"noopener\"" if l["href"].startswith("http") else ""}>{l["label"]}{ARROW_UP}</a></li>' for l in home["links"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}{og_url}">
<meta name="twitter:card" content="summary_large_image">
{fav_tag}
<link rel="preload" href="/assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
{extra_head}
</head>
<body>
<a class="sr-only" href="#content">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Home">{img_tag(home["logo"], "Logo", lazy=False)}</a>
    <nav aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="content">
{body}
</main>
<footer class="site-footer" id="contact">
  <div class="wrap">
    <div>
      <p class="eyebrow">Contact</p>
      <h2>Looking for a Designer?</h2>
    </div>
    <ul>{links}</ul>
  </div>
</footer>
<script src="/assets/js/site.js" defer></script>
{extra_js}
</body>
</html>
"""


# ---------- home ----------
def build_home(home):
    links = "".join(f'<a class="pill" href="{esc(l["href"])}"{" target=\"_blank\" rel=\"noopener\"" if l["href"].startswith("http") else ""}>{l["label"]}</a>' for l in home["links"])

    def card(c, big):
        flags = " ".join(f'data-{k.lower() if k in ("product", "graphic") else k}="{str(c[k]).lower()}"' for k in ("product", "graphic", "featured"))
        flags += f' data-featured-product="{str(c["featuredProduct"]).lower()}" data-featured-graphic="{str(c["featuredGraphic"]).lower()}"'
        return f'''<a class="card{" big" if big else ""}" href="/project/{c["slug"]}/" {flags}>
        <div class="pic">{img_tag("/assets/media/" + c["image"], c["alt"])}</div>
        <h3>{esc(c["title"])}</h3><p>{esc(c["subtitle"])}</p></a>'''

    cards = home["cards"]
    top = [c for c in cards if c["featured"]][:2]
    rest = [c for c in cards if c not in top]
    counts = {"all": len(cards), "product": sum(c["product"] for c in cards), "graphic": sum(c["graphic"] for c in cards)}
    tabs = "".join(f'<button type="button" class="tab" data-tab="{k}" aria-pressed="{str(k == "all").lower()}">{esc(v)} <span>{counts[k]}</span></button>' for k, v in home["tabs"].items())

    def timeline(entries):
        out = []
        for e in entries:
            roles = "".join(f'<div class="role-row"><h3>{esc(r["title"])}</h3><span class="dates"><span class="long">{esc(r["dates"])}</span><span class="short">{esc(r["short"])}</span></span></div>' for r in e["roles"])
            out.append(f'<div class="entry"><p class="org">{esc(e["org"])}</p><div class="roles">{roles}</div></div>')
        return "".join(out)

    skills = "".join(f'<div><h3>{esc(s["title"])}</h3><ul>{"".join(f"<li>{esc(i)}</li>" for i in s["items"])}</ul></div>' for s in home["skills"])
    body = f"""
<div class="wrap">
  <section class="intro" aria-label="About">
    <div class="portrait">{img_tag(home["portrait"], home["portraitAlt"], lazy=False)}</div>
    <div class="intro-text">
      <p class="role">{esc(home["role"])}</p>
      <h1>{esc(home["name"])}</h1>
      <p class="bio">{esc(home["bio"])}</p>
      <p class="open">{esc(home["availability"])}</p>
      <p class="more">More about me</p>
      <div class="pills">{links}</div>
    </div>
  </section>

  <section class="section" id="projects" aria-labelledby="projects-title">
    <h2 class="eyebrow" id="projects-title">Projects</h2>
    <div class="tabs" role="group" aria-label="Filter projects">{tabs}</div>
    <div class="cards" data-cards>
      <div class="top">{"".join(card(c, True) for c in top)}</div>
      <div class="rest">{"".join(card(c, False) for c in rest)}</div>
    </div>
  </section>

  <section class="section" id="experience" aria-labelledby="experience-title">
    <h2 class="eyebrow" id="experience-title">Experience</h2>
    <div class="timeline">{timeline(home["experience"])}</div>
  </section>

  <section class="section" aria-labelledby="education-title">
    <h2 class="eyebrow" id="education-title">Education</h2>
    <div class="timeline">{timeline(home["education"])}</div>
  </section>

  <section class="section" aria-labelledby="skills-title">
    <h2 class="eyebrow" id="skills-title">Skills</h2>
    <div class="skills">{skills}</div>
  </section>

  <figure class="quote">
    <blockquote>{esc(home["quote"]["text"])}</blockquote>
    <figcaption>{esc(home["quote"]["author"])}</figcaption>
  </figure>
</div>"""
    site = json.loads((ROOT / "content/site.json").read_text()) if (ROOT / "content/site.json").exists() else {}
    title = site.get("title") or f'{home["name"]} | UX/UI Designer'
    desc = site.get("description") or home["bio"]
    return page(title, desc, "/", body, home)


# ---------- case studies ----------
def is_empty(b):
    return b["t"] == "p" and not strip(b["html"].replace("<br>", ""))


def carousel(images):
    slides = []
    for im in images:
        url, w, h, _ = media(im["src"])
        ratio = f"{w / h:.4f}" if w and h else "1"
        slides.append(f'<div class="slide" data-ratio="{ratio}">{img_tag(im["src"], im.get("alt", ""))}</div>')
    dots = "".join(f'<button type="button" aria-label="Slide {i + 1}"></button>' for i in range(len(images)))
    return f'''<div class="carousel media plain" role="region" aria-roledescription="carousel" aria-label="Gallery">
  <div class="track">{"".join(slides)}</div>
  <button type="button" class="arrow prev" aria-label="Previous">{CHEV("M15 18l-6-6 6-6")}</button>
  <button type="button" class="arrow next" aria-label="Next">{CHEV("M9 18l6-6-6-6")}</button>
  <div class="dots" hidden>{dots}</div>
</div>'''


def compare(after, before):
    return f'''<div class="compare">
  {img_tag(after["src"], "After")}
  <div class="before">{img_tag(before["src"], "Before")}</div>
  <div class="handle" aria-hidden="true"></div>
  <span class="label l">Before</span><span class="label r">After</span>
  <input type="range" min="0" max="100" value="50" aria-label="Before and after comparison">
</div>'''


def build_case(c, home):
    blocks = [b for b in c["blocks"] if not is_empty(b)]
    i = 0
    title = strip(blocks[0]["html"]) if blocks and blocks[0]["t"] == "h" else c["title"]
    if blocks and blocks[0]["t"] == "h":
        i = 1
    tags = ""
    if i < len(blocks) and blocks[i]["t"] == "p":
        tags = blocks[i]["html"]
        i += 1
    intro = []
    while i < len(blocks) and blocks[i]["t"] == "p":
        intro.append(f'<p>{blocks[i]["html"]}</p>')
        i += 1

    out = []
    jarvis_done = False
    n = len(blocks)
    while i < n:
        b = blocks[i]
        t = b["t"]
        if t == "h" and strip(b["html"]).lower().startswith("project summary"):
            out.append(f'<h3>{b["html"]}</h3>')
            i += 1
            if i < n and blocks[i]["t"] == "p" and not strip(blocks[i]["html"]).endswith(":"):
                out.append(f'<p class="summary-date">{blocks[i]["html"]}</p>')
                i += 1
            cols = []
            while i + 1 < n and blocks[i]["t"] == "p" and strip(blocks[i]["html"]).endswith(":") and blocks[i + 1]["t"] == "list":
                label, items = strip(blocks[i]["html"]), blocks[i + 1]["items"]
                wide = "contribution" in label.lower() or len(items) > 5
                cols.append(f'<div class="col{" wide" if wide else ""}"><p>{esc(label)}</p><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>')
                i += 2
            if cols:
                out.append(f'<div class="summary-cols">{"".join(cols)}</div>')
            continue
        if t == "h":
            lvl = 3 if b["level"] <= 3 else 4
            out.append(f'<h{lvl}>{b["html"]}</h{lvl}>')
        elif t == "p":
            if re.fullmatch(r"Feature \d+", strip(b["html"])):
                out.append(f'<p class="eyebrow-label">{b["html"]}</p>')
            else:
                out.append(f'<p>{b["html"]}</p>')
        elif t == "list":
            out.append(f'<ul>{"".join(f"<li>{x}</li>" for x in b["items"])}</ul>')
        elif t == "link":
            if b["href"] and b["text"]:
                out.append(f'<p><a class="case-link" href="{esc(b["href"])}" target="_blank" rel="noopener">{esc(b["text"])}</a></p>')
        elif t == "text":
            if c["slug"] == "jarvis" and not jarvis_done:
                out.append('<div class="jarvis-demo media plain" data-jarvis aria-label="Interactive demo of the Jarvis notch"></div>')
                jarvis_done = True
            # other loose labels (After/Before) are consumed by the compare rule
        elif t == "bg":
            if i + 3 < n and blocks[i + 1]["t"] == "text" and blocks[i + 2]["t"] == "bg" and blocks[i + 3]["t"] == "text":
                a, b2 = (b, blocks[i + 2]) if blocks[i + 1]["text"] == "After" else (blocks[i + 2], b)
                out.append(compare(a, b2))
                i += 4
                continue
            run = [b]
            while i + 1 < n and blocks[i + 1]["t"] == "bg":
                i += 1
                run.append(blocks[i])
            cls = "cols-2" if len(run) == 2 else "cols-3" if len(run) == 3 else "cols-2"
            out.append(f'<div class="grid {cls}">{"".join(f"<div class=\"media\">{img_tag(x["src"])}</div>" for x in run)}</div>')
        elif t in ("img", "video"):
            run = [b]
            while i + 1 < n and blocks[i + 1]["t"] in ("img", "video"):
                i += 1
                run.append(blocks[i])
            if len(run) == 1:
                _, w, h, _k = media(b["src"])
                tall = " tall" if w and h and h > w * 1.25 else ""
                out.append(f'<figure class="media{tall}">{img_tag(b["src"], b.get("alt", ""))}</figure>')
            else:
                cls = "cols-3" if len(run) == 3 else "cols-2"
                out.append(f'<div class="grid {cls}">{"".join(f"<figure class=\"media\">{img_tag(x["src"], x.get("alt", ""))}</figure>" for x in run)}</div>')
        elif t == "carousel":
            srcs = {x["src"] for x in b["images"]}
            prev_srcs = {x["src"] for x in blocks[i - 1]["images"]} if i and blocks[i - 1]["t"] == "carousel" else set()
            if b["images"] and not srcs <= prev_srcs:
                out.append(carousel(b["images"]))
        elif t == "iframe":
            src = b.get("src") or ""
            if src:
                out.append(f'<div class="embed"><iframe src="{esc(src)}" title="Interactive prototype" loading="lazy" allowfullscreen></iframe></div>')
        i += 1

    body = f"""
<div class="wrap">
  <a class="back" href="/#projects">{ARROW_LEFT}Back to Projects</a>
  <header class="case-head">
    <h1>{esc(title)}</h1>
    <p class="tags">{tags}</p>
  </header>
  <div class="case-intro">{"".join(intro)}</div>
  <article class="case-body">
{chr(10).join(out)}
  </article>
  <div class="case-foot"><a class="back" href="/#projects">{ARROW_LEFT}Back to Projects</a></div>
</div>"""
    extra_head = '<link rel="stylesheet" href="/assets/css/jarvis.css">' if jarvis_done else ""
    extra_js = '<script src="/assets/js/jarvis.js" defer></script>' if jarvis_done else ""
    desc = c.get("description") or (strip(intro[0]) if intro else "")
    return page(c.get("title") or title, desc, f'/project/{c["slug"]}/', body, home, c.get("ogImage") or None, extra_head, extra_js)


def main():
    home = json.loads((ROOT / "data/home.json").read_text())
    (ROOT / "index.html").write_text(build_home(home))
    for slug in ORDER:
        f = ROOT / "content" / f"{slug}.json"
        if not f.exists():
            print("missing", f)
            continue
        c = json.loads(f.read_text())
        d = ROOT / "project" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(build_case(c, home))
    nf = page("Page not found | Joaquín Solares Costa", "This page does not exist.", "/404.html",
              '<div class="wrap"><h1 class="case-head" style="font:700 32px/1.4 var(--display);color:var(--accent)">Page not found</h1><p style="margin-top:12px"><a class="back" href="/">' + ARROW_LEFT + "Back to the portfolio</a></p></div>", home)
    (ROOT / "404.html").write_text(nf)
    print("built", 2 + len(ORDER), "pages")


if __name__ == "__main__":
    main()
