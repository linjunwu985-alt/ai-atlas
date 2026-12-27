#!/usr/bin/env python3
"""Static site generator for AI ATLAS · 视觉志.

Inputs : data/items.json, data/assets.json, assets/skills/*.webp
Outputs: index.html, rooms/*.html, exhibits/*.html, collection.html, about.html,
         404.html, data/atlas-data.js, sitemap.xml, robots.txt, llms.txt
"""
from __future__ import annotations

import json
import math
import shutil
from collections import Counter, OrderedDict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://linjunwu985-alt.github.io/ai-atlas/"
REPO = "https://github.com/linjunwu985-alt/ai-atlas"
TEMPLATE_REPO = "https://github.com/wekobear/personal-blog-template"
BUILD_DATE = "2026-12-27"

LEADS = OrderedDict([
    ("nav", "futurepedia"),
    ("models", "claude"),
    ("skills", "skills-sh"),
    ("workflow", "n8n"),
    ("mcp", "glama-mcp"),
    ("cli", "claude-code"),
    ("rank", "arena"),
    ("more", "gemini-notebook"),
    ("control", "orca"),
])

ROOM_COVERS = {
    "nav": "futurepedia",
    "models": "claude",
    "workflow": "n8n",
    "mcp": "glama-mcp",
    "cli": "claude-code",
    "rank": "arena",
    "more": "gemini-notebook",
    "control": "astrbot",
}

SKILL_COVER = ["anthropic-skills", "skills-sh", "superpowers"]
CONTROL_COVER = ["orca", "vibex", "paseo"]

CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九", 10: "十", 11: "十一", 12: "十二"}
EN_NUM = {8: "EIGHT", 9: "NINE", 10: "TEN", 11: "ELEVEN", 12: "TWELVE"}
FEATURE_ART = ["skills-sh", "claude-plugins-official", "ui-ux-pro-max", "superpowers"]
SEARCH_DEFAULTS = ["skills-sh", "claude-code", "claude", "n8n", "anthropic-skills", "gemini-notebook", "superpowers", "glama-mcp"]

IMG_TYPE_LABEL = {
    "screenshot": "真实首页截图",
    "capture": "官网采集图",
    "repo": "GitHub 仓库卡片",
    "poster": "官方预览图",
    "og": "官方社交预览图",
}


def esc(s) -> str:
    return escape(str(s), quote=True)


def write(path: str, text: str) -> None:
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


ICONS = {
    "search": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.2 4.2" stroke-linecap="round"/></svg>',
    "moon": '<svg class="icon-moon" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a6.8 6.8 0 0 0 10.5 10.5Z" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "sun": '<svg class="icon-sun" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5V5M12 19v2.5M4.6 4.6 6.4 6.4M17.6 17.6l1.8 1.8M2.5 12H5M19 12h2.5M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8" stroke-linecap="round"/></svg>',
    "chevron": '<svg width="11" height="11" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "arrow": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "arrow_left": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "up_right": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.5-7.5 10.1-7.5 10.1Z" stroke-linejoin="round"/></svg>',
    "link": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M10 13.5a4 4 0 0 0 5.7.1l2.6-2.6a4 4 0 0 0-5.7-5.7l-1.4 1.4M14 10.5a4 4 0 0 0-5.7-.1l-2.6 2.6a4 4 0 0 0 5.7 5.7l1.4-1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "lock": '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/></svg>',
    "copy": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="8.5" y="8.5" width="11" height="11" rx="2.5"/><path d="M15.5 8.5V6.8a2.3 2.3 0 0 0-2.3-2.3H6.8a2.3 2.3 0 0 0-2.3 2.3v6.4a2.3 2.3 0 0 0 2.3 2.3h1.7" stroke-linecap="round"/></svg>',
    "github": '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2C6.48 2 2 6.58 2 12.26c0 4.54 2.87 8.39 6.84 9.75.5.09.68-.22.68-.49 0-.24-.01-.88-.01-1.72-2.78.62-3.37-1.37-3.37-1.37-.45-1.18-1.11-1.5-1.11-1.5-.91-.64.07-.63.07-.63 1 .07 1.53 1.06 1.53 1.06.89 1.56 2.34 1.11 2.91.85.09-.66.35-1.11.63-1.37-2.22-.26-4.55-1.14-4.55-5.08 0-1.12.39-2.04 1.03-2.76-.1-.26-.45-1.3.1-2.71 0 0 .84-.28 2.75 1.05A9.38 9.38 0 0 1 12 6.84c.85 0 1.71.12 2.51.35 1.91-1.33 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.64 1.03 2.76 0 3.95-2.34 4.82-4.57 5.07.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.82 0 .27.18.59.69.49A10.02 10.02 0 0 0 22 12.26C22 6.58 17.52 2 12 2Z"/></svg>',
}

THEME_BOOT = """<script>(function(){try{var m=localStorage.getItem('atlas:theme')||'dark';var t=m==='system'?(window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):m;document.documentElement.dataset.theme=t;}catch(e){}})();</script>"""


def page_head(title: str, desc: str, prefix: str, canonical_path: str, *, body_class: str = "", extra_head: str = "", og_type: str = "website") -> str:
    canonical = SITE + canonical_path
    og = SITE + "assets/img/og.png"
    return f"""<!DOCTYPE html>
<html lang="zh-CN" class="no-js" data-theme="dark" data-root="{prefix}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#07080d">
<meta name="author" content="AI ATLAS">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="AI ATLAS · 视觉志">
<meta property="og:locale" content="zh_CN">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og}">
<link rel="icon" href="{prefix}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{prefix}assets/fonts/roboto-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}assets/css/site.css">
{THEME_BOOT}
{extra_head}
<script>document.documentElement.classList.remove('no-js');</script>
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">跳到主要内容</a>
"""


def brand_html(prefix: str) -> str:
    return f"""<a class="brand" href="{prefix}index.html" aria-label="AI ATLAS 首页">
  <img class="brand__mark" src="{prefix}assets/img/logo.svg" alt="" width="34" height="34">
  <span class="brand__word">AI ATLAS</span>
  <span class="brand__sub">视觉志</span>
</a>"""


