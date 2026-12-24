// Header, motion, project filter tabs, carousels and before/after sliders. No dependencies.
(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fine = matchMedia("(pointer: fine)").matches;

  // Reading progress on case studies
  const header = document.querySelector(".site-header");
  const progress = document.querySelector(".progress");
  const onScroll = () => {
    if (progress) {
      const max = document.documentElement.scrollHeight - innerHeight;
      progress.style.setProperty("--p", max > 0 ? (scrollY / max).toFixed(4) : 0);
    }
  };
  onScroll();
  addEventListener("scroll", onScroll, { passive: true });

  // Reveal on scroll
  const io = new IntersectionObserver(
    (entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }),
    { rootMargin: "0px 0px -8% 0px" }
  );
  const watch = (root = document) => root.querySelectorAll("[data-reveal]:not(.in)").forEach((el) => io.observe(el));
  watch();

  // Case study: split the title into letters, reveal blocks, parallax on big images
  const caseTitle = document.querySelector(".case-head h1");
  if (caseTitle && !reduced) {
    const text = caseTitle.textContent;
    caseTitle.setAttribute("aria-label", text);
    caseTitle.innerHTML = '<span aria-hidden="true">' + [...text].map((c, i) => (c === " " ? " " : `<span class="ch" style="--i:${i}">${c}</span>`)).join("") + "</span>";
  }
  document.querySelectorAll(".case-intro > *, .case-body > *").forEach((el) => { el.setAttribute("data-reveal", ""); });
  watch();
  if (!reduced) {
    const para = [...document.querySelectorAll(".case-body > figure.media:not(.tall)")];
    para.forEach((m) => m.classList.add("parallax"));
    const tick = () => {
      for (const m of para) {
        const r = m.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) continue;
        const k = (r.top + r.height / 2 - innerHeight / 2) / innerHeight; // -1..1
        m.style.setProperty("--py", (k * -3).toFixed(2) + "%");
      }
    };
    if (para.length) { tick(); addEventListener("scroll", () => requestAnimationFrame(tick), { passive: true }); }
  }

  // Role line: cycle the first word; the box takes the width of each word
  const cycle = document.querySelector(".cycle");
  if (cycle) {
    const words = [...cycle.children];
    let k = 0;
    const fit = () => cycle.style.setProperty("--cw", words[k].offsetWidth + "px");
    words[0].classList.add("on");
    fit();
    document.fonts && document.fonts.ready.then(fit);
    if (!reduced) setInterval(() => {
      const prev = words[k];
      k = (k + 1) % words.length;
      const next = words[k];
      prev.classList.replace("on", "out");
      next.classList.add("reset"); next.classList.remove("out"); void next.offsetWidth; next.classList.remove("reset");
      next.classList.add("on");
      fit();
      setTimeout(() => { prev.classList.add("reset"); prev.classList.remove("out"); void prev.offsetWidth; prev.classList.remove("reset"); }, 650);
    }, 3000);
  }

  // Experience: on touch screens, tap a role to open its description (one at a time)
  document.querySelectorAll(".xp-item.has-desc").forEach((it) => {
    it.setAttribute("role", "button");
    it.setAttribute("aria-expanded", "false");
    const toggle = () => {
      const open = !it.classList.contains("open");
      document.querySelectorAll(".xp-item.open").forEach((o) => { o.classList.remove("open"); o.setAttribute("aria-expanded", "false"); });
      it.classList.toggle("open", open);
      it.setAttribute("aria-expanded", String(open));
    };
    it.addEventListener("click", () => { if (!matchMedia("(hover: hover)").matches) toggle(); });
    it.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } });
  });

  // Name: each letter jumps and takes a color from the site palette
  const palette = ["#666666", "#9f968d", "#b5afa8", "#847c74", "#c9c3bc", "#7a756f"];
  let pi = 0;
  document.querySelectorAll(".intro-text h1 .ch").forEach((ch) => {
    let t;
    ch.addEventListener("pointerenter", () => {
      clearTimeout(t);
      ch.classList.add("lit");
      ch.style.color = palette[pi++ % palette.length];
      if (!reduced) ch.animate([{ translate: "0 0", scale: 1 }, { translate: "0 -12px", scale: 1.18, offset: 0.35 }, { translate: "0 0", scale: 1 }], { duration: 520, easing: "cubic-bezier(.22,1,.36,1)" });
      t = setTimeout(() => { ch.classList.remove("lit"); ch.style.color = ""; }, 900);
    });
  });

  // Skills: the fill grows from where the pointer enters
  document.querySelectorAll(".skill").forEach((s) => {
    s.addEventListener("pointerenter", (e) => {
      const r = s.getBoundingClientRect();
      s.style.setProperty("--mx", ((e.clientX - r.left) / r.width) * 100 + "%");
      s.style.setProperty("--my", ((e.clientY - r.top) / r.height) * 100 + "%");
    });
    s.addEventListener("pointerleave", (e) => {
      const r = s.getBoundingClientRect();
      s.style.setProperty("--mx", ((e.clientX - r.left) / r.width) * 100 + "%");
      s.style.setProperty("--my", ((e.clientY - r.top) / r.height) * 100 + "%");
    });
  });

  // Project tabs: the featured projects of each tab (up to three) show larger
  const box = document.querySelector("[data-cards]");
  if (box) {
    const cards = [...box.querySelectorAll(".card")];
    const top = box.querySelector(".top");
    const rest = box.querySelector(".rest");
    const tabs = [...document.querySelectorAll(".tab")];
    const ink = document.querySelector(".tab-ink");
    const flags = { all: "featured", product: "featuredProduct", graphic: "featuredGraphic" };
    const moveInk = (t) => {
      if (!ink || !t) return;
      ink.style.setProperty("--x", t.offsetLeft + "px");
      ink.style.setProperty("--w", t.offsetWidth + "px");
    };
    const show = (key) => {
      const list = cards.filter((c) => key === "all" || c.dataset[key] === "true");
      const big = list.filter((c) => c.dataset[flags[key]] === "true");
      if (key === "graphic") big.sort((a, b) => a.dataset.graphicOrder - b.dataset.graphicOrder);
      big.splice(3);
      const apply = () => {
        for (const c of cards) c.hidden = !list.includes(c);
        top.replaceChildren(...big);
        top.style.setProperty("--n", big.length);
        rest.replaceChildren(...list.filter((c) => !big.includes(c)), ...cards.filter((c) => !list.includes(c)));
        cards.forEach((c, i) => {
          c.classList.toggle("big", big.includes(c));
          c.classList.remove("in");
          c.style.setProperty("--d", list.indexOf(c) * 45 + "ms");
        });
        requestAnimationFrame(() => requestAnimationFrame(() => list.forEach((c) => c.classList.add("in"))));
      };
      if (reduced || !document.startViewTransition) apply();
      else document.startViewTransition(apply);
      tabs.forEach((t) => t.setAttribute("aria-pressed", String(t.dataset.tab === key)));
      moveInk(tabs.find((t) => t.dataset.tab === key));
    };
    tabs.forEach((t) => t.addEventListener("click", () => show(t.dataset.tab)));
    const sync = () => moveInk(tabs.find((t) => t.getAttribute("aria-pressed") === "true"));
    sync();
    document.fonts && document.fonts.ready.then(sync);
    addEventListener("resize", sync);
  }

  // Carousels: slides keep their aspect; the widest image fills the row
  document.querySelectorAll(".carousel").forEach((car) => {
    const track = car.querySelector(".track");
    const slides = [...track.children];
    const prev = car.querySelector(".prev");
    const next = car.querySelector(".next");
    const dots = car.querySelector(".dots");
    const ratios = slides.map((s) => +s.dataset.ratio || 1);
    const layout = () => {
      const w = track.clientWidth;
      const maxRatio = Math.max(...ratios);
      const h = maxRatio >= 1.2 ? w / maxRatio : Math.min(+car.dataset.max || 400, w / maxRatio);
      car.style.setProperty("--h", Math.round(h) + "px");
      const single = ratios.every((r) => r * h >= w * 0.9);
      car.classList.toggle("single", single);
      if (dots) dots.hidden = !single;
      update();
    };
    const update = () => {
      const max = track.scrollWidth - track.clientWidth - 2;
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= max;
      if (dots && !dots.hidden) {
        const i = Math.round(track.scrollLeft / track.clientWidth);
        [...dots.children].forEach((d, k) => d.setAttribute("aria-current", String(k === i)));
      }
    };
    const step = (dir) => {
      const x = track.scrollLeft;
      const edges = slides.map((s) => s.offsetLeft - track.offsetLeft);
      const target = dir > 0 ? edges.find((e) => e > x + 4) : [...edges].reverse().find((e) => e < x - 4);
      track.scrollTo({ left: target ?? (dir > 0 ? track.scrollWidth : 0) });
    };
    prev.addEventListener("click", () => step(-1));
    next.addEventListener("click", () => step(1));
    if (dots) [...dots.children].forEach((d, i) => d.addEventListener("click", () => track.scrollTo({ left: i * track.clientWidth })));
    track.addEventListener("scroll", update, { passive: true });
    new ResizeObserver(layout).observe(track);
  });

  // Image viewer: click any image in a case study to see it large
  const zoomables = [...document.querySelectorAll(".case-body figure.media img, .case-body .grid .media img, .case-body .carousel .slide img, .greet-grid video")];
  if (zoomables.length) {
    const chev = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
    const dlg = document.createElement("dialog");
    dlg.className = "viewer";
    dlg.setAttribute("aria-label", "Image viewer");
    dlg.innerHTML = `<span class="v-count"></span><button type="button" class="v-close" aria-label="Close">×</button><button type="button" class="v-prev" aria-label="Previous">${chev("M15 18l-6-6 6-6")}</button><img alt=""><video muted loop playsinline hidden></video><button type="button" class="v-next" aria-label="Next">${chev("M9 18l6-6-6-6")}</button><p class="v-cap"></p>`;
    document.body.append(dlg);
    const big = dlg.querySelector("img"), vid = dlg.querySelector("video"), cap = dlg.querySelector(".v-cap"), count = dlg.querySelector(".v-count");
    const one = zoomables.length === 1;
    dlg.querySelector(".v-prev").hidden = dlg.querySelector(".v-next").hidden = one;
    let at = 0;
    const open = (i) => {
      at = (i + zoomables.length) % zoomables.length;
      const im = zoomables[at];
      const isVid = im.tagName === "VIDEO";
      big.hidden = isVid; vid.hidden = !isVid;
      if (isVid) {
        // never wider than ~1.3x the original, so it doesn't pixelate
        vid.style.maxWidth = `min(${Math.round(+im.dataset.w * 1.3)}px, calc(100vw - 150px))`;
        vid.poster = im.poster; vid.src = im.currentSrc || im.src; vid.play().catch(() => {});
        cap.textContent = im.getAttribute("aria-label") || "";
      } else {
        vid.pause();
        big.src = im.currentSrc || im.src;
        big.alt = im.alt;
        cap.textContent = im.alt;
      }
      count.textContent = one ? "" : `${at + 1} / ${zoomables.length}`;
      if (!dlg.open) dlg.showModal();
    };
    zoomables.forEach((im, i) => {
      im.classList.add("zoomable");
      im.tabIndex = 0;
      im.addEventListener("click", () => open(i));
      im.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); } });
    });
    dlg.querySelector(".v-close").addEventListener("click", () => dlg.close());
    dlg.addEventListener("close", () => vid.pause());
    dlg.querySelector(".v-prev").addEventListener("click", () => open(at - 1));
    dlg.querySelector(".v-next").addEventListener("click", () => open(at + 1));
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("keydown", (e) => { if (e.key === "ArrowRight") open(at + 1); if (e.key === "ArrowLeft") open(at - 1); });
  }

  // Before / after
  document.querySelectorAll(".compare").forEach((c) => {
    const input = c.querySelector("input");
    const set = (v) => c.style.setProperty("--pos", v + "%");
    input.addEventListener("input", () => set(input.value));
    set(input.value);
  });
})();

