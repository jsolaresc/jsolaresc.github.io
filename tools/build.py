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
ORDER = ["banking-platform", "jarvis", "artume", "up", "workflow-app-features", "yeti", "cui-cronos", "lineartec", "holiday-animations", "goicoechea", "tatuajes-neuron"]
MAX_W = 2400

esc = lambda s: html.escape(s or "", quote=True)
strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()



def v(path):
    """Asset URL with a content hash, so browsers fetch the new file after each change."""
    import hashlib
    f = ROOT / path.lstrip("/")
    h = hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"
    return f"{path}?v={h}"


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
    fav_tag = '<link rel="icon" type="image/png" href="/assets/favicon-black.png" media="(prefers-color-scheme: light)">\n<link rel="icon" type="image/png" href="/assets/favicon-white.png" media="(prefers-color-scheme: dark)">\n<link rel="apple-touch-icon" href="/assets/favicon-black.png">'
    nav = "".join(f'<a href="/#{k}">{k.title()}</a>' for k in ("projects", "experience", "contact"))
    links = "".join(f'<li><a href="{esc(l["href"])}"{" target=\"_blank\" rel=\"noopener\"" if l["href"].startswith("http") or l["href"].endswith(".pdf") else ""}>{l["label"]}{ARROW_UP}</a></li>' for l in home["links"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.add("js")</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="website">\n<meta property="og:site_name" content="Joaquín Solares Costa">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}{og_url}">
<meta name="twitter:card" content="summary_large_image">
{fav_tag}
<link rel="preload" href="/assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v("/assets/css/site.css")}">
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
<script src="{v("/assets/js/site.js")}" defer></script>
{extra_js}
</body>
</html>
"""


# ---------- home ----------
GREETINGS = [("snap", "IAE team · Snap Inc."), ("lineartec", "Lineartec"), ("quiscayo", "Estancia Alto de Quiscayo"), ("goicoechea", "Goicoechea"), ("solares", "Solares Consultores"), ("rona-v2", "Rona Videogames"), ("glux", "My UX team · Hitachi Digital")]
_gvid = lambda k, extra="": f'<video src="/assets/greetings/{k}.mp4" poster="/assets/greetings/{k}.webp" muted playsinline preload="none" {extra}></video>'
_gbars = lambda *ws: "".join(f'<i style="width:{w}%"></i>' for w in ws)


def card_pic(c):
    """Card cover: a looping video when the card has one, otherwise the image."""
    if c.get("video"):
        url, w, h, _ = media("/assets/media/" + c["image"])
        return f'<video src="{c["video"]}" poster="{url}" muted loop playsinline preload="none" data-autoplay aria-label="{esc(c["alt"])}"></video>'
    return img_tag("/assets/media/" + c["image"], c["alt"])


def greet_context():
    """Desktop mockup that changes channel with each animation (email, Slack, Google Chat) and a WhatsApp phone."""
    bars = _gbars
    slot = lambda ch: f'<video class="g-slot" data-ch="{ch}" muted playsinline preload="none"></video>'
    mail = f"""<div class="skin skin-mail" data-skin="mail">
          <div class="gm-head"><b class="gm-avatar"></b><div class="gm-lines">{bars(38, 24)}</div></div>
          <div class="gm-subject">{bars(62)}</div>
          <div class="gm-body">{bars(92, 84, 88, 46)}<span class="gm-gap"></span>{bars(90, 72)}<span class="gm-gap"></span>{bars(22, 30)}</div>
          <div class="gm-sign">{slot("mail")}</div>
          <div class="gm-foot">{bars(70, 55)}</div>
        </div>"""
    slack = f"""<div class="skin skin-slack" data-skin="slack">
          <aside class="sl-side"><b></b>{bars(70, 55, 62, 48, 66)}</aside>
          <div class="sl-main">
            <div class="sl-head"><span>#</span>{bars(28)}</div>
            <div class="sl-msg"><b></b><div>{bars(22)}{bars(80, 46)}</div></div>
            <div class="sl-msg"><b></b><div>{bars(18)}{bars(36)}<div class="sl-media">{slot("slack")}</div></div></div>
            <div class="sl-input">{bars(30)}</div>
          </div>
        </div>"""
    gchat = f"""<div class="skin skin-gchat" data-skin="gchat">
          <div class="gc-head"><b class="gm-avatar"></b><div class="gm-lines">{bars(30, 18)}</div></div>
          <div class="gc-chat">
            <div class="gc-in">{bars(84, 50)}</div>
            <div class="gc-out"><div class="gc-media">{slot("gchat")}</div></div>
            <div class="gc-in">{bars(60)}</div>
          </div>
          <div class="gc-input">{bars(34)}</div>
        </div>"""
    desk = f"""<figure class="gm gm-desk" data-channel="mail">
      <div class="gm-window" aria-hidden="true">
        <div class="gm-chrome"><span></span><span></span><span></span></div>
        <div class="skins">{mail}{slack}{gchat}</div>
      </div>
      <figcaption><span data-cap="mail">In an email signature</span><span data-cap="slack">On Slack</span><span data-cap="gchat">On Google Chat</span></figcaption>
    </figure>"""
    phone = f"""<figure class="gm gm-wa">
      <div class="gm-phone" aria-hidden="true">
        <div class="wa-top"><span class="wa-back"></span><b class="gm-avatar"></b><div class="gm-lines">{bars(55, 32)}</div></div>
        <div class="wa-chat">
          <div class="wa-in">{bars(80, 52)}<em>16:12</em></div>
          <div class="wa-out wa-media"><video class="wa-vid" muted playsinline loop preload="none"></video><div class="wa-cap">{bars(86, 40)}</div><em>16:20 <s>✓✓</s></em></div>
          <div class="wa-in">{bars(64)}<em>16:21</em></div>
        </div>
        <div class="wa-input"><span>{bars(40)}</span><b></b></div>
      </div>
      <figcaption>On WhatsApp</figcaption>
    </figure>"""
    return f'<div class="greet-context" data-greet>{desk}{phone}</div>'


def greet_grid():
    native = {"glux": 800, "rona-v2": 960}  # GIF widths; the rest are 640 px
    tiles = "".join(f'<figure class="gt"><div class="gt-frame">{_gvid(k, f"loop data-autoplay data-w={native.get(k, 640)} aria-label=\"{esc(n)}\"")}</div><figcaption>{esc(n)}</figcaption></figure>' for k, n in GREETINGS)
    return f'<div class="greet-grid">{tiles}</div>'


def build_home(home):
    links = "".join(f'<a class="pill" href="{esc(l["href"])}"{" target=\"_blank\" rel=\"noopener\"" if l["href"].startswith("http") or l["href"].endswith(".pdf") else ""}>{l["label"]}</a>' for l in home["links"])

    def card(c, big):
        flags = " ".join(f'data-{k.lower() if k in ("product", "graphic") else k}="{str(c[k]).lower()}"' for k in ("product", "graphic", "featured"))
        flags += f' data-featured-product="{str(c["featuredProduct"]).lower()}" data-featured-graphic="{str(c["featuredGraphic"]).lower()}" data-graphic-order="{c.get("graphicOrder", 9)}"'
        return f'''<a class="card{" big" if big else ""}" data-reveal href="/project/{c["slug"]}/" {flags}>
        <div class="pic">{card_pic(c)}</div>
        <h3>{esc(c["title"])}</h3><p>{esc(c["subtitle"])}</p></a>'''

    cards = home["cards"]
    top = [c for c in cards if c["featured"]][:3]
    rest = [c for c in cards if c not in top]
    counts = {"all": len(cards), "product": sum(c["product"] for c in cards), "graphic": sum(c["graphic"] for c in cards)}
    tabs = "".join(f'<button type="button" class="tab" data-tab="{k}" aria-pressed="{str(k == "all").lower()}">{esc(v)} <span>{counts[k]}</span></button>' for k, v in home["tabs"].items())

    def xp_rows(entries):
        rows = []
        for e in entries:
            for r in e["roles"]:
                y0 = r["start"][:4]
                y1 = "Now" if r["end"] == "now" else r["end"][:4]
                years = y0 if y0 == y1 else f"{y0}<span>—</span>{y1}"
                desc = f'<div class="xp-desc"><ul>{"".join(f"<li>{esc(x)}</li>" for x in r["desc"])}</ul></div>' if r.get("desc") else ""
                has = " has-desc" if desc else ""
                rows.append(f'''<li class="xp-item{has}" data-reveal{' tabindex="0"' if desc else ""}>
          <p class="xp-years" aria-hidden="true">{years}</p>
          <div class="xp-main"><h3>{esc(r["title"])}</h3><p>{esc(e["org"])}</p>{desc}</div>
          <p class="xp-dates">{esc(r["dates"])}</p>
        </li>''')
        return "".join(rows)

    chart = f'''<div class="xp">
      <ol>{xp_rows(home["experience"])}</ol>
      <h2 class="eyebrow xp-sub" id="education">Education</h2>
      <ol>{xp_rows(home["education"])}</ol>
    </div>'''

    skills = "".join(f'''<li class="skill" data-reveal style="--d:{k * 70}ms"><h3>{esc(sk["title"])}</h3><ul>{"".join(f"<li>{esc(i)}</li>" for i in sk["items"])}</ul></li>''' for k, sk in enumerate(home["skills"]))
    every = [i for sk in home["skills"] for i in sk["items"]]
    half = len(every) // 2
    row = lambda items: "".join(f"<span>{esc(i)}</span>" for i in items)
    marquee = f'''<div class="marquee" aria-hidden="true">
    <div class="lane"><div>{row(every[:half])}</div><div>{row(every[:half])}</div></div>
    <div class="lane rev"><div>{row(every[half:])}</div><div>{row(every[half:])}</div></div>
  </div>'''

    orbit_text = " · ".join(["UX/UI", "PRODUCT", "CONTENT", "VISUAL", "DESIGNER"] * 2) + " · "
    first, last = home["name"].split(" ", 1)
    split = lambda w, off: "".join(f'<span class="ch" style="--i:{off + k}">{esc(c)}</span>' for k, c in enumerate(w))
    name_html = f'<span class="word">{split(first, 0)}</span> <span class="word">{split(last.split(" ")[0], len(first))}</span> <span class="word">{split(last.split(" ")[1], len(first) + 8)}</span>'
    body = f"""
<div class="wrap">
  <section class="intro" aria-label="About">
    <div class="portrait-wrap">
      <svg class="orbit" viewBox="0 0 300 300" aria-hidden="true"><defs><path id="orbit-path" d="M150,150 m-138,0 a138,138 0 1,1 276,0 a138,138 0 1,1 -276,0"/></defs><text><textPath href="#orbit-path" textLength="862" lengthAdjust="spacing">{orbit_text}</textPath></text></svg>
      <div class="portrait">{img_tag(home["portrait"], home["portraitAlt"], lazy=False)}</div>
    </div>
    <div class="intro-text">
      <p class="role"><span class="cycle" aria-hidden="true"><span>Product</span><span>UX/UI</span><span>Content</span><span>Visual</span></span><span class="sr-only">Product</span> Designer</p>
      <h1 aria-label="{esc(home["name"])}"><span aria-hidden="true">{name_html}</span></h1>
      <p class="bio" data-reveal>{esc(home["bio"])}</p>
      <p class="open" data-reveal>{esc(home["availability"])}</p>
      <p class="more" data-reveal>More about me</p>
      <div class="pills" data-reveal>{links}</div>
    </div>
  </section>

  <section class="section" id="projects" aria-labelledby="projects-title">
    <h2 class="eyebrow" id="projects-title">Projects</h2>
    <div class="tabs" role="group" aria-label="Filter projects">{tabs}<span class="tab-ink" aria-hidden="true"></span></div>
    <div class="cards" data-cards>
      <div class="top" style="--n:{len(top)}">{"".join(card(c, True) for c in top)}</div>
      <div class="rest">{"".join(card(c, False) for c in rest)}</div>
    </div>
  </section>

  <section class="section" id="experience" aria-labelledby="experience-title">
    <h2 class="eyebrow" id="experience-title">Experience</h2>
    {chart}
  </section>

  <section class="section" aria-labelledby="skills-title">
    <h2 class="eyebrow" id="skills-title">Skills</h2>
    <ul class="skills">{skills}</ul>
  </section>
</div>
{marquee}
<div class="wrap">
  <figure class="quote" data-reveal>
    <blockquote>{esc(home["quote"]["text"])}</blockquote>
    <figcaption>{esc(home["quote"]["author"])}</figcaption>
  </figure>
</div>"""
    site = json.loads((ROOT / "content/site.json").read_text()) if (ROOT / "content/site.json").exists() else {}
    title = site.get("title") or f'{home["name"]} | UX/UI Designer'
    desc = site.get("description") or home["bio"]
    return page(title, desc, "/", body, home)



# ---------- interactive pieces ----------
GOICO_BRANDS = {"zjszlX1ZtnVe38vN9R50hou4cbE", "FAtG5wKICCaN3fSRKhaXlDN6XY", "5kKCK6yHgtWmEJRzo4YaqyDRQ", "GipT5sbQJKuLnx868kYQX8Tzkkc", "YDy6kZH34WbtdSXbSWGnExrnRs", "kNWxYMBkXKMtnrBYvtF8LhIGdyM", "lCMH9t64AodpMiSacAJuOSh7Ws", "wSOEReKjVrFzFeQHpXmDUouvQA", "QKfzxdNLDaO1uJkiyuOBLVvTig"}


def goico_feed(images):
    items, counts = [], {"brand": 0, "category": 0}
    for k, im in enumerate(images):
        key = im["src"].rsplit("/", 1)[1].split(".")[0]
        kind = "brand" if key in GOICO_BRANDS else "other" if "logo" in im.get("alt", "").lower() else "category"
        if kind in counts:
            counts[kind] += 1
        label = im.get("alt", "").replace(" post", "")
        items.append(f'<li class="post" data-kind="{kind}" style="--k:{k}"><button type="button" aria-label="Open: {esc(label)}">{img_tag(im["src"], im.get("alt", ""))}<span>{esc(label)}</span></button></li>')
    tabs = f'<button type="button" class="feed-tab" data-f="all" aria-pressed="true">All <span>{len(images)}</span></button><button type="button" class="feed-tab" data-f="brand" aria-pressed="false">Brand posts <span>{counts["brand"]}</span></button><button type="button" class="feed-tab" data-f="category" aria-pressed="false">Category posts <span>{counts["category"]}</span></button>'
    return f'''<div class="feed" data-feed>
  <div class="feed-tabs" role="group" aria-label="Filter posts">{tabs}</div>
  <ul class="feed-grid">{"".join(items)}</ul>
  <dialog class="lightbox" aria-label="Post">
    <button type="button" class="lb-close" aria-label="Close">×</button>
    <button type="button" class="lb-prev" aria-label="Previous">{CHEV("M15 18l-6-6 6-6")}</button>
    <img alt="">
    <button type="button" class="lb-next" aria-label="Next">{CHEV("M9 18l6-6-6-6")}</button>
    <p class="lb-cap"></p>
  </dialog>
</div>'''


def share_image(slug, src):
    """1200x630 JPG for link previews (LinkedIn and WhatsApp skip WebP)."""
    out = ROOT / "assets/og" / f"{slug}.jpg"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(ROOT / src.lstrip("/")) as im:
            im = im.convert("RGB")
            W, H = 1200, 630
            k = max(W / im.width, H / im.height)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            l, t = (im.width - W) // 2, (im.height - H) // 2
            im.crop((l, t, l + W, t + H)).save(out, "JPEG", quality=85)
    return f"/assets/og/{slug}.jpg"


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
    interactive = False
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
        elif t == "carousel" and c["slug"] == "goicoechea" and not interactive:
            out.append(goico_feed(b["images"]))
            interactive = True
        elif t == "carousel" and c["slug"] == "goicoechea":
            pass
        elif t == "carousel":
            srcs = {x["src"] for x in b["images"]}
            prev_srcs = {x["src"] for x in blocks[i - 1]["images"]} if i and blocks[i - 1]["t"] == "carousel" else set()
            if b["images"] and not srcs <= prev_srcs:
                out.append(carousel(b["images"]))
        elif t == "greet-context":
            out.append(greet_context())
        elif t == "greet-grid":
            out.append(greet_grid())
        elif t == "reels":
            figs = "".join(f'<figure class="reel"><div class="reel-frame"><video src="/assets/reels/goico-{k}.mp4" poster="/assets/reels/goico-{k}.webp" muted loop playsinline preload="none" aria-label="{esc(cap)} Reel"></video></div><figcaption>{esc(cap)}</figcaption></figure>' for k, cap in b["items"])
            out.append(f'<div class="reels">{figs}</div>')
        elif t == "iframe":
            src = b.get("src") or ""
            if src:
                out.append(f'<div class="embed"><iframe src="{esc(src)}" title="Interactive prototype" loading="lazy" allowfullscreen></iframe></div>')
        i += 1

    body = f"""
<div class="progress" aria-hidden="true"></div>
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
    extra_head = '<link rel="stylesheet" href="' + v("/assets/css/jarvis.css") + '">' if jarvis_done else ""
    extra_js = '<script src="' + v("/assets/js/jarvis.js") + '" defer></script>' if jarvis_done else ""
    if interactive:
        extra_head += '<link rel="stylesheet" href="' + v("/assets/css/interactive.css") + '">'
        extra_js += '<script src="' + v("/assets/js/interactive.js") + '" defer></script>'
    desc = c.get("description") or (strip(intro[0]) if intro else "")
    card = next((x for x in home["cards"] if x["slug"] == c["slug"]), None)
    og = share_image(c["slug"], media("/assets/media/" + card["image"])[0]) if card else None
    return page(c.get("title") or title, desc, f'/project/{c["slug"]}/', body, home, og, extra_head, extra_js)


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
