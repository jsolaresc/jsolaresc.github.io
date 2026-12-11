// Interactive pieces inside case studies: brand switcher (Banking), clickable prototype (Yeti), filterable feed (Goicoechea).
(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- Banking: one app, many brands ----------
  const kit = document.querySelector("[data-brandkit]");
  if (kit) {
    const brands = JSON.parse(kit.dataset.brandkit);
    const screen = kit.querySelector(".bk-screen");
    const chips = [...kit.querySelectorAll(".bk-chip")];
    const path = kit.querySelector(".bk-icon path");
    const name = kit.querySelector(".bk-name");
    const tokens = Object.fromEntries([...kit.querySelectorAll("[data-t]")].map((d) => [d.dataset.t, d]));
    let cur = -1, auto, userTook = false;
    const dark = (b) => b.id === "prairie" || b.bg.startsWith("linear") || b.id === "harbor";
    const apply = (i) => {
      if (i === cur) return;
      cur = i;
      const b = brands[i];
      const st = screen.style;
      st.setProperty("--bk-bg", b.bg);
      st.setProperty("--bk-surface", b.surface);
      st.setProperty("--bk-primary", b.primary);
      st.setProperty("--bk-onp", b.onp);
      st.setProperty("--bk-ink", b.ink);
      st.setProperty("--bk-field", b.field);
      st.setProperty("--bk-radius", b.radius);
      st.setProperty("--bk-btn", b.btn);
      st.setProperty("--bk-font", b.font);
      st.setProperty("--bk-onbg", dark(b) ? "#ffffff" : b.ink);
      path.setAttribute("d", b.icon);
      name.textContent = b.name;
      chips.forEach((c, k) => c.setAttribute("aria-pressed", String(k === i)));
      const vals = { primary: b.primary.toUpperCase(), radius: b.radius, btn: b.btn === "999px" ? "Pill" : b.btn, type: b.type };
      for (const [k, el] of Object.entries(tokens)) { el.textContent = vals[k]; el.classList.remove("flash"); void el.offsetWidth; el.classList.add("flash"); }
      if (!reduced) { screen.classList.remove("swap"); void screen.offsetWidth; screen.classList.add("swap"); }
    };
    chips.forEach((c, k) => c.addEventListener("click", () => { userTook = true; clearInterval(auto); apply(k); }));
    apply(0);
    // Cycle through brands while visible, until the visitor picks one
    if (!reduced) {
      new IntersectionObserver(([e]) => {
        clearInterval(auto);
        if (e.isIntersecting && !userTook) auto = setInterval(() => apply((cur + 1) % brands.length), 2200);
      }, { threshold: 0.5 }).observe(kit);
    }
  }

  // ---------- Yeti: clickable prototype on top of the real screens ----------
  const yeti = document.querySelector("[data-yeti]");
  if (yeti) {
    const imgs = [...yeti.querySelectorAll(".yeti-page img")];
    const state = { size: "27", color: "charcoal" };
    const show = () => {
      if (state.size === "20") state.color = "charcoal"; // the 20 oz screen exists in Charcoal
      const key = `${state.size}-${state.color}`;
      imgs.forEach((im) => im.classList.toggle("on", im.dataset.v === key));
    };
    yeti.querySelectorAll(".ys").forEach((b) =>
      b.addEventListener("click", () => {
        if (b.dataset.size) state.size = b.dataset.size;
        if (b.dataset.color) { state.color = b.dataset.color; if (b.dataset.color !== "charcoal") state.size = "27"; }
        show();
        yeti.classList.remove("hinting");
      })
    );
    // preload the other variants once the prototype is near
    new IntersectionObserver(([e], o) => {
      if (!e.isIntersecting) return;
      imgs.forEach((im) => (im.loading = "eager"));
      if (!reduced) yeti.classList.add("hinting");
      o.disconnect();
    }, { rootMargin: "300px" }).observe(yeti);
  }

  // ---------- Goicoechea: filterable feed with lightbox ----------
  const feed = document.querySelector("[data-feed]");
  if (feed) {
    const posts = [...feed.querySelectorAll(".post")];
    const tabs = [...feed.querySelectorAll(".feed-tab")];
    let filter = "all";
    new IntersectionObserver(([e], o) => { if (e.isIntersecting) { feed.classList.add("in"); o.disconnect(); } }, { threshold: 0.15 }).observe(feed);
    tabs.forEach((t) =>
      t.addEventListener("click", () => {
        filter = t.dataset.f;
        feed.classList.add("filtered");
        tabs.forEach((x) => x.setAttribute("aria-pressed", String(x === t)));
        posts.forEach((p) => p.classList.toggle("dim", filter !== "all" && p.dataset.kind !== filter));
      })
    );
    const dlg = feed.querySelector("dialog");
    const big = dlg.querySelector("img");
    const cap = dlg.querySelector(".lb-cap");
    let at = 0;
    const visible = () => posts.filter((p) => !p.classList.contains("dim"));
    const open = (p) => {
      const list = visible();
      at = list.indexOf(p);
      const im = p.querySelector("img");
      big.src = im.currentSrc || im.src;
      big.alt = im.alt;
      cap.textContent = p.querySelector("span").textContent;
      if (!dlg.open) dlg.showModal();
    };
    const step = (d) => { const list = visible(); open(list[(at + d + list.length) % list.length]); };
    posts.forEach((p) => p.querySelector("button").addEventListener("click", () => open(p)));
    dlg.querySelector(".lb-close").addEventListener("click", () => dlg.close());
    dlg.querySelector(".lb-prev").addEventListener("click", () => step(-1));
    dlg.querySelector(".lb-next").addEventListener("click", () => step(1));
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("keydown", (e) => { if (e.key === "ArrowRight") step(1); if (e.key === "ArrowLeft") step(-1); });
  }
})();
