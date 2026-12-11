// Interactive pieces inside case studies: brand switcher (Banking), clickable prototype (Yeti), filterable feed (Goicoechea).
(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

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