def site_nav(prefix: str, cats, active: str = "") -> str:
    total = sum(c["count"] for c in cats)
    n_rooms = len(cats)
    room_items = "".join(
        f'<a class="nav-drop__item" href="{prefix}rooms/{c["id"]}.html" role="menuitem" style="--ac:{c["accent"]}">'
        f'<span class="nav-drop__num">{c["num"]}</span>'
        f'<span><span class="nav-drop__name"><i></i>{esc(c["name"])}</span><span class="nav-drop__en">{esc(c["en"])}</span></span>'
        f'<span class="nav-drop__count">{c["count"]}</span></a>'
        for c in cats
    )
    drop_active = " is-active" if active in ("rooms", "room") else ""
    skills_active = " is-active" if active == "skills" else ""
    return f"""<header class="site-nav" id="siteNav">
  <div class="site-nav__inner container--wide">
    {brand_html(prefix)}
    <nav class="nav-links" aria-label="主导航">
      <div class="nav-drop" data-nav-drop>
        <button class="nav-link nav-link--btn{drop_active}" type="button" aria-expanded="false" aria-haspopup="true">展馆 {ICONS["chevron"]}</button>
        <div class="nav-drop__panel" role="menu" aria-label="{CN_NUM.get(n_rooms, n_rooms)}个展馆">
          <a class="nav-drop__all" href="{prefix}index.html#rooms" role="menuitem"><span>全部展馆 · 一页一个重点</span><span>{total} 件藏品 →</span></a>
          <div class="nav-drop__grid">{room_items}</div>
        </div>
      </div>
      <a class="nav-link{skills_active}" href="{prefix}rooms/skills.html">技能图鉴</a>
      <a class="nav-link{' is-active' if active == 'collection' else ''}" href="{prefix}collection.html">我的藏品<span class="nav-count" data-fav-count hidden>0</span></a>
      <a class="nav-link{' is-active' if active == 'about' else ''}" href="{prefix}about.html">关于</a>
    </nav>
    <div class="nav-actions">
      <button class="nav-icon nav-search" type="button" data-search-open aria-label="搜索展品" title="搜索展品（⌘K / Ctrl K）">{ICONS["search"]}<span class="nav-search__label">搜索</span><kbd>⌘K</kbd></button>
      <button class="nav-icon theme-toggle" type="button" data-theme-toggle aria-label="切换深浅色">{ICONS["moon"]}{ICONS["sun"]}</button>
      <button class="nav-icon nav-burger" type="button" data-menu-toggle aria-label="打开菜单" aria-expanded="false" aria-controls="mobileMenu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobileMenu" hidden>
  <div class="mobile-menu__group">
    <p class="mobile-menu__label">{CN_NUM.get(n_rooms, n_rooms)}个展馆 · {EN_NUM.get(n_rooms, n_rooms)} ROOMS</p>
    <div class="mobile-menu__rooms">
      {"".join(f'<a class="mobile-menu__room" href="{prefix}rooms/{c["id"]}.html" style="--ac:{c["accent"]}"><span>{c["num"]}</span>{esc(c["name"])}<i></i></a>' for c in cats)}
    </div>
  </div>
  <div class="mobile-menu__group">
    <p class="mobile-menu__label">站内</p>
    <div class="mobile-menu__links">
      <a href="{prefix}rooms/skills.html"><span>技能图鉴</span><span>31 幅原创插画 →</span></a>
      <a href="{prefix}collection.html"><span>我的藏品</span><span>→</span></a>
      <a href="{prefix}about.html"><span>关于这本图鉴</span><span>→</span></a>
    </div>
  </div>
</div>"""


def search_overlay(prefix: str) -> str:
    return f"""<div class="search-overlay" id="searchOverlay" hidden>
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="搜索展品">
    <div class="search-top">
      {ICONS["search"]}
      <input id="searchInput" type="search" placeholder="搜索藏品：名称、场景、类型…" autocomplete="off" spellcheck="false" aria-label="搜索展品">
      <button class="search-close" type="button" data-search-close>ESC</button>
    </div>
    <div class="search-results" id="searchResults"></div>
    <div class="search-foot">
      <span><kbd>↑</kbd><kbd>↓</kbd> 选择</span>
      <span><kbd>Enter</kbd> 打开展签</span>
      <span><kbd>Esc</kbd> 关闭</span>
    </div>
  </div>
</div>"""


def site_footer(prefix: str, cats) -> str:
    total = sum(c["count"] for c in cats)
    n_rooms = len(cats)
    room_cols = ""
    for i in range(0, len(cats), 3):
        chunk = cats[i:i + 3]
        links = "".join(f'<a href="{prefix}rooms/{c["id"]}.html"><span>{c["num"]}</span>{esc(c["name"])}</a>' for c in chunk)
        room_cols += f'<div><p class="footer__title">展馆 · {chunk[0]["num"]} — {chunk[-1]["num"]}</p><div class="footer__links">{links}</div></div>'
    year = 2026
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer__top">
      <div class="footer__brand">
        {brand_html(prefix)}
        <p>一座聚合精品的 AI 视觉博物馆。{total} 件藏品，{CN_NUM.get(n_rooms, n_rooms)}座展馆，一页只讲一个重点。</p>
        <span class="footer__badge"><span class="dot"></span> VOL. 01 · CURATED IN 2026.12</span>
      </div>
      <div class="footer__cols">
        {room_cols}
        <div>
          <p class="footer__title">关于本站</p>
          <div class="footer__links">
            <a href="{prefix}rooms/skills.html">技能图鉴 · 31 幅插画</a>
            <a href="{prefix}collection.html">我的藏品</a>
            <a href="{prefix}about.html">关于这本图鉴</a>
            <a href="{REPO}" target="_blank" rel="noopener noreferrer">GitHub 仓库 {ICONS["up_right"]}</a>
            <a href="{REPO}/issues" target="_blank" rel="noopener noreferrer">纠错与建议 {ICONS["up_right"]}</a>
          </div>
        </div>
      </div>
    </div>
    <div class="footer__bottom">
      <p>© {year} AI ATLAS · 仅作索引、介绍与评论；截图、标识与预览图版权归原站所有。AI Skill 插画为本站原创绘制。</p>
      <div class="footer__meta">
        <div class="theme-switch" role="group" aria-label="外观主题">
          <button type="button" data-theme-set="system">跟随系统</button>
          <button type="button" data-theme-set="light">浅色</button>
          <button type="button" data-theme-set="dark" class="is-active">深色</button>
        </div>
        <a href="{TEMPLATE_REPO}" target="_blank" rel="noopener noreferrer">设计语言参考 Mica Template</a>
      </div>
    </div>
  </div>
  <div class="footer__wordmark" aria-hidden="true">AI ATLAS</div>
</footer>"""


def scripts(prefix: str, hero: bool = False) -> str:
    hero_tag = f'<script src="{prefix}assets/js/hero.js" defer></script>\n' if hero else ""
    return f"""{search_overlay(prefix)}
{hero_tag}<script src="{prefix}data/atlas-data.js" defer></script>
<script src="{prefix}assets/js/site.js" defer></script>
</body>
</html>
"""


def frame_html(item, prefix: str, *, eager: bool = False, bar_label: str | None = None) -> str:
    if item["skill"]:
        bar = f'<span class="frame__dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="frame__label frame__label--art">{esc(bar_label or "ORIGINAL PLATE — DRAWN FOR AI ATLAS")}</span>'
    else:
        bar = f'<span class="frame__dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="frame__url">{ICONS["lock"]}{esc(item["domain"])}</span>'
    loading = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f"""<div class="frame">
  <div class="frame__bar">{bar}</div>
  <div class="frame__media"><img src="{prefix}{esc(item['image'] if eager else item['imageSmall'])}" alt="{esc(item['name'])} 预览图" width="800" height="500" {loading}></div>
