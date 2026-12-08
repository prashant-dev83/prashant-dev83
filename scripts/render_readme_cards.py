#!/usr/bin/env python3
"""
Render animated SVG cards for the GitHub profile README.

Reads data/contributions.json and writes cards/*.svg:
  hero, graph, activity, tile-automate, tile-build, tile-ship, repos

STATIC=1 shows final frames (no entrance animation) for screenshots.

  python scripts/render_readme_cards.py
  STATIC=1 python scripts/render_readme_cards.py
"""
from __future__ import annotations

import datetime
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "cards")
ASCII = os.path.join(ROOT, "prashant-ascii.svg")
STATIC = os.environ.get("STATIC", "").strip() in ("1", "true", "yes")

# Prashant GitHub identity (not the AutoAny marketing site)
BG = "#0d1117"
BG2 = "#111722"
FRAME = "#30363d"
TEXT = "#e6edf3"
MUTED = "#7d8590"
CYAN = "#22d3ee"
GREEN = "#39d353"
INK = "#c9d1d9"

# Brand graph palette (cyan ramp instead of GitHub green)
GRAPH = ["#161b22", "#0a3a44", "#0e6e7e", "#1494a8", CYAN]

SANS = "ui-sans-serif, system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Stagger offsets so the README plays top → bottom
T_HERO = 0.0
T_GRAPH = 1.4
T_ACTIVITY = 2.6
T_TILES = 3.6
T_REPOS = 4.8


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def esc_text(s: str) -> str:
    return html.escape(str(s), quote=False)


def write(name: str, svg: str) -> None:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", path)


def motion_css(rules: str) -> str:
    if STATIC:
        return (
            "* { animation: none !important; } "
            ".in, .cell, .bar, .tile, .row, .line, .shine { opacity: 1 !important; transform: none !important; } "
        )
    return rules + (
        " @media (prefers-reduced-motion: reduce) { "
        "* { animation: none !important; } "
        ".in, .cell, .bar, .tile, .row, .line, .shine { opacity: 1 !important; transform: none !important; } }"
    )


def load_data() -> dict:
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def extract_ascii_rows(limit: int = 48) -> list[str]:
    """Pull printable ASCII portrait rows from the existing SVG."""
    if not os.path.isfile(ASCII):
        return ["(portrait missing)"]
    raw = open(ASCII, encoding="utf-8").read()
    rows = re.findall(
        r'<text xml:space="preserve"[^>]*>(.*?)</text>',
        raw,
    )
    # Drop empty / sparse rows at edges; keep middle character of portrait
    cleaned = []
    for r in rows:
        t = html.unescape(r)
        if t.strip():
            cleaned.append(t.rstrip())
    if len(cleaned) > limit:
        # center crop
        start = max(0, (len(cleaned) - limit) // 2)
        cleaned = cleaned[start : start + limit]
    return cleaned or ["Prashant"]


def build_grid(days: list[dict]) -> list[list]:
    grid = []
    col = []
    for d in days:
        date = datetime.date.fromisoformat(d["date"])
        weekday = (date.weekday() + 1) % 7
        while len(col) < weekday:
            col.append(None)
        col.append((d["date"], d["count"], max(0, min(4, int(d.get("level", 0))))))
        if len(col) == 7:
            grid.append(col)
            col = []
    if col:
        col.extend([None] * (7 - len(col)))
        grid.append(col)
    return grid


def fmt_date(iso: str | None) -> str:
    if not iso:
        return "—"
    d = datetime.date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}, {d.year}"


# ─── cards ───────────────────────────────────────────────────────────────────

