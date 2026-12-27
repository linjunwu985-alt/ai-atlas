#!/usr/bin/env python3
"""Original editorial plates for the 31 AI Skill exhibits.

Each plate is drawn from scratch as vector art in a 1600x1000 (16:10) frame.
Run: python3 scripts/draw_skills.py
Output: assets/skills/src/<slug>.svg
"""
from __future__ import annotations

import json
import math
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "skills" / "src"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1600, 1000
SANS = "Roboto, 'Helvetica Neue', Helvetica, Arial, sans-serif"
CJK = "'PingFang SC', 'Hiragino Sans GB', 'Noto Sans SC', 'Microsoft YaHei', sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', Menlo, Consolas, monospace"
SERIF = "Georgia, 'Times New Roman', 'Songti SC', serif"

INK = "#0A0C12"
NIGHT = "#080A11"
PAPER = "#F2EEE5"
CREAM = "#F8F4EB"
WHITE = "#F6F8FC"
COBALT = "#2338C9"
BLUE = "#4F8BFF"
SKY = "#38BDF8"
AMBER = "#E5A92B"
ORANGE = "#F97316"
CORAL = "#E5603A"
ROSE = "#E14D86"
TEAL = "#1F9D73"
MINT = "#2DD4BF"
LIME = "#C6F26B"
VIOLET = "#7C5CFF"


def esc(s: str) -> str:
    return escape(str(s), quote=True)


def T(x, y, s, size=32, fill=INK, weight=700, font=SANS, anchor="start", ls=0, opacity=1, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" opacity="{opacity}" {extra}>{esc(s)}</text>'
    )


def R(x, y, w, h, fill="none", stroke="none", sw=2, rx=0, opacity=1, extra=""):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw}" opacity="{opacity}" {extra}/>'
    )


def C(cx, cy, r, fill="none", stroke="none", sw=2, opacity=1, extra=""):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" {extra}/>'


def L(x1, y1, x2, y2, stroke=INK, sw=2, opacity=1, extra=""):
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" '
        f'opacity="{opacity}" {extra}/>'
    )


def P(d, fill="none", stroke=INK, sw=2, opacity=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" {extra}/>'


def G(content, transform="", opacity=1, extra=""):
    return f'<g transform="{transform}" opacity="{opacity}" {extra}>{content}</g>'


def dot_grid(x, y, w, h, step, r, fill, opacity=0.16):
    out = [f'<g fill="{fill}" opacity="{opacity}">']
    yy = y
    row = 0
    while yy <= y + h:
        xx = x + (step / 2 if row % 2 else 0)
        while xx <= x + w:
            out.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="{r}"/>')
            xx += step
        yy += step * 0.86
        row += 1
    out.append("</g>")
    return "".join(out)


def line_grid(x, y, w, h, step, stroke, opacity=0.1, sw=1):
    out = [f'<g stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}">']
    xx = x
    while xx <= x + w:
        out.append(f'<line x1="{xx}" y1="{y}" x2="{xx}" y2="{y+h}"/>')
        xx += step
    yy = y
    while yy <= y + h:
        out.append(f'<line x1="{x}" y1="{yy}" x2="{x+w}" y2="{yy}"/>')
        yy += step
    out.append("</g>")
    return "".join(out)


def star4(cx, cy, r, fill, inner=None, opacity=1):
    inner = r * 0.24 if inner is None else inner
    d = (
        f"M{cx} {cy-r} Q{cx+inner} {cy-inner} {cx+r} {cy} Q{cx+inner} {cy+inner} {cx} {cy+r} "
        f"Q{cx-inner} {cy+inner} {cx-r} {cy} Q{cx-inner} {cy-inner} {cx} {cy-r}Z"
    )
    return P(d, fill=fill, stroke="none", opacity=opacity)


def asterisk(cx, cy, r, stroke, sw=14, spokes=8, rotate=0, cap="round", opacity=1):
    out = [f'<g stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" opacity="{opacity}">']
    for i in range(spokes):
        a = rotate + i * math.pi / spokes
        out.append(
            f'<line x1="{cx + math.cos(a)*r:.1f}" y1="{cy + math.sin(a)*r:.1f}" '
            f'x2="{cx - math.cos(a)*r:.1f}" y2="{cy - math.sin(a)*r:.1f}"/>'
        )
    out.append("</g>")
    return "".join(out)


def window(x, y, w, h, fill, stroke, bar=None, rx=18, dots=True, sw=2, opacity=1):
    bar = bar or stroke
    s = R(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, opacity=opacity)
    s += P(
        f"M{x} {y+46} V{y+rx} Q{x} {y} {x+rx} {y} H{x+w-rx} Q{x+w} {y} {x+w} {y+rx} V{y+46} Z",
        fill=bar,
        stroke="none",
        opacity=opacity,
    )
    if dots:
        for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
            s += C(x + 26 + i * 20, y + 23, 5.5, fill=c, opacity=0.95 * opacity)
    return s


def pill(x, y, w, h, fill, stroke="none", label="", color=INK, size=17, weight=600, font=MONO, sw=1.5, opacity=1):
    s = R(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=h / 2, opacity=opacity)
    if label:
        s += T(x + w / 2, y + h / 2 + size * 0.36, label, size=size, fill=color, weight=weight, font=font, anchor="middle", opacity=opacity)
    return s


def frame(idx, sub_en, body, bg, muted, line, accent, dark=False):
    top = (
        star4(88, 55, 10, accent)
        + T(108, 62, "AI ATLAS", 19, muted, 800, SANS, ls=3.4)
        + T(256, 62, "/ 技能图鉴", 17, muted, 500, CJK, ls=1.2, opacity=0.86)
        + T(1512, 62, f"SKILL PLATE {idx:02d} / 31", 16, muted, 600, MONO, anchor="end", ls=2.2, opacity=0.9)
    )
    bottom = (
        L(88, 926, 1512, 926, line, 1.4)
        + T(88, 958, f"03 · {sub_en}", 15, muted, 600, SANS, ls=2.6)
        + T(1512, 958, "ORIGINAL ILLUSTRATION — DRAWN FOR AI ATLAS · 2026", 14, muted, 600, SANS, anchor="end", ls=2.2, opacity=0.85)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
        f"<defs>"
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg}"/><stop offset="1" stop-color="{bg}" stop-opacity=".72"/></linearGradient>'
        f"</defs>"
        f"{R(0, 0, W, H, fill=bg)}"
        f"{body}"
        f"{top}{bottom}</svg>"
    )


def shadow_rect(x, y, w, h, fill, stroke="none", rx=20, sw=2, dx=10, dy=14, sh="#000", op=0.18, so=0.14):
    return R(x + dx, y + dy, w, h, fill=sh, rx=rx, opacity=so) + R(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, opacity=op)