</div>"""


def fav_button(slug: str, name: str, extra_class: str = "") -> str:
    cls = f"fav-btn {extra_class}".strip()
    if extra_class:
        return f'<button class="{cls}" type="button" data-fav="{esc(slug)}" aria-label="收藏 {esc(name)}" aria-pressed="false">{ICONS["heart"]}<span class="fav-label">收藏</span></button>'
    return f'<button class="{cls}" type="button" data-fav="{esc(slug)}" aria-label="收藏 {esc(name)}" aria-pressed="false">{ICONS["heart"]}</button>'


def work_card(item, prefix: str, index: int = 0) -> str:
    thumb = item["imageSmall"]
    kind = "原创插画" if item["skill"] else item["kind"]
    href = f"{prefix}exhibits/{item['slug']}.html"
    d = min(index, 8) * 35
    return f"""<article class="work-card reveal" data-sub="{esc(item['sub'])}" data-slug="{esc(item['slug'])}" style="--d:{d}ms">
  <a class="work-card__media" href="{href}" aria-label="查看 {esc(item['name'])} 展签">
    <img src="{prefix}{esc(thumb)}" alt="{esc(item['name'])} 预览图" width="800" height="500" loading="lazy" decoding="async">
    <span class="work-card__kind{' work-card__kind--art' if item['skill'] else ''}">{esc(kind)}</span>
  </a>
  {fav_button(item['slug'], item['name'])}
  <div class="work-card__body">
    <div class="work-card__meta"><span>{esc(item['sub'])}</span><i></i><span>{esc(item['catName'])}</span></div>
    <h3><a href="{href}">{esc(item['name'])}</a></h3>
    <p class="work-card__desc">{esc(item['desc'])}</p>
  </div>
</article>"""


# ---------------------------------------------------------------------------
# Enrichment
# ---------------------------------------------------------------------------
def build_model(raw):
    cats = []
    for c in raw["cats"]:
        cc = dict(c)
        cc["count"] = sum(1 for i in raw["items"] if i["cat"] == c["id"])
        subs = Counter(i["sub"] for i in raw["items"] if i["cat"] == c["id"])
        cc["subs"] = [{"name": k, "count": v} for k, v in subs.items()]
        cats.append(cc)
    cats_by_id = {c["id"]: c for c in cats}
    items = []
    for it in raw["items"]:
        c = cats_by_id[it["cat"]]
        d = dict(it)
        d.update({
            "catName": c["name"], "catEn": c["en"], "accent": c["accent"], "catNum": c["num"],
            "roomUrl": f"rooms/{c['id']}.html", "skill": it["cat"] == "skills",
            "origImg": it["img"], "origSmall": it["imgSmall"], "origCredit": it["imgCredit"], "origType": it["imgType"],
        })
        if d["skill"]:
            d["image"] = f"assets/skills/{it['slug']}.webp"
            d["imageSmall"] = f"assets/skills/{it['slug']}.800.webp"
            d["credit"] = "原创插画 · 为 AI ATLAS 单独绘制 · 2026"
            d["imgType"] = "original"
        else:
            d["image"] = it["img"]
            d["imageSmall"] = it["imgSmall"]
            d["credit"] = it["imgCredit"]
        d["thumb"] = d["imageSmall"]
        items.append(d)
    by_slug = {i["slug"]: i for i in items}
    return cats, items, by_slug


def assert_assets(items):
    missing = []
    for it in items:
        for k in ("image", "imageSmall", "thumb", "origImg"):
            if not (ROOT / it[k]).exists():
                missing.append((it["slug"], k, it[k]))
    if missing:
        raise SystemExit(f"missing assets: {missing[:10]}")


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def build_home(cats, items, by_slug):
    p = ""
    total = len(items)
    n_rooms = len(cats)
    n_skills = sum(1 for i in items if i["skill"])
    n_subs = len({i["sub"] for i in items})
    n_real = sum(1 for i in items if i["origType"] != "poster")
    cn_rooms = CN_NUM.get(n_rooms, n_rooms)
    en_rooms = EN_NUM.get(n_rooms, n_rooms)

    room_cards = []
    for idx, c in enumerate(cats):
        if c["id"] == "skills":
            media_block = '<div class="room-card__mosaic">' + "".join(
                f'<img src="assets/skills/{s}.800.webp" alt="" width="800" height="500" loading="lazy">' for s in SKILL_COVER
            ) + "</div>"
        elif c["id"] == "control":
            media_block = '<div class="room-card__mosaic">' + "".join(
                f'<img src="{esc(by_slug[s]["imageSmall"])}" alt="" width="800" height="500" loading="lazy" decoding="async">' for s in CONTROL_COVER
            ) + "</div>"
        else:
            cover = by_slug[ROOM_COVERS[c["id"]]]
            media_block = f'<img src="{esc(cover["image"])}" alt="" width="800" height="500" loading="lazy" decoding="async">'
        is_mosaic = c["id"] in ("skills", "control")
        cls = "room-card reveal room-card--mosaic" if is_mosaic else "room-card reveal"
        room_cards.append(f"""<a class="{cls}" href="rooms/{c['id']}.html" style="--ac:{c['accent']}; --d:{idx * 55}ms" aria-label="进入{c['name']}展馆">
  <div class="room-card__media">{media_block}</div>
  <div class="room-card__top"><span class="room-card__tag"><i></i>{esc(c['en'])}</span><span class="room-card__count">{c['count']} 件</span></div>
  <div class="room-card__body">
    <div><span class="room-card__num">ROOM {c['num']} / {n_rooms:02d}</span><h3>{esc(c['name'])}</h3><p class="room-card__tagline">{esc(c['tagline'])}</p></div>
    <span class="room-card__arrow" aria-hidden="true">{ICONS["arrow"]}</span>
  </div>
</a>""")

    feature_art = "".join(f'<img src="assets/skills/{s}.800.webp" alt="" width="800" height="500" loading="lazy">' for s in FEATURE_ART)

    kws = ["形状", "灵感", "秩序", "边界", "审美", "未来"]
    kw_spans = "".join(f'<span class="{"is-current" if i == 0 else ""}">{w}</span>' for i, w in enumerate(kws))

    html = page_head(
        f"AI ATLAS · 视觉志 — 看见 AI 的形状，{total} 件 AI 精品视觉图鉴",
        f"一座可以慢慢逛的 AI 视觉博物馆：聚合 {total} 件 AI 精品，分为 {n_rooms} 座展馆；每页一个重点，每件展品一页独立展签，31 个 AI Skill 均配原创插画。",
        p, "", body_class="page-home",
    )
    html += site_nav(p, cats, "home")
    html += f"""<main id="main">
<section class="hero" data-hero aria-labelledby="hero-title">
  <canvas class="hero__canvas" data-hero-canvas aria-hidden="true"></canvas>
  <div class="hero__scrim" aria-hidden="true"></div>
  <div class="hero__content">
    <div class="hero__eyebrow"><span class="dot"></span><span>AI ATLAS · 2026 视觉志</span><i></i><span class="hide-sm">{total} 件藏品 · {n_rooms} 座展馆</span></div>
    <h1 id="hero-title" aria-label="看见 AI 的形状 — AI ATLAS 视觉图鉴"><span>看见 AI 的</span><span class="hero__kw" aria-hidden="true" data-hero-keyword>{kw_spans}</span></h1>
    <p class="hero__lede">一座可以慢慢逛的 AI 视觉博物馆。我们聚合全球 {total} 件精品，为每座展馆、每个 AI Skill 配好图——一页只讲一个重点。</p>
    <div class="hero__actions">
      <a class="btn btn--primary btn--lg" href="#rooms"><span>开始逛展</span><span class="btn__arrow" aria-hidden="true">↓</span></a>
      <a class="btn btn--ghost btn--lg" href="rooms/skills.html"><span>翻开技能图鉴</span><span class="btn__arrow" aria-hidden="true">→</span></a>
    </div>
  </div>
  <a class="hero__scroll" href="#rooms" aria-label="向下滚动进入展馆"><span class="hero__scroll-line" aria-hidden="true"></span><span>SCROLL</span></a>
  <div class="hero__foot" aria-hidden="true"><span><i class="dot"></i> VOL. 01 — CURATED VISUAL ATLAS</span><span>{total} WORKS · {n_rooms} ROOMS · 31 ORIGINAL PLATES</span></div>
  <div class="hero__veil" aria-hidden="true"></div>
