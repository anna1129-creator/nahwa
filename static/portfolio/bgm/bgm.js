(() => {
  const TRACKS = { "/portfolio/svs": "svs", "/portfolio/nahwa": "nahwa" };
  const here = location.pathname.replace(/\/+$/, "") || "/portfolio";
  const name = TRACKS[here] || "main";
  const url = `/static/portfolio/bgm/${name}.mp3`;
  const KEY = "pf-bgm-on";

  const read = () => { try { return localStorage.getItem(KEY) === "1"; } catch { return false; } };
  const save = (on) => { try { localStorage.setItem(KEY, on ? "1" : "0"); } catch {} };

  fetch(url, { method: "HEAD" }).then((res) => {
    if (!res.ok) return;
    const audio = new Audio(url);
    audio.loop = true;
    audio.preload = "none";
    audio.volume = 0;

    const style = document.createElement("style");
    style.textContent = `
      .pfbgm{position:fixed;right:16px;bottom:16px;z-index:9998;display:flex;align-items:center;gap:8px;
        padding:9px 14px;border:1px solid rgba(255,255,255,.18);border-radius:999px;background:rgba(17,24,39,.86);
        color:#f9fafb;font:600 13px/1 "Noto Sans KR",system-ui,sans-serif;cursor:pointer;backdrop-filter:blur(6px)}
      .pfbgm:hover,.pfbgm:focus-visible{background:rgba(31,41,55,.95);outline:none}
      .pfbgm i{display:inline-flex;gap:2px;align-items:flex-end;height:12px}
      .pfbgm i b{width:3px;height:4px;background:currentColor;border-radius:1px}
      .pfbgm[aria-pressed=true] i b{animation:pfbgm .9s ease-in-out infinite}
      .pfbgm[aria-pressed=true] i b:nth-child(2){animation-delay:.2s}
      .pfbgm[aria-pressed=true] i b:nth-child(3){animation-delay:.4s}
      @keyframes pfbgm{0%,100%{height:4px}50%{height:12px}}
      @media (prefers-reduced-motion:reduce){.pfbgm i b{animation:none!important}}`;
    document.head.appendChild(style);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "pfbgm";
    btn.innerHTML = '<i aria-hidden="true"><b></b><b></b><b></b></i><span></span>';
    const label = btn.querySelector("span");
    document.body.appendChild(btn);

    let timer;
    const fade = (to, done) => {
      clearInterval(timer);
      timer = setInterval(() => {
        const next = audio.volume + (to > audio.volume ? 0.03 : -0.03);
        if ((to > audio.volume && next >= to) || (to <= audio.volume && next <= to)) {
          audio.volume = Math.max(0, Math.min(1, to));
          clearInterval(timer);
          if (done) done();
        } else audio.volume = Math.max(0, Math.min(1, next));
      }, 40);
    };
    const show = (on) => { btn.setAttribute("aria-pressed", String(on)); label.textContent = on ? "소리 끄기" : "소리 켜기"; };
    const start = () => audio.play().then(() => { show(true); save(true); fade(0.35); }).catch(() => show(false));
    const stop = () => { show(false); save(false); fade(0, () => audio.pause()); };

    show(false);
    btn.addEventListener("click", () => (audio.paused ? start() : stop()));
    if (read()) start();
  }).catch(() => {});
})();