def render_hero() -> str:
    rows = extract_ascii_rows(42)
    W, H = 860, 360
    left_w = 460
    css = motion_css(
        f"@keyframes rise {{ from {{ opacity:0; transform:translateY(14px); }} "
        f"to {{ opacity:1; transform:translateY(0); }} }} "
        f"@keyframes fade {{ from {{ opacity:0; }} to {{ opacity:1; }} }} "
        f".line {{ opacity:0; animation:rise .55s cubic-bezier(.2,.8,.2,1) both; }} "
        f".row {{ opacity:0; animation:fade .25s ease both; }} "
        f".dot {{ animation:fade 1.2s ease-in-out infinite alternate; }} "
        f"@keyframes sweep {{ from {{ transform:translateX(-120%); }} to {{ transform:translateX(220%); }} }} "
        f".shine {{ animation:sweep 3.2s ease-in-out {T_HERO + 2.2:.1f}s infinite; }}"
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Prashant Tilwani — AI Automation Expert and Full-Stack Software Developer">',
        f"<defs><style>{css}</style>",
        f'<linearGradient id="shineGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>',
        f'<clipPath id="nameClip"><rect x="28" y="88" width="400" height="70"/></clipPath>',
        "</defs>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>',
        # left copy
        f'<text class="line" style="animation-delay:{T_HERO:.2f}s" x="32" y="48" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="13" font-weight="600" letter-spacing="0.14em">PRASHANT @ GITHUB</text>',
        f'<text class="line" style="animation-delay:{T_HERO+0.15:.2f}s" x="32" y="118" fill="{TEXT}" '
        f'font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-0.03em">Prashant</text>',
        f'<g clip-path="url(#nameClip)">'
        f'<text class="line" style="animation-delay:{T_HERO+0.28:.2f}s" x="32" y="168" fill="{CYAN}" '
        f'font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-0.03em">Tilwani</text>'
        f'<rect class="shine" x="32" y="130" width="90" height="50" fill="url(#shineGrad)" opacity=".55"/>'
        f"</g>",
        f'<text class="line" style="animation-delay:{T_HERO+0.45:.2f}s" x="32" y="214" fill="{INK}" '
        f'font-family="{SANS}" font-size="16">'
        f"AI Automation Expert &amp; Full-Stack Software Developer</text>",
        f'<text class="line" style="animation-delay:{T_HERO+0.55:.2f}s" x="32" y="242" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="14">Building n8n pipelines, agents, and shipped web apps.</text>',
        f'<circle class="dot" cx="40" cy="286" r="4" fill="{GREEN}"/>',
        f'<text class="line" style="animation-delay:{T_HERO+0.7:.2f}s" x="54" y="291" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="13">Full-stack automation · Autoanyio</text>',
    ]
    # ascii portrait panel
    px, py = left_w + 20, 28
    pw, ph = W - px - 28, H - 56
    parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{BG2}" stroke="{FRAME}"/>')
    fs = 7.2
    lh = 7.6
    # scale rows to fit
    max_chars = max((len(r) for r in rows), default=1)
    usable_w = pw - 16
    # show every other row if needed
    step = 1 if len(rows) * lh < ph - 20 else 2
    shown = rows[::step][: int((ph - 24) / lh)]
    for i, row in enumerate(shown):
        delay = T_HERO + 0.35 + i * 0.018
        y = py + 18 + i * lh
        # trim to panel width ~ roughly
        clip = row[: max(20, int(max_chars * 0.55))]
        parts.append(
            f'<text class="row" style="animation-delay:{delay:.3f}s" xml:space="preserve" '
            f'x="{px + 8}" y="{y}" fill="{INK}" font-family="{MONO}" font-size="{fs}">'
            f"{esc_text(clip)}</text>"
        )
    parts.append("</svg>")
    return "\n".join(parts)