</section>

<section class="section" id="rooms" aria-labelledby="rooms-title">
  <div class="container">
    <div class="stats-strip reveal" role="list" aria-label="图鉴数据">
      <div class="stats-strip__item" role="listitem"><span class="stats-strip__num">{total}</span><span class="stats-strip__label">件精选藏品</span></div>
      <div class="stats-strip__item" role="listitem"><span class="stats-strip__num">{n_rooms:02d}</span><span class="stats-strip__label">座主题展馆</span></div>
      <div class="stats-strip__item" role="listitem"><span class="stats-strip__num">{n_skills}</span><span class="stats-strip__label">幅原创技能插画</span></div>
      <div class="stats-strip__item" role="listitem"><span class="stats-strip__num">{n_real}</span><span class="stats-strip__label">张实拍与官方预览</span></div>
    </div>
    <header class="section-head reveal">
      <p class="eyebrow"><b>01</b> {cn_rooms}个展馆 · {en_rooms} ROOMS</p>
      <div class="section-head__row">
        <h2 id="rooms-title">一馆一页，<br>每次只看一个重点。</h2>
        <p>{total} 件藏品按主题归入{cn_rooms}座展馆。每馆先留一件「馆长首选」，其余按图浏览；点开任意一件，就是一页一件的独立展签。</p>
      </div>
    </header>
    <div class="room-grid">
      {"".join(room_cards)}
    </div>
  </div>
</section>

<section class="skill-feature" aria-labelledby="special-title">
  <div class="container">
    <div class="feature-card reveal">
      <div class="feature-card__art" aria-hidden="true">
        {feature_art}
        <span class="feature-card__badge">31 ORIGINAL PLATES · DRAWN IN-HOUSE</span>
      </div>
      <div class="feature-card__copy">
        <p class="eyebrow eyebrow--plain"><b>02</b> 特别展 · AI SKILL</p>
        <h2 id="special-title">31 个技能，<br>31 幅亲手画的插画。</h2>
        <p>不用千篇一律的仓库卡片。我们为每个 AI Skill 单独构图、单独绘制了一幅 16:10 视觉作品：技能市场是货架，Superpowers 是闪电，Impeccable 是精密钻石。点开每件展品，还能切换查看官网预览。</p>
        <div class="feature-card__meta"><span>5 个方向</span><span>31 幅原创插画</span><span>一技能一构图</span></div>
        <a class="btn" href="rooms/skills.html"><span>走进技能图鉴</span><span class="btn__arrow" aria-hidden="true">→</span></a>
      </div>
    </div>
  </div>
</section>
</main>
"""
    html += site_footer(p, cats) + scripts(p, hero=True)
    write("index.html", html)


# ---------------------------------------------------------------------------
# Room pages
# ---------------------------------------------------------------------------
def build_room(cat, cats, items, by_slug, prev_cat, next_cat):
    cid = cat["id"]
    p = "../"
    room_items = [i for i in items if i["cat"] == cid]
    lead = by_slug[LEADS[cid]]
    rest = [i for i in room_items if i["slug"] != lead["slug"]]
    subs = [s for s in cat["subs"]]
    rest_subs = Counter(i["sub"] for i in rest)
    is_skills = cid == "skills"

    extra_desc = ""
    if is_skills:
        extra_desc = " 本馆 31 件藏品全部配有单独绘制的原创插画，点开任意展签还能切换查看官网原图。"

    filters = f'<button class="chip is-active" type="button" data-filter="all" aria-pressed="true">全部 <span class="chip__count">{len(rest)}</span></button>'
    for s in subs:
        cnt = rest_subs.get(s["name"], 0)
        if cnt == 0:
            continue
        filters += f'<button class="chip" type="button" data-filter="{esc(s["name"])}" aria-pressed="false">{esc(s["name"])} <span class="chip__count">{cnt}</span></button>'

    cards = "".join(work_card(it, p, idx) for idx, it in enumerate(rest))
    limit = 9 if is_skills else (14 if cid == "control" else 12)
    if len(rest) <= limit:
        more_hidden = " hidden"
    else:
        more_hidden = ""

    stats = [
        f'<span class="room-head__stat"><b>{len(room_items)}</b> 件藏品</span>',
        f'<span class="room-head__stat"><b>{len(subs)}</b> 个子类</span>',
    ]
    if is_skills:
        stats.append(f'<span class="room-head__stat"><b>{len(room_items)}</b> 幅原创插画</span>')
    elif cid == "control":
        stats.append('<span class="room-head__stat"><b>GitHub</b> 开源项目</span>')
    else:
        stats.append('<span class="room-head__stat"><b>1</b> 页 1 件展签</span>')

    collection_title = "每个技能，都有自己的一幅画" if is_skills else "本馆其他藏品"
    collection_sub = f"另有 <b data-collection-visible>{len(rest)}</b> 件，按图慢慢看"

    lead_href = f"{p}exhibits/{lead['slug']}.html"
    lead_link_label = "打开 GitHub" if lead["url"].startswith("https://github.com/") else "直达官网"
    lead_label = "馆长首选 · CURATOR'S PICK"
    ticks = "".join(f"<li>{esc(h)}</li>" for h in lead["highlights"][:3])

    def room_nav_item(c, direction: str) -> str:
        if direction == "prev":
            return f'<a class="room-nav__item" href="{c["id"]}.html"><span class="room-nav__arrow" aria-hidden="true">{ICONS["arrow_left"]}</span><span><small>上一座展馆 · ROOM {c["num"]}</small><strong>{esc(c["name"])}</strong></span></a>'
        return f'<a class="room-nav__item" href="{c["id"]}.html"><span><small>下一座展馆 · ROOM {c["num"]}</small><strong>{esc(c["name"])}</strong></span><span class="room-nav__arrow" aria-hidden="true">{ICONS["arrow"]}</span></a>'

    title = f"{cat['name']} · {cat['tagline']} — AI ATLAS 视觉志"
    desc = f"{cat['name']}展馆：{cat['desc']} 共 {len(room_items)} 件藏品，馆长首选 {lead['name']}。"
    if is_skills:
        desc = "AI Skill 技能图鉴：31 个技能，31 幅单独绘制的原创插画，外加官网预览可切换查看，一页一件展签。"

    html = page_head(title, desc, p, f"rooms/{cid}.html", body_class="page-room", og_type="website")
    # inject accent + background style
    html = html.replace("</head>", f'<style>:root{{--room-accent:{cat["accent"]}}}</style>\n</head>')
    html += site_nav(p, cats, "skills" if is_skills else "room")
    html += f"""<main id="main">
<header class="room-head">
  <div class="room-head__num" aria-hidden="true">{cat['num']}</div>
  <div class="container">
    <nav class="crumbs" aria-label="面包屑"><a href="{p}index.html">首页</a><i>/</i><a href="{p}index.html#rooms">展馆</a><i>/</i><span aria-current="page">{esc(cat['name'])}</span></nav>
    <div class="room-head__main">
      <div>
        <p class="room-head__title"><i></i> ROOM {cat['num']} · {esc(cat['en'])} · 0{len(subs)} COLLECTIONS</p>
        <h1>{esc(cat['name'])}</h1>
        <p class="room-head__tagline">{esc(cat['tagline'])}</p>
      </div>
      <div class="room-head__side">
        <span class="room-head__en">AI ATLAS · VOL. 01</span>
        <span class="pill"><b>{cat['num']}</b> / {len(cats):02d} 号展馆</span>
      </div>
    </div>
    <p class="room-head__desc">{esc(cat['desc'])}{esc(extra_desc)}</p>
    <div class="room-head__stats">{"".join(stats)}</div>
  </div>
