(() => {
  if (document.body && document.body.dataset.job) return;
  const PROJECTS = [
    { path: "/portfolio/nahwa", name: "나화 · AI 에이전트 앱" },
    { path: "/portfolio/mart", name: "B2B 데이터 마트" },
    { path: "/portfolio/svs", name: "Science Visual Studio" },
    { path: "/portfolio/dl", name: "DistilBERT 파인튜닝" },
    { path: "/portfolio/data", name: "학생 우울 위험 예측" },
  ];
  const here = location.pathname.replace(/\/+$/, "") || "/portfolio";
  const index = PROJECTS.findIndex((p) => p.path === here);

  const style = document.createElement("style");
  style.textContent = `
    .pjnav{position:fixed;top:0;left:0;right:0;z-index:9999;display:flex;align-items:center;justify-content:center;gap:4px;
      height:44px;padding:0 8px;background:#111827;color:#f9fafb;box-shadow:0 2px 10px rgba(0,0,0,.18);
      font:500 13px/1.2 "Noto Sans KR",system-ui,sans-serif}
    .pjnav__list{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
    .pjnav__list::-webkit-scrollbar{display:none}
    .pjnav a{flex:none;color:inherit;text-decoration:none;padding:7px 12px;border-radius:999px;white-space:nowrap}
    .pjnav a:hover,.pjnav a:focus-visible{background:rgba(255,255,255,.14);outline:none}
    .pjnav a[aria-current="page"]{background:#f9fafb;color:#111827;font-weight:700}
    .pjnav__step{font-weight:700}
    .pjnext{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between;max-width:960px;margin:48px auto 24px;padding:0 16px;
      font:500 14px/1.4 "Noto Sans KR",system-ui,sans-serif}
    .pjnext a{flex:1 1 260px;display:block;padding:16px 18px;border:1px solid rgba(127,127,127,.35);border-radius:14px;
      color:inherit;text-decoration:none;background:rgba(127,127,127,.06)}
    .pjnext a:hover,.pjnext a:focus-visible{border-color:currentColor}
    .pjnext small{display:block;opacity:.7;margin-bottom:4px}
    .pjnext .pjnext__next{text-align:right}
    @media (max-width:640px){.pjnav{font-size:12px}.pjnav a{padding:7px 10px}}
  `;
  document.head.appendChild(style);

  const link = (href, text, extra) => {
    const a = document.createElement("a");
    a.href = href;
    a.textContent = text;
    Object.assign(a, extra || {});
    return a;
  };

  const nav = document.createElement("nav");
  nav.className = "pjnav";
  nav.setAttribute("aria-label", "프로젝트 이동");
  const prev = index > 0 ? PROJECTS[index - 1] : null;
  const next = index >= 0 && index < PROJECTS.length - 1 ? PROJECTS[index + 1] : null;
  if (prev) nav.appendChild(link(prev.path, "←", { className: "pjnav__step", title: "이전 프로젝트: " + prev.name }));
  const list = document.createElement("div");
  list.className = "pjnav__list";
  const all = link("/portfolio", "전체");
  if (index < 0) all.setAttribute("aria-current", "page");
  list.appendChild(all);
  PROJECTS.forEach((p, i) => {
    const a = link(p.path, p.name);
    if (i === index) a.setAttribute("aria-current", "page");
    list.appendChild(a);
  });
  nav.appendChild(list);
  if (next) nav.appendChild(link(next.path, "→", { className: "pjnav__step", title: "다음 프로젝트: " + next.name }));
  document.body.appendChild(nav);
  const current = list.querySelector('[aria-current="page"]');
  if (current) list.scrollLeft = current.offsetLeft - list.clientWidth / 2 + current.clientWidth / 2;

  if (index >= 0) {
    const box = document.createElement("div");
    box.className = "pjnext";
    if (prev) {
      const a = link(prev.path, "");
      a.innerHTML = "<small>← 이전 프로젝트</small>";
      a.appendChild(document.createTextNode(prev.name));
      box.appendChild(a);
    }
    if (next) {
      const a = link(next.path, "", { className: "pjnext__next" });
      a.innerHTML = "<small>다음 프로젝트 →</small>";
      a.appendChild(document.createTextNode(next.name));
      box.appendChild(a);
    }
    document.body.insertBefore(box, nav);
  }
  const H = nav.offsetHeight || 44;
  const padTop = parseFloat(getComputedStyle(document.body).paddingTop) || 0;
  document.body.style.paddingTop = padTop + H + "px";
  document.querySelectorAll("body *").forEach((el) => {
    if (el === nav || nav.contains(el)) return;
    const cs = getComputedStyle(el);
    if (cs.position === "sticky" && cs.top !== "auto") el.style.top = (parseFloat(cs.top) || 0) + H + "px";
  });
  const root = document.documentElement;
  const sp = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0;
  root.style.scrollPaddingTop = sp + H + 8 + "px";
})();

(() => {
  const s = document.createElement("script");
  s.src = "/static/portfolio/bgm/bgm.js";
  s.defer = true;
  document.head.appendChild(s);
})();