// Videos that play only while on screen (Reels, card covers, holiday grid)
(() => {
  const vids = document.querySelectorAll(".reels video, video[data-autoplay]");
  if (!vids.length) return;
  if (!("IntersectionObserver" in window)) { vids.forEach((v) => v.play().catch(() => {})); return; }
  const io = new IntersectionObserver((es) => es.forEach((e) => { const v = e.target; if (e.isIntersecting) v.play().catch(() => {}); else v.pause(); }), { threshold: 0.35 });
  vids.forEach((v) => io.observe(v));
})();

// Holiday Animations: the desktop mockup switches channel (email, Slack, Google Chat)
// to match where each animation was shared; the phone shows the WhatsApp ones.
(() => {
  const box = document.querySelector("[data-greet]");
  if (!box) return;
  const desk = box.querySelector(".gm-desk");
  const slots = Object.fromEntries([...box.querySelectorAll(".g-slot")].map((v) => [v.dataset.ch, v]));
  const wa = box.querySelector(".wa-vid");
  const seq = [["snap", "slack"], ["lineartec", "mail"], ["glux", "gchat"], ["quiscayo", "mail"], ["rona-v2", "mail"], ["goicoechea", "mail"], ["solares", "mail"]];
  const phone = ["goicoechea", "solares", "lineartec", "quiscayo"];
  const src = (k) => `/assets/greetings/${k}`;
  let i = 0, p = 0, on = false;
  const set = (v, k) => { v.poster = src(k) + ".webp"; v.src = src(k) + ".mp4"; };
  const showDesk = () => {
    const [k, ch] = seq[i];
    Object.values(slots).forEach((v) => { if (v.dataset.ch !== ch) v.pause(); });
    set(slots[ch], k);
    desk.dataset.channel = ch;
    if (on) slots[ch].play().catch(() => {});
  };
  const showPhone = () => {
    if (phone[p] === seq[i][0]) p = (p + 1) % phone.length;
    set(wa, phone[p]);
    if (on) wa.play().catch(() => {});
  };
  Object.values(slots).forEach((v) => v.addEventListener("ended", () => {
    i = (i + 1) % seq.length;
    p = (p + 1) % phone.length;
    showDesk(); showPhone();
  }));
  showDesk(); showPhone();
  const run = (yes) => { on = yes; const v = slots[seq[i][1]]; if (yes) { v.play().catch(() => {}); wa.play().catch(() => {}); } else { v.pause(); wa.pause(); } };
  if (!("IntersectionObserver" in window)) return run(true);
  new IntersectionObserver((es) => run(es[0].isIntersecting), { threshold: 0.3 }).observe(box);
})();