</header>

<section class="lead" aria-labelledby="lead-title">
  <div class="container">
    <div class="lead__label"><b>{lead_label}</b><span>本馆只留一个开场重点</span></div>
    <div class="lead__card reveal">
      <a class="lead__media" href="{lead_href}" aria-label="查看 {esc(lead['name'])} 展签">
        {frame_html(lead, p, eager=True)}
      </a>
      <div class="lead__copy">
        <p class="eyebrow eyebrow--plain"><b>01</b> {esc(lead['sub'])} · {esc('原创插画' if is_skills else lead['kind'])}</p>
        <h2 id="lead-title">{esc(lead['name'])}</h2>
        <p class="lead__desc">{esc(lead['desc'])}</p>
        <p class="lead__why">{esc(lead['why'])}</p>
        <ul class="ticks">{ticks}</ul>
        <div class="lead__actions">
          <a class="btn btn--primary" href="{lead_href}"><span>看展签</span><span class="btn__arrow" aria-hidden="true">→</span></a>
          <a class="btn btn--ghost" href="{esc(lead['url'])}" target="_blank" rel="noopener noreferrer"><span>{lead_link_label}</span>{ICONS["up_right"]}</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="collection" aria-labelledby="collection-title">
  <div class="container">
    <div class="collection__head">
      <div>
        <p class="eyebrow"><b>02</b> 本馆藏品 · COLLECTION</p>
        <h2 id="collection-title">{collection_title}<span>{collection_sub}</span></h2>
      </div>
      <div class="filters" data-filters role="group" aria-label="按子类筛选">{filters}</div>
    </div>
    <div class="card-grid" data-card-grid data-limit="{limit}">{cards}</div>
    <div class="load-more" data-load-more-wrap{more_hidden}>
      <button class="btn btn--ghost load-more__btn" type="button" data-load-more><span>展开更多</span> <span>+{max(0, len(rest) - limit)}</span></button>
    </div>
  </div>
</section>

<nav class="room-nav" aria-label="展馆切换">
  <div class="container">
    <div class="room-nav__grid">
      {room_nav_item(prev_cat, 'prev')}
      {room_nav_item(next_cat, 'next')}
    </div>
  </div>
</nav>
</main>
"""
    html += site_footer(p, cats) + scripts(p)
    write(f"rooms/{cid}.html", html)


# ---------------------------------------------------------------------------
# Exhibit pages
# ---------------------------------------------------------------------------
def build_exhibit(item, cats, room_items, by_slug):
    p = "../"
    cat = next(c for c in cats if c["id"] == item["cat"])
    n = len(room_items)
    idx = next(i for i, x in enumerate(room_items) if x["slug"] == item["slug"])
    prev_item = room_items[(idx - 1) % n]
    next_item = room_items[(idx + 1) % n]
    is_skill = item["skill"]

    def orig_label_for(it) -> str:
        if "原创" in (it.get("origCredit") or ""):
            return "旧版封面"
        return "官网预览"

    orig_tab = orig_label_for(item)
    if is_skill:
        orig_kind = "旧版星图封面 · AI ATLAS" if orig_tab == "旧版封面" else f"官网预览 · {IMG_TYPE_LABEL.get(item['origType'], '原站公开页面')}"
        bar = f'<span class="frame__dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="frame__label frame__label--art" data-frame-label>原创插画 · AI ATLAS</span>' + \
              '<div class="viewer-tabs" role="tablist" aria-label="切换图像">' + \
              f'<button class="viewer-tab is-active" type="button" role="tab" aria-selected="true" data-viewer-tab data-src="{esc(item["image"])}" data-label="原创插画 · AI ATLAS" data-credit="原创插画 · 为 AI ATLAS 单独绘制 · 2026" data-alt="{esc(item["name"])} 原创插画">原创插画</button>' + \
              f'<button class="viewer-tab" type="button" role="tab" aria-selected="false" data-viewer-tab data-src="{esc(item["origImg"])}" data-label="{esc(orig_kind)}" data-credit="{esc(item["origCredit"])}" data-alt="{esc(item["name"])} {esc(orig_tab)}">{esc(orig_tab)}</button>' + \
              '</div>'
        credit = "原创插画 · 为 AI ATLAS 单独绘制 · 2026"
        img_src = item["image"]
        img_label = f"{item['name']} 原创插画"
        credit_note = " 主图为本站原创绘制；切换到右侧标签可查看对应网站公开页面、官方社交卡片或旧版原创封面。"
        img_spec = "原创插画 + " + orig_tab
    else:
        bar = f'<span class="frame__dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="frame__url">{ICONS["lock"]}{esc(item["domain"])}</span>'
        credit = item["origCredit"]
        img_src = item["image"]
        img_label = f"{item['name']} 预览图"
        credit_note = " 图像版权归原站所有，仅用于索引、介绍与评论。" if orig_tab != "旧版封面" else " 该站访问受限，使用 AI ATLAS 绘制的星图封面示意，不冒充实拍。"
        img_spec = "旧版封面" if orig_tab == "旧版封面" else IMG_TYPE_LABEL.get(item["origType"], "官网预览")

    specs = [
        ("定价", item.get("pricing") or "未标注"),
        ("地区", item.get("region") or "全球"),
        ("收录分类", f"{cat['name']} · {item['sub']}"),
    ]
    if item.get("stars"):
        specs.append(("GitHub Stars", f"{int(item['stars']):,} ★"))
    else:
        specs.append(("图像来源", img_spec))
    specs_html = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in specs)

    highlights = "".join(f'<li><span class="num">{j + 1:02d}</span><span>{esc(h)}</span></li>' for j, h in enumerate(item["highlights"][:3]))
    fits = "".join(f"<span>{esc(x)}</span>" for x in item["bestFor"][:4])

    repo_url = f"https://github.com/{item['repo']}" if item.get("repo") else ""
    primary_label = "打开 GitHub" if item["url"].startswith("https://github.com/") else "访问官网"
    actions = f'<a class="btn btn--primary" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer"><span>{primary_label}</span>{ICONS["up_right"]}</a>'
    if repo_url and item["url"].rstrip("/") != repo_url.rstrip("/"):
        actions += f'<a class="btn btn--ghost" href="{esc(repo_url)}" target="_blank" rel="noopener noreferrer"><span>GitHub</span>{ICONS["up_right"]}</a>'
    actions += fav_button(item["slug"], item["name"], "fav-btn--inline icon-btn")
    actions += f'<button class="icon-btn" type="button" data-copy-link>{ICONS["copy"]}<span>复制链接</span></button>'

    def pager_item(it, direction: str) -> str:
        thumb = it["imageSmall"]
        if direction == "prev":
            return f'<a class="pager__item" href="{it["slug"]}.html"><img class="pager__thumb" src="{p}{esc(thumb)}" alt="" width="92" height="58" loading="lazy"><span class="pager__text"><small>← 上一件 · {esc(it["sub"])}</small><strong>{esc(it["name"])}</strong></span></a>'
        return f'<a class="pager__item pager__item--next" href="{it["slug"]}.html"><span class="pager__text"><small>下一件 · {esc(it["sub"])} →</small><strong>{esc(it["name"])}</strong></span><img class="pager__thumb" src="{p}{esc(thumb)}" alt="" width="92" height="58" loading="lazy"></a>'

    title = f"{item['name']} · {cat['name']} — AI ATLAS 视觉志"
    desc = f"{item['name']}：{item['desc']} 为什么收录、三个看点、适合人群与上手建议。"
    html = page_head(title, desc, p, f"exhibits/{item['slug']}.html", body_class="page-exhibit", og_type="article")
    html = html.replace("</head>", f'<style>:root{{--room-accent:{cat["accent"]}; --exhibit-accent:{cat["accent"]}}}</style>\n</head>')
    html += site_nav(p, cats, "skills" if is_skill else "room")
    html += f"""<main id="main" class="exhibit-page container">
  <nav class="crumbs exhibit-page__crumbs" aria-label="面包屑"><a href="{p}index.html">首页</a><i>/</i><a href="{p}rooms/{cat['id']}.html">{cat['num']} {esc(cat['name'])}</a><i>/</i><span aria-current="page">{esc(item['name'])}</span></nav>
  <div class="exhibit__grid">
    <div class="exhibit__viewer" data-viewer>
      <div class="frame">
        <div class="frame__bar">{bar}</div>
        <div class="frame__media"><img data-viewer-image src="{p}{esc(img_src)}" alt="{esc(img_label)}" width="800" height="500" fetchpriority="high"></div>
      </div>
      <div class="viewer-caption">
        <span data-viewer-credit>{esc(credit)}</span>
        <span>N° {idx + 1:02d} / {n:02d}</span>
      </div>
      <dl class="viewer-plaque">
        <div><dt>展馆</dt><dd>ROOM {cat['num']} · {esc(cat['name'])}</dd></div>
        <div><dt>编号</dt><dd>N° {idx + 1:02d} / {n:02d}</dd></div>
        <div><dt>图像</dt><dd>{'原创插画 + 官网预览' if is_skill else esc(img_spec)}</dd></div>
      </dl>
    </div>
    <div class="exhibit__info">
      <div class="exhibit__roomline"><span class="dot"></span><a href="{p}rooms/{cat['id']}.html">ROOM {cat['num']} · {esc(cat['name'])}</a><i>/</i><span>{esc(item['sub'])}</span></div>
      <h1>{esc(item['name'])}</h1>
      <p class="exhibit__desc">{esc(item['desc'])}</p>
      <div class="exhibit__actions">{actions}</div>
      <hr class="rule">
      <div class="info-block">
        <div class="info-label">为什么收录</div>
        <p class="why-text">{esc(item['why'])}</p>
      </div>
      <div class="info-block">
        <div class="info-label">三个看点</div>
        <ol class="highlights">{highlights}</ol>
      </div>
      <div class="info-block">
        <div class="info-label">适合这样的你</div>
        <div class="fit-chips">{fits}</div>
      </div>
      <div class="tip-box">
        <div class="info-label">上手建议</div>
        <p>{esc(item['tip'])}</p>
      </div>
      <dl class="specs">{specs_html}</dl>
      <p class="img-credit">图像说明：{esc(credit)}。{esc(credit_note)}</p>
    </div>
  </div>
  <nav class="pager" aria-label="同馆展品切换">
    {pager_item(prev_item, 'prev')}
    {pager_item(next_item, 'next')}
  </nav>
  <div class="back-row"><a class="btn btn--ghost btn--sm" href="{p}rooms/{cat['id']}.html"><span>← 返回「{esc(cat['name'])}」展馆</span></a></div>
