// Header, project filter tabs, carousels and before/after sliders. No dependencies.
(() => {
  // Header slides in after the first screenful
  const header = document.querySelector(".site-header");
  if (header) {
    const onScroll = () => header.classList.toggle("show", window.scrollY > 240);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // Project tabs: the two featured projects of each tab show larger
  const box = document.querySelector("[data-cards]");
  if (box) {
    const cards = [...box.querySelectorAll(".card")];
    const top = box.querySelector(".top");
    const rest = box.querySelector(".rest");
    const flags = { all: "featured", product: "featuredProduct", graphic: "featuredGraphic" };
    const show = (key) => {
      const list = cards.filter((c) => key === "all" || c.dataset[key] === "true");
      const big = list.filter((c) => c.dataset[flags[key]] === "true").slice(0, 2);
      for (const c of cards) c.hidden = !list.includes(c);
      top.replaceChildren(...big);
      rest.replaceChildren(...list.filter((c) => !big.includes(c)), ...cards.filter((c) => !list.includes(c)));
      for (const c of cards) c.classList.toggle("big", big.includes(c));
      document.querySelectorAll(".tab").forEach((t) => t.setAttribute("aria-pressed", String(t.dataset.tab === key)));
    };
    document.querySelectorAll(".tab").forEach((t) => t.addEventListener("click", () => show(t.dataset.tab)));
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

  // Before / after
  document.querySelectorAll(".compare").forEach((c) => {
    const input = c.querySelector("input");
    const set = (v) => c.style.setProperty("--pos", v + "%");
    input.addEventListener("input", () => set(input.value));
    set(input.value);
  });
})();
