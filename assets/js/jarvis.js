// Jarvis desktop demo: the notch with eyes that follow the pointer and the hover panel of the real app.
// Plain-JS port of the Framer code component.
(() => {
  const root = document.querySelector("[data-jarvis]");
  if (!root) return;

  const EYE = "#8BE9FF";
  const t = {
    placeholder: "Type or talk to Jarvis…",
    quick: "Quick actions",
    listening: "Listening…",
    hint: "Hover the notch · click a quick action",
    nothing: "Nothing playing",
    modes: ["Normal", "Work", "Game", "Sleep"],
    actions: [
      { id: "music", label: "Play music", ask: "Play my Supermix", say: "Playing your Supermix", done: "Music" },
      { id: "photo", label: "Send a photo", ask: "Send Ana a photo", say: "Photo sent to Ana", done: "WhatsApp" },
      { id: "clip", label: "Save clip", ask: "Clip that!", say: "Saved the last 30 seconds", done: "Clip" },
      { id: "game", label: "Game mode", ask: "Game mode", say: "Headset on, Steam open", done: "Game mode" },
    ],
    ok: "done",
    song: "Supermix",
    artist: "YouTube Music",
  };
  const icons = {
    music: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    photo: '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>',
    clip: `<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.5" fill="${EYE}"/>`,
    game: `<rect x="2" y="6" width="20" height="12" rx="4"/><path d="M6 12h4M8 10v4"/><circle cx="16" cy="11" r="0.6" fill="${EYE}"/><circle cx="18" cy="13" r="0.6" fill="${EYE}"/>`,
  };
  const svg = (inner) => `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="${EYE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  root.innerHTML = `
  <div class="jd">
    <div class="jd-glow" aria-hidden="true"></div>
    <div class="jd-icons" aria-hidden="true">${["#5B8DEF", "#F4B400", "#25D366"].map((c) => `<div><i style="background:linear-gradient(145deg,${c},${c}99)"></i><b></b></div>`).join("")}</div>
    <div class="jd-top">
      <div class="jd-notch" role="button" tabindex="0" aria-label="Jarvis" aria-expanded="false">
        <div class="jd-bar">
          <div class="jd-eyes"><div class="jd-anim"><i></i><i></i></div></div>
          <div class="jd-legend"></div>
          <div class="jd-gear" aria-hidden="true"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-2.82 1.17V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 7 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 3.6 15a1.65 1.65 0 0 0-1.51-1H2a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 3.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 7.92 3.6H8a1.65 1.65 0 0 0 1-1.51V2a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 20.4 8v.09a1.65 1.65 0 0 0 1.51 1H22a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg></div>
        </div>
        <div class="jd-drawer"><div class="jd-inner"><div class="jd-panel">
          <div class="jd-row"><div class="jd-input">${t.placeholder}</div><button type="button" class="jd-mic" aria-label="Mic"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#04121a" stroke-width="2.2" stroke-linecap="round"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5"/></svg></button></div>
          <div class="jd-small">${t.quick}</div>
          <div class="jd-tiles">${t.actions.map((a, i) => `<button type="button" class="jd-tile" data-i="${i}">${svg(icons[a.id])}${a.label}</button>`).join("")}</div>
          <div class="jd-player"><div class="jd-art"></div><div class="jd-song"><b>${t.nothing}</b><small></small></div><button type="button" class="jd-play" aria-label="Play"></button></div>
          <div class="jd-modes">${t.modes.map((m, i) => `<button type="button" data-m="${i}">${m}</button>`).join("")}</div>
        </div></div></div>
      </div>
    </div>
    <div class="jd-hint">${t.hint}</div>
    <div class="jd-taskbar" aria-hidden="true"><div class="jd-apps">${["#4CC2FF", "#9ba1ac", "#F4B400", "#25D366", "#E5484D", "#8B5CF6"].map((c, i) => `<i style="${i === 0 ? `border:2px solid ${c}` : `background:linear-gradient(145deg,${c},${c}aa)`}"></i>`).join("")}</div><div class="jd-time"></div></div>
  </div>`;

  const $ = (s) => root.querySelector(s);
  const notch = $(".jd-notch"), eyes = $(".jd-eyes"), anim = $(".jd-anim"), eyeEls = [...root.querySelectorAll(".jd-anim i")];
  const legendEl = $(".jd-legend"), top = $(".jd-top"), hint = $(".jd-hint"), mic = $(".jd-mic");
  const songB = $(".jd-song b"), songS = $(".jd-song small"), art = $(".jd-art"), playBtn = $(".jd-play"), timeEl = $(".jd-time");

  const s = { open: false, phase: "rest", legend: "", mode: 0, playing: false, beat: 0, blink: false, look: { x: 0, y: 0 } };
  let timers = [], closeT, openT, demoDone = false, beatT;

  const render = () => {
    const active = s.phase !== "rest";
    const dancing = s.playing && !active && !reduced;
    notch.style.width = (s.open ? 360 : active ? 280 : 165) + "px";
    notch.classList.toggle("open", s.open);
    notch.setAttribute("aria-expanded", String(s.open));
    hint.hidden = s.open;
    legendEl.textContent = s.legend;
    legendEl.classList.toggle("on", !!s.legend);
    $(".jd-bar").style.gap = s.legend ? "10px" : "0";
    legendEl.style.maxWidth = s.legend ? (s.open ? 230 : 170) + "px" : "0";

    let h = 19, w = 12, color = EYE, rot = 0, radius = "6px";
    if (s.phase === "listening") { h = 22; w = 13; }
    if (s.phase === "thinking") h = 13;
    if (dancing) { h = 13; radius = "9px 9px 3px 3px"; }
    const lean = dancing ? (s.beat % 4 < 2 ? -6 : 6) : 0;
    const glow = s.phase === "ok" ? 18 : dancing && s.beat % 2 === 0 ? 16 : 10;
    anim.style.animation = s.phase === "thinking" && !reduced ? "jdThink 1.6s ease-in-out infinite" : s.phase === "ok" && !reduced ? "jdJump .45s cubic-bezier(.3,.9,.3,1)" : "none";
    eyeEls.forEach((e, k) => {
      e.style.width = w + "px";
      e.style.height = h + "px";
      e.style.borderRadius = radius;
      e.style.background = color;
      e.style.boxShadow = `0 0 ${glow}px ${color}${s.phase === "ok" ? "d9" : "8c"}`;
      e.style.transform = s.blink && !active ? "scaleY(0.08)" : "";
      e.style.rotate = (k === 0 ? 1 : -1) * rot + lean + "deg";
      e.style.animation = s.blink && !active ? "none" : s.phase === "ok" && !reduced ? "jdNod .8s ease-in-out" : s.phase === "listening" && !reduced ? "jdBreath 1.2s ease-in-out infinite" : "none";
    });
    moveEyes();
    mic.style.animation = s.phase === "listening" && !reduced ? "jdPulse 1.2s ease-in-out infinite" : "none";
    songB.textContent = s.playing ? t.song : t.nothing;
    songS.textContent = s.playing ? t.artist : "";
    art.classList.toggle("on", s.playing);
    playBtn.innerHTML = s.playing
      ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>'
      : '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4l13 8-13 8z"/></svg>';
    root.querySelectorAll(".jd-modes button").forEach((b, i) => b.classList.toggle("on", i === s.mode));
  };
  const moveEyes = () => {
    const dancing = s.playing && s.phase === "rest" && !reduced;
    const bounce = dancing ? (s.beat % 2 === 0 ? -3 : 0) : 0;
    const x = s.phase === "thinking" ? 0 : s.look.x;
    const y = (s.phase === "thinking" ? -3 : s.look.y) + bounce;
    eyes.style.transform = `translate(${x}px, ${y}px)`;
  };
  const set = (patch) => { Object.assign(s, patch); render(); };
  const later = (fn, ms) => timers.push(setTimeout(fn, ms));
  const setPlaying = (p) => {
    clearInterval(beatT);
    if (p && !reduced) beatT = setInterval(() => { s.beat++; render(); }, 60000 / 108);
    set({ playing: p });
  };
  const run = (i, fromMic = false) => {
    const a = t.actions[i];
    timers.forEach(clearTimeout);
    timers = [];
    setPlaying(false);
    const d = fromMic ? 1100 : 0;
    set(fromMic ? { phase: "listening", legend: t.listening } : { phase: "thinking", legend: a.ask });
    later(() => set({ phase: "thinking", legend: a.ask }), d);
    later(() => set({ phase: "speaking", legend: a.say }), d + 1200);
    later(() => set({ phase: "ok", legend: `${a.done} · ${t.ok}`, mode: a.id === "game" ? 2 : s.mode }), d + 2800);
    later(() => { set({ phase: "rest", legend: "" }); if (a.id === "music") setPlaying(true); }, d + 3800);
  };
  const enter = () => {
    clearTimeout(closeT);
    openT = setTimeout(() => {
      set({ open: true });
      if (!demoDone) { demoDone = true; run(0); }
    }, 170);
  };
  const leave = () => { clearTimeout(openT); closeT = setTimeout(() => set({ open: false }), 480); };

  notch.addEventListener("mouseenter", enter);
  notch.addEventListener("mouseleave", leave);
  notch.addEventListener("focusin", enter);
  notch.addEventListener("focusout", (e) => { if (!notch.contains(e.relatedTarget)) leave(); });
  notch.addEventListener("click", (e) => { if (e.target === notch || e.target.closest(".jd-bar")) set({ open: !s.open }); });
  mic.addEventListener("click", () => run(0, true));
  root.querySelectorAll(".jd-tile").forEach((b) => b.addEventListener("click", () => run(+b.dataset.i)));
  root.querySelectorAll(".jd-modes button").forEach((b) => b.addEventListener("click", () => set({ mode: +b.dataset.m })));
  playBtn.addEventListener("click", () => setPlaying(!s.playing));

  let raf = 0;
  addEventListener("pointermove", (e) => {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      const r = eyes.getBoundingClientRect();
      s.look = { x: clamp((e.clientX - (r.left + r.width / 2)) / 32, -5, 5), y: clamp((e.clientY - (r.top + r.height / 2)) / 48, -2, 3.5) };
      moveEyes();
    });
  }, { passive: true });

  const blinkLoop = () => setTimeout(() => { set({ blink: true }); setTimeout(() => set({ blink: false }), 120); blinkLoop(); }, 2400 + Math.random() * 3800);
  blinkLoop();

  const scale = () => {
    const k = clamp(root.clientWidth / 1050, 0.7, 1.05);
    root.style.setProperty("--s", k);
  };
  new ResizeObserver(scale).observe(root);
  const clock = () => (timeEl.textContent = new Date().toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" }));
  clock();
  setInterval(clock, 30000);
  render();
})();