</main>
"""
    html += site_footer(p, cats) + scripts(p)
    write(f"exhibits/{item['slug']}.html", html)


# ---------------------------------------------------------------------------
# Collection, About, 404
# ---------------------------------------------------------------------------
def build_collection(cats):
    p = ""
    html = page_head(
        "我的藏品 — AI ATLAS 视觉志",
        "在 AI ATLAS 收藏你喜欢的 AI 展品。收藏保存在当前浏览器，不会上传到任何地方。",
        p, "collection.html", body_class="page-collection",
    )
    html += site_nav(p, cats, "collection")
    html += f"""<main id="main" class="collection-page container">
  <nav class="crumbs" aria-label="面包屑"><a href="index.html">首页</a><i>/</i><span aria-current="page">我的藏品</span></nav>
  <div class="collection-page__head">
    <div>
      <h1>我的藏品</h1>
      <p>在任意展品或卡片上点一下心形，它就会留在这里。收藏只保存在当前浏览器，不会上传到任何地方。</p>
    </div>
    <div class="collection-page__tools" id="collectionTools" hidden>
      <span class="collection-page__count" data-collection-count>00 件藏品</span>
      <button class="icon-btn btn--sm" type="button" data-clear-favs>清空藏品</button>
    </div>
  </div>
  <div class="card-grid" id="collectionGrid" hidden></div>
  <div class="collection-empty" id="collectionEmpty">
    <div class="collection-empty__icon"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.1A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 7.5 2.8c0 5.5-7.5 10.1-7.5 10.1Z" stroke-linejoin="round"/></svg></div>
    <h2>展厅还是空的</h2>
    <p>先去逛一圈。看到喜欢的展品，点右上角的心形，它就会被放进这里，之后随时回来接着看。</p>
    <a class="btn btn--primary" href="index.html#rooms"><span>开始逛展</span><span class="btn__arrow" aria-hidden="true">→</span></a>
  </div>
</main>
"""
    html += site_footer(p, cats) + scripts(p)
    write("collection.html", html)


def build_about(cats, items):
    p = ""
    total = len(items)
    n_rooms = len(cats)
    cn_rooms = CN_NUM.get(n_rooms, n_rooms)
    n_subs = len({i["sub"] for i in items})
    n_skills = sum(1 for i in items if i["cat"] == "skills")
    type_counts = Counter(i["origType"] for i in items)
    n_old_covers = type_counts.get("poster", 0)
    n_real = total - n_old_covers

    room_cards = "".join(
        f'<a class="about-room" href="rooms/{c["id"]}.html" style="--ac:{c["accent"]}"><i></i><span>{c["num"]}</span><strong>{esc(c["name"])}</strong><em>{c["count"]} 件</em></a>'
        for c in cats
    )
    html = page_head(
        "关于这本图鉴 — AI ATLAS 视觉志",
        f"AI ATLAS 视觉志的编辑方法、图像来源、选品标准与设计致谢：{total} 件藏品、{n_rooms} 座展馆、31 幅为 AI Skill 单独绘制的原创插画。",
        p, "about.html", body_class="page-about about-page",
    )
    html += site_nav(p, cats, "about")
    html += f"""<main id="main">