def render_graph(data: dict) -> str:
    grid = build_grid(data["days"])
    CELL, GAP = 11, 3
    STEP = CELL + GAP
    PAD_L, PAD_T, PAD_R, PAD_B = 36, 48, 20, 28
    n_cols = len(grid)
    art_w = n_cols * STEP
    art_h = 7 * STEP
    W = PAD_L + art_w + PAD_R
    H = PAD_T + art_h + PAD_B + 8
    css = motion_css(
        f"@keyframes pop {{ from {{ opacity:0; transform:translateY(-5px); }} "
        f"to {{ opacity:1; transform:translateY(0); }} }} "
        f".cell {{ opacity:0; animation:pop .35s cubic-bezier(.2,.8,.2,1) both; }} "
        f".in {{ opacity:0; animation:pop .5s ease both; }}"
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Contribution graph">',
        f"<defs><style>{css}</style></defs>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>',
        f'<text class="in" style="animation-delay:{T_GRAPH:.2f}s" x="20" y="28" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="13" font-weight="600" letter-spacing="0.12em">CONTRIBUTIONS</text>',
        f'<text class="in" style="animation-delay:{T_GRAPH+0.1:.2f}s" x="{W-20}" y="28" fill="{CYAN}" '
        f'font-family="{SANS}" font-size="13" text-anchor="end">{data["total_contributions"]} in the last year</text>',
    ]
    days = ["", "Mon", "", "Wed", "", "Fri", ""]
    for ri, lab in enumerate(days):
        if not lab:
            continue
        parts.append(
            f'<text x="8" y="{PAD_T + ri * STEP + CELL - 1}" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="9">{lab}</text>'
        )
    for ci, column in enumerate(grid):
        for ri, cell in enumerate(column):
            if cell is None:
                continue
            _date, _count, level = cell
            x = PAD_L + ci * STEP
            y = PAD_T + ri * STEP
            delay = T_GRAPH + 0.2 + ci * 0.012 + ri * 0.008
            parts.append(
                f'<rect class="cell" style="animation-delay:{delay:.3f}s" x="{x}" y="{y}" '
                f'width="{CELL}" height="{CELL}" rx="2" fill="{GRAPH[level]}"/>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def render_activity(data: dict) -> str:
    months = data.get("monthly") or []
    totals = [int(m.get("total", 0)) for m in months]
    max_t = max(totals) if totals else 1
    best_i = totals.index(max_t) if totals else 0
    streak = data.get("current_streak") or {}
    longest = data.get("longest_streak") or {}
    best = data.get("best_day") or {}
    W, H = 860, 220
    chart_x, chart_y = 28, 56
    chart_w, chart_h = 520, 120
    n = max(1, len(months))
    gap = 6
    bar_w = (chart_w - gap * (n - 1)) / n
    css = motion_css(
        f"@keyframes grow {{ from {{ transform:scaleY(0); }} to {{ transform:scaleY(1); }} }} "
        f"@keyframes rise {{ from {{ opacity:0; transform:translateY(10px); }} "
        f"to {{ opacity:1; transform:translateY(0); }} }} "
        f".bar {{ transform-box:fill-box; transform-origin:bottom; "
        f"transform:scaleY(0); animation:grow .55s cubic-bezier(.2,.8,.2,1) both; }} "
        f".in {{ opacity:0; animation:rise .45s ease both; }}"
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Monthly contributions and streak">',
        f"<defs><style>{css}</style></defs>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>',
        f'<text class="in" style="animation-delay:{T_ACTIVITY:.2f}s" x="28" y="32" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="13" font-weight="600" letter-spacing="0.12em">MONTHLY</text>',
    ]
    for i, m in enumerate(months):
        total = int(m.get("total", 0))
        h = 4 if max_t == 0 else max(4, (total / max_t) * chart_h)
        x = chart_x + i * (bar_w + gap)
        y = chart_y + chart_h - h
        fill = CYAN if i == best_i and total > 0 else "#21262d"
        delay = T_ACTIVITY + 0.15 + i * 0.05
        parts.append(
            f'<rect class="bar" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" '
            f'width="{bar_w:.1f}" height="{h:.1f}" rx="3" fill="{fill}"/>'
        )
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")[0]
        parts.append(
            f'<text x="{x + bar_w/2:.1f}" y="{chart_y + chart_h + 16}" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="10" text-anchor="middle">{label}</text>'
        )
        if i == best_i and total > 0:
            parts.append(
                f'<text class="in" style="animation-delay:{T_ACTIVITY + 0.9:.2f}s" '
                f'x="{x + bar_w/2:.1f}" y="{y - 8}" fill="{CYAN}" font-family="{SANS}" '
                f'font-size="12" font-weight="700" text-anchor="middle">{total}</text>'
            )
    # stats panel
    sx = 580
    stats = [
        ("Streak", f"{streak.get('length', 0)} day"),
        ("Longest", f"{longest.get('length', 0)} day"),
        ("Active days", str(data.get("active_days", 0))),
        ("Busiest", f"{best.get('count', 0)} on {fmt_date(best.get('date'))}"),
    ]
    for i, (k, v) in enumerate(stats):
        yy = 58 + i * 36
        parts.append(
            f'<text class="in" style="animation-delay:{T_ACTIVITY + 0.3 + i*0.08:.2f}s" '
            f'x="{sx}" y="{yy}" fill="{MUTED}" font-family="{SANS}" font-size="12">{esc_text(k)}</text>'
        )
        parts.append(
            f'<text class="in" style="animation-delay:{T_ACTIVITY + 0.35 + i*0.08:.2f}s" '
            f'x="{sx}" y="{yy + 18}" fill="{TEXT}" font-family="{SANS}" font-size="16" font-weight="700">'
            f"{esc_text(v)}</text>"
        )
    parts.append("</svg>")
    return "\n".join(parts)


def render_tile(kind: str, title: str, metric: str, blurb: str, accent: str, delay: float) -> str:
    W, H = 270, 160
    css = motion_css(
        f"@keyframes swing {{ 0% {{ opacity:0; transform:translateY(28px) rotate(-2deg); }} "
        f"70% {{ opacity:1; transform:translateY(-4px) rotate(.4deg); }} "
        f"100% {{ opacity:1; transform:translateY(0) rotate(0); }} }} "
        f"@keyframes pulse {{ 0% {{ opacity:.35; r:10; }} 100% {{ opacity:0; r:28; }} }} "
        f".tile {{ opacity:0; animation:swing .7s cubic-bezier(.2,.8,.2,1) both; animation-delay:{delay:.2f}s; }} "
        f".ring {{ animation:pulse 2.4s ease-out {delay+0.8:.2f}s infinite; }} "
        f"@keyframes nudge {{ 0%,100% {{ transform:translateX(0); }} 50% {{ transform:translateX(3px); }} }} "
        f".arrow {{ animation:nudge 1.6s ease-in-out {delay+1.2:.2f}s infinite; }}"
    )
    # count-up via SMIL sets for numeric metrics when possible
    count_nodes = ""
    if metric.isdigit():
        n = int(metric)
        steps = min(18, max(1, n))
        for i in range(steps + 1):
            val = int(round(n * i / steps))
            begin = delay + 0.35 + i * 0.04
            end = begin + 0.04 if i < steps else begin + 10
            op0, op1 = ("0", "1") if i == 0 else ("0", "1")
            count_nodes += (
                f'<text x="22" y="88" fill="{TEXT}" font-family="{SANS}" font-size="40" font-weight="800" '
                f'letter-spacing="-0.04em" opacity="0">{val}'
                f'<set attributeName="opacity" to="1" begin="{begin:.2f}s"/>'
                f'<set attributeName="opacity" to="0" begin="{end:.2f}s"/>'
                f"</text>"
            )
        # final frozen value
        count_nodes += (
            f'<text x="22" y="88" fill="{TEXT}" font-family="{SANS}" font-size="40" font-weight="800" '
            f'letter-spacing="-0.04em" opacity="0">{n}'
            f'<set attributeName="opacity" to="1" begin="{delay + 0.35 + steps * 0.04:.2f}s"/>'
            f"</text>"
        )
        metric_text = count_nodes
    else:
        metric_text = (
            f'<text class="tile" x="22" y="88" fill="{TEXT}" font-family="{SANS}" font-size="32" '
            f'font-weight="800" letter-spacing="-0.03em">{esc_text(metric)}</text>'
        )

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{esc(title)}">',
        f"<defs><style>{css}</style></defs>",
        f'<g class="tile">',
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG2}"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>',
        f'<circle cx="{W-28}" cy="28" r="10" fill="{accent}" opacity=".9"/>',
        f'<circle class="ring" cx="{W-28}" cy="28" fill="none" stroke="{accent}" stroke-width="2"/>',
        f'<text x="22" y="36" fill="{MUTED}" font-family="{SANS}" font-size="11" font-weight="700" '
        f'letter-spacing="0.16em">{esc_text(title.upper())}</text>',
        metric_text,
        f'<text x="22" y="118" fill="{MUTED}" font-family="{SANS}" font-size="13">{esc_text(blurb)}</text>',
        f'<text class="arrow" x="22" y="142" fill="{accent}" font-family="{SANS}" font-size="13" font-weight="600">'
        f"Explore →</text>",
        "</g></svg>",
    ])