# ---------------------------------------------------------------------------
# 01 skills.sh — terminal + live leaderboard
# ---------------------------------------------------------------------------
def art_skills_sh():
    bg, ink, mut, line_c, acc = "#0A0D16", "#F4F6FB", "#8792AC", "#242A3C", AMBER
    b = []
    # warm/cool glows
    b.append(f'<circle cx="1260" cy="210" r="380" fill="url(#glow)" opacity=".55"/>')
    b.append(line_grid(88, 110, 1424, 780, 89, "#FFFFFF", 0.045))
    b.append(dot_grid(900, 130, 560, 300, 26, 1.5, "#FFFFFF", 0.14))
    b.append(f'<defs><radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{AMBER}" stop-opacity=".34"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient></defs>')

    # Main terminal window
    tx, ty, tw, th = 116, 170, 820, 560
    b.append(R(tx + 16, ty + 22, tw, th, fill="#000", rx=24, opacity=0.4))
    b.append(window(tx, ty, tw, th, fill="#10141F", stroke="#2B3348", bar="#171C2B", rx=24))
    b.append(T(tx + 100, ty + 30, "skills — zsh — 92×26", 17, mut, 600, MONO))
    # terminal text
    y = ty + 112
    b.append(T(tx + 46, y, "~", 30, "#6E7B98", 600, MONO))
    b.append(T(tx + 86, y, "$", 30, AMBER, 700, MONO))
    b.append(T(tx + 122, y, "npx skills add vercel-labs/skills", 26, ink, 600, MONO))
    b.append(R(tx + 682, y - 24, 12, 30, fill=AMBER, opacity=0.95))
    y += 62
    b.append(T(tx + 46, y, "◇ Resolving 1,806,765 skills…", 23, "#8FA0C4", 500, MONO))
    y += 42
    b.append(T(tx + 46, y, "✓ Installed ", 23, "#68D391", 600, MONO) + T(tx + 186, y, "find-skills", 23, ink, 700, MONO) + T(tx + 358, y, "→ .claude/skills", 23, mut, 500, MONO))
    y += 42
    b.append(T(tx + 46, y, "✓ Audit passed · 0 warnings", 23, "#68D391", 600, MONO))
    y += 56
    # inline ranking rows in terminal
    b.append(L(tx + 46, y - 24, tx + tw - 46, y - 24, line_c, 1.5))
    b.append(T(tx + 46, y + 12, "#", 17, mut, 600, MONO) + T(tx + 108, y + 12, "SKILL", 17, mut, 600, MONO, ls=2) + T(tx + tw - 48, y + 12, "8W ACTIVITY", 17, mut, 600, MONO, anchor="end", ls=2))
    rows = [("01", "find-skills", "vercel-labs/skills", "4.9M", 0.96), ("02", "agent-browser", "vercel-labs/agent-browser", "2.3M", 0.58), ("03", "frontend-design", "anthropics/skills", "1.8M", 0.42)]
    yy = y + 56
    for rank, name, repo, cnt, frac in rows:
        b.append(T(tx + 46, yy, rank, 23, AMBER if rank == "01" else "#8FA0C4", 700, MONO))
        b.append(T(tx + 108, yy - 2, name, 25, ink, 700, SANS))
        b.append(T(tx + 108, yy + 22, repo, 16, mut, 500, MONO))
        bx, bw = tx + 470, 210
        b.append(R(bx, yy - 8, bw, 8, fill="#232A3C", rx=4))
        b.append(R(bx, yy - 8, bw * frac, 8, fill=AMBER if rank == "01" else "#5D7BFF", rx=4))
        b.append(T(tx + tw - 48, yy + 4, cnt, 23, ink, 600, MONO, anchor="end"))
        yy += 64

    # Right: tall poster panel with big SKILLS typography
    px, py, pw, ph = 990, 132, 510, 700
    b.append(R(px + 14, py + 18, pw, ph, fill="#000", rx=22, opacity=0.35))
    b.append(R(px, py, pw, ph, fill=AMBER, rx=22))
    b.append(line_grid(px, py, pw, ph, 56, INK, 0.09))
    # black bold diagonal band
    b.append(P(f"M{px} {py+468} L{px+pw} {py+318} L{px+pw} {py+448} L{px} {py+598}Z", fill=INK, stroke="none"))
    b.append(T(px + 42, py + 126, "THE OPEN", 26, INK, 800, SANS, ls=6))
    b.append(T(px + 42, py + 164, "AGENT SKILLS ECOSYSTEM", 20, INK, 700, SANS, ls=2.2, opacity=0.74))
    # giant stacked letters
    b.append(T(px + 34, py + 328, "SKILL", 158, INK, 900, SANS, ls=-7))
    b.append(T(px + 34, py + 474, "SKILL", 158, "none", 900, SANS, ls=-7, extra=f'stroke="{CREAM}" stroke-width="2.4"') .replace('fill="none"', 'fill="none"'))
    b.append(T(px + 34, py + 610, "SH.", 158, CREAM, 900, SANS, ls=-7))
    b.append(T(px + 42, py + 668, "INSTALL WITH ONE COMMAND", 17, "#2A2410", 700, MONO, ls=2.2))
    # corner badges
    b.append(pill(px + pw - 182, py + 34, 144, 42, INK, label="1.8M+ SKILLS", color=AMBER, size=15))
    b.append(star4(px + pw - 56, py + 56, 15, INK))

    # floating pill bottom left
    b.append(pill(118, 756, 378, 58, "#141927", "#2C3550", "npx skills add  +1", color=ink, size=21, sw=1.5))
    b.append(C(146, 785, 7, fill="#68D391"))
    b.append(pill(516, 756, 248, 58, AMBER, label="FIND YOUR NEXT SKILL ↗", color=INK, size=15, weight=800))
    return frame(1, "SKILL MARKET / LEADERBOARD", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 02 SkillsMP — open marketplace / search shelf
# ---------------------------------------------------------------------------
def art_skillsmp():
    bg, ink, mut, line_c, acc = "#F1ECE0", INK, "#6E6656", "#D8D0BF", "#E0582B"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 34, 1.6, "#3E3626", 0.13))
    b.append(C(1300, 650, 330, fill="#E7DFCE"))
    b.append(C(1300, 650, 250, fill="none", stroke="#D4CAB5", sw=2, extra='stroke-dasharray="4 12"'))
    # awning strips top center
    stripes = 9
    for i in range(stripes):
        col = acc if i % 2 == 0 else CREAM
        b.append(R(864 + i * 42, 118, 42, 104, fill=col, stroke=ink, sw=2.2))
        b.append(C(864 + i * 42 + 21, 222, 21, fill=col, stroke=ink, sw=2.2))
    b.append(R(865, 112, 378, 18, fill=ink, rx=4))

    # Search bar
    sx, sy, sw_, sh = 220, 282, 1160, 104
    b.append(R(sx + 12, sy + 16, sw_, sh, fill=ink, rx=26, opacity=0.12))
    b.append(R(sx, sy, sw_, sh, fill=CREAM, stroke=ink, sw=3, rx=26))
    b.append(C(sx + 62, sy + 50, 21, fill="none", stroke=ink, sw=4))
    b.append(L(sx + 78, sy + 67, sx + 98, sy + 87, ink, 4.5, extra='stroke-linecap="round"'))
    b.append(T(sx + 130, sy + 67, "SKILL.md", 44, ink, 700, MONO, ls=-1))
    b.append(R(sx + 370, sy + 24, 5, 56, fill=acc))
    b.append(pill(sx + sw_ - 258, sy + 24, 226, 56, ink, label="SEARCH 1.2M SKILLS", color=CREAM, size=16, weight=700))
    # filter chips
    for i, (lab, on) in enumerate([("ALL", True), ("FRONTEND", False), ("DESIGN", False), ("DOCS", False), ("DATA", False)]):
        x = 220 + i * 146
        b.append(pill(x, 412, 130 if i == 0 else 146, 40, ink if on else "none", "#B8AE9A", lab, color=CREAM if on else "#5E5646", size=14, sw=1.6))

    # floating skill cards wall
    cards = [
        (120, 498, 400, 152, "#11141C", CREAM, "find-skills", "vercel-labs", "4.9M", acc, -3),
        (548, 488, 376, 152, "#FBF7EE", INK, "agent-browser", "vercel-labs", "2.3M", COBALT, 2),
        (950, 504, 390, 152, acc, CREAM, "frontend-design", "anthropics", "1.8M", INK, -1.5),
        (208, 682, 390, 152, "#FBF7EE", INK, "doc-coauthoring", "anthropics", "1.1M", INK, 2.4),
        (632, 692, 390, 152, "#1E2A5E", CREAM, "web-quality", "addyosmani", "986K", AMBER, -2),
        (1056, 690, 370, 152, "#FBF7EE", INK, "ui-ux-pro-max", "nextlevelbuilder", "842K", acc, 2.8),
    ]
    for x, y, w, h, fill, fg, name, repo, count, tag, rot in cards:
        c = []
        c.append(R(10, 14, w, h, fill=ink, rx=20, opacity=0.14))
        c.append(R(0, 0, w, h, fill=fill, stroke=ink, sw=2.4, rx=20))
        c.append(C(44, 46, 20, fill=tag))
        c.append(star4(44, 46, 9, fg if fill != acc else INK))
        c.append(T(78, 53, name, 27, fg, 800, SANS, ls=-0.4))
        c.append(T(32, 92, repo + " / SKILL.md", 15, fg, 500, MONO, opacity=0.72))
        c.append(L(32, 110, w - 32, 110, fg, 1.2, opacity=0.2))
        c.append(T(32, 137, "INSTALLS", 12, fg, 700, MONO, ls=2, opacity=0.62))
        c.append(T(w - 32, 138, count, 26, fg, 800, MONO, anchor="end"))
        b.append(G("".join(c), f"rotate({rot} {x + w/2} {y + h/2}) translate({x} {y})"))
    # big circular seal bottom left
    b.append(G(
        C(1030, 406, 0, fill="none"), ""
    ))
    # corner big index
    b.append(T(96, 214, "SKILLS", 100, ink, 900, SANS, ls=-4))
    b.append(T(502, 214, "MP", 100, "none", 900, SANS, ls=-4, extra=f'stroke="{ink}" stroke-width="2.6"'))
    b.append(T(96, 252, "THE OPEN SKILL MARKETPLACE", 16, acc, 800, MONO, ls=2.6))
    b.append(T(500, 252, "1.2M INDEXED", 15, "#5E5646", 600, MONO, ls=2.2))
    b.append(T(1504, 206, "N° 02", 36, ink, 800, MONO, anchor="end", opacity=0.36))
    return frame(2, "SKILL MARKET / SEARCH", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 03 ClawHub — orbital hub held by two claws
# ---------------------------------------------------------------------------
def art_clawhub():
    bg, ink, mut, line_c, acc = "#06120F", "#EBF7F2", "#76988E", "#17322B", "#2DD4BF"
    b = []
    b.append(f'<defs><radialGradient id="hg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{acc}" stop-opacity=".26"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient></defs>')
    b.append(C(1080, 500, 440, fill="url(#hg)"))
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.08))
    # orbit circles
    b.append(C(1080, 500, 292, fill="none", stroke="#2A4A41", sw=2, extra='stroke-dasharray="3 11"'))
    b.append(C(1080, 500, 208, fill="none", stroke=acc, sw=2, opacity=0.45))
    b.append(C(1080, 500, 124, fill="none", stroke="#FFFFFF", sw=1.5, opacity=0.2))

    # hub body: stacked hex rings
    hub = []
    for r, fill, stroke, sw, op in [(132, "#0C231E", acc, 4, 1), (104, "#0F2D26", "none", 0, 1), (72, acc, "none", 0, 1), (38, "#06120F", "none", 0, 1)]:
        pts = " ".join(f"{r*math.cos(math.radians(60*i-30)):.1f},{r*math.sin(math.radians(60*i-30)):.1f}" for i in range(6))
        hub.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
    hub.append(asterisk(0, 0, 24, "#06120F", 9, 6))
    b.append(G("".join(hub), "translate(1080 500)"))
    # 6 orbit nodes with labels
    labels = ["SKILLS", "PLUGINS", "VERSIONS", "SCANS", "AUTHORS", "INSTALL"]
    for i, lab in enumerate(labels):
        a = math.radians(-90 + i * 60)
        nx, ny = 1080 + 292 * math.cos(a), 500 + 292 * math.sin(a)
        b.append(C(nx, ny, 17, fill=bg, stroke=acc, sw=3))
        b.append(C(nx, ny, 7, fill=acc))
        lx, ly = 1080 + 370 * math.cos(a), 500 + 370 * math.sin(a)
        anchor = "start" if math.cos(a) > 0.1 else "end" if math.cos(a) < -0.1 else "middle"
        b.append(T(lx, ly + 5, lab, 15, "#9FC0B6", 700, MONO, anchor=anchor, ls=1.8))

    # two claws (pincers) gripping hub from left/bottom-left
    b.append(P("M760 706 C 610 650 548 520 620 372 C 656 300 724 246 806 232 C 748 292 726 354 738 414 C 700 356 660 340 630 350 C 590 430 606 536 676 602 C 706 630 748 648 794 654 Z", fill="#FF7A59", stroke="none"))
    b.append(P("M838 660 C 756 620 706 550 702 472 C 700 408 732 352 782 318 C 760 380 768 436 800 474 C 778 448 752 440 730 452 C 728 512 770 574 840 600 Z", fill="#FFB199", stroke="none"))
    b.append(P("M924 664 C 1040 640 1132 572 1178 474 C 1204 420 1208 358 1186 300 C 1152 370 1112 412 1062 430 C 1100 438 1122 462 1128 494 C 1084 580 1014 632 930 646 Z", fill="#FF7A59", stroke="none"))
    b.append(C(806, 232, 6, fill="#FFE1D6") + C(1186, 300, 6, fill="#FFE1D6"))

    # left editorial block
    b.append(pill(88, 150, 232, 42, "none", "#2B4B42", "OPENCLAW NATIVE", color="#9FC0B6", size=14, sw=1.5))
    b.append(T(84, 330, "CLAW", 148, ink, 900, SANS, ls=-6))
    b.append(T(84, 470, "HUB", 148, "none", 900, SANS, ls=-6, extra=f'stroke="{acc}" stroke-width="2.8"'))
    b.append(T(90, 548, "抓取、版本化、扫描，", 31, "#A9C6BD", 500, CJK))
    b.append(T(90, 592, "再装进你的智能体。", 31, "#A9C6BD", 500, CJK))
    b.append(L(90, 636, 500, 636, line_c, 1.5))
    stats = [("VERSIONED", "版本可追溯"), ("SCANNED", "安装前扫描"), ("NATIVE", "OpenClaw 原生")]
    for i, (a, c_) in enumerate(stats):
        x = 90 + i * 146
        b.append(T(x, 684, a, 16, acc, 800, MONO, ls=2))
        b.append(T(x, 714, c_, 19, "#C4DAD3", 500, CJK))
    # vertical coordinates right
    b.append(T(1512, 866, "34.05°N / 118.24°W", 14, "#5D7C73", 600, MONO, anchor="end", ls=1.6))
    return frame(3, "SKILL MARKET / OPENCLAW HUB", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 04 SkillHub — red seal + hub wheels (localized China community)
# ---------------------------------------------------------------------------
def art_skillhub_cn():
    bg, ink, mut, line_c, acc = "#A61E2A", "#FFF3E6", "#F0B4AD", "#7E1420", "#FFD166"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#FFFFFF", 0.06))
    # big paper circle with seal labyrinth
    cx, cy = 1120, 500
    b.append(C(cx, cy, 342, fill="#F6EBDD"))
    b.append(C(cx, cy, 342, fill="none", stroke="#3A0B12", sw=3, opacity=0.15))
    # concentric square "hub" rings rotated
    for i, r in enumerate([268, 212, 156, 100]):
        s = r * 0.78
        b.append(R(cx - s, cy - s, 2 * s, 2 * s, fill="none", stroke=acc if i == 0 else "#B32632", sw=7 if i == 0 else 4, rx=28, extra=f'transform="rotate({45 if i%2==0 else 0} {cx} {cy})"'))
    # hub nodes on ring
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        nx, ny = cx + 246 * math.cos(a), cy + 246 * math.sin(a)
        b.append(C(nx, ny, 20, fill="#A61E2A", stroke="#F6EBDD", sw=5))
        b.append(C(nx, ny, 7, fill=acc))
    # center glyph 技
    b.append(C(cx, cy, 88, fill="#A61E2A"))
    b.append(T(cx, cy + 31, "技", 92, "#FFF3E6", 800, CJK, anchor="middle"))
    # floating tag pills around wheel
    for x, y, lab, rot in [(800, 190, "安全审核", -6), (1320, 236, "本地化", 5), (810, 768, "中文社区", 4), (1318, 780, "版本安装", -5)]:
        b.append(G(pill(-92, -24, 184, 48, "#FFD166", label=lab, color="#3D0B12", size=21, weight=700, font=CJK) + C(-70, 0, 5, fill="#A61E2A"), f"translate({x} {y}) rotate({rot})"))

    # left typography
    b.append(pill(88, 140, 252, 42, "none", "#E9A5A0", "LOCALIZED FOR CHINA", color="#FFD9D4", size=14, sw=1.5))
    b.append(T(80, 330, "Skill", 132, "#FFF3E6", 900, SANS, ls=-5))
    b.append(T(80, 468, "Hub", 132, ink, 900, SANS, ls=-5, extra=f'stroke="{ink}" stroke-width="2.6"'))
    # red seal stamp
    b.append(G(R(-96, -96, 192, 192, fill="none", stroke="#FFD166", sw=6, rx=18) + T(0, 22, "技能", 66, "#FFD166", 800, CJK, anchor="middle") + T(0, 68, "HUB · CN", 17, "#FFD166", 800, MONO, anchor="middle", ls=2), "translate(340 640) rotate(-7)"))
    b.append(T(84, 790, "为中国用户优化的 AI Skills 社区。", 29, "#FFE1DB", 500, CJK))
    b.append(T(84, 834, "安全审核 · 本地化推荐 · 一键安装", 23, "#F0B4AD", 500, CJK))
    # vertical text
    b.append(T(1512, 190, "技能 · 社区 · 安心用", 19, "#FFD9D4", 600, CJK, anchor="end", ls=4))
    b.append(C(802, 892, 0, fill="none"))
    return frame(4, "SKILL MARKET / CHINA COMMUNITY", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 05 Skills 中文站 — huge Chinese typography + ranking stairs
# ---------------------------------------------------------------------------
def art_skills_cn():
    bg, ink, mut, line_c, acc = "#EFE8DA", INK, "#716856", "#D6CDBB", "#D94A32"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#2A2418", 0.055))
    # giant red sun
    b.append(C(1180, 380, 228, fill=acc))
    b.append(C(1180, 380, 228, fill="none", stroke=INK, sw=2.5, opacity=0.25, extra='stroke-dasharray="2 10"'))
    # giant glyphs 技 / 能 as typographic heroes (two offset slabs)
    b.append(T(92, 476, "技", 466, ink, 900, CJK, ls=-10))
    b.append(T(556, 500, "能", 466, "none", 900, CJK, ls=-10, extra=f'stroke="{ink}" stroke-width="3.4"'))
    # inside second glyph a red seal offset
    b.append(R(1146, 172, 68, 68, fill=CREAM, stroke=ink, sw=3, rx=8))
    b.append(T(1180, 222, "中", 42, acc, 800, CJK, anchor="middle"))
    # ascending ranking stairs on right lower
    steps = [("01", "superpowers", 196), ("02", "find-skills", 146), ("03", "ui-ux-pro-max", 98), ("04", "frontend-design", 52)]
    base_y = 842
    for i, (n, name, h) in enumerate(steps):
        x = 1000 + i * 132
        b.append(R(x, base_y - h, 118, h, fill=ink if i != 0 else acc, rx=6))
        b.append(T(x + 14, base_y - h + 34, n, 23, CREAM, 800, MONO))
        b.append(G(T(0, 0, name, 16, CREAM, 600, MONO), f"translate({x + 100} {base_y - 14}) rotate(-90)"))
    b.append(L(976, 860, 1512, 860, ink, 3))
    # top-right label
    b.append(T(1512, 148, "中文 Agent Skills 排行榜", 21, ink, 700, CJK, anchor="end", ls=1.2))
    b.append(T(1512, 180, "TRENDING · CURATED · IN CHINESE", 14, mut, 700, MONO, anchor="end", ls=2.2))
    # bottom strip statement with inline English
    b.append(T(92, 654, "SKILLS", 45, acc, 900, SANS, ls=-2))
    b.append(T(270, 654, "中文站", 45, ink, 800, CJK, ls=-1))
    b.append(T(92, 704, "按热度整理技能，用中文读懂每一个 SKILL.md。", 27, "#4C4639", 500, CJK))
    b.append(L(92, 736, 760, 736, "#BFB5A2", 1.5))
    b.append(T(92, 778, "热度榜 / 使用指南 / 一键安装", 20, mut, 600, CJK, ls=1.2))
    # small star sticker
    b.append(G(star4(0, 0, 34, acc) + star4(0, 0, 12, CREAM), "translate(920 776) rotate(12)"))
    return frame(5, "SKILL MARKET / CHINESE INDEX", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 06 SkillsCatalog.ai — library card catalog
# ---------------------------------------------------------------------------
def art_skillscatalog():
    bg, ink, mut, line_c, acc = "#E5E9F3", "#101425", "#5B647E", "#C3CBDE", "#3157E8"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 32, 1.5, "#1A2236", 0.11))
    # Back cabinet on the right
    cx, cy, cw, ch = 478, 152, 1034, 700
    b.append(R(cx + 16, cy + 20, cw, ch, fill="#101425", rx=20, opacity=0.14))
    b.append(R(cx, cy, cw, ch, fill="#F7F8FC", stroke=ink, sw=3, rx=20))
    # cabinet top bar
    b.append(R(cx, cy, cw, 66, fill=INK, rx=20))
    b.append(R(cx, cy + 40, cw, 26, fill=INK))
    b.append(T(cx + 28, cy + 42, "SKILLS CATALOG", 22, CREAM, 800, SANS, ls=3))
    b.append(T(cx + cw - 28, cy + 42, "A — Z  /  VERIFIED REGISTRY", 16, "#AAB6D6", 600, MONO, anchor="end", ls=2))

    # Drawer grid: 3 x 3 cards with alphabet tabs
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    idx = 0
    for row in range(3):
        ry = cy + 96 + row * 190
        for col in range(3):
            x = cx + 28 + col * 330
            w, h = 298, 158
            lit = (row == 1 and col == 1)
            fill = acc if lit else "#EEF1F8"
            b.append(R(x + 5, ry + 7, w, h, fill=INK, rx=12, opacity=0.12))
            b.append(R(x, ry, w, h, fill=fill, stroke=ink, sw=2.4, rx=12))
            # label holder
            b.append(R(x + 24, ry + 24, 150, 46, fill="#F7F8FC", stroke=ink, sw=1.8, rx=6))
            b.append(T(x + 38, ry + 55, f"{letters[idx % 26]}{letters[(idx + 1) % 26]}", 24, INK if lit else ink, 800, MONO, ls=1.5))
            b.append(C(x + w - 36, ry + 46, 12, fill=acc if not lit else "#FFFFFF", stroke=ink, sw=2))
            # text lines
            for li in range(2):
                b.append(R(x + 24, ry + 92 + li * 22, 176 - li * 46, 8, fill="#C6D4FA" if lit else "#9AA6C2", rx=4))
            # pull handle
            b.append(R(x + 208, ry + 94, 62, 28, fill="none", stroke="#FFFFFF" if lit else ink, sw=3, rx=14))
            idx += 1
    b.append(L(cx + 28, cy + 650, cx + cw - 28, cy + 650, "#C3CBDE", 2))
    b.append(T(cx + 28, cy + 680, "3,000+ SKILLS  ·  SCANNED & GRADED", 14, "#5B647E", 700, MONO, ls=2.2))

    # giant pulled-out card in front bottom-left, tilted
    card = []
    cw_, ch_ = 440, 272
    card.append(R(14, 18, cw_, ch_, fill=INK, rx=16, opacity=0.2))
    card.append(R(0, 0, cw_, ch_, fill=AMBER, stroke=INK, sw=3.2, rx=16))
    card.append(R(0, 0, cw_, 22, fill=INK, rx=10))
    card.append(T(28, 72, "SKILL CARD", 18, INK, 800, MONO, ls=3))
    card.append(T(28, 126, "frontend-design", 38, INK, 800, SANS, ls=-1.2))
    card.append(T(28, 160, "anthropics/skills · design", 19, "#493A10", 600, MONO))
    card.append(L(28, 184, cw_ - 28, 184, INK, 2))
    # barcode
    random.seed(7)
    bx = 28
    while bx < 226:
        bw = random.choice([2, 3, 5, 8])
        card.append(R(bx, 202, bw, 42, fill=INK))
        bx += bw + random.choice([3, 4, 6])
    card.append(C(cw_ - 58, 222, 26, fill=INK))
    card.append(star4(cw_ - 58, 222, 12, AMBER))
    b.append(G("".join(card), "translate(94 604) rotate(-5)"))

    # left typography
    b.append(pill(88, 138, 226, 42, "none", "#B5BFD8", "SKILL REGISTRY", color="#3A4668", size=14, sw=1.5))
    b.append(T(80, 300, "CATA", 122, INK, 900, SANS, ls=-5))
    b.append(T(80, 420, "LOG", 122, "none", 900, SANS, ls=-5, extra=f'stroke="{INK}" stroke-width="2.8"'))
    b.append(T(80, 540, ".AI", 122, acc, 900, SANS, ls=-5))
    # stamp over cabinet corner
    b.append(G(C(0, 0, 66, fill="#F7F8FC", stroke=acc, sw=5, extra='stroke-dasharray="6 8"') + T(0, -6, "SAFETY", 16, acc, 800, MONO, anchor="middle", ls=2) + T(0, 24, "FIRST", 24, acc, 900, SANS, anchor="middle", ls=2), "translate(1424 780) rotate(8)"))
    return frame(6, "SKILL MARKET / REGISTRY", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 07 Agent-Skills.md — markdown document sheet
# ---------------------------------------------------------------------------
def art_agent_skills_md():
    bg, ink, mut, line_c, acc = "#0D0F15", "#F2F4F8", "#818BA1", "#242938", LIME
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#FFFFFF", 0.04))
    b.append(C(1130, 470, 390, fill=LIME, opacity=0.07))
    # giant hash mark left
    b.append(asterisk(310, 470, 330, "none", 0))
    for off, w_ in [(-118, 78), (22, 78)]:
        b.append(G("", ""))
    b.append(T(88, 540, "#", 420, LIME, 900, MONO, ls=-20))
    b.append(T(88, 660, "Markdown", 52, ink, 800, SANS, ls=-1.8))
    b.append(T(88, 720, "是技能最好的包装。", 34, "#B8C0D2", 500, CJK))
    b.append(pill(88, 770, 248, 46, "none", "#313849", "AGENT-SKILLS.MD", color=LIME, size=16, sw=1.6))

    # big tilted document
    doc = []
    dw, dh = 650, 760
    doc.append(R(16, 20, dw, dh, fill="#000", rx=16, opacity=0.45))
    doc.append(R(0, 0, dw, dh, fill="#F5F2E9", stroke="#FFFFFF", sw=2, rx=16))
    doc.append(T(44, 62, "AGENT-SKILLS.MD", 18, "#7A7466", 700, MONO, ls=3))
    doc.append(L(44, 82, dw - 44, 82, "#D9D3C4", 2))
    # frontmatter block
    doc.append(R(44, 112, dw - 88, 134, fill="#EAE5D7", rx=10))
    for i, (k, v) in enumerate([("name:", "agent-skills"), ("description:", "procedural knowledge")]):
        doc.append(T(64, 152 + i * 38, k, 24, "#9B3D2A", 700, MONO))
        doc.append(T(258, 152 + i * 38, v, 24, "#2B2E38", 600, MONO))
    doc.append(T(44, 314, "# Agent Skills", 52, INK, 800, SANS, ls=-2))
    doc.append(T(44, 372, "SKILL.md is the whole interface.", 26, "#565B69", 500, MONO))
    # checklist
    checks = ["YAML frontmatter + clear description", "Step-by-step instructions in Markdown", "Scripts and references live beside it", "Composable, portable, human-readable"]
    for i, item in enumerate(checks):
        yy = 440 + i * 54
        doc.append(R(48, yy - 26, 28, 28, fill=LIME, stroke=INK, sw=2, rx=6))
        doc.append(P(f"M54 {yy-13} l7 8 l14 -16", stroke=INK, sw=4, extra='stroke-linecap="round" stroke-linejoin="round"'))
        doc.append(T(92, yy, item, 23, "#23262E", 600, SANS))
    # code block
    doc.append(R(44, 652, dw - 88, 70, fill="#10131B", rx=10))
    doc.append(T(64, 695, "npx skills add <owner>/<repo>", 22, LIME, 600, MONO))
    doc.append(C(606, 688, 8, fill=AMBER))
    b.append(G("".join(doc), "translate(820 118) rotate(4)"))

    # little spark stickers
    b.append(star4(760, 220, 26, LIME))
    b.append(star4(1478, 790, 34, LIME))
    b.append(star4(724, 780, 14, "#5D7BFF"))
    b.append(T(1508, 176, "PLAIN TEXT. REAL CAPABILITY.", 16, "#8B94A9", 700, MONO, anchor="end", ls=2.4))
    return frame(7, "SKILL MARKET / OPEN FORMAT", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 08 LobeHub Skills — organic modular lobes
# ---------------------------------------------------------------------------
def art_lobehub_skills():
    bg, ink, mut, line_c, acc = "#110D22", "#F1ECFF", "#9B91BD", "#2A2447", "#B69CFF"
    b = []
    b.append(f'<defs><radialGradient id="lg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{ACC_PINK}" stop-opacity=".32"/><stop offset="1" stop-color="{ACC_PINK}" stop-opacity="0"/></radialGradient></defs>')
    b.append(C(1080, 480, 450, fill="url(#lg)"))
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.08))

    # flower of linked lobes
    cx, cy = 1080, 486
    # connection web behind
    nodes = []
    for ring, (rr, n) in enumerate([(130, 6), (286, 6)]):
        for i in range(n):
            a = math.radians(-90 + i * 60 + (30 if ring else 0))
            nodes.append((ring, i, cx + rr * math.cos(a), cy + rr * math.sin(a), a))
    web = []
    for ring, i, x, y, a in nodes:
        if ring == 1:
            web.append(L(cx, cy, x, y, "#5B4A94", 2, 0.6))
    for i in range(6):
        _, _, x1, y1, _ = nodes[i]
        _, _, x2, y2, _ = nodes[6 + i]
        web.append(L(x1, y1, x2, y2, "#7B67BD", 2, 0.55))
    b.append("".join(web))

    # central core: four overlapping petal lobes
    petal_cols = ["#B69CFF", "#FF8FB8", "#6FD6FF", "#FFD166"]
    petals = []
    for i, col in enumerate(petal_cols):
        a = i * 90
        petals.append(f'<ellipse cx="0" cy="-62" rx="62" ry="102" fill="{col}" transform="rotate({a})"/>')
    b.append(G("".join(petals), f"translate({cx} {cy})", 0.96))
    b.append(G(C(0, 0, 42, fill="#110D22") + star4(0, 0, 22, "#FFFFFF"), f"translate({cx} {cy})"))

    # outer lobes: rounded blobs with icons
    palette = ["#B69CFF", "#FF8FB8", "#6FD6FF", "#FFD166", "#8AF0C2", "#FF9F6B"]
    for k, (ring, i, x, y, a) in enumerate(nodes):
        col = palette[(i + (3 if ring else 0)) % 6]
        r = 54 if ring == 0 else 68
        if ring == 0:
            b.append(C(x, y, r, fill=bg, stroke=col, sw=4))
            b.append(C(x, y, r - 16, fill=col, opacity=0.16))
            # dot glyph
            b.append(C(x, y, 12, fill=col))
        else:
            # rounded square rotated
            b.append(G(R(-r, -r, 2 * r, 2 * r, fill=bg, stroke=col, sw=4, rx=r * 0.62) + R(-r + 18, -r + 18, 2 * r - 36, 2 * r - 36, fill=col, rx=r * 0.42), f"translate({x} {y}) rotate({(i * 17 + 10) % 30 - 15})"))
            # tiny glyphs
            if i % 3 == 0:
                b.append(T(x, y + 10, "{ }", 28, "#110D22", 800, MONO, anchor="middle"))
            elif i % 3 == 1:
                b.append(asterisk(x, y, 15, "#110D22", 6, 6))
            else:
                b.append(P(f"M{x-16} {y} h32 M{x} {y-16} v32", stroke="#110D22", sw=6, extra='stroke-linecap="round"'))

    # left typography
    b.append(pill(88, 142, 214, 42, "#1C1733", "#3C3263", "MODULAR BY DESIGN", color="#CBBEF4", size=14, sw=1.5))
    b.append(T(84, 318, "Lobe", 146, ink, 900, SANS, ls=-6))
    b.append(T(84, 454, "Hub", 146, "none", 900, SANS, ls=-6, extra='stroke="#B69CFF" stroke-width="3"'))
    b.append(T(418, 438, "Skills", 58, "#FF8FB8", 800, SANS, ls=-2))
    b.append(T(88, 560, "把技能拆成圆润的模块，", 31, "#BFB5DE", 500, CJK))
    b.append(T(88, 604, "像搭积木一样装进工作流。", 31, "#BFB5DE", 500, CJK))
    b.append(L(88, 654, 510, 654, line_c, 1.5))
    for i, (en, cn) in enumerate([("SHARE", "共享"), ("REMIX", "组合"), ("RUN", "运行")]):
        x = 88 + i * 150
        b.append(T(x, 708, en, 17, "#B69CFF", 800, MONO, ls=2.4))
        b.append(T(x, 742, cn, 23, "#D9D1F2", 600, CJK))
    return frame(8, "SKILL MARKET / MODULAR PLATFORM", "".join(b), bg, mut, line_c, acc)


ACC_PINK = "#FF8FB8"


# ---------------------------------------------------------------------------
# 09 Hugging Face Skills — friendly sun-face badge + {skill} brackets
# ---------------------------------------------------------------------------
def art_hf_skills():
    bg, ink, mut, line_c, acc = "#F8F1E3", INK, "#7A705C", "#DDD2BC", "#F4B61E"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 32, 1.6, "#3C3322", 0.12))
    # giant sunny disc
    cx, cy = 1090, 490
    b.append(C(cx, cy, 318, fill=acc))
    b.append(C(cx, cy, 362, fill="none", stroke=INK, sw=2.2, extra='stroke-dasharray="3 12"'))
    # rays
    for i in range(18):
        a = math.radians(i * 20)
        x1, y1 = cx + 344 * math.cos(a), cy + 344 * math.sin(a)
        x2, y2 = cx + 388 * math.cos(a), cy + 388 * math.sin(a)
        b.append(L(x1, y1, x2, y2, INK, 7, extra='stroke-linecap="round"'))
    # abstract "hugging" face plaque (does not copy trademark)
    fx, fy = cx - 152, cy - 152
    b.append(R(fx + 12, fy + 18, 304, 304, fill=INK, rx=86, opacity=0.18))
    b.append(R(fx, fy, 304, 304, fill="#FFF8E6", stroke=INK, sw=6, rx=86))
    # eyes: happy arcs
    b.append(P(f"M{fx+74} {fy+132} q26 -36 52 0", stroke=INK, sw=13, extra='stroke-linecap="round"'))
    b.append(P(f"M{fx+178} {fy+132} q26 -36 52 0", stroke=INK, sw=13, extra='stroke-linecap="round"'))
    # cheeks
    b.append(C(fx + 62, fy + 176, 20, fill="#FF9E8E", opacity=0.85) + C(fx + 242, fy + 176, 20, fill="#FF9E8E", opacity=0.85))
    # smile
    b.append(P(f"M{fx+104} {fy+182} q48 56 96 0", stroke=INK, sw=13, extra='stroke-linecap="round"'))
    # little hugging hands
    b.append(G(R(-40, -22, 80, 44, fill="#FFF8E6", stroke=INK, sw=5, rx=22) + L(-20, 0, 20, 0, INK, 4), f"translate({fx - 24} {fy + 188}) rotate(-28)"))
    b.append(G(R(-40, -22, 80, 44, fill="#FFF8E6", stroke=INK, sw=5, rx=22) + L(-20, 0, 20, 0, INK, 4), f"translate({fx + 328} {fy + 188}) rotate(28)"))
    # thinking brackets + tags
    b.append(T(786, 344, "{", 192, INK, 500, MONO))
    b.append(T(1392, 690, "}", 192, INK, 500, MONO))
    b.append(G(pill(-94, -24, 188, 48, COBALT, label="SKILL.md", color=CREAM, size=20), "translate(820 658) rotate(-6)"))
    b.append(G(pill(-88, -23, 176, 46, INK, label="+ DATASETS", color=LIME, size=17), "translate(1330 264) rotate(5)"))
    b.append(star4(764, 480, 26, "#FF8E7A"))
    # left copy
    b.append(pill(88, 140, 240, 42, "none", "#C8BBA3", "OFFICIAL · HUGGING FACE", color="#5F5644", size=14, sw=1.5))
    b.append(T(84, 316, "Hugging", 128, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 444, "Face", 128, ink, 900, SANS, ls=-5.5))
    b.append(T(380, 444, "Skills", 128, "none", 900, SANS, ls=-5.5, extra=f'stroke="{COBALT}" stroke-width="3.2"'))
    b.append(T(88, 548, "把模型、数据集与文档，", 31, "#4E4637", 500, CJK))
    b.append(T(88, 592, "都包成可以调用的技能。", 31, "#4E4637", 500, CJK))
    b.append(L(88, 642, 512, 642, "#CFC3AD", 1.6))
    b.append(T(88, 692, "HUB", 17, COBALT, 800, MONO, ls=2.6) + T(88, 730, "官方技能库", 24, ink, 700, CJK))
    b.append(T(268, 692, "REUSE", 17, COBALT, 800, MONO, ls=2.6) + T(268, 730, "开箱即用", 24, ink, 700, CJK))
    b.append(T(470, 692, "OPEN", 17, COBALT, 800, MONO, ls=2.6) + T(470, 730, "社区共建", 24, ink, 700, CJK))
    return frame(9, "OFFICIAL LIBRARY / HUGGING FACE", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 10 Anthropic Skills — clay starburst arch
# ---------------------------------------------------------------------------
def art_anthropic_skills():
    bg, ink, mut, line_c, acc = "#ECE3D7", "#1B1815", "#786D60", "#D3C5B4", "#D97757"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#3D2C1F", 0.055))
    # arch portal
    ax, ay, aw, ah = 838, 164, 620, 716
    b.append(P(f"M{ax} {ay+ah} V{ay+310} A{aw/2} {aw/2} 0 0 1 {ax+aw} {ay+310} V{ay+ah} Z", fill="#E2D5C5", stroke=INK, sw=3))
    b.append(P(f"M{ax+56} {ay+ah} V{ay+318} A{aw/2-56} {aw/2-56} 0 0 1 {ax+aw-56} {ay+318} V{ay+ah} Z", fill="#F7EFE4", stroke=INK, sw=2))
    # starburst inside arch
    cx, cy = ax + aw / 2, ay + 402
    # irregular 12-ray asterisk
    rays = []
    for i in range(12):
        a = math.radians(i * 30 - 90 + (i % 2) * 2)
        r = 226 if i % 2 == 0 else 178
        rays.append(f'<line x1="{cx - r*math.cos(a):.1f}" y1="{cy - r*math.sin(a):.1f}" x2="{cx + r*math.cos(a):.1f}" y2="{cy + r*math.sin(a):.1f}"/>')
    b.append(f'<g stroke="{acc}" stroke-width="34" stroke-linecap="round">' + "".join(rays) + "</g>")
    b.append(C(cx, cy, 44, fill="#F7EFE4"))
    b.append(C(cx, cy, 18, fill=INK))
    # tiles at bottom of arch
    for i in range(5):
        x = ax + 44 + i * 110
        y = ay + ah - 136
        b.append(R(x, y, 92, 92, fill=INK if i == 2 else "#F7EFE4", stroke=INK, sw=2.5, rx=16))
        if i == 2:
            b.append(asterisk(x + 46, y + 46, 20, acc, 9, 6))
        else:
            b.append(star4(x + 46, y + 46, 15, acc))
    # left copy
    b.append(pill(88, 140, 210, 42, "#E0D2C1", "none", "OFFICIAL · ANTHROPIC", color="#5D4A3B", size=14))
    b.append(T(84, 318, "Anthropic", 120, ink, 900, SANS, ls=-5))
    b.append(T(84, 448, "Skills", 126, "none", 900, SANS, ls=-5, extra=f'stroke="{acc}" stroke-width="3.4"'))
    b.append(T(88, 548, "让 Claude 学会你的工作方式。", 30, "#4E4135", 500, CJK))
    b.append(T(88, 592, "一套文件夹，装下可复用的流程与判断。", 26, "#73665A", 500, CJK))
    b.append(L(88, 642, 760, 642, "#CDBFAE", 1.6))
    tags = ["DOCS", "CANVA", "PDF", "SPREADSHEETS", "BRAND"]
    for i, t_ in enumerate(tags):
        b.append(pill(88 + (i % 3) * 152, 674 + (i // 3) * 56, 140, 40, "none", "#C2B19D", t_, color="#4E4135", size=13, weight=700, sw=1.5))
    b.append(star4(786, 794, 22, acc))
    b.append(T(1508, 866, "THINK · WRITE · BUILD", 15, "#8D7F70", 700, MONO, anchor="end", ls=2.6))
    return frame(10, "OFFICIAL LIBRARY / ANTHROPIC", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 11 OpenAI Skills — monochrome interlocking bloom
# ---------------------------------------------------------------------------
def art_openai_skills():
    bg, ink, mut, line_c, acc = "#07080A", "#F4F5F7", "#7D828C", "#1E2026", "#10A37F"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.3, "#FFFFFF", 0.08))
    cx, cy = 1092, 492
    # technical circles
    for r, op in [(346, 0.2), (292, 0.12), (236, 0.35), (176, 0.12)]:
        b.append(C(cx, cy, r, fill="none", stroke="#FFFFFF", sw=1.4, opacity=op, extra='stroke-dasharray="2 8"' if r in (292, 176) else ""))
    # degree ticks
    ticks = []
    for i in range(72):
        a = math.radians(i * 5)
        r1 = 350
        r2 = 362 if i % 6 else 372
        ticks.append(f'<line x1="{cx + r1*math.cos(a):.1f}" y1="{cy + r1*math.sin(a):.1f}" x2="{cx + r2*math.cos(a):.1f}" y2="{cy + r2*math.sin(a):.1f}"/>')
    b.append(f'<g stroke="#FFFFFF" stroke-width="1.4" opacity=".38">' + "".join(ticks) + "</g>")
    # bloom: 6 rotated pill loops
    loops = []
    for i in range(6):
        loops.append(f'<rect x="-44" y="-210" width="88" height="240" rx="44" transform="rotate({i*60})"/>')
    b.append(f'<g transform="translate({cx} {cy})" fill="none" stroke="{ink}" stroke-width="11" stroke-linejoin="round">' + "".join(loops) + "</g>")
    b.append(C(cx, cy, 54, fill=bg, stroke=ink, sw=11))
    b.append(C(cx, cy, 16, fill=acc))
    # floating node labels
    for lab, x, y in [("REASON", 760, 214), ("EXECUTE", 1318, 210), ("REUSE", 1374, 706), ("COMPOSE", 748, 730)]:
        b.append(C(x - 14 if lab in ("REASON", "COMPOSE") else x - 14, y - 5, 5, fill=acc))
        b.append(T(x, y, lab, 16, "#AEB3BD", 700, MONO, ls=2.4))
    # left copy
    b.append(pill(88, 140, 208, 42, "none", "#2A2D34", "OFFICIAL · OPENAI", color="#AEB3BD", size=14, sw=1.5))
    b.append(T(84, 320, "OpenAI", 128, ink, 300, SANS, ls=-5))
    b.append(T(84, 456, "Skills", 134, ink, 900, SANS, ls=-5.5))
    b.append(T(548, 452, "®", 34, "#8E939D", 400, SANS))
    b.append(T(88, 558, "把通用能力，收束成可靠的手艺。", 29, "#B9BDC6", 500, CJK))
    b.append(L(88, 636, 500, 636, line_c, 1.5))
    for i, (en, cn) in enumerate([("01", "清晰的指令"), ("02", "可复用的脚本"), ("03", "稳定的结果")]):
        y = 690 + i * 48
        b.append(T(88, y, en, 18, acc, 800, MONO, ls=1.8))
        b.append(T(142, y, cn, 23, "#C9CDD5", 500, CJK))
    b.append(T(1508, 862, "SIMPLE. COMPOSABLE. RELIABLE.", 15, "#6C717A", 700, MONO, anchor="end", ls=2.4))
    return frame(11, "OFFICIAL LIBRARY / OPENAI", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 12 Vercel Agent Skills — black triangle + layered skill planes
# ---------------------------------------------------------------------------
def art_vercel_agent_skills():
    bg, ink, mut, line_c, acc = "#050505", "#F5F5F5", "#8A8A8A", "#1D1D1D", "#3B82F6"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#FFFFFF", 0.055))
    # big triangle
    tx, ty = 1170, 470
    tri = f"{tx},{ty-275} {tx+300},{ty+190} {tx-300},{ty+190}"
    b.append(f'<polygon points="{tri}" fill="#FFFFFF"/>')
    tri_in = f"{tx},{ty-160} {tx+178},{ty+113} {tx-178},{ty+113}"
    b.append(f'<polygon points="{tri_in}" fill="#050505"/>')
    # connecting ripple rings
    b.append(C(tx, ty + 70, 392, fill="none", stroke="#FFFFFF", sw=1.4, opacity=0.18))
    b.append(C(tx, ty + 70, 462, fill="none", stroke="#FFFFFF", sw=1.2, opacity=0.1, extra='stroke-dasharray="3 10"'))

    # stacked skill planes flowing to triangle from left
    layers = [(790, 252, 520, 126, "#0E0E0E", "#FFFFFF", "SKILL.md", "01", 0.22), (760, 404, 566, 126, "#0E0E0E", "#FFFFFF", "scripts/run.ts", "02", 0.14), (790, 556, 520, 126, "#0E0E0E", "#FFFFFF", "references/api.md", "03", 0.09)]
    for x, y, w, h, fill, stroke, lab, n, op in layers:
        b.append(R(x + 8, y + 10, w, h, fill="#000", rx=18, opacity=0.5))
        b.append(R(x, y, w, h, fill=fill, stroke="#FFFFFF", sw=1.8, rx=18, opacity=0.95))
        b.append(R(x + 26, y + 28, 46, 46, fill="#FFFFFF", rx=10))
        b.append(T(x + 49, y + 60, n, 20, "#050505", 800, MONO, anchor="middle"))
        b.append(T(x + 92, y + 58, lab, 25, "#F2F2F2", 600, MONO))
        b.append(L(x + 92, y + 80, x + w - 40, y + 80, "#FFFFFF", 1.2, 0.2))
        b.append(C(x + w - 40, y + 50, 6, fill=acc if n == "01" else "#FFFFFF"))
    # small dots decor
    for i in range(7):
        b.append(C(820 + i * 38, 760, 3.5, fill="#FFFFFF", opacity=0.25 + i * 0.08))
    b.append(L(820, 760, 1130, 760, "#FFFFFF", 1.2, 0.22))

    # left copy
    b.append(pill(88, 140, 260, 42, "none", "#333333", "OFFICIAL · VERCEL AGENT SKILLS", color="#BDBDBD", size=13, sw=1.5))
    b.append(T(84, 322, "Vercel", 116, ink, 800, SANS, ls=-5))
    b.append(T(84, 446, "Agent", 126, "none", 800, SANS, ls=-5, extra=f'stroke="#FFFFFF" stroke-width="2.6"'))
    b.append(T(84, 586, "Skills", 150, ink, 900, SANS, ls=-6))
    b.append(T(88, 678, "把部署、框架与前端经验，", 30, "#B8B8B8", 500, CJK))
    b.append(T(88, 722, "写成智能体直接可用的步骤。", 30, "#B8B8B8", 500, CJK))
    b.append(T(88, 806, "vercel-labs/skills", 22, acc, 600, MONO))
    b.append(T(1508, 862, "▲ SHIP WITH AGENTS", 15, "#777777", 700, MONO, anchor="end", ls=2.4))
    return frame(12, "OFFICIAL LIBRARY / VERCEL", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 13 Remotion Skills — video frames, timeline and keyframes
# ---------------------------------------------------------------------------
def art_remotion_skills():
    bg, ink, mut, line_c, acc = "#0B0C12", "#F5F6FA", "#858BA0", "#232633", "#FF5C8A"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.3, "#FFFFFF", 0.06))
    # preview frame
    px, py, pw, ph = 660, 146, 760, 428
    b.append(f'<defs><linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2A2E7A"/><stop offset=".55" stop-color="#6D3FA8"/><stop offset="1" stop-color="#FF6A8B"/></linearGradient><clipPath id="clipv"><rect x="{px+4}" y="{py+50}" width="{pw-8}" height="{ph-54}" rx="18"/></clipPath></defs>')
    b.append(R(px + 14, py + 18, pw, ph, fill="#000", rx=24, opacity=0.45))
    b.append(window(px, py, pw, ph, fill="#12141C", stroke="#343A4E", bar="#1A1D29", rx=24))
    b.append(T(px + 92, py + 30, "Composition.tsx — 30fps", 15, mut, 600, MONO))
    scene = []
    scene.append(R(px + 4, py + 50, pw - 8, ph - 54, fill="url(#sky)"))
    # sun
    scene.append(C(px + 580, py + 190, 78, fill="#FFD166"))
    scene.append(C(px + 580, py + 190, 104, fill="none", stroke="#FFD166", sw=2, opacity=0.4, extra='stroke-dasharray="4 9"'))
    # hills / wave shapes
    scene.append(P(f"M{px} {py+372} C {px+150} {py+282}, {px+270} {py+418}, {px+430} {py+336} S {px+640} {py+310}, {px+pw} {py+364} V {py+ph} H {px} Z", fill="#1B1F5E"))
    scene.append(P(f"M{px} {py+410} C {px+180} {py+342}, {px+340} {py+440}, {px+520} {py+384} S {px+690} {py+360}, {px+pw} {py+408} V {py+ph} H {px} Z", fill="#11143E"))
    # bouncing ball with onion-skin rings
    for dx, op in [(-112, 0.14), (-56, 0.24), (0, 1)]:
        scene.append(C(px + 210 + dx, py + 300 - (0 if dx == 0 else 48), 30 if dx == 0 else 22, fill="#58E0C2" if dx == 0 else "#FFFFFF", opacity=op))
    # title in scene
    scene.append(T(px + 52, py + 150, "HELLO,", 56, "#FFFFFF", 900, SANS, ls=-2))
    scene.append(T(px + 52, py + 208, "FRAME 090.", 56, "#FFFFFF", 900, SANS, ls=-2))
    scene.append(pill(px + 52, py + 236, 168, 36, "#FFFFFF", label="useCurrentFrame()", color="#1B1F5E", size=13))
    # play overlay
    scene.append(C(px + pw - 66, py + ph - 68, 32, fill="#0B0C12", opacity=0.75))
    scene.append(P(f"M{px + pw - 74} {py + ph - 82} l24 14 l-24 14 Z", fill="#FFFFFF", stroke="none"))
    b.append(f'<g clip-path="url(#clipv)">{"".join(scene)}</g>')
    # corner target marks
    for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        x = px + (pw - 36 if dx else 16) + (12 if dx else 0)
        y = py + 50 + (ph - 72 if dy else 12) + (12 if dy else 0)
        b.append(P(f"M{x} {y} h{14 if dx else -14} M{x} {y} v{14 if dy else -14}", stroke="#FFFFFF", sw=2, opacity=0.55))

    # timeline panel
    tx, ty, tw, th = 660, 612, 760, 236
    b.append(R(tx, ty, tw, th, fill="#11131B", stroke="#2B3042", sw=2, rx=20))
    b.append(T(tx + 28, ty + 40, "TIMELINE", 15, mut, 700, MONO, ls=2.6))
    b.append(T(tx + tw - 28, ty + 40, "00:00:03:00", 16, "#FFD166", 700, MONO, anchor="end"))
    tracks = [("#FF5C8A", 86, [(80, 180, 0), (420, 112, 0), (640, 0, 0)]), ("#5B8CFF", 132, [(60, 300, 0), (470, 150, 0)]), ("#58E0C2", 178, [(110, 110, 0), (300, 0, 0), (560, 120, 0)])]
    # use simpler keyframes
    tdata = [(86, 44, [110, 330]), (140, 44, [250, 560, 690]), (194, 44, [90, 420])]
    for i, (yy, hh, keys) in enumerate(tdata):
        col = ["#FF5C8A", "#5B8CFF", "#58E0C2"][i]
        b.append(R(tx + 28, ty + yy - 8, 40, 24, fill=col, rx=6, opacity=0.9))
        b.append(L(tx + 88, ty + yy + 4, tx + tw - 28, ty + yy + 4, "#2A2F40", 2))
        for k in keys:
            b.append(R(tx + k, ty + yy - 10, 110 if k != keys[-1] else 70, 30, fill=col, rx=8, opacity=0.28))
            b.append(G(R(-8, -8, 16, 16, fill=col, rx=2), f"translate({tx + k} {ty + yy + 5}) rotate(45)"))
    # playhead
    phx = tx + 478
    b.append(L(phx, ty + 54, phx, ty + th - 18, "#FFFFFF", 2, 0.85))
    b.append(P(f"M{phx-8} {ty+54} h16 l-8 12 Z", fill="#FFFFFF"))

    # left copy
    b.append(pill(88, 140, 200, 42, "#1A1D29", "#30354A", "OFFICIAL · REMOTION", color="#AAB1C7", size=14, sw=1.5))
    b.append(T(84, 322, "Remotion", 112, ink, 900, SANS, ls=-5))
    b.append(T(84, 444, "Skills", 132, "none", 900, SANS, ls=-5.5, extra=f'stroke="{acc}" stroke-width="3.2"'))
    b.append(T(88, 544, "用 React 写视频，", 31, "#C4C9D8", 500, CJK))
    b.append(T(88, 588, "把动画知识写成技能。", 31, "#C4C9D8", 500, CJK))
    b.append(pill(88, 648, 300, 54, "#151824", "#2E3346", "npx create-video@latest", color="#58E0C2", size=18))
    b.append(pill(88, 720, 212, 54, "#FF5C8A", label="RENDER → MP4", color="#1B0B13", size=16, weight=800))
    b.append(T(88, 834, "FRAME · MOTION · CODE", 15, "#7F879C", 700, MONO, ls=2.6))
    return frame(13, "OFFICIAL LIBRARY / REMOTION", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 14 Claude Plugins Official — plug, socket and sparks
# ---------------------------------------------------------------------------
def art_claude_plugins():
    bg, ink, mut, line_c, acc = "#EAE1D5", "#1D1A17", "#7C7063", "#D2C3B1", "#D97757"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#3A2B1E", 0.055))
    # big socket disc right
    sx, sy = 1240, 500
    b.append(C(sx, sy, 236, fill="#1D1A17"))
    b.append(C(sx, sy, 198, fill="#2A2520", stroke="#4B4239", sw=3))
    b.append(C(sx, sy, 164, fill="none", stroke=acc, sw=3, extra='stroke-dasharray="4 10"'))
    # socket holes: two slots and ground hole
    b.append(R(sx - 74, sy - 34, 28, 68, fill="#0D0B09", rx=14) + R(sx + 46, sy - 34, 28, 68, fill="#0D0B09", rx=14) + C(sx, sy + 58, 14, fill="#0D0B09"))

    # plug approaching from left, rotated -15 deg
    plug = []
    # cable loop from left
    plug.append(P("M-102 0 C -210 -92 -274 66 -312 148 C -338 204 -352 242 -358 292", stroke=INK, sw=26, extra='stroke-linecap="round"'))
    plug.append(P("M-102 0 C -210 -92 -274 66 -312 148 C -338 204 -352 242 -358 292", stroke=acc, sw=10, extra='stroke-linecap="round"'))
    # prongs (pointing right)
    plug.append(R(132, -46, 112, 30, fill="#C9BBA9", stroke=INK, sw=5, rx=8) + R(132, 18, 112, 30, fill="#C9BBA9", stroke=INK, sw=5, rx=8))
    # plug body
    plug.append(R(-96, -112, 232, 224, fill=acc, stroke=INK, sw=6, rx=46))
    plug.append(R(-58, -72, 158, 144, fill="#F7EFE4", stroke=INK, sw=4, rx=28))
    plug.append(asterisk(20, 0, 34, INK, 11, 8))
    plug.append(R(-110, -54, 24, 108, fill="#B85F42", stroke=INK, sw=4, rx=10))
    b.append(G("".join(plug), f"translate(892 500) rotate(-12)"))
    # sparks
    for x, y, r, col in [(1090, 218, 34, acc), (1432, 292, 24, "#F5B942"), (1444, 724, 30, acc), (1060, 776, 20, INK), (812, 190, 14, INK)]:
        b.append(star4(x, y, r, col))
    # motion lines
    for yy in [350, 500, 650]:
        b.append(L(630, yy, 678, yy, INK, 4, 0.35, extra='stroke-linecap="round"'))

    # left copy
    b.append(pill(88, 140, 268, 42, "#E0D2C1", "none", "OFFICIAL · CLAUDE PLUGINS", color="#5D4A3B", size=14))
    b.append(T(84, 326, "Plugins", 134, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 452, "Official", 92, "none", 900, SANS, ls=-4, extra=f'stroke="{acc}" stroke-width="3"'))
    b.append(T(88, 544, "一个插头，接上整套技能。", 30, "#4E4135", 500, CJK))
    b.append(T(88, 590, "打包 Skills、MCP 与命令，", 24, "#73665A", 500, CJK))
    b.append(T(88, 626, "一键接入 Claude。", 24, "#73665A", 500, CJK))
    b.append(L(88, 664, 452, 664, "#CDBFAE", 1.6))
    for i, (en, cn) in enumerate([("PLUG IN", "官方插件目录"), ("COMPOSE", "组合多种能力"), ("SHIP", "随项目分发")]):
        b.append(T(88, 712 + i * 44, en, 16, "#A2492E", 800, MONO, ls=2.2) + T(210, 712 + i * 44, cn, 23, "#3E342A", 500, CJK))
    return frame(14, "OFFICIAL LIBRARY / CLAUDE PLUGINS", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 15 Matt Pocock Skills — TypeScript types card
# ---------------------------------------------------------------------------
def art_mattpocock():
    bg, ink, mut, line_c, acc = "#0A1220", "#F1F5FB", "#7F8CA5", "#1F2A40", "#3178C6"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.06))
    # TS badge
    bx, by = 824, 160
    b.append(R(bx + 10, by + 14, 142, 142, fill="#000", rx=24, opacity=0.35))
    b.append(R(bx, by, 142, 142, fill=acc, rx=24))
    b.append(T(bx + 71, by + 102, "TS", 78, "#FFFFFF", 900, SANS, anchor="middle", ls=-3))

    # editor panel
    ex, ey, ew, eh = 760, 322, 660, 436
    b.append(R(ex + 12, ey + 16, ew, eh, fill="#000", rx=20, opacity=0.4))
    b.append(window(ex, ey, ew, eh, fill="#0E1627", stroke="#293753", bar="#162238", rx=20))
    b.append(T(ex + 100, ey + 30, "skills.ts", 16, "#93A4C4", 600, MONO))
    # line numbers
    lines = [
        [("type ", "#C792EA"), ("Skill", "#FFD166"), (" = {", "#E6EDF7")],
        [("  name", "#7FDBFF"), (": ", "#E6EDF7"), ("string", "#7EE787")],
        [("  when", "#7FDBFF"), (": ", "#E6EDF7"), ("string", "#7EE787")],
        [("  steps", "#7FDBFF"), (": ", "#E6EDF7"), ("Step[]", "#FFA657")],
        [("  verify", "#7FDBFF"), (": ", "#E6EDF7"), ("() => boolean", "#FFA657")],
        [("}", "#E6EDF7")],
        [],
        [("const ", "#C792EA"), ("review", "#FFD166"), (" = ", "#E6EDF7"), ("skill", "#7FDBFF"), ("({", "#E6EDF7")],
        [("  name", "#7FDBFF"), (": ", "#E6EDF7"), ("'typescript-review'", "#A5D6FF"), (",", "#E6EDF7")],
        [("  steps", "#7FDBFF"), (": ", "#E6EDF7"), ("[readDiff, checkTypes, test]", "#A5D6FF")],
        [("})", "#E6EDF7")],
    ]
    for i, spans in enumerate(lines):
        yy = ey + 112 + i * 27
        b.append(T(ex + 30, yy, f"{i+1:>2}", 16, "#4E6082", 500, MONO))
        xx = ex + 78
        for text, col in spans:
            b.append(f'<text x="{xx}" y="{yy}" font-family="{MONO}" font-size="21" font-weight="600" fill="{col}" xml:space="preserve">{esc(text)}</text>')
            xx += len(text) * 12.2
    # active line highlight
    b.append(R(ex + 18, ey + 270, ew - 36, 30, fill="#FFFFFF", opacity=0.05, rx=4))
    b.append(C(ex + ew - 36, ey + 86, 6, fill="#7EE787"))
    b.append(pill(ex + ew - 164, ey + 68, 114, 36, "#193052", label="STRICT ✓", color="#7FDBFF", size=14, weight=700, sw=1.4))

    # flying checks
    for x, y, s in [(1470, 232, 34), (704, 704, 26), (1464, 820, 28)]:
        b.append(C(x, y, s, fill=acc))
        b.append(P(f"M{x - s*0.42} {y + 1} l{s*0.3} {s*0.32} l{s*0.56} -{s*0.62}", stroke="#FFFFFF", sw=5, extra='stroke-linecap="round" stroke-linejoin="round"'))

    # left copy
    b.append(pill(88, 140, 272, 42, "#121D31", "#25334E", "METHODOLOGY · TYPESCRIPT", color="#9DB4DB", size=14, sw=1.5))
    b.append(T(84, 318, "Matt", 136, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 448, "Pocock", 136, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 580, "Skills", 128, "none", 900, SANS, ls=-5.5, extra=f'stroke="{acc}" stroke-width="3.4"'))
    b.append(T(88, 666, "让类型系统替你守住技能的边界。", 28, "#BAC5D9", 500, CJK))
    b.append(T(88, 710, "把工程判断，写成可执行的步骤。", 28, "#BAC5D9", 500, CJK))
    b.append(L(88, 752, 512, 752, line_c, 1.5))
    b.append(T(88, 796, "TYPE-SAFE", 15, "#FFD166", 700, MONO, ls=2.4) + T(232, 796, "TESTED", 15, "#7FDBFF", 700, MONO, ls=2.4) + T(348, 796, "REUSABLE", 15, "#7EE787", 700, MONO, ls=2.4))
    b.append(T(1508, 862, "types first, then steps.", 17, "#7F8CA5", 500, MONO, anchor="end"))
    return frame(15, "METHODOLOGY / TYPESCRIPT", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 16 pstack — isometric stack of skill slabs
# ---------------------------------------------------------------------------
def art_pstack():
    bg, ink, mut, line_c, acc = "#0D1412", "#EEF7F1", "#7E978E", "#1D2E29", "#A3E635"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.06))
    cx, cy = 1086, 500
    # vertical axis
    b.append(L(cx, 160, cx, 846, "#3A544B", 2, extra='stroke-dasharray="4 10"'))
    # 5 isometric slabs from top to bottom
    slabs = [
        (160, 250, "#1B2E28", "#56766A", "#C7D9D1", "05", "COMPOSE"),
        (296, 250, "#20372F", "#5F8477", "#D4E4DD", "04", "REVIEW"),
        (432, 250, acc, "#D9FFA0", "#12200F", "03", "TEST"),
        (568, 250, "#1B2E28", "#56766A", "#C7D9D1", "02", "PLAN"),
        (704, 250, "#F0E9D8", "#FFFFFF", "#161B18", "01", "READ"),
    ]
    for top_y, half_w, top_fill, stroke, label_col, num, name in slabs:
        hh = 74
        pts_top = f"{cx},{top_y} {cx+half_w},{top_y+hh} {cx},{top_y+2*hh} {cx-half_w},{top_y+hh}"
        # side thickness
        pts_side = f"{cx-half_w},{top_y+hh} {cx},{top_y+2*hh} {cx+half_w},{top_y+hh} {cx+half_w},{top_y+hh+22} {cx},{top_y+2*hh+22} {cx-half_w},{top_y+hh+22}"
        b.append(f'<polygon points="{pts_side}" fill="#0A100E" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>')
        b.append(f'<polygon points="{pts_top}" fill="{top_fill}" stroke="{stroke}" stroke-width="2.5" stroke-linejoin="round"/>')
        # label chip on top face
        b.append(T(cx - 36, top_y + hh + 10, num, 21, label_col, 800, MONO, anchor="middle"))
        b.append(T(cx + 6, top_y + hh + 10, name, 18, label_col, 700, MONO, anchor="middle", ls=1.4))
        b.append(C(cx + half_w - 46, top_y + hh - 4, 7, fill=label_col))
        # right-hand annotation
        b.append(L(cx + half_w + 10, top_y + hh, 1424, top_y + hh, "#375148", 1.4, extra='stroke-dasharray="2 6"'))
        b.append(T(1440, top_y + hh + 6, num, 16, "#9EB5AC", 700, MONO, ls=1.6))
    # floating step badges left of stack
    for i, lab in enumerate(["READ", "PLAN", "TEST", "REVIEW", "COMPOSE"]):
        y = 720 - i * 136
        b.append(T(770, y + 4, lab, 13, "#7E978E", 700, MONO, ls=1.8, anchor="end"))
        b.append(C(786, y, 4, fill=acc if i == 2 else "#5A766C"))

    # left copy
    b.append(pill(88, 140, 228, 42, "#13201C", "#294138", "METHODOLOGY · PRACTICAL", color="#9EB5AC", size=14, sw=1.5))
    b.append(T(82, 344, "pstack", 152, ink, 900, SANS, ls=-6))
    b.append(T(88, 448, "一层一层，把经验叠成方法。", 31, "#C1D4CC", 500, CJK))
    b.append(L(88, 492, 512, 492, line_c, 1.5))
    b.append(T(88, 548, "1", 74, acc, 800, MONO))
    b.append(T(150, 516, "READ", 17, "#EEF7F1", 800, MONO, ls=2.4) + T(150, 550, "先读懂上下文，再动手。", 25, "#B9CCC4", 500, CJK))
    b.append(T(150, 588, "每个 skill 只把一件事做到扎实。", 20, "#7E978E", 500, CJK))
    b.append(T(150, 626, "可独立取用，也可逐层叠加。", 20, "#7E978E", 500, CJK))
    b.append(pill(88, 722, 190, 44, "none", "#355046", "→ STACK UPWARD", color=acc, size=14, weight=700))
    return frame(16, "METHODOLOGY / PRACTICAL STACK", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 17 Superpowers — comic burst + flowing cape
# ---------------------------------------------------------------------------
def art_superpowers():
    bg, ink, mut, line_c, acc = "#1C33C6", "#FFF7E3", "#B9C5FF", "#14268F", "#FFD84D"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 26, 3.2, "#FFFFFF", 0.1))
    # halftone corner
    for i in range(9):
        b.append(C(1400 - i * 16, 160 + i * 18, 20 - i * 1.6, fill="#FFD84D", opacity=0.22))
    # cape ribbon
    b.append(P("M720 260 C 1010 120 1320 250 1428 480 C 1500 640 1400 810 1200 846 C 1310 720 1280 566 1140 470 C 1016 386 852 404 760 512 Z", fill="#E5603A", stroke="none"))
    b.append(P("M760 512 C 852 404 1016 386 1140 470 C 1280 566 1310 720 1200 846 C 1192 712 1104 622 1000 576 C 912 536 826 540 760 512 Z", fill="#B93418", stroke="none"))
    # comic starburst
    cx, cy = 1010, 492
    pts = []
    n = 18
    for i in range(n * 2):
        a = math.radians(i * 180 / n - 90)
        r = 306 if i % 2 == 0 else 196
        r += (i * 37 % 19) - 9
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    b.append(G(f'<polygon points="{" ".join(pts)}" fill="{acc}" stroke="#0A0F2E" stroke-width="8" stroke-linejoin="round"/>', f"rotate(-8 {cx} {cy})"))
    # lightning bolt
    bolt = "M1046 286 L884 512 L990 512 L942 700 L1142 446 L1022 446 Z"
    b.append(P(bolt, fill="#0A0F2E", stroke="none"))
    b.append(P("M1046 286 L884 512 L990 512 L942 700 L1142 446 L1022 446 Z", fill="none", stroke="#FFF7E3", sw=5, extra='stroke-linejoin="round"'))
    # speed marks
    for x, y, l in [(730, 286, 64), (692, 500, 86), (752, 712, 56)]:
        b.append(L(x, y, x + l, y - 6, "#FFF7E3", 5, 0.7, extra='stroke-linecap="round"'))
    # stars
    b.append(star4(1390, 314, 30, "#FFF7E3") + star4(792, 204, 18, "#FFD84D") + star4(1322, 782, 22, "#FFD84D") + star4(700, 782, 14, "#FFF7E3"))

    # left copy
    b.append(pill(88, 140, 250, 42, "#16289E", "#4A62E8", "METHODOLOGY · AGENTIC", color="#D5DDFF", size=14, sw=1.5))
    b.append(T(78, 336, "Super", 146, "#FFF7E3", 900, SANS, ls=-6))
    b.append(T(78, 482, "powers", 146, "none", 900, SANS, ls=-6, extra=f'stroke="{acc}" stroke-width="4"'))
    b.append(T(88, 580, "给智能体装上真正的超能力：", 30, "#DCE3FF", 500, CJK))
    b.append(T(88, 624, "先想清楚，再写代码，最后自检。", 30, "#DCE3FF", 500, CJK))
    b.append(L(88, 672, 508, 672, "#4C63E2", 1.6))
    for i, t_ in enumerate(["BRAINSTORM", "PLAN", "BUILD", "REVIEW"]):
        x = 88 + (i % 2) * 220
        y = 712 + (i // 2) * 50
        b.append(star4(x + 8, y - 6, 8, acc))
        b.append(T(x + 26, y, t_, 17, "#FFF7E3", 700, MONO, ls=1.8))
    return frame(17, "METHODOLOGY / AGENTIC WORKFLOW", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 18 GitHub Spec Kit — spec steps + branch graph
# ---------------------------------------------------------------------------
def art_spec_kit():
    bg, ink, mut, line_c, acc = "#0D1117", "#E6EDF3", "#8B949E", "#262D36", "#3FB950"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#FFFFFF", 0.035))
    b.append(pill(88, 140, 212, 42, "#161B22", "#30363D", "METHODOLOGY · GITHUB", color="#A5B4C4", size=14, sw=1.5))
    b.append(T(84, 288, "Spec Kit", 128, ink, 900, SANS, ls=-5.5))
    # GitHub mark hint: octocat-like abstract circle silhouette? Use simple branch icon + pill
    b.append(pill(88, 322, 168, 44, "#161B22", "#30363D", "● GitHub", color="#E6EDF3", size=16, sw=1.5))
    b.append(T(88, 438, "把「想法」变成可执行的规格。", 29, "#C9D1D9", 500, CJK))
    b.append(T(88, 482, "先写清楚，再让 Agent 动手。", 29, "#C9D1D9", 500, CJK))
    b.append(L(88, 534, 500, 534, line_c, 1.5))
    phases = [("01", "SPECIFY", "定义要解决的问题"), ("02", "PLAN", "拆出技术方案"), ("03", "TASKS", "切成可验证任务"), ("04", "IMPLEMENT", "逐步执行与验收")]
    for i, (num, en, cn) in enumerate(phases):
        y = 586 + i * 60
        b.append(T(88, y, num, 19, acc if i == 0 else "#6E7681", 800, MONO))
        b.append(T(140, y, en, 21, ink, 800, SANS, ls=0.8))
        b.append(T(336, y, cn, 21, "#9DA7B3", 500, CJK))

    # spec document panel
    dx, dy, dw, dh = 650, 150, 560, 670
    b.append(R(dx + 12, dy + 16, dw, dh, fill="#000", rx=20, opacity=0.4))
    b.append(R(dx, dy, dw, dh, fill="#161B22", stroke="#30363D", sw=2.4, rx=20))
    b.append(R(dx, dy, dw, 66, fill="#1C232D", rx=20) + R(dx, dy + 40, dw, 26, fill="#1C232D"))
    b.append(T(dx + 28, dy + 42, "specs / 001-ai-atlas /", 19, "#C9D1D9", 600, MONO))
    b.append(pill(dx + dw - 122, dy + 18, 94, 32, "#23332A", "#2E5A3A", "SPEC.MD", color=acc, size=12, weight=700, sw=1.2))
    rows = [("✓", "SPECIFY", "User scenarios, constraints & success criteria", "done"), ("✓", "PLAN", "Architecture, data model and delivery slices", "done"), ("●", "TASKS", "Ordered, independently verifiable work items", "active"), ("○", "IMPLEMENT", "Execute tasks with review gates", "todo")]
    for i, (mark, title, desc, state) in enumerate(rows):
        y = dy + 104 + i * 136
        col = acc if state != "todo" else "#6E7681"
        if state == "active":
            b.append(R(dx + 18, y - 6, dw - 36, 112, fill="#1F2A24", stroke="#2E5A3A", sw=1.5, rx=14))
        b.append(C(dx + 52, y + 34, 16, fill=col if state != "active" else "#238636", stroke="none"))
        b.append(T(dx + 52, y + 40, mark, 17, "#0D1117", 900, SANS, anchor="middle"))
        b.append(T(dx + 86, y + 28, f"{i+1:02d}  {title}", 25, ink, 800, SANS, ls=0.4))
        b.append(T(dx + 86, y + 62, desc, 17, "#8B949E", 500, SANS))
        b.append(L(dx + 86, y + 86, dx + dw - 44, y + 86, "#30363D", 1.2))
        b.append(R(dx + 86, y + 80, (dw - 150) * [0.95, 0.88, 0.52, 0.08][i], 7, fill=col, rx=3.5, opacity=0.9))

    # branch graph right
    gx = 1270
    b.append(L(gx, 236, gx, 770, "#30363D", 7, extra='stroke-linecap="round"'))
    for i, y in enumerate([270, 420, 570, 720]):
        b.append(C(gx, y, 14, fill="#0D1117", stroke=acc if i < 2 else "#58A6FF", sw=5))
    b.append(P(f"M{gx} 420 C {gx+70} 420 {gx+70} 500 {gx} 500", stroke="#58A6FF", sw=5, opacity=0.9))
    b.append(C(gx, 500, 12, fill="#58A6FF"))
    b.append(P(f"M{gx} 570 C {gx-70} 570 {gx-70} 650 {gx} 650", stroke=acc, sw=5, opacity=0.9))
    b.append(C(gx, 650, 12, fill=acc))
    b.append(pill(gx - 54, 796, 108, 36, "#132A1C", "#2E5A3A", "READY ✓", color=acc, size=13, weight=700, sw=1.2))
    b.append(T(gx, 210, "SPEC → CODE", 14, "#8B949E", 700, MONO, anchor="middle", ls=2.2))
    return frame(18, "METHODOLOGY / SPEC-DRIVEN", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 19 OpenSpec — big brackets framing spec cards
# ---------------------------------------------------------------------------
def art_openspec():
    bg, ink, mut, line_c, acc = "#F2EEE5", INK, "#6F6758", "#D6CDBC", "#FF5B2E"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 32, 1.6, "#3A3325", 0.13))
    # giant brackets
    b.append(T(818, 580, "{", 640, INK, 300, SERIF))
    b.append(T(1392, 580, "}", 640, INK, 300, SERIF))
    # stacked spec cards inside
    cards = [(1040, 256, 250, "#FFFFFF", INK, 0.35, False), (1006, 360, 276, "#FFFFFF", INK, 0.6, False), (962, 470, 328, "#FF5B2E", CREAM, 1, True)]
    for x, y, w, fill, fg, op, main in cards:
        h = 184 if main else 140
        c = []
        c.append(R(8, 10, w, h, fill=INK, rx=16, opacity=0.14 if main else 0.08))
        c.append(R(0, 0, w, h, fill=fill, stroke=INK, sw=3 if main else 2.2, rx=16, opacity=op if not main else 1))
        if main:
            c.append(T(26, 42, "CHANGE PROPOSAL", 15, "#5E1A07", 800, MONO, ls=2.2))
            c.append(T(26, 84, "add-dark-mode", 31, CREAM, 800, SANS, ls=-0.8))
            c.append(L(26, 102, w - 26, 102, CREAM, 1.6, 0.45))
            for i, t_ in enumerate(["Why", "What changes", "Impact"]):
                yy = 130 + i * 0  # horizontal checklist
            for i in range(3):
                c.append(R(26 + i * 98, 122, 86, 34, fill="none", stroke=CREAM, sw=1.8, rx=17))
                c.append(T(26 + i * 98 + 43, 145, ["WHY", "WHAT", "IMPACT"][i], 12, CREAM, 700, MONO, anchor="middle", ls=1.4))
        else:
            c.append(R(24, 26, 96, 22, fill="#D9D2C4", rx=11) + R(24, 64, w - 100, 10, fill="#C9C1B1", rx=5) + R(24, 86, w - 140, 10, fill="#C9C1B1", rx=5))
            c.append(C(w - 36, 38, 10, fill="none", stroke=INK, sw=2.5, opacity=0.5))
        b.append(G("".join(c), f"translate({x} {y}) rotate({-3 if main else 3})"))
    # annotation arrows
    b.append(P("M870 250 C 940 210 1000 212 1040 232", stroke=acc, sw=3, extra='stroke-dasharray="6 8" stroke-linecap="round"'))
    b.append(T(860, 244, "AGREE", 15, "#A43B17", 800, MONO, ls=2))
    b.append(P("M878 748 C 930 790 984 792 1028 766", stroke=INK, sw=3, extra='stroke-dasharray="6 8" stroke-linecap="round"'))
    b.append(T(860, 760, "ARCHIVE", 15, "#5E574A", 800, MONO, ls=2, anchor="end"))

    # left copy
    b.append(pill(88, 140, 232, 42, "#E6DFD2", "none", "METHODOLOGY · OPEN SOURCE", color="#5C5446", size=14))
    b.append(T(80, 330, "Open", 146, ink, 900, SANS, ls=-6))
    b.append(T(80, 468, "Spec", 146, "none", 900, SANS, ls=-6, extra=f'stroke="{acc}" stroke-width="3.8"'))
    b.append(T(88, 564, "先把变更讲明白，再写第一行代码。", 29, "#4D4639", 500, CJK))
    b.append(T(88, 608, "轻量、开放、可协作的规格工作流。", 25, "#756D5E", 500, CJK))
    b.append(L(88, 654, 730, 654, "#CFC5B3", 1.6))
    for i, (en, cn) in enumerate([("PROPOSE", "提案"), ("DISCUSS", "讨论"), ("ARCHIVE", "归档")]):
        x = 88 + i * 214
        b.append(T(x, 704, f"0{i+1}", 17, acc, 800, MONO))
        b.append(T(x, 740, en, 22, ink, 800, SANS, ls=0.6))
        b.append(T(x, 770, cn, 19, "#6F6758", 500, CJK))
    return frame(19, "METHODOLOGY / SPEC WORKFLOW", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 20 BMAD Method — four agent roles around an agile loop
# ---------------------------------------------------------------------------
def art_bmad_method():
    bg, ink, mut, line_c, acc = "#0F1220", "#F2F0FF", "#8F93B2", "#242A44", "#8B5CF6"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.06))
    cx, cy, Rr = 1030, 500, 248
    b.append(C(cx, cy, Rr, fill="none", stroke="#343B5C", sw=3, extra='stroke-dasharray="4 10"'))
    b.append(C(cx, cy, Rr - 52, fill="none", stroke=acc, sw=2, opacity=0.3))
    # arrows along loop
    for i in range(4):
        a0 = math.radians(-90 + i * 90 + 34)
        a1 = math.radians(-90 + i * 90 + 56)
        x1, y1 = cx + Rr * math.cos(a0), cy + Rr * math.sin(a0)
        x2, y2 = cx + Rr * math.cos(a1), cy + Rr * math.sin(a1)
        b.append(P(f"M{x1:.1f} {y1:.1f} A{Rr} {Rr} 0 0 1 {x2:.1f} {y2:.1f}", stroke="#C4B5FD", sw=5, extra='stroke-linecap="round"'))
        # arrow head approximated at end
        ang = a1 + math.pi / 2
        hx, hy = x2 + 24 * math.cos(ang), y2 + 24 * math.sin(ang)
        lx, ly = hx + 22 * math.cos(ang + 2.5), hy + 22 * math.sin(ang + 2.5)
        rx_, ry_ = hx + 22 * math.cos(ang - 2.5), hy + 22 * math.sin(ang - 2.5)
        b.append(P(f"M{hx:.1f} {hy:.1f} L{lx:.1f} {ly:.1f} M{hx:.1f} {hy:.1f} L{rx_:.1f} {ry_:.1f}", stroke="#C4B5FD", sw=5, extra='stroke-linecap="round"'))

    # center BHAG
    b.append(C(cx, cy, 128, fill="#151A2E", stroke="#343B5C", sw=2.5))
    b.append(T(cx, cy - 8, "BMAD", 57, "#FFFFFF", 900, SANS, anchor="middle", ls=-2))
    b.append(T(cx, cy + 30, "AGILE · AGENT · LOOP", 13, "#A6A9C8", 700, MONO, anchor="middle", ls=2.2))
    b.append(asterisk(cx, cy - 100, 20, acc, 8, 4))

    # four role nodes
    roles = [(-90, "ANALYST", "分析师", "#F5B942", "A"), (0, "PM", "产品经理", "#FF6B6B", "P"), (90, "ARCHITECT", "架构师", "#4ADE80", "R"), (180, "DEV / QA", "开发与测试", "#60A5FA", "D")]
    for deg, en, cn, col, glyph in roles:
        a = math.radians(deg)
        x, y = cx + Rr * math.cos(a), cy + Rr * math.sin(a)
        b.append(C(x, y, 86, fill=bg, stroke=col, sw=4))
        b.append(C(x, y, 60, fill=col))
        # face glyph
        b.append(T(x, y + 16, glyph, 46, "#0F1220", 900, SANS, anchor="middle"))
        # label plate
        if deg == -90:
            b.append(T(x, y - 102, en, 18, col, 800, MONO, anchor="middle", ls=1.8) + T(x, y - 76, cn, 19, "#C9CBE4", 500, CJK, anchor="middle"))
        elif deg == 90:
            b.append(T(x, y + 122, en, 18, col, 800, MONO, anchor="middle", ls=1.8) + T(x, y + 148, cn, 19, "#C9CBE4", 500, CJK, anchor="middle"))
        elif deg == 0:
            b.append(T(x + 100, y + 2, en, 18, col, 800, MONO, ls=1.8) + T(x + 100, y + 28, cn, 19, "#C9CBE4", 500, CJK))
        else:
            b.append(T(x - 100, y + 2, en, 18, col, 800, MONO, ls=1.8, anchor="end") + T(x - 100, y + 28, cn, 19, "#C9CBE4", 500, CJK, anchor="end"))

    # left copy
    b.append(pill(88, 140, 248, 42, "#171C33", "#313959", "METHODOLOGY · AGILE AGENTS", color="#A7ACD0", size=14, sw=1.5))
    b.append(T(84, 332, "BMAD", 150, ink, 900, SANS, ls=-6))
    b.append(T(88, 438, "Method", 100, "none", 900, SANS, ls=-4, extra=f'stroke="{acc}" stroke-width="3.2"'))
    b.append(T(88, 536, "四个角色，一圈协作。", 31, "#C6C8E0", 500, CJK))
    b.append(T(88, 580, "把分析师、产品、架构与开发，", 26, "#9B9FBE", 500, CJK))
    b.append(T(88, 616, "编进同一套智能体工作流。", 26, "#9B9FBE", 500, CJK))
    b.append(L(88, 662, 500, 662, line_c, 1.5))
    b.append(T(88, 708, "AGILE AI-DRIVEN DEVELOPMENT", 15, "#F5B942", 700, MONO, ls=2.2))
    return frame(20, "METHODOLOGY / AGILE AGENTS", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 21 gstack — layered lowercase g's + compounding growth
# ---------------------------------------------------------------------------
def art_gstack():
    bg, ink, mut, line_c, acc = "#07130F", "#EEF8F1", "#7D9A8C", "#1A3128", "#B8F04A"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.4, "#FFFFFF", 0.06))
    # concentric arcs
    for r, op in [(330, 0.25), (404, 0.14), (478, 0.08)]:
        b.append(P(f"M{1260-r} 760 A{r} {r} 0 0 1 {1260+r} 760", stroke=acc, sw=1.6, opacity=op))
    # three giant g glyphs stacked
    b.append(T(822, 610, "g", 560, "#2A4D3E", 900, SANS, ls=-14, opacity=0.55))
    b.append(T(884, 570, "g", 560, acc, 900, SANS, ls=-14))
    b.append(T(946, 530, "g", 560, "none", 900, SANS, ls=-14, extra=f'stroke="{ink}" stroke-width="4"'))
    # dots under g
    b.append(C(1030, 686, 28, fill=ink) + C(1130, 700, 20, fill=acc))
    # growth steps / arrow
    pts = [(730, 800), (850, 724), (970, 760), (1090, 660), (1210, 690), (1370, 560)]
    b.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#F1E8D2" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y in pts:
        b.append(C(x, y, 11, fill=bg, stroke="#F1E8D2", sw=4))
    b.append(P("M1370 560 l30 -10 l-12 30", stroke="#F1E8D2", sw=5, extra='stroke-linecap="round" stroke-linejoin="round"'))
    b.append(T(1376, 534, "COMPOUND", 16, acc, 800, MONO, anchor="end", ls=2.4))

    # left copy
    b.append(pill(88, 140, 228, 42, "#10241D", "#28463A", "METHODOLOGY · LAYERED", color="#9DB9AC", size=14, sw=1.5))
    b.append(T(84, 340, "gstack", 150, ink, 900, SANS, ls=-6))
    b.append(T(88, 444, "技能像复利，一层叠一层。", 31, "#C3D7CD", 500, CJK))
    b.append(T(88, 488, "每一次调用，都站在上一次之上。", 26, "#8CA79A", 500, CJK))
    b.append(L(88, 536, 512, 536, line_c, 1.5))
    steps = [("g1", "LEARN", "把判断写下来"), ("g2", "APPLY", "在任务里用起来"), ("g3", "STACK", "组合成工作流")]
    for i, (g, en, cn) in enumerate(steps):
        y = 594 + i * 76
        b.append(C(108, y - 8, 21, fill="none", stroke=acc, sw=2))
        b.append(T(108, y - 1, str(i + 1), 18, acc, 800, MONO, anchor="middle"))
        b.append(T(148, y - 12, en, 18, "#EEF8F1", 800, MONO, ls=1.8))
        b.append(T(148, y + 14, cn, 20, "#9DB9AC", 500, CJK))
    b.append(T(88, 834, "PUT THE SKILLS IN THE STACK.", 14, "#6F8C7F", 700, MONO, ls=2.4))
    return frame(21, "METHODOLOGY / COMPOUNDING SKILLS", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 22 UI/UX Pro Max — design canvas, swatches and giant cursor
# ---------------------------------------------------------------------------
def art_uiux_pro_max():
    bg, ink, mut, line_c, acc = "#F0EEE8", INK, "#6D6A62", "#D4D0C6", "#2646E8"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 40, "#1A1A1A", 0.04))
    # canvas window
    wx, wy, ww, wh = 600, 176, 820, 590
    b.append(R(wx + 16, wy + 20, ww, wh, fill=INK, rx=22, opacity=0.15))
    b.append(window(wx, wy, ww, wh, fill="#FBFAF7", stroke=INK, bar="#EEEAE1", rx=22, sw=3))
    b.append(pill(wx + ww - 190, wy + 13, 164, 26, "#FFFFFF", "#D8D3C8", "ui-ux-pro-max.design", color="#5D5A53", size=11, weight=600, sw=1.2))
    # canvas content: left hero block + right cards
    b.append(R(wx + 34, wy + 78, 430, 300, fill=acc, rx=16))
    b.append(T(wx + 62, wy + 138, "DESIGN WITH", 18, "#B9C6FF", 800, MONO, ls=2.4))
    b.append(T(wx + 60, wy + 206, "Clarity", 60, "#FFFFFF", 900, SANS, ls=-2.4))
    b.append(T(wx + 60, wy + 270, "first.", 60, "#FFFFFF", 900, SANS, ls=-2.4))
    b.append(R(wx + 62, wy + 304, 154, 44, fill="#FFFFFF", rx=22))
    b.append(T(wx + 139, wy + 332, "START →", 15, INK, 800, MONO, anchor="middle", ls=1.2))
    # right side stacked UI cards
    b.append(R(wx + 486, wy + 78, 300, 140, fill="#F1EEE7", stroke=INK, sw=2, rx=14))
    b.append(C(wx + 530, wy + 122, 26, fill="#FF8A5B") + C(wx + 572, wy + 122, 26, fill="#F2C14E") + C(wx + 614, wy + 122, 26, fill="#2BB673"))
    b.append(T(wx + 508, wy + 182, "Aa", 45, INK, 800, SANS, ls=-2) + T(wx + 594, wy + 182, "Aa", 30, "#66625A", 400, SANS))
    b.append(R(wx + 486, wy + 234, 300, 144, fill="#FFFFFF", stroke=INK, sw=2, rx=14))
    for i in range(4):
        b.append(C(wx + 520, wy + 270 + i * 24, 7, fill=acc if i == 0 else "#D6D2C8"))
        b.append(R(wx + 540, wy + 265 + i * 24, 190 - i * 24, 10, fill="#D6D2C8", rx=5))
    # bottom row inside window
    b.append(R(wx + 34, wy + 396, 752, 158, fill="#17181D", rx=16))
    b.append(T(wx + 62, wy + 438, "DESIGN SYSTEM", 15, "#A7A9B5", 700, MONO, ls=2.2))
    for i, (col, lab) in enumerate([("#2646E8", "PRIMARY"), ("#FF8A5B", "ACCENT"), ("#F2C14E", "WARN"), ("#2BB673", "OK"), ("#F5F3EE", "SURFACE")]):
        x = wx + 62 + i * 136
        b.append(R(x, wy + 460, 108, 50, fill=col, rx=10))
        b.append(T(x, wy + 532, lab, 11, "#9FA2AE", 700, MONO, ls=1.4))
    # color swatch strip left of canvas
    for i, col in enumerate(["#2646E8", "#FF8A5B", "#F2C14E", "#2BB673", "#17181D"]):
        b.append(R(528, 206 + i * 86, 46, 70, fill=col, stroke=INK, sw=2.2, rx=10))
    # giant cursor arrow clicking button
    cur = "M0 0 L0 112 L28 86 L50 132 L74 120 L52 76 L90 72 Z"
    b.append(G(P(cur, fill="#FFFFFF", stroke=INK, sw=5, extra='stroke-linejoin="round"') + R(14, 14, 8, 56, fill=acc, rx=4), f"translate({wx+168} {wy+334}) rotate(-8)"))
    # click rings
    b.append(C(wx + 180, wy + 350, 30, fill="none", stroke="#FFFFFF", sw=3, opacity=0.7) + C(wx + 180, wy + 350, 48, fill="none", stroke="#FFFFFF", sw=2, opacity=0.35))
    # annotations
    b.append(L(wx - 28, wy + 78, wx - 28, wy + 378, "#A29D92", 2) + L(wx - 38, wy + 78, wx - 18, wy + 78, "#A29D92", 2) + L(wx - 38, wy + 378, wx - 18, wy + 378, "#A29D92", 2))
    b.append(G(T(0, 0, "300 PX", 12, "#7A766C", 700, MONO, ls=1.4), f"translate({wx - 44} {wy + 238}) rotate(-90)"))
    b.append(G(pill(-74, -20, 148, 40, "#F2C14E", INK if False else INK, "8PT GRID", color=INK, size=13, weight=800, sw=2), f"translate(1430 800) rotate(5)"))

    # left copy
    b.append(pill(88, 140, 238, 42, "#E5E1D7", "none", "DESIGN & FRONTEND", color="#57544C", size=14))
    b.append(T(80, 330, "UI/UX", 142, ink, 900, SANS, ls=-6))
    b.append(T(80, 468, "Pro Max", 124, "none", 900, SANS, ls=-5.5, extra=f'stroke="{acc}" stroke-width="3.6"'))
    b.append(T(88, 560, "把设计判断，变成 Agent 的默认动作。", 28, "#49463F", 500, CJK))
    b.append(T(88, 604, "版式、配色、交互与可访问性，一次到位。", 24, "#756F65", 500, CJK))
    b.append(L(88, 648, 520, 648, "#C9C4B9", 1.6))
    b.append(T(88, 700, "01  DESIGN SYSTEM", 16, "#4B4840", 700, MONO, ls=1.8))
    b.append(T(88, 734, "02  INTERACTION", 16, "#4B4840", 700, MONO, ls=1.8))
    b.append(T(88, 768, "03  ACCESSIBILITY", 16, "#4B4840", 700, MONO, ls=1.8))
    b.append(star4(500, 760, 26, "#FF8A5B"))
    return frame(22, "DESIGN & FRONTEND / DESIGN INTELLIGENCE", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 23 Impeccable — constructed diamond / star with measurement guides
# ---------------------------------------------------------------------------
def art_impeccable():
    bg, ink, mut, line_c, acc = "#090A0E", "#F4F6FA", "#7E8492", "#20232D", "#DDE7FF"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 40, "#FFFFFF", 0.035))
    cx, cy = 1090, 496
    # construction guides
    b.append(L(cx - 420, cy, cx + 420, cy, "#FFFFFF", 1.2, 0.22))
    b.append(L(cx, cy - 360, cx, cy + 360, "#FFFFFF", 1.2, 0.22))
    b.append(L(cx - 330, cy - 330, cx + 330, cy + 330, "#FFFFFF", 1.2, 0.14, extra='stroke-dasharray="2 8"'))
    b.append(L(cx + 330, cy - 330, cx - 330, cy + 330, "#FFFFFF", 1.2, 0.14, extra='stroke-dasharray="2 8"'))
    for r, op in [(344, 0.42), (262, 0.25), (180, 0.5)]:
        b.append(C(cx, cy, r, fill="none", stroke="#FFFFFF", sw=1.5, opacity=op))
    # tick marks around outer circle
    ticks = []
    for i in range(48):
        a = math.radians(i * 7.5)
        r1 = 344
        r2 = 356 if i % 4 else 366
        ticks.append(f'<line x1="{cx + r1*math.cos(a):.1f}" y1="{cy + r1*math.sin(a):.1f}" x2="{cx + r2*math.cos(a):.1f}" y2="{cy + r2*math.sin(a):.1f}"/>')
    b.append(f'<g stroke="#FFFFFF" stroke-width="1.4" opacity=".55">' + "".join(ticks) + "</g>")
    # faceted four-point star / diamond built from polygons
    top = (cx, cy - 264)
    right = (cx + 264, cy)
    bottom = (cx, cy + 264)
    left = (cx - 264, cy)
    # 8-point star: outer cardinal tips + diagonal inner points
    diag = 118
    outer = [top, right, bottom, left]
    # draw 8 triangle "gem" facets with alternating shades
    center = (cx, cy)
    pts = []
    for i in range(8):
        a = math.radians(-90 + i * 45)
        r = 264 if i % 2 == 0 else 158
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    fills = ["#F4F6FA", "#9BA8C4", "#E2E9F7", "#7B88A6", "#F4F6FA", "#9BA8C4", "#E2E9F7", "#7B88A6"]
    star_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    b.append(f'<polygon points="{star_pts}" fill="#12151D" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>')
    for i in range(8):
        p1 = pts[i]
        p2 = pts[(i + 1) % 8]
        mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        b.append(f'<polygon points="{center[0]},{center[1]} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{fills[i]}" opacity="{0.92 if i % 2 == 0 else 0.5}" stroke="#0B0C10" stroke-width="1.5"/>')
    # inner facet lines
    b.append(C(cx, cy, 78, fill="#0B0C10", stroke=ink, sw=2))
    b.append(star4(cx, cy, 24, ink))
    # small construction nodes
    for px, py in [top, right, bottom, left, (cx + 158 * 0.707, cy - 158 * 0.707), (cx - 158 * 0.707, cy + 158 * 0.707)]:
        b.append(C(px, py, 5.5, fill=bg, stroke="#FFFFFF", sw=2))
    # dimension labels
    b.append(T(cx + 12, cy - 276, "R 264.00", 13, "#8B91A0", 600, MONO))
    b.append(G(T(0, 0, "45.00°", 13, "#8B91A0", 600, MONO), f"translate({cx + 250} {cy - 212}) rotate(38)"))
    b.append(T(cx - 360, cy + 378, "FIG. 01 — PRECISION", 13, "#6F7583", 600, MONO, ls=1.8))
    # crosshairs
    for dx, dy in [(0, -344), (344, 0), (0, 344), (-344, 0)]:
        b.append(C(cx + dx, cy + dy, 3, fill=acc))

    # left copy
    b.append(pill(88, 140, 214, 42, "#11141B", "#272B36", "DESIGN & FRONTEND", color="#9CA3B3", size=14, sw=1.5))
    b.append(T(82, 342, "Impeccable", 108, ink, 300, SANS, ls=-4.5))
    b.append(T(88, 426, "细节不是装饰，是判断力。", 34, "#D7DCE8", 500, CJK))
    b.append(T(88, 476, "让对齐、节奏与比例，成为看得见的秩序。", 25, "#8E95A6", 500, CJK))
    b.append(L(88, 532, 560, 532, line_c, 1.5))
    specs = [("GRID", "8 PT"), ("TYPE", "1.25×"), ("MOTION", "220 MS"), ("CONTRAST", "AA+")]
    for i, (k, v) in enumerate(specs):
        x = 88 + (i % 2) * 240
        y = 592 + (i // 2) * 86
        b.append(T(x, y, k, 14, "#7E8492", 700, MONO, ls=2.2))
        b.append(T(x, y + 36, v, 31, "#F4F6FA", 600, MONO, ls=-0.8))
    b.append(T(88, 824, "LESS, BUT BETTER.", 18, "#DDE7FF", 700, SANS, ls=4))
    return frame(23, "DESIGN & FRONTEND / PRECISION CRAFT", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 24 Taste Skill — fan of swatches and a calligraphic brush stroke
# ---------------------------------------------------------------------------
def art_taste_skill():
    bg, ink, mut, line_c, acc = "#EDE4D5", "#1B1712", "#776C5C", "#D2C5B1", "#E5603A"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 34, 1.5, "#3B2E1E", 0.13))
    # big brush sweep
    b.append(P("M760 760 C 880 560 1060 420 1290 330 C 1390 292 1470 300 1500 356 C 1420 372 1330 414 1240 488 C 1100 606 990 736 920 806 C 852 858 760 832 760 760 Z", fill="#E5603A", stroke="none"))
    b.append(P("M796 780 C 930 600 1110 470 1320 394 C 1220 502 1060 660 940 814 C 880 842 808 830 796 780 Z", fill="#1B1712", stroke="none", opacity=0.9))
    # swatch fan
    cx, cy = 1130, 540
    swatches = [("#6B7A3A", -58, "OLIVE"), ("#F2C14E", -29, "BUTTER"), ("#2338C9", 0, "COBALT"), ("#E5603A", 29, "CORAL"), ("#1B1712", 58, "INK")]
    for col, ang, lab in swatches:
        card = []
        card.append(R(-62, -190, 124, 380, fill=col, stroke=INK, sw=3, rx=16))
        card.append(R(-62, 128, 124, 62, fill="#F7F1E5", stroke=INK, sw=3, rx=12))
        card.append(T(0, 166, lab, 13, INK, 800, MONO, anchor="middle", ls=1.6))
        card.append(C(0, -162, 8, fill=bg, stroke=INK, sw=2.5))
        b.append(G("".join(card), f"translate({cx} {cy}) rotate({ang}) translate(0 -18)"))
    b.append(C(cx, cy + 162, 15, fill=bg, stroke=INK, sw=4))
    b.append(C(cx, cy + 162, 5, fill=INK))

    # color codes strip bottom
    for i, (col, code, name) in enumerate([("#6B7A3A", "#6B7A3A", "MOSS"), ("#F2C14E", "#F2C14E", "BUTTER"), ("#2338C9", "#2338C9", "COBALT"), ("#E5603A", "#E5603A", "TERRA"), ("#1B1712", "#1B1712", "SUM I")]):
        x = 88 + i * 150
        b.append(C(x + 14, 836, 11, fill=col, stroke=INK, sw=2))
        b.append(T(x + 34, 832, name, 13, INK, 800, MONO, ls=1.2))
        b.append(T(x + 34, 852, code, 12, mut, 500, MONO))

    # left copy
    b.append(pill(88, 140, 196, 42, "#E2D7C5", "none", "DESIGN & FRONTEND", color="#5B4E3E", size=14))
    b.append(T(84, 320, "Taste", 186, ink, 800, SERIF, ls=-7))
    b.append(T(88, 420, "is a skill.", 96, "none", 800, SERIF, ls=-4, extra=f'stroke="{acc}" stroke-width="2.8"'))
    b.append(T(88, 500, "审美不是玄学，是可以练出来的判断。", 28, "#51463A", 500, CJK))
    b.append(T(88, 542, "先学会看，再学会删。", 26, "#7A6E5F", 500, CJK))
    b.append(P("M88 600 C 170 576 260 590 346 584 C 410 580 452 594 512 574", stroke=INK, sw=5, extra='stroke-linecap="round"'))
    b.append(T(88, 658, "TASTE SKILL / 配色 · 留白 · 节奏", 16, "#6A5E4E", 700, CJK, ls=1.4))
    b.append(star4(500, 760, 30, "#F2C14E") + star4(630, 814, 16, "#2338C9"))
    return frame(24, "DESIGN & FRONTEND / ART DIRECTION", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 25 Emil Kowalski Skills — easing curve, spring and cursor
# ---------------------------------------------------------------------------
def art_emil_skills():
    bg, ink, mut, line_c, acc = "#0B0C10", "#F4F5F7", "#838894", "#22252E", "#FF5A1F"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 40, "#FFFFFF", 0.035))
    # graph frame
    gx, gy, gw, gh = 700, 170, 780, 520
    b.append(R(gx, gy, gw, gh, fill="#101218", stroke="#2A2E3A", sw=2, rx=22))
    # graph grid
    for i in range(1, 8):
        b.append(L(gx + i * gw / 8, gy + 24, gx + i * gw / 8, gy + gh - 24, "#FFFFFF", 1, 0.06))
    for j in range(1, 5):
        b.append(L(gx + 24, gy + j * gh / 5, gx + gw - 24, gy + j * gh / 5, "#FFFFFF", 1, 0.06))
    # axes
    x0, y0 = gx + 70, gy + gh - 66
    x1, y1 = gx + gw - 70, gy + 66
    b.append(L(x0, y0, x1, y0, "#FFFFFF", 2, 0.3) + L(x0, y0, x0, y1, "#FFFFFF", 2, 0.3))
    # bezier curve
    c1 = (gx + 300, y1 + 20)
    c2 = (gx + 340, y1 + 165)
    p0 = (x0, y0)
    p3 = (x1, y1)
    b.append(P(f"M{p0[0]} {p0[1]} C {c1[0]} {c1[1]} {c2[0]} {c2[1]} {p3[0]} {p3[1]}", stroke=acc, sw=8, extra='stroke-linecap="round"'))
    # handle lines and points
    b.append(L(p0[0], p0[1], c1[0], c1[1], "#FFFFFF", 2.5, 0.7) + L(p3[0], p3[1], c2[0], c2[1], "#FFFFFF", 2.5, 0.7))
    b.append(C(c1[0], c1[1], 12, fill=bg, stroke="#FFFFFF", sw=4) + C(c2[0], c2[1], 12, fill=bg, stroke="#FFFFFF", sw=4))
    b.append(C(p0[0], p0[1], 10, fill=acc) + C(p3[0], p3[1], 10, fill=acc))
    # sampled easing dots
    # cubic points
    for t in [0.12, 0.26, 0.42, 0.58, 0.72, 0.84, 0.93]:
        mt = 1 - t
        bx = mt**3 * p0[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p3[0]
        by = mt**3 * p0[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p3[1]
        b.append(C(bx, by, 6, fill="#FFFFFF", opacity=0.85))
    b.append(T(gx + 54, gy + 66, "cubic-bezier(0.22, 1, 0.36, 1)", 16, "#A4A9B5", 600, MONO))
    b.append(pill(gx + gw - 158, gy + 36, 128, 36, "#22140D", "#5B2B13", "220 MS", color=acc, size=15, weight=700, sw=1.4))
    # floating cursor circle demonstrating motion
    b.append(G(C(0, 0, 24, fill="#FFFFFF") + P("M0 0 L0 28 L8 21 L13 32 L18 29 L13 19 L23 18 Z", fill=INK, stroke="#FFFFFF", sw=2, extra='stroke-linejoin="round"'), f"translate({gx+gw-96} {gy+68}) rotate(8)"))

    # spring coil bottom-right
    coil = []
    for i in range(7):
        x = gx + 96 + i * 56
        coil.append(f'<ellipse cx="{x}" cy="790" rx="14" ry="34" fill="none" stroke="#FFFFFF" stroke-width="3.5" opacity="{0.35 + i*0.07}"/>')
    b.append("".join(coil))
    b.append(C(gx + 96 + 7 * 56, 790, 16, fill=acc))
    b.append(T(gx + 96, 850, "SPRING(1, 180, 12)", 14, "#7F8490", 700, MONO, ls=1.6))
    b.append(T(gx + gw - 24, 850, "MOTION THAT FEELS RIGHT", 14, "#7F8490", 700, MONO, anchor="end", ls=1.8))

    # left copy
    b.append(pill(88, 140, 240, 42, "#14161C", "#2B2F3A", "DESIGN & FRONTEND · MOTION", color="#A0A5B1", size=14, sw=1.5))
    b.append(T(84, 330, "Emil", 142, ink, 900, SANS, ls=-6))
    b.append(T(84, 456, "Kowalski", 112, ink, 700, SANS, ls=-5))
    b.append(T(84, 582, "Skills", 124, "none", 900, SANS, ls=-5, extra=f'stroke="{acc}" stroke-width="3.4"'))
    b.append(T(88, 666, "让每一次交互，都恰到好处。", 30, "#C2C6D0", 500, CJK))
    b.append(T(88, 710, "动效不是装饰，是空间与因果的语言。", 24, "#8B909C", 500, CJK))
    b.append(L(88, 750, 512, 750, line_c, 1.5))
    b.append(T(88, 794, "EASING · SPRING · INTERACTION", 14, "#FF5A1F", 700, MONO, ls=2))
    return frame(25, "DESIGN & FRONTEND / MOTION CRAFT", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 26 HyperFrames — receding frames & timecode
# ---------------------------------------------------------------------------
def art_hyperframes():
    bg, ink, mut, line_c, acc = "#07070C", "#F5F6FA", "#858A9B", "#20222E", "#FF3D8B"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.3, "#FFFFFF", 0.06))
    # glow blobs
    b.append(f'<defs><radialGradient id="hg1" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{acc}" stop-opacity=".3"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient><radialGradient id="hg2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#5B7CFF" stop-opacity=".3"/><stop offset="1" stop-color="#5B7CFF" stop-opacity="0"/></radialGradient></defs>')
    b.append(C(930, 300, 360, fill="url(#hg1)") + C(1350, 700, 360, fill="url(#hg2)"))
    # receding frames
    cx, cy = 1090, 484
    sizes = [(560, 340, -7, "#12142A", "#5B7CFF", 2.4, 0.28), (480, 292, -3, "#1B1740", "#FF8A3D", 2.6, 0.6), (392, 240, 2, "#241444", "#FF3D8B", 3, 0.95)]
    for i, (w, h, rot, fill, stroke, sw, op) in enumerate(sizes):
        c = [R(-w / 2, -h / 2, w, h, fill=fill, stroke=stroke, sw=sw, rx=26, opacity=op)]
        if i == 2:
            # scene inside top frame: mini sunset & wave
            c.append(C(110, -42, 46, fill="#FFD166"))
            c.append(P(f"M{-w/2+10} {h/2-40} C -80 20, 10 60, 80 10 S 160 0, {w/2-10} 34 V {h/2-10} H {-w/2+10} Z", fill="#0B0C26"))
            c.append(P(f"M{-w/2+10} {h/2-14} C -60 60, 40 96, 110 56 S 170 44, {w/2-10} 70 V {h/2-10} H {-w/2+10} Z", fill="#07070C"))
            c.append(T(-w / 2 + 26, -h / 2 + 40, "04 · RENDER", 14, "#FFFFFF", 700, MONO, ls=2))
            c.append(C(w / 2 - 36, h / 2 - 36, 22, fill="#FFFFFF", opacity=0.95) + P(f"M{w/2-42} {h/2-48} l18 12 l-18 12 Z", fill="#07070C", stroke="none"))
        b.append(G("".join(c), f"translate({cx} {cy}) rotate({rot}) translate(-26 -8)" if i < 2 else f"translate({cx} {cy}) rotate({rot})"))
    # small sparkle on frames
    b.append(star4(cx + 318, cy - 172, 26, "#FFD166") + star4(cx - 336, cy + 160, 18, "#3EE0C4") + star4(cx + 250, cy + 196, 14, "#FFFFFF"))

    # timecode and transport
    b.append(T(1478, 162, "00:04:12:08", 27, ink, 700, MONO, anchor="end", ls=1.4))
    b.append(T(1478, 190, "TIMECODE · 24 FPS", 13, "#8A8FA1", 600, MONO, anchor="end", ls=2.2))
    # waveform strip bottom
    random.seed(26)
    bx = 700
    for i in range(45):
        h = 8 + abs(math.sin(i * 0.55) * 36) + random.random() * 16
        b.append(R(bx + i * 15, 812 - h / 2, 7, h, fill=acc if 16 < i < 28 else "#FFFFFF", rx=3.5, opacity=0.9 if 16 < i < 28 else 0.35))
    b.append(L(700, 774, 1420, 774, "#FFFFFF", 1.2, 0.14))
    b.append(L(1052, 766, 1052, 858, "#FFFFFF", 2.4, 0.85))

    # left copy
    b.append(pill(88, 140, 222, 42, "#15161F", "#2C2F3E", "DESIGN & FRONTEND · VIDEO", color="#A3A8B8", size=14, sw=1.5))
    b.append(T(82, 330, "Hyper", 148, ink, 900, SANS, ls=-6))
    b.append(T(82, 468, "Frames", 148, "none", 900, SANS, ls=-6, extra=f'stroke="{acc}" stroke-width="3.6"'))
    b.append(T(88, 562, "把每一帧，当成一个可组合的组件。", 29, "#C6C9D6", 500, CJK))
    b.append(T(88, 606, "用代码驱动画面、节奏与转场。", 25, "#8E93A4", 500, CJK))
    b.append(L(88, 650, 560, 650, line_c, 1.6))
    b.append(T(88, 700, "COMPOSE → PREVIEW → RENDER", 15, "#FF8A3D", 700, MONO, ls=2))
    b.append(pill(88, 738, 198, 44, "#FF3D8B", label="PLAY REEL ▶", color="#1D0712", size=15, weight=800))
    b.append(T(88, 834, "FRAME-BY-FRAME, CODE-FIRST.", 14, "#707588", 700, MONO, ls=2.2))
    return frame(26, "DESIGN & FRONTEND / MOTION FRAMES", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 27 Agent Skills 规范 — folder tree + SKILL.md hex badge
# ---------------------------------------------------------------------------
def art_agent_skills_spec():
    bg, ink, mut, line_c, acc = "#0B1322", "#F0F6FF", "#8393B3", "#1F2E47", "#38BDF8"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 40, "#7FB8FF", 0.05))
    b.append(dot_grid(88, 100, 1424, 800, 32, 1.4, "#FFFFFF", 0.06))
    # hex badge top-right
    hx, hy, hr = 1264, 286, 118
    pts = " ".join(f"{hx + hr*math.cos(math.radians(60*i-30)):.1f},{hy + hr*math.sin(math.radians(60*i-30)):.1f}" for i in range(6))
    b.append(f'<polygon points="{pts}" fill="{acc}" stroke="#E0F4FF" stroke-width="4" stroke-linejoin="round"/>')
    b.append(C(hx, hy, 78, fill="#0B1322", opacity=0.92))
    b.append(T(hx, hy - 4, "SKILL", 34, "#FFFFFF", 900, SANS, anchor="middle", ls=-0.5))
    b.append(T(hx, hy + 30, ".MD", 30, "#38BDF8", 800, MONO, anchor="middle"))
    b.append(T(hx, hy + 160, "ONE FOLDER. ONE CONTRACT.", 13, "#7E93B5", 700, MONO, anchor="middle", ls=2))

    # folder tree panel
    fx, fy, fw, fh = 760, 404, 690, 398
    b.append(R(fx + 12, fy + 16, fw, fh, fill="#000", rx=20, opacity=0.4))
    b.append(window(fx, fy, fw, fh, fill="#0F1A2E", stroke="#2B3E5F", bar="#15233C", rx=20))
    b.append(T(fx + 100, fy + 30, "my-skill/ — file tree", 16, "#9DB4D8", 600, MONO))
    # root
    b.append(T(fx + 34, fy + 102, "▾", 19, acc, 700, MONO) + T(fx + 62, fy + 102, "my-skill/", 25, "#FFFFFF", 700, MONO))
    tree = [("SKILL.md", "required · name + description", acc, True), ("scripts/", "deterministic helpers", "#F5B942", False), ("references/", "docs loaded on demand", "#A78BFA", False), ("assets/", "templates & static files", "#4ADE80", False)]
    for i, (name, note, col, req) in enumerate(tree):
        y = fy + 148 + i * 56
        if req:
            b.append(R(fx + 24, y - 32, fw - 48, 46, fill="#122B3E", stroke="#1D4B66", sw=1.4, rx=10))
        b.append(L(fx + 46, y - 34, fx + 46, y + 10, "#31476B", 2) + L(fx + 46, y - 12, fx + 66, y - 12, "#31476B", 2))
        b.append(R(fx + 72, y - 25, 22, 26, fill=col, rx=5, opacity=0.9))
        b.append(T(fx + 108, y - 4, name, 23, "#FFFFFF" if req else "#C6D5EB", 700, MONO))
        b.append(T(fx + fw - 36, y - 4, note, 15, "#8098BC", 500, MONO, anchor="end"))
    # annotated rules around
    rules = [("01", "NAME + DESCRIPTION"), ("02", "PROGRESSIVE DISCLOSURE"), ("03", "TOOL-AGNOSTIC"), ("04", "COMPOSABLE")]
    for i, (n, r) in enumerate(rules):
        x = 760 if i % 2 == 0 else 1080
        y = 838 if i < 2 else 868
    # left copy
    b.append(pill(88, 140, 242, 42, "#111F36", "#263D61", "PROMPTS & SPEC · OPEN STANDARD", color="#9DB4D8", size=14, sw=1.5))
    b.append(T(80, 330, "Agent", 134, ink, 900, SANS, ls=-5.5))
    b.append(T(80, 462, "Skills", 134, "none", 900, SANS, ls=-5.5, extra=f'stroke="{acc}" stroke-width="3.4"'))
    b.append(T(88, 560, "一个文件夹，就是一项能力。", 31, "#C6D5EB", 500, CJK))
    b.append(T(88, 604, "用最朴素的 Markdown，定义智能体能做什么。", 23, "#8297B8", 500, CJK))
    b.append(L(88, 650, 640, 650, line_c, 1.5))
    for i, (en, cn) in enumerate([("NAME", "名字与描述"), ("STEPS", "可执行步骤"), ("RESOURCES", "按需加载的资源")]):
        y = 700 + i * 44
        b.append(T(88, y, f"0{i+1}", 16, acc, 800, MONO))
        b.append(T(132, y, en, 17, "#DCE8FA", 800, MONO, ls=1.8))
        b.append(T(290, y, cn, 21, "#8FA6C8", 500, CJK))
    b.append(T(88, 852, "AGENTSKILLS.IO", 15, "#38BDF8", 700, MONO, ls=3))
    return frame(27, "PROMPTS & SPEC / OPEN STANDARD", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 28 Claude Agent Skills 文档 — open book + clay asterisk
# ---------------------------------------------------------------------------
def art_claude_skills_docs():
    bg, ink, mut, line_c, acc = "#E9E0D3", "#1B1815", "#7A6E61", "#D1C2B0", "#D97757"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 89, "#3A2B1E", 0.05))
    # giant asterisk bookmark
    ax, ay = 1100, 262
    b.append(C(ax, ay, 104, fill="#F7EFE4", stroke=INK, sw=2.6))
    b.append(asterisk(ax, ay, 62, acc, 20, 8, rotate=math.radians(0)))
    b.append(C(ax, ay, 15, fill="#F7EFE4"))
    # open book
    bx, by = 760, 388
    # left page
    b.append(P(f"M{bx+24} {by+36} Q{bx+210} {by+6} {bx+386} {by+48} V {by+416} Q{bx+210} {by+376} {bx+24} {by+404} Z", fill="#FBF7EF", stroke=INK, sw=3.2))
    b.append(P(f"M{bx+386} {by+48} Q{bx+562} {by+6} {bx+748} {by+36} V {by+404} Q{bx+562} {by+376} {bx+386} {by+416} Z", fill="#F4EDE2", stroke=INK, sw=3.2))
    b.append(L(bx + 386, by + 48, bx + 386, by + 416, INK, 3))
    # book cover peeking
    b.append(P(f"M{bx+2} {by+48} L{bx+22} {by+36} L{bx+22} {by+412} L{bx+2} {by+426} Z", fill=acc, stroke=INK, sw=2.4))
    b.append(P(f"M{bx+770} {by+48} L{bx+750} {by+36} L{bx+750} {by+412} L{bx+770} {by+426} Z", fill=acc, stroke=INK, sw=2.4))
    # left page content: table of contents
    b.append(T(bx + 62, by + 96, "CONTENTS", 15, "#8E8172", 700, MONO, ls=2.4))
    toc = [("01", "What are Skills?"), ("02", "How Skills work"), ("03", "Create a SKILL.md"), ("04", "Ship & share"), ("05", "Best practices")]
    for i, (n, t_) in enumerate(toc):
        y = by + 146 + i * 46
        if i == 0:
            b.append(R(bx + 48, y - 26, 310, 36, fill=acc, rx=8, opacity=0.24))
        b.append(T(bx + 62, y, n, 15, "#A34D31", 800, MONO))
        b.append(T(bx + 98, y, t_, 20, "#2B2620", 600, SANS))
    b.append(C(bx + 88, by + 374, 12, fill="none", stroke=INK, sw=2.4))
    b.append(P(f"M{bx+82} {by+374} l5 5 l9 -10", stroke=INK, sw=2.5, extra='stroke-linecap="round" stroke-linejoin="round"'))
    # right page content: doc page with code
    b.append(T(bx + 424, by + 96, "SKILL.md", 28, INK, 800, SANS, ls=-0.6))
    b.append(L(bx + 424, by + 112, bx + 700, by + 112, "#CFC1AF", 1.6))
    b.append(T(bx + 424, by + 146, "A skill is a folder with instructions", 19, "#4C4339", 500, SANS))
    doc_lines = [0.9, 0.82, 0.66]
    for i, f in enumerate(doc_lines):
        b.append(R(bx + 424, by + 164 + i * 16, 286 * f, 7, fill="#BDB09E", rx=3.5))
    b.append(R(bx + 424, by + 220, 274, 132, fill="#1B1815", rx=12))
    code = [("---", "#8E8172"), ("name: pdf-tools", "#F2C14E"), ("description: ...", "#F2C14E"), ("---", "#8E8172"), ("# Instructions", "#9BD4FF"), ("1. Read the file", "#F7EFE4")]
    for i, (t_, col) in enumerate(code):
        b.append(T(bx + 444, by + 250 + i * 19, t_, 15, col, 600, MONO))
    b.append(R(bx + 424, by + 368, 220, 8, fill="#D4C7B5", rx=4))
    # little tab stickers on right edge
    for i, col in enumerate(["#F2C14E", "#6A8DFF", "#2BB673"]):
        b.append(R(bx + 752, by + 86 + i * 62, 34, 44, fill=col, stroke=INK, sw=2.4, rx=6))

    # left copy
    b.append(pill(88, 140, 268, 42, "#E0D2C1", "none", "PROMPTS & SPEC · OFFICIAL DOCS", color="#5D4A3B", size=14))
    b.append(T(84, 328, "Agent", 132, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 456, "Skills", 132, ink, 900, SANS, ls=-5.5))
    b.append(T(84, 584, "Docs", 132, "none", 900, SANS, ls=-5.5, extra=f'stroke="{acc}" stroke-width="3.4"'))
    b.append(T(88, 674, "把官方文档读薄，再动手写第一个技能。", 27, "#4E4135", 500, CJK))
    b.append(T(88, 716, "概念、结构、示例与最佳实践。", 24, "#78695B", 500, CJK))
    b.append(T(88, 812, "READ THE DOCS. WRITE THE SKILL.", 14, "#8E7F70", 700, MONO, ls=2))
    return frame(28, "PROMPTS & SPEC / OFFICIAL DOCUMENTATION", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 29 prompts.chat — overlapping chat bubbles and blinking prompt
# ---------------------------------------------------------------------------
def art_prompts_chat():
    bg, ink, mut, line_c, acc = "#0B1020", "#F3F6FF", "#8490AE", "#202A48", "#4F8BFF"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 30, 1.5, "#FFFFFF", 0.07))
    # glow
    b.append(f'<defs><radialGradient id="pg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{acc}" stop-opacity=".28"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient></defs>')
    b.append(C(1100, 470, 430, fill="url(#pg)"))
    # chat bubbles cluster
    # bubble back left dark
    b.append(G(R(0, 0, 320, 118, fill="#1A2340", stroke="#33456F", sw=2.4, rx=34) + P("M44 118 L44 156 L86 118 Z", fill="#1A2340", stroke="#33456F", sw=2.4) + T(34, 50, "Write a sharper hook", 23, "#DBE3F7", 600, SANS) + R(34, 72, 196, 9, fill="#516590", rx=4.5) + R(34, 90, 134, 9, fill="#3F527A", rx=4.5), "translate(704 174) rotate(-4)"))
    # bubble right pale
    b.append(G(R(0, 0, 370, 128, fill="#F7F2E7", stroke=INK, sw=2.6, rx=36) + P("M326 128 L326 170 L284 128 Z", fill="#F7F2E7", stroke=INK, sw=2.6) + T(34, 56, "Here are 3 sharper drafts:", 23, INK, 700, SANS) + R(34, 80, 250, 9, fill="#C9C1B3", rx=4.5) + R(34, 99, 190, 9, fill="#D9D2C6", rx=4.5) + C(312, 48, 18, fill="#F2C14E") + T(312, 54, "3", 18, INK, 800, SANS, anchor="middle"), "translate(1060 600) rotate(3)"))
    # giant main blue bubble
    gx, gy, gw, gh = 830, 310, 620, 220
    b.append(R(gx + 14, gy + 18, gw, gh, fill="#000", rx=42, opacity=0.4))
    b.append(R(gx, gy, gw, gh, fill=acc, stroke="#9FBBFF", sw=2.6, rx=42))
    b.append(P(f"M{gx+64} {gy+gh} L{gx+48} {gy+gh+62} L{gx+128} {gy+gh} Z", fill=acc, stroke="#9FBBFF", sw=2.6))
    b.append(R(gx + gw - 176, gy + 30, 142, 40, fill="#0B1020", rx=20, opacity=0.72))
    b.append(T(gx + gw - 105, gy + 56, "/prompt", 19, "#FFFFFF", 700, MONO, anchor="middle"))
    b.append(T(gx + 44, gy + 96, "Act as a senior editor.", 36, "#0B1020", 800, SANS, ls=-0.8))
    b.append(T(gx + 44, gy + 142, "Cut the filler. Keep the pulse.", 29, "#DFE9FF", 500, SANS))
    b.append(R(gx + 44, gy + 172, 196, 8, fill="#C9DAFF", rx=4) + R(gx + 254, gy + 172, 112, 8, fill="#C9DAFF", rx=4, opacity=0.6))
    # caret
    b.append(R(gx + 382, gy + 160, 5, 30, fill="#FFFFFF"))
    # reactions
    b.append(G(pill(-52, -22, 104, 44, "#151E38", "#35456D", "♥ 2.4K", color="#FF8FA8", size=15, weight=700, sw=1.4), f"translate({gx + 478} {gy + 306}) rotate(-4)"))
    b.append(G(pill(-48, -20, 96, 40, "#151E38", "#35456D", "☆ 812", color="#F2C14E", size=14, weight=700, sw=1.4), f"translate({gx + 36} {gy - 34}) rotate(5)"))
    b.append(star4(1488, 216, 22, "#5EEAD4") + star4(720, 700, 18, "#F2C14E") + star4(1470, 824, 14, acc))

    # left copy
    b.append(pill(88, 140, 236, 42, "#131C36", "#2A3A63", "PROMPTS & SPEC · COMMUNITY", color="#9EB0D8", size=14, sw=1.5))
    b.append(T(82, 326, "prompts", 142, ink, 900, SANS, ls=-6))
    b.append(T(82, 462, ".chat", 146, "none", 900, SANS, ls=-6, extra=f'stroke="{acc}" stroke-width="4"'))
    b.append(T(88, 560, "好提示词，值得被分享、收藏与改写。", 28, "#C7D2EA", 500, CJK))
    b.append(T(88, 604, "一个属于提示词创作者的开放社区。", 25, "#8695B6", 500, CJK))
    b.append(L(88, 650, 520, 650, line_c, 1.5))
    for i, (en, cn) in enumerate([("SHARE", "发布"), ("REMIX", "改写"), ("COLLECT", "收藏")]):
        x = 88 + i * 150
        b.append(T(x, 700, en, 17, "#5EEAD4", 800, MONO, ls=2.2))
        b.append(T(x, 732, cn, 22, "#D1DBF0", 600, CJK))
    b.append(T(88, 830, "PROMPTS.CHAT / OPEN LIBRARY", 14, "#7484A6", 700, MONO, ls=2))
    return frame(29, "PROMPTS & SPEC / PROMPT COMMUNITY", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 30 Prompt Engineering Guide — blueprint compass + prompt formula
# ---------------------------------------------------------------------------
def art_promptingguide():
    bg, ink, mut, line_c, acc = "#0E2545", "#F1F6FF", "#93ADD3", "#284B78", "#FFC857"
    b = []
    b.append(line_grid(88, 100, 1424, 800, 40, "#BFD9FF", 0.1))
    b.append(line_grid(88, 100, 1424, 800, 200, "#BFD9FF", 0.12, sw=1.2))
    # compass rose right
    cx, cy = 1100, 492
    for r, op, dash in [(310, 0.5, ""), (238, 0.35, 'stroke-dasharray="4 10"'), (164, 0.45, ""), (82, 0.3, "")]:
        b.append(C(cx, cy, r, fill="none", stroke="#DDEBFF", sw=1.6, opacity=op, extra=dash))
    # degree ticks
    ticks = []
    for i in range(36):
        a = math.radians(i * 10)
        r1 = 310
        r2 = 328 if i % 3 else 342
        ticks.append(f'<line x1="{cx + r1*math.cos(a):.1f}" y1="{cy + r1*math.sin(a):.1f}" x2="{cx + r2*math.cos(a):.1f}" y2="{cy + r2*math.sin(a):.1f}"/>')
    b.append(f'<g stroke="{acc}" stroke-width="2" opacity=".7">' + "".join(ticks) + "</g>")
    # 8-point compass star
    pts = []
    for i in range(16):
        a = math.radians(-90 + i * 22.5)
        r = 286 if i % 4 == 0 else 194 if i % 2 == 0 else 104
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    # use alternating light fill by drawing 4 long triangles & 4 short
    for i in range(4):
        a = math.radians(-90 + i * 90)
        a2 = a + math.radians(45)
        tip = (cx + 286 * math.cos(a), cy + 286 * math.sin(a))
        tip2 = (cx + 186 * math.cos(a2), cy + 186 * math.sin(a2))
        left = (cx + 62 * math.cos(a - math.radians(45)), cy + 62 * math.sin(a - math.radians(45)))
        right = (cx + 62 * math.cos(a + math.radians(45)), cy + 62 * math.sin(a + math.radians(45)))
        b.append(f'<polygon points="{cx},{cy} {left[0]:.1f},{left[1]:.1f} {tip[0]:.1f},{tip[1]:.1f}" fill="#F1F6FF" opacity=".94"/>')
        b.append(f'<polygon points="{cx},{cy} {tip[0]:.1f},{tip[1]:.1f} {right[0]:.1f},{right[1]:.1f}" fill="#7FA5E0" opacity=".85"/>')
        b.append(f'<polygon points="{cx},{cy} {right[0]:.1f},{right[1]:.1f} {tip2[0]:.1f},{tip2[1]:.1f}" fill="{acc}" opacity=".95"/>')
        b.append(f'<polygon points="{cx},{cy} {tip2[0]:.1f},{tip2[1]:.1f} {left[0]:.1f},{left[1]:.1f}" fill="#2D558C" opacity=".95"/>')
    b.append(C(cx, cy, 34, fill=bg, stroke="#F1F6FF", sw=3) + C(cx, cy, 10, fill=acc))
    # labels N E S W
    for lab, dx, dy in [("N", 0, -352), ("E", 352, 0), ("S", 0, 352), ("W", -352, 0)]:
        b.append(T(cx + dx, cy + dy + 7, lab, 21, acc if lab == "N" else "#A9C1E5", 800, MONO, anchor="middle"))
    # prompt formula chips around
    formula = [("ROLE", 760, 172), ("TASK", 1378, 250), ("CONTEXT", 1400, 690), ("FORMAT", 730, 760)]
    for lab, x, y in formula:
        b.append(G(pill(-84, -23, 168, 46, "#16335B", "#4D76AA", lab, color="#F1F6FF", size=15, weight=700, sw=1.6) + C(-68, 0, 4, fill=acc), f"translate({x} {y})"))
    b.append(P(f"M760 172 C 880 130 1010 150 1090 196", stroke=acc, sw=2.2, opacity=0.6, extra='stroke-dasharray="5 7"'))

    # left copy
    b.append(pill(88, 140, 248, 42, "#122C52", "#33598A", "PROMPTS & SPEC · FIELD GUIDE", color="#A9C1E5", size=14, sw=1.5))
    b.append(T(82, 300, "Prompt", 112, ink, 900, SANS, ls=-5))
    b.append(T(82, 406, "Engineering", 96, "none", 900, SANS, ls=-4.4, extra=f'stroke="{acc}" stroke-width="3"'))
    b.append(T(82, 506, "Guide", 112, ink, 900, SANS, ls=-5))
    b.append(T(88, 586, "从「碰运气」到「有方法」。", 32, "#D5E3F9", 500, CJK))
    b.append(T(88, 630, "拆解上下文、示例、推理与输出格式。", 25, "#93ADD3", 500, CJK))
    b.append(L(88, 674, 560, 674, line_c, 1.5))
    b.append(T(88, 720, "CONTEXT  →  EXAMPLES  →  FORMAT", 15, acc, 700, MONO, ls=2))
    b.append(T(88, 834, "LEARN THE PRINCIPLES, NOT THE HACKS.", 13, "#7E9BC3", 700, MONO, ls=2))
    return frame(30, "PROMPTS & SPEC / FIELD GUIDE", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# 31 Learn Prompting — staircase, paper plane, graduation cap
# ---------------------------------------------------------------------------
def art_learnprompting():
    bg, ink, mut, line_c, acc = "#F6F0E2", "#1B1A16", "#746D5F", "#D8CEBB", "#1F9D73"
    b = []
    b.append(dot_grid(88, 100, 1424, 800, 34, 1.5, "#3B3426", 0.12))
    # staircase blocks rising right
    steps = [(720, 770, 190, 100, "#F2B84B", "01", "BASICS"), (900, 668, 190, 202, "#E5603A", "02", "TECHNIQUES"), (1080, 566, 190, 304, "#2338C9", "03", "APPLICATIONS"), (1260, 464, 200, 406, "#1F9D73", "04", "AGENTS")]
    for x, y, w, h, col, n, lab in steps:
        b.append(R(x + 10, y + 12, w, h, fill=INK, rx=16, opacity=0.14))
        b.append(R(x, y, w, h, fill=col, stroke=INK, sw=3, rx=16))
        b.append(T(x + 22, y + 44, n, 22, "#FFFFFF", 800, MONO))
        b.append(T(x + w - 20, y + 48, lab, 12, "#FFFFFF", 800, MONO, anchor="end", ls=1.4))
        # little stair texture lines
        for k in range(3):
            b.append(R(x + 22, y + 70 + k * 18, 68 - k * 12, 7, fill="#FFFFFF", rx=3.5, opacity=0.32))
    # graduation cap on top step
    gx, gy = 1360, 414
    b.append(P(f"M{gx-96} {gy} L{gx} {gy-46} L{gx+96} {gy} L{gx} {gy+46} Z", fill=INK, stroke=INK, sw=3, extra='stroke-linejoin="round"'))
    b.append(P(f"M{gx-54} {gy+28} V{gy+72} Q{gx} {gy+104} {gx+54} {gy+72} V{gy+28} L{gx} {gy+54} Z", fill="#F2C14E", stroke=INK, sw=3))
    b.append(L(gx + 84, gy + 12, gx + 84, gy + 76, INK, 5, extra='stroke-linecap="round"'))
    b.append(C(gx + 84, gy + 86, 10, fill="#E5603A", stroke=INK, sw=2.5))
    # paper plane + dashed trail
    b.append(P("M612 304 L848 206 L792 372 L738 310 Z", fill="#FFFFFF", stroke=INK, sw=3.4, extra='stroke-linejoin="round"'))
    b.append(P("M612 304 L738 310 L792 372", fill="none", stroke=INK, sw=3, extra='stroke-linejoin="round"'))
    b.append(P("M612 304 L792 372", stroke=INK, sw=2.4))
    b.append(P("M520 384 C 566 352 604 332 646 320", stroke=INK, sw=3, opacity=0.45, extra='stroke-dasharray="8 10" stroke-linecap="round"'))
    # prompt card floating left
    b.append(G(R(-118, -72, 236, 144, fill="#FFFFFF", stroke=INK, sw=3, rx=18) + R(16, -48, 84, 26, fill=acc, rx=13) + T(58, -29, "PROMPT", 12, "#FFFFFF", 800, MONO, anchor="middle", ls=1.4) + R(-94, -8, 188, 9, fill="#CFC6B6", rx=4.5) + R(-94, 14, 146, 9, fill="#CFC6B6", rx=4.5) + R(-94, 36, 104, 9, fill="#CFC6B6", rx=4.5) + C(84, 40, 18, fill="#F2C14E", stroke=INK, sw=2.4), "translate(960 356) rotate(6)"))
    # sparkles
    b.append(star4(1180, 184, 26, "#E5603A") + star4(662, 626, 20, "#F2B84B") + star4(1462, 222, 18, "#2338C9") + star4(1010, 800, 16, "#1F9D73"))

    # left copy
    b.append(pill(88, 140, 242, 42, "#ECE4D3", "none", "PROMPTS & SPEC · LEARN BY DOING", color="#5C5444", size=14))
    b.append(T(80, 330, "Learn", 148, ink, 900, SANS, ls=-6))
    b.append(T(80, 470, "Prompting", 116, "none", 900, SANS, ls=-5, extra=f'stroke="{acc}" stroke-width="3.6"'))
    b.append(T(88, 566, "从第一句提示词，到真正会用的能力。", 28, "#494334", 500, CJK))
    b.append(T(88, 610, "一门可以逐级攀登的提示词课程。", 25, "#766E5D", 500, CJK))
    b.append(L(88, 652, 590, 652, "#CEC3B0", 1.6))
    b.append(T(88, 700, "FREE · HANDS-ON · SELF-PACED", 15, "#A85818", 700, MONO, ls=2.2))
    return frame(31, "PROMPTS & SPEC / LEARNING PATH", "".join(b), bg, mut, line_c, acc)


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
ARTISTS = {
    "skills-sh": art_skills_sh,
    "skillsmp": art_skillsmp,
    "clawhub": art_clawhub,
    "skillhub-cn": art_skillhub_cn,
    "skills-cn": art_skills_cn,
    "skillscatalog": art_skillscatalog,
    "agent-skills-md": art_agent_skills_md,
    "lobehub-skills": art_lobehub_skills,
    "hf-skills": art_hf_skills,
    "anthropic-skills": art_anthropic_skills,
    "openai-skills": art_openai_skills,
    "vercel-agent-skills": art_vercel_agent_skills,
    "remotion-skills": art_remotion_skills,
    "claude-plugins-official": art_claude_plugins,
    "mattpocock-skills": art_mattpocock,
    "pstack": art_pstack,
    "superpowers": art_superpowers,
    "spec-kit": art_spec_kit,
    "openspec": art_openspec,
    "bmad-method": art_bmad_method,
    "gstack": art_gstack,
    "ui-ux-pro-max": art_uiux_pro_max,
    "impeccable": art_impeccable,
    "taste-skill": art_taste_skill,
    "emil-skills": art_emil_skills,
    "hyperframes": art_hyperframes,
    "agentskills-io": art_agent_skills_spec,
    "claude-skills-docs": art_claude_skills_docs,
    "prompts-chat": art_prompts_chat,
    "promptingguide": art_promptingguide,
    "learnprompting": art_learnprompting,
}


def main():
    items = json.loads((ROOT / "data" / "items.json").read_text(encoding="utf-8"))["items"]
    skills = [i for i in items if i["cat"] == "skills"]
    slugs = [i["slug"] for i in skills]
    missing = [s for s in slugs if s not in ARTISTS]
    extra = [s for s in ARTISTS if s not in slugs]
    if missing or extra:
        raise SystemExit(f"artist mismatch missing={missing} extra={extra}")
    for idx, item in enumerate(skills, 1):
        svg = ARTISTS[item["slug"]]()
        (OUT / f"{item['slug']}.svg").write_text(svg, encoding="utf-8")
    print(f"wrote {len(skills)} skill plates to {OUT}")


if __name__ == "__main__":
    main()