<section class="about-hero">
  <div class="container">
    <nav class="crumbs" aria-label="面包屑"><a href="index.html">首页</a><i>/</i><span aria-current="page">关于这本图鉴</span></nav>
    <h1>把 {total} 件 AI 精品，做成一座可以<em>慢慢逛</em>的视觉博物馆。</h1>
    <div class="about-hero__row">
      <p class="about-hero__lede">AI ATLAS 不是又一张密密麻麻的导航表。我们把值得打开的 AI 网站、模型、Skill、工作流、MCP、CLI、榜单、隐藏宝藏与多机器人总控，按「一页一个重点」重新编排：先看图，再读判断，最后决定要不要亲自打开。</p>
      <div class="about-hero__chips">
        <span class="pill"><b>{total}</b> 件藏品</span>
        <span class="pill"><b>{n_rooms}</b> 座展馆</span>
        <span class="pill"><b>{n_subs}</b> 个子类</span>
        <span class="pill"><b>{n_skills}</b> 幅原创插画</span>
      </div>
    </div>
  </div>
</section>

<div class="container">
  <section class="about-section">
    <div class="about-section__aside"><h2>01 / Principle<span>一页，只讲一个重点</span></h2></div>
    <div class="about-section__body">
      <p>信息越多，注意力越少。旧版图鉴把 {total} 张卡片放进同一片星图里，找得到，却很难停下来看。新版把浏览拆成三个清晰的动作：<strong>在首页选一座展馆</strong>，<strong>在展馆里看一件「馆长首选」与一组图</strong>，<strong>点开一件展品，进入它自己的展签页</strong>。</p>
      <p>每张展签只做三件事：用一张足够大的图让你看见它；用一句人话讲清楚它是什么；用「为什么收录、三个看点、适合谁、上手建议」帮你判断它和你有没有关系。没有弹窗，没有信息流，也没有打断阅读的广告。</p>
      <div class="about-quote">「不把 {total} 张卡片堆在一屏里，而是给每件展品一页独立的展签。」</div>
      <div class="about-cards">
        <div class="about-card"><b>01</b><h3>一个主视觉</h3><p>图片占据页面最大面积。实拍截图、官方预览或原创插画，先让你一眼看懂它大概长什么样。</p></div>
        <div class="about-card"><b>02</b><h3>一段编辑判断</h3><p>不写参数说明书，只回答为什么值得看、最值得看的三个地方在哪里，以及它最适合谁。</p></div>
        <div class="about-card"><b>03</b><h3>一条上手建议</h3><p>每件展品都附一条可以立刻执行的小建议，让你从「知道」走到「用过」。</p></div>
      </div>
    </div>
  </section>

  <section class="about-section">
    <div class="about-section__aside"><h2>02 / Rooms<span>{cn_rooms}座展馆</span></h2></div>
    <div class="about-section__body">
      <p>展馆负责回答「我现在想找什么」。从发现入口、模型与实验室、AI Skill、自动化工作流、MCP 生态、CLI 与编程智能体、排行榜与基准、隐藏宝藏，到新增的多机器人总控，每座展馆都有自己的封面、馆长首选与子类筛选。</p>
      <div class="about-rooms">{room_cards}</div>
    </div>
  </section>

  <section class="about-section">
    <div class="about-section__aside"><h2>03 / Images<span>图像从哪里来</span></h2></div>
    <div class="about-section__body">
      <p>图像是这本图鉴的主角，所以来源必须说清楚。全部 {total} 件藏品中，有 {n_skills} 件 AI Skill 使用本站<strong>单独绘制的原创插画</strong>作为主图；每幅插画围绕该技能的实际用途单独构图，而不是套用模板。在技能展签页，你可以一键切换查看它的官网预览，看到「画」与「原站」的对应关系。</p>
      <p>非技能藏品使用原站公开页面截图、GitHub 仓库卡片或官方社交预览图；其中少数被登录墙或风控拦截的站点，保留了明确标注的旧版原创星图封面，不冒充实拍。每件展品的展签底部都标有图像类型与来源说明。</p>
      <div class="source-list">
        <div class="source-row"><b>{total}</b><span>件精选藏品</span><small>{n_rooms} 座展馆 · {n_subs} 个子类</small></div>
        <div class="source-row"><b>{n_skills}</b><span>幅 AI Skill 原创插画</span><small>矢量绘制 · 逐张构图</small></div>
        <div class="source-row"><b>{n_real}</b><span>张实拍截图、仓库卡片与官方预览</span><small>原站公开页面 / 官方社交图</small></div>
        <div class="source-row"><b>{n_old_covers}</b><span>张旧版原创星图封面</span><small>用于被拦截站点，已明确标注</small></div>
      </div>
      <div class="about-quote">截图、标识与预览图版权归原站所有，这里仅用于索引、介绍与评论；如权利人希望移除某张图片，欢迎在 GitHub 提 Issue。</div>
    </div>
  </section>

  <section class="about-section">
    <div class="about-section__aside"><h2>04 / Curation<span>选品标准</span></h2></div>
    <div class="about-section__body">
      <p>一个条目要进入图鉴，至少满足三件事之一：它是某个方向的<strong>入口级产品</strong>；它提供了别人没有的<strong>独特能力或视角</strong>；或者它正在被一线创作者反复使用，值得你至少知道一次。</p>
      <div class="about-cards">
        <div class="about-card"><b>A</b><h3>真的会被用上</h3><p>不是「看起来很酷」，而是能解决一个具体任务，或者明显缩短某段工作流。</p></div>
        <div class="about-card"><b>B</b><h3>有清晰的入口</h3><p>官网、文档或仓库可以直接到达，不靠邀请码、二手转载或模糊截图。</p></div>
        <div class="about-card"><b>C</b><h3>经得起再看</h3><p>信息与图像标注来源，定价、地区与状态尽量跟进；发现失效会更新或替换。</p></div>
      </div>
    </div>
  </section>

  <section class="about-section">
    <div class="about-section__aside"><h2>05 / Credits<span>设计与版权</span></h2></div>
    <div class="about-section__body">
      <p>本站的深空星野首屏、钴蓝强调色、克制的玻璃质感、胶囊按钮、分段控件与巨型描边字标，设计语言参考了开源个人博客模板 <a href="{TEMPLATE_REPO}" target="_blank" rel="noopener noreferrer">Mica · personal-blog-template</a>（MIT）。站点本身是零运行时依赖的纯静态 HTML / CSS / JS，直接由 GitHub Pages 托管。</p>
      <p>字体使用自托管的 Roboto Variable（OFL）与系统中文字体，不加载任何外部字体、统计脚本或追踪代码。源码与内容位于 <a href="{REPO}" target="_blank" rel="noopener noreferrer">linjunwu985-alt/ai-atlas</a>；发现错误、失效链接或更好的藏品，欢迎提交 Issue。</p>
      <p style="margin-top:18px"><a class="btn btn--ghost btn--sm" href="{REPO}/issues" target="_blank" rel="noopener noreferrer"><span>提交纠错或推荐</span>{ICONS["up_right"]}</a></p>
    </div>
  </section>
</div>
</main>
"""
    html += site_footer(p, cats) + scripts(p)
    write("about.html", html)


def build_404(cats):
    p = "/ai-atlas/"
    total = sum(c["count"] for c in cats)
    html = page_head("页面走失了 — AI ATLAS 视觉志", f"这个展厅暂时不存在。回到 AI ATLAS 首页，继续逛 {total} 件 AI 精品。", p, "404.html", body_class="page-404", extra_head='<base href="/ai-atlas/">')
    html += site_nav(p, cats, "")
    html += f"""<main id="main" class="collection-page container">
  <div class="collection-empty" style="margin-top:12vh">
    <p class="eyebrow eyebrow--plain" style="justify-content:center"><b>404</b> LOST IN THE ATLAS</p>
    <h2 style="margin-top:16px;font-size:clamp(34px,5vw,58px)">这间展厅暂时不存在。</h2>
    <p>可能链接写错了，或者这件藏品已经换了一个位置。回到首页重新选一座展馆吧。</p>
    <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><a class="btn btn--primary" href="index.html"><span>回到首页</span><span class="btn__arrow" aria-hidden="true">→</span></a><a class="btn btn--ghost" href="rooms/skills.html"><span>翻开技能图鉴</span></a></div>
  </div>
