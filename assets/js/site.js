/* AI ATLAS · 视觉志 — shared interactions (theme, nav, search, favorites, filters). */
(() => {
  const doc = document.documentElement;
  const root = doc.dataset.root || "";
  const $ = (sel, el = document) => el.querySelector(sel);
  const $$ = (sel, el = document) => Array.from(el.querySelectorAll(sel));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pad2 = (n) => String(n).padStart(2, "0");

  /* ----------------------------------------------------------------------
     Toast
     ---------------------------------------------------------------------- */
  let toastEl = null, toastTimer = 0;
  function toast(message) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "toast";
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = message;
    toastEl.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("is-visible"), 2000);
  }

  /* ----------------------------------------------------------------------
     Theme (dark default · light · system)
     ---------------------------------------------------------------------- */
  const THEME_KEY = "atlas:theme";
  const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
  function readThemeMode() {
    try {
      const v = localStorage.getItem(THEME_KEY);
      return v === "light" || v === "dark" || v === "system" ? v : "dark";
    } catch { return "dark"; }
  }
  function resolveTheme(mode) {
    if (mode === "system") return darkQuery.matches ? "dark" : "light";
    return mode;
  }
  function applyTheme(mode, persist = true) {
    const resolved = resolveTheme(mode);
    doc.dataset.theme = resolved;
    if (persist) { try { localStorage.setItem(THEME_KEY, mode); } catch {} }
    $$("[data-theme-set]").forEach((btn) => {
      const on = btn.dataset.themeSet === mode;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-pressed", String(on));
    });
    $$("[data-theme-toggle]").forEach((btn) => {
      btn.setAttribute("aria-label", resolved === "dark" ? "切换到浅色模式" : "切换到深色模式");
      btn.setAttribute("title", resolved === "dark" ? "切换到浅色模式" : "切换到深色模式");
    });
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", resolved === "dark" ? "#07080d" : "#f6f4ee");
    window.dispatchEvent(new CustomEvent("atlas:theme", { detail: resolved }));
  }
  applyTheme(readThemeMode(), false);
  darkQuery.addEventListener("change", () => { if (readThemeMode() === "system") applyTheme("system", false); });
  $$("[data-theme-toggle]").forEach((btn) => btn.addEventListener("click", () => {
    const next = doc.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(next);
  }));
  $$("[data-theme-set]").forEach((btn) => btn.addEventListener("click", () => applyTheme(btn.dataset.themeSet)));

  /* ----------------------------------------------------------------------
     Header: scrolled state, rooms dropdown, mobile menu
     ---------------------------------------------------------------------- */
  const nav = $("#siteNav");
  if (nav) {
    const syncNav = () => nav.classList.toggle("is-scrolled", window.scrollY > 12);
    syncNav();
    window.addEventListener("scroll", syncNav, { passive: true });
  }

  const drop = $("[data-nav-drop]");
  if (drop) {
    const trigger = $(".nav-link--btn", drop);
    let closeTimer = 0;
    const openDrop = () => { drop.classList.add("is-open"); trigger.setAttribute("aria-expanded", "true"); };
    const closeDrop = () => { drop.classList.remove("is-open"); trigger.setAttribute("aria-expanded", "false"); };
    trigger.addEventListener("click", (e) => {
      e.stopPropagation();
      drop.classList.contains("is-open") ? closeDrop() : openDrop();
    });
    trigger.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") { clearTimeout(closeTimer); openDrop(); } });
    drop.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") { closeTimer = setTimeout(closeDrop, 150); } });
    drop.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") clearTimeout(closeTimer); });
    document.addEventListener("click", (e) => { if (!drop.contains(e.target)) closeDrop(); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrop(); });
    drop.addEventListener("focusout", (e) => { if (!drop.contains(e.relatedTarget)) closeDrop(); });
  }

  const burger = $("[data-menu-toggle]");
  const mobileMenu = $("#mobileMenu");
  if (burger && mobileMenu) {
    const setMenu = (open) => {
      mobileMenu.hidden = !open;
      burger.setAttribute("aria-expanded", String(open));
      burger.setAttribute("aria-label", open ? "关闭菜单" : "打开菜单");
      document.body.classList.toggle("no-scroll", open);
    };
    burger.addEventListener("click", () => setMenu(mobileMenu.hidden));
    mobileMenu.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
    window.addEventListener("resize", () => { if (window.innerWidth > 960 && !mobileMenu.hidden) setMenu(false); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !mobileMenu.hidden) { setMenu(false); burger.focus(); } });
  }

  /* ----------------------------------------------------------------------
     Hero keyword rotator
     ---------------------------------------------------------------------- */
  const kw = $("[data-hero-keyword]");
  if (kw) {
    const words = $$("span", kw);
    if (words.length > 1 && !reduceMotion.matches) {
      let index = 0;
      const advance = () => {
        const prev = index;
        index = (index + 1) % words.length;
        words.forEach((el, i) => {
          el.classList.toggle("is-current", i === index);
          el.classList.toggle("is-out", i === prev && i !== index);
          if (i !== index && i !== prev) el.classList.remove("is-out");
        });
      };
      let timer = 0;
      const start = () => { stop(); timer = setInterval(advance, 2900); };
      const stop = () => { clearInterval(timer); };
      start();
      document.addEventListener("visibilitychange", () => { document.hidden ? stop() : start(); });
      reduceMotion.addEventListener("change", () => { if (reduceMotion.matches) stop(); else start(); });
    }
  }

  /* ----------------------------------------------------------------------
     Scroll reveal
     ---------------------------------------------------------------------- */
  const revealEls = $$(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion.matches) {
    const io = new IntersectionObserver((entries) => {
      for (const en of entries) {
        if (en.isIntersecting) {
          en.target.classList.add("is-visible");
          io.unobserve(en.target);
        }
      }
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.05 });
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  /* ----------------------------------------------------------------------
     Favorites (localStorage)
     ---------------------------------------------------------------------- */
  const FAV_KEY = "atlas:favorites:v1";
  const items = (window.ATLAS_DATA && window.ATLAS_DATA.items) || [];
  const itemBySlug = new Map(items.map((it) => [it.slug, it]));

  function getFavs() {
    try {
      const arr = JSON.parse(localStorage.getItem(FAV_KEY) || "[]");
      return Array.isArray(arr) ? arr.filter((x) => typeof x === "string" && itemBySlug.has(x)) : [];
    } catch { return []; }
  }
  function saveFavs(list) {
    try { localStorage.setItem(FAV_KEY, JSON.stringify(Array.from(new Set(list)))); } catch {}
    syncFavUI();
  }
  function syncFavUI() {
    const favs = new Set(getFavs());
    $$(".fav-btn[data-fav]").forEach((btn) => {
      const on = favs.has(btn.dataset.fav);
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-pressed", String(on));
      const label = $(".fav-label", btn);
      if (label) label.textContent = on ? "已收藏" : "收藏";
    });
    $$("[data-fav-count]").forEach((el) => {
      el.textContent = String(favs.size);
      el.hidden = favs.size === 0;
    });
    const total = $("[data-collection-count]");
    if (total) total.textContent = `${pad2(favs.size)} 件藏品`;
    if ($("#collectionGrid")) renderCollection();
  }
  function toggleFav(slug) {
    if (!itemBySlug.has(slug)) return;
    const favs = getFavs();
    const i = favs.indexOf(slug);
    if (i >= 0) { favs.splice(i, 1); toast("已从藏品中移除"); }
    else { favs.push(slug); toast("已收藏，可在「我的藏品」查看"); }
    saveFavs(favs);
  }
  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".fav-btn");
    if (!btn) return;
    e.preventDefault();
    e.stopPropagation();
    toggleFav(btn.dataset.fav);
  });

  function cardHTML(item, index = 0) {
    const thumb = item.skill ? item.artSmall : item.imgSmall;
    const kind = item.skill ? "原创插画" : item.kind;
    const href = `${root}exhibits/${item.slug}.html`;
    return `
      <article class="work-card reveal is-visible" data-slug="${esc(item.slug)}">
        <a class="work-card__media" href="${href}" aria-label="查看 ${esc(item.name)}">
          <img src="${root}${esc(thumb)}" alt="${esc(item.name)} 预览" width="800" height="500" loading="lazy" decoding="async">
          <span class="work-card__kind${item.skill ? " work-card__kind--art" : ""}">${esc(kind)}</span>
        </a>
        <button class="fav-btn" type="button" data-fav="${esc(item.slug)}" aria-label="收藏 ${esc(item.name)}" aria-pressed="false">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.5-7.5 10.1-7.5 10.1Z" stroke-linejoin="round"/></svg>
        </button>
        <div class="work-card__body">
          <div class="work-card__meta"><span>${esc(item.sub)}</span><i></i><span>${esc(item.catName)}</span></div>
          <h3><a href="${href}">${esc(item.name)}</a></h3>
          <p class="work-card__desc">${esc(item.desc)}</p>
        </div>
      </article>`;
  }

  function renderCollection() {
    const grid = $("#collectionGrid");
    if (!grid) return;
    const empty = $("#collectionEmpty");
    const favs = getFavs();
    const tools = $("#collectionTools");
    if (!favs.length) {
      grid.innerHTML = "";
      grid.hidden = true;
      if (empty) empty.hidden = false;
      if (tools) tools.hidden = true;
      return;
    }
    grid.hidden = false;
    if (empty) empty.hidden = true;
    if (tools) tools.hidden = false;
    grid.innerHTML = favs.map((slug) => itemBySlug.get(slug)).filter(Boolean).map(cardHTML).join("");
    grid.querySelectorAll(".fav-btn").forEach((btn) => { btn.classList.add("is-active"); btn.setAttribute("aria-pressed", "true"); });
  }
  const clearFavs = $("[data-clear-favs]");
  if (clearFavs) clearFavs.addEventListener("click", () => {
    if (!getFavs().length) return;
    saveFavs([]);
    toast("已清空我的藏品");
  });
  syncFavUI();

  /* ----------------------------------------------------------------------
     Room collection: subcategory filter + progressive reveal
     ---------------------------------------------------------------------- */
  const grid = $("[data-card-grid]");
  if (grid) {
    const cards = Array.from(grid.children);
    const limit = Math.max(3, parseInt(grid.dataset.limit || "12", 10));
    const filterBar = $("[data-filters]");
    const loadWrap = $("[data-load-more-wrap]");
    const loadBtn = $("[data-load-more]");
    let active = "all";
    let shown = limit;

    const apply = () => {
      const matched = cards.filter((c) => active === "all" || c.dataset.sub === active);
      let visible = 0;
      cards.forEach((card) => {
        const match = active === "all" || card.dataset.sub === active;
        if (match && visible < shown) {
          card.hidden = false;
          visible += 1;
        } else {
          card.hidden = true;
        }
      });
      if (loadWrap) loadWrap.hidden = matched.length <= shown;
      if (loadBtn) {
        const remain = Math.max(0, matched.length - shown);
        const label = $("span", loadBtn);
        if (label) label.textContent = `+${Math.min(limit, remain)}`;
      }
      $$("[data-collection-visible]").forEach((el) => { el.textContent = String(matched.length); });
    };

    if (filterBar) {
      filterBar.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-filter]");
        if (!btn) return;
        active = btn.dataset.filter || "all";
        shown = limit;
        $$("[data-filter]", filterBar).forEach((b) => {
          const on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", String(on));
        });
        apply();
      });
    }
    if (loadBtn) {
      loadBtn.addEventListener("click", () => {
        shown += limit;
        apply();
        // make sure newly revealed cards animate in even if IO missed them
        requestAnimationFrame(() => {
          cards.forEach((c) => { if (!c.hidden) c.classList.add("is-visible"); });
        });
      });
    }
    apply();
  }

  /* ----------------------------------------------------------------------
     Exhibit viewer tabs (original plate / official preview)
     ---------------------------------------------------------------------- */
  const viewer = $("[data-viewer]");
  if (viewer) {
    const img = $("[data-viewer-image]", viewer);
    const credit = $("[data-viewer-credit]");
    const label = $("[data-frame-label]");
    $$("[data-viewer-tab]", viewer).forEach((tab) => {
      tab.addEventListener("click", () => {
        $$("[data-viewer-tab]", viewer).forEach((t) => {
          const on = t === tab;
          t.classList.toggle("is-active", on);
          t.setAttribute("aria-selected", String(on));
        });
        if (img && tab.dataset.src) {
          img.src = root + tab.dataset.src;
          if (tab.dataset.alt) img.alt = tab.dataset.alt;
        }
        if (credit && tab.dataset.credit) credit.textContent = tab.dataset.credit;
        if (label && tab.dataset.label) label.textContent = tab.dataset.label;
      });
    });
  }

  /* ----------------------------------------------------------------------
     Copy link
     ---------------------------------------------------------------------- */
  $$("[data-copy-link]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = location.href;
      let ok = false;
      try {
        if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(url); ok = true; }
      } catch {}
      if (!ok) {
        const ta = document.createElement("textarea");
        ta.value = url;
        ta.setAttribute("readonly", "");
        ta.style.cssText = "position:fixed;left:-9999px;top:0";
        document.body.appendChild(ta);
        ta.select();
        try { ok = document.execCommand("copy"); } catch {}
        ta.remove();
      }
      btn.classList.add("is-copied");
      setTimeout(() => btn.classList.remove("is-copied"), 1600);
      toast(ok ? "展品链接已复制" : "复制失败，请手动复制地址栏链接");
    });
  });

  /* ----------------------------------------------------------------------
     Search overlay (⌘K / Ctrl K / /)
     ---------------------------------------------------------------------- */
  const overlay = $("#searchOverlay");
  if (overlay) {
    const input = $("#searchInput");
    const resultsEl = $("#searchResults");
    const defaults = (window.ATLAS_DATA && window.ATLAS_DATA.searchDefaults) || [];
    let lastFocus = null;
    let matches = [];
    let activeIndex = 0;

    const normalize = (s) => String(s || "").toLowerCase();
    const scoreItem = (it, q) => {
      const name = normalize(it.name);
      const slug = normalize(it.slug);
      const sub = normalize(it.sub);
      const cat = normalize(it.catName + " " + it.catEn);
      const kind = normalize(it.kind);
      const desc = normalize(it.desc + " " + it.why);
      let score = 0;
      if (name === q) score += 120;
      else if (name.startsWith(q)) score += 80;
      else if (name.includes(q)) score += 55;
      if (slug.includes(q)) score += 28;
      if (sub.includes(q)) score += 24;
      if (kind.includes(q)) score += 14;
      if (cat.includes(q)) score += 12;
      if (desc.includes(q)) score += 10;
      if (score === 0) return 0;
      // require every token to appear somewhere for multi-word queries
      return score;
    };

    const render = (query) => {
      const q = normalize(query).trim();
      let list;
      if (!q) {
        matches = defaults.map((slug) => itemBySlug.get(slug)).filter(Boolean);
        resultsEl.innerHTML = `<div class="search-hint">推荐搜索 · 试试这些展品</div>`;
      } else {
        const tokens = q.split(/\s+/).filter(Boolean);
        matches = items
          .filter((it) => {
            const hay = normalize([it.name, it.slug, it.sub, it.catName, it.catEn, it.kind, it.desc, it.why, it.domain].join(" "));
            return tokens.every((tk) => hay.includes(tk));
          })
          .map((it) => ({ it, s: scoreItem(it, q) + (tokens.length > 1 ? 1 : 0) }))
          .sort((a, b) => b.s - a.s || a.it.name.localeCompare(b.it.name, "zh-Hans-CN"))
          .slice(0, 9)
          .map((x) => x.it);
        resultsEl.innerHTML = matches.length
          ? `<div class="search-hint">找到 ${matches.length} 件相关展品</div>`
          : "";
      }
      activeIndex = 0;
      if (!matches.length) {
        resultsEl.innerHTML = `<div class="search-empty"><b>没有找到「${esc(query.trim())}」</b>换个关键词试试，例如「Skill」「视频」或「MCP」。</div>`;
        return;
      }
      resultsEl.innerHTML += matches.map((it, i) => {
        const thumb = it.skill ? it.artSmall : it.imgSmall;
        return `
          <a class="search-result${i === 0 ? " is-active" : ""}" href="${root}exhibits/${esc(it.slug)}.html" data-index="${i}">
            <img class="search-result__thumb" src="${root}${esc(thumb)}" alt="" width="78" height="49" loading="lazy">
            <span class="search-result__text">
              <span class="search-result__title">${esc(it.name)}${it.skill ? "<em>原创插画</em>" : ""}</span>
              <span class="search-result__meta">${esc(it.catName)} · ${esc(it.sub)}${it.kind ? " · " + esc(it.kind) : ""}</span>
              <span class="search-result__desc">${esc(it.desc)}</span>
            </span>
            <svg class="search-result__go" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </a>`;
      }).join("");
    };

    const setActive = (next) => {
      if (!matches.length) return;
      activeIndex = (next + matches.length) % matches.length;
      $$(".search-result", resultsEl).forEach((el, i) => el.classList.toggle("is-active", i === activeIndex));
      const cur = resultsEl.querySelector(`.search-result[data-index="${activeIndex}"]`);
      if (cur) cur.scrollIntoView({ block: "nearest" });
    };

    const openSearch = () => {
      if (!overlay.hidden) return;
      lastFocus = document.activeElement;
      overlay.hidden = false;
      document.body.classList.add("no-scroll");
      input.value = "";
      render("");
      requestAnimationFrame(() => input.focus());
    };
    const closeSearch = () => {
      if (overlay.hidden) return;
      overlay.hidden = true;
      document.body.classList.remove("no-scroll");
      if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
    };

    $$("[data-search-open]").forEach((btn) => btn.addEventListener("click", openSearch));
    overlay.addEventListener("click", (e) => { if (e.target === overlay) closeSearch(); });
    $("[data-search-close]", overlay)?.addEventListener("click", closeSearch);
    input.addEventListener("input", () => render(input.value));
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(activeIndex + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(activeIndex - 1); }
      else if (e.key === "Enter") {
        e.preventDefault();
        const cur = matches[activeIndex];
        if (cur) location.href = `${root}exhibits/${cur.slug}.html`;
      } else if (e.key === "Escape") { e.preventDefault(); closeSearch(); }
    });
    resultsEl.addEventListener("pointermove", (e) => {
      const res = e.target.closest(".search-result");
      if (!res) return;
      const i = Number(res.dataset.index);
      if (!Number.isNaN(i) && i !== activeIndex) setActive(i);
    });

    document.addEventListener("keydown", (e) => {
      const tag = (e.target && e.target.tagName) || "";
      const typing = /INPUT|TEXTAREA|SELECT/.test(tag) || (e.target && e.target.isContentEditable);
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        overlay.hidden ? openSearch() : closeSearch();
      } else if (e.key === "/" && !typing && overlay.hidden) {
        e.preventDefault();
        openSearch();
      } else if (e.key === "Escape" && !overlay.hidden) {
        closeSearch();
      }
    });
  }
})();