def render_repos() -> str:
    repos = [
        ("maali-portfolio-website", "public", "Client portfolio website"),
        ("yext-workflow-automation", "private", "Fairplay Yext n8n workflows"),
        ("cafe-highway", "private", "Cafe POS / ledger dashboard"),
        ("prashant-dev83", "public", "This profile README"),
    ]
    W, H = 860, 52 + len(repos) * 44
    css = motion_css(
        f"@keyframes slide {{ from {{ opacity:0; transform:translateX(-10px); }} "
        f"to {{ opacity:1; transform:translateX(0); }} }} "
        f".row {{ opacity:0; animation:slide .4s ease both; }}"
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Featured repositories">',
        f"<defs><style>{css}</style></defs>",
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>',
        f'<text x="28" y="30" fill="{MUTED}" font-family="{SANS}" font-size="13" font-weight="600" '
        f'letter-spacing="0.12em">WHAT I\'M CODING</text>',
    ]
    for i, (name, vis, desc) in enumerate(repos):
        y = 52 + i * 44
        delay = T_REPOS + i * 0.1
        parts.append(
            f'<g class="row" style="animation-delay:{delay:.2f}s">'
            f'<text x="28" y="{y}" fill="{CYAN}" font-family="{MONO}" font-size="14">{esc_text(name)}</text>'
            f'<text x="420" y="{y}" fill="{MUTED}" font-family="{SANS}" font-size="13">{esc_text(desc)}</text>'
            f'<text x="{W-28}" y="{y}" fill="{MUTED}" font-family="{SANS}" font-size="12" text-anchor="end">'
            f"{esc_text(vis)}</text>"
            f"</g>"
        )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    data = load_data()
    write("hero.svg", render_hero())
    write("graph.svg", render_graph(data))
    write("activity.svg", render_activity(data))
    write(
        "tile-automate.svg",
        render_tile("automate", "Automate", "n8n", "Agents · workflows · ops", CYAN, T_TILES),
    )
    write(
        "tile-build.svg",
        render_tile("build", "Build", "Web", "Portfolios · POS · apps", GREEN, T_TILES + 0.15),
    )
    write(
        "tile-ship.svg",
        render_tile("ship", "Ship", "Live", "Clients in production", "#58a6ff", T_TILES + 0.3),
    )
    write("repos.svg", render_repos())


if __name__ == "__main__":
    main()