</main>
"""
    html += site_footer(p, cats) + scripts(p)
    write("404.html", html)


# ---------------------------------------------------------------------------
# Data JS, sitemap, robots, llms.txt
# ---------------------------------------------------------------------------
def build_data_js(cats, items):
    slim_items = []
    for it in items:
        slim_items.append({
            "slug": it["slug"], "name": it["name"], "cat": it["cat"], "catName": it["catName"],
            "catEn": it["catEn"], "accent": it["accent"], "sub": it["sub"], "kind": it["kind"],
            "url": it["url"], "repo": it.get("repo"), "domain": it["domain"], "desc": it["desc"],
            "why": it["why"], "pricing": it.get("pricing"), "region": it.get("region"),
            "stars": it.get("stars"), "imgSmall": it["imageSmall"], "image": it["image"],
            "artSmall": f"assets/skills/{it['slug']}.800.webp" if it["skill"] else it["imageSmall"],
            "skill": it["skill"], "credit": it["credit"],
        })
    payload = {
        "brand": "AI ATLAS",
        "site": SITE,
        "total": len(items),
        "cats": cats,
        "searchDefaults": SEARCH_DEFAULTS,
        "items": slim_items,
    }
    js = "/* Generated by scripts/build_site.py — do not edit by hand. */\nwindow.ATLAS_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    write("data/atlas-data.js", js)


def build_sitemap(cats, items):
    urls = [
        ("", "1.0", "daily"),
        ("rooms/skills.html", "0.9", "weekly"),
        ("about.html", "0.5", "monthly"),
        ("collection.html", "0.3", "monthly"),
    ]
    urls += [(f"rooms/{c['id']}.html", "0.9", "weekly") for c in cats]
    urls += [(f"exhibits/{it['slug']}.html", "0.7", "monthly") for it in items]
    body = "".join(
        f'  <url><loc>{SITE}{path}</loc><lastmod>{BUILD_DATE}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority></url>\n'
        for path, prio, freq in urls
    )
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")


def update_asset_manifest(items):
    """Record provenance for every exhibit (and original skill plates) in data/assets.json."""
    path = ROOT / "data" / "assets.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for it in items:
        entry = manifest.setdefault(it["slug"], {})
        entry.setdefault("img", it["origImg"])
        entry.setdefault("imgSmall", it["origSmall"])
        entry.setdefault("imgType", it["origType"])
        entry.setdefault("credit", it["origCredit"])
        entry.setdefault("source", it["url"])
        if it["skill"]:
            entry["art"] = f"assets/skills/{it['slug']}.webp"
            entry["artSmall"] = f"assets/skills/{it['slug']}.800.webp"
            entry["artSrc"] = f"assets/skills/src/{it['slug']}.svg"
            entry["artType"] = "original-illustration"
            entry["artCredit"] = "原创插画 · 为 AI ATLAS 单独绘制 · 2026"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_llms(cats, items):
    skills = [i for i in items if i["cat"] == "skills"]
    controls = [i for i in items if i["cat"] == "control"]
    total = len(items)
    n_rooms = len(cats)
    cn_rooms = CN_NUM.get(n_rooms, n_rooms)
    en_rooms = EN_NUM.get(n_rooms, n_rooms)
    n_subs = len({i["sub"] for i in items})
    lines = [
        "# AI ATLAS · 视觉志",
        "",
        f"> 一座聚合精品的 AI 视觉博物馆：{total} 件藏品、{n_rooms} 座展馆、{n_subs} 个子类；每页一个重点，每件展品一页独立展签，31 个 AI Skill 均配单独绘制的原创插画。",
        "",
        f"- 站点：{SITE}",
        f"- 源码：{REPO}",
        f"- 更新：{BUILD_DATE}",
        "",
        "## 页面结构",
        "",
        f"- 首页：{SITE} — 星野首屏 + {cn_rooms}座展馆入口 + 特别展「31 个技能，31 幅亲手画的插画」",
        f"- 技能图鉴：{SITE}rooms/skills.html — 31 件 AI Skill，每件配原创插画，可切换官网预览",
        f"- 多机器人总控：{SITE}rooms/control.html — 统一管理多平台机器人、多实例与多模型渠道的 GitHub 开源项目",
        f"- 我的藏品：{SITE}collection.html — 本地收藏夹（localStorage）",
        f"- 关于：{SITE}about.html — 编辑方法、图像来源与版权说明",
        "",
        f"## {cn_rooms}座展馆",
        "",
    ]
    for c in cats:
        lines.append(f"- [{c['num']} {c['name']}]({SITE}rooms/{c['id']}.html) — {c['count']} 件 · {c['tagline']}")
    lines += ["", "## 31 件 AI Skill 与原创插画", ""]
    for it in skills:
        lines.append(f"- [{it['name']}]({SITE}exhibits/{it['slug']}.html) — {it['sub']} · {it['desc']}（原创插画：{SITE}assets/skills/{it['slug']}.webp）")
    if controls:
        lines += ["", "## 09 多机器人总控 · GitHub 开源项目", ""]
        for it in controls:
            repo_note = f" · GitHub: https://github.com/{it['repo']}" if it.get("repo") else ""
            lines.append(f"- [{it['name']}]({SITE}exhibits/{it['slug']}.html) — {it['sub']} · {it['desc']}{repo_note}")
    lines += ["", "## 说明", "", "- 所有页面为静态 HTML，可直接抓取；数据源为 data/items.json 与 data/atlas-data.js。", "- 截图与预览图版权归原站所有，仅用于索引、介绍与评论；AI Skill 插画为本站原创绘制。", ""]
    write("llms.txt", "\n".join(lines))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    raw = json.loads((ROOT / "data" / "items.json").read_text(encoding="utf-8"))
    cats, items, by_slug = build_model(raw)
    assert_assets(items)

    # clean generated HTML / JS-adjacent outputs
    for d in ("rooms", "exhibits"):
        target = ROOT / d
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)
    for f in ("index.html", "collection.html", "about.html", "404.html", "sitemap.xml", "robots.txt", "llms.txt"):
        fp = ROOT / f
        if fp.exists():
            fp.unlink()

    build_home(cats, items, by_slug)
    for idx, c in enumerate(cats):
        prev_cat = cats[(idx - 1) % len(cats)]
        next_cat = cats[(idx + 1) % len(cats)]
        build_room(c, cats, items, by_slug, prev_cat, next_cat)
    for it in items:
        room_items = [x for x in items if x["cat"] == it["cat"]]
        build_exhibit(it, cats, room_items, by_slug)
    build_collection(cats)
    build_about(cats, items)
    build_404(cats)
    build_data_js(cats, items)
    update_asset_manifest(items)
    build_sitemap(cats, items)
    build_llms(cats, items)
    print(f"built {len(items)} exhibits, {len(cats)} rooms, home/about/collection/404")


if __name__ == "__main__":
    main()
