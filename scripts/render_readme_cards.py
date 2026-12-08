#!/usr/bin/env python3
"""
Render animated SVG cards for the GitHub profile README.

Reads data/contributions.json → cards/*.svg
  hero, graph, activity, tile-automate, tile-build, tile-ship, repos

STATIC=1 freezes every card at its end state (for screenshots).

  python scripts/render_readme_cards.py
  STATIC=1 python scripts/render_readme_cards.py
"""
from __future__ import annotations

import datetime
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "cards")
STATIC = os.environ.get("STATIC", "").strip().lower() in ("1", "true", "yes")

BG, BG2, FRAME = "#0d1117", "#111722", "#30363d"
TEXT, MUTED, INK = "#e6edf3", "#7d8590", "#c9d1d9"
CYAN, GREEN, BLUE = "#22d3ee", "#39d353", "#58a6ff"
GRAPH = ["#161b22", "#0a3a44", "#0e6e7e", "#1494a8", CYAN]

SANS = "ui-sans-serif,system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# Stagger so the page reads top → bottom
T_HERO, T_GRAPH, T_ACTIVITY, T_TILES, T_REPOS = 0.0, 0.8, 1.6, 2.4, 3.4


def esc_text(s: object) -> str:
    return html.escape(str(s), quote=False)


def write(name: str, svg: str) -> None:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", path)


def css(block: str = "") -> str:
    """GitHub <img> SVG: avoid CSS transform on shapes/text — many clients
    paint those elements blank. Prefer no motion, or opacity-only accents.
    """
    if STATIC:
        return "*{animation:none!important}"
    # Keep cards fully painted; optional opacity pulse only.
    return (
        block
        + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )


def load_data() -> dict:
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def build_grid(days: list[dict]) -> list[list]:
    grid, col = [], []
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


def card_shell(w: int, h: int, label: str, style: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label, True)}">'
        f"<defs><style>{style}</style></defs>"
        f'<rect width="{w}" height="{h}" rx="14" fill="{BG}"/>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{FRAME}"/>'
        f"{body}</svg>"
    )


# ─── cards ───────────────────────────────────────────────────────────────────

def render_hero() -> str:
    # Text-only hero. Portrait stays prashant-ascii.svg in README.
    # No CSS transform on text — GitHub <img> often paints those blank.
    W, H = 860, 250
    style = css(
        "@keyframes pulse{from{opacity:.45}to{opacity:1}}"
        ".dot{animation:pulse 1.4s ease-in-out infinite alternate}"
    )
    body = f"""
<text x="40" y="48" fill="{MUTED}" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing=".16em">PRASHANT @ GITHUB</text>
<text x="40" y="112" fill="{TEXT}" font-family="{SANS}" font-size="48" font-weight="800" letter-spacing="-.035em">Prashant <tspan fill="{CYAN}">Tilwani</tspan></text>
<text x="40" y="152" fill="{INK}" font-family="{SANS}" font-size="17">AI Automation Expert &amp; Full-Stack Software Developer</text>
<text x="40" y="182" fill="{MUTED}" font-family="{SANS}" font-size="15">Building n8n pipelines, agents, and shipped web apps.</text>
<circle class="dot" cx="48" cy="218" r="4.5" fill="{GREEN}"/>
<text x="64" y="223" fill="{MUTED}" font-family="{SANS}" font-size="14">Full-stack automation · Autoanyio</text>
"""
    return card_shell(W, H, "Prashant Tilwani", style, body)


def render_graph(data: dict) -> str:
    grid = build_grid(data["days"])
    W, H = 860, 180
    CELL, GAP = 10, 3
    STEP = CELL + GAP
    art_w = len(grid) * STEP
    art_h = 7 * STEP
    # Center the grid inside a fixed 860 card
    PAD_L = max(40, int((W - art_w) / 2))
    PAD_T = 52
    style = css()
    parts = [
        f'<text x="40" y="30" fill="{MUTED}" font-family="{SANS}" font-size="12" font-weight="700" '
        f'letter-spacing=".14em">CONTRIBUTIONS</text>',
        f'<text x="{W-40}" y="30" fill="{CYAN}" font-family="{SANS}" font-size="13" text-anchor="end">'
        f'{data["total_contributions"]} in the last year</text>',
    ]
    for ri, lab in enumerate(["", "Mon", "", "Wed", "", "Fri", ""]):
        if not lab:
            continue
        parts.append(
            f'<text x="{PAD_L - 28}" y="{PAD_T + ri * STEP + CELL - 1}" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="9">{lab}</text>'
        )
    for ci, column in enumerate(grid):
        for ri, cell in enumerate(column):
            if cell is None:
                continue
            _d, _c, level = cell
            x = PAD_L + ci * STEP
            y = PAD_T + ri * STEP
            parts.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{GRAPH[level]}"/>'
            )
    # legend
    lx = W - 40 - 5 * (CELL + 3) - 70
    ly = H - 22
    parts.append(
        f'<text x="{lx}" y="{ly + CELL - 1}" fill="{MUTED}" font-family="{SANS}" font-size="10">Less</text>'
    )
    for i, c in enumerate(GRAPH):
        parts.append(
            f'<rect x="{lx + 32 + i * (CELL + 3)}" y="{ly}" width="{CELL}" height="{CELL}" rx="2" fill="{c}"/>'
        )
    parts.append(
        f'<text x="{lx + 32 + 5 * (CELL + 3) + 6}" y="{ly + CELL - 1}" fill="{MUTED}" '
        f'font-family="{SANS}" font-size="10">More</text>'
    )
    return card_shell(W, H, "Contribution graph", style, "\n".join(parts))


def render_activity(data: dict) -> str:
    months = data.get("monthly") or []
    totals = [int(m.get("total", 0)) for m in months]
    max_t = max(totals) if any(totals) else 1
    best_i = max(range(len(totals)), key=lambda i: totals[i]) if totals else 0
    streak = data.get("current_streak") or {}
    longest = data.get("longest_streak") or {}
    best = data.get("best_day") or {}

    W, H = 860, 210
    chart_x, chart_y, chart_w, chart_h = 40, 50, 500, 110
    n = max(1, len(months))
    gap = 7
    bar_w = (chart_w - gap * (n - 1)) / n
    style = css()
    parts = [
        f'<text x="40" y="30" fill="{MUTED}" font-family="{SANS}" font-size="12" font-weight="700" '
        f'letter-spacing=".14em">MONTHLY</text>',
        f'<line x1="{chart_x}" y1="{chart_y + chart_h}" x2="{chart_x + chart_w}" '
        f'y2="{chart_y + chart_h}" stroke="{FRAME}" stroke-width="1"/>',
    ]
    for i, m in enumerate(months):
        total = totals[i]
        h = 6 if max_t == 0 else max(6, (total / max_t) * chart_h)
        x = chart_x + i * (bar_w + gap)
        y = chart_y + chart_h - h
        fill = CYAN if i == best_i and total > 0 else "#21262d"
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" rx="3" fill="{fill}"/>'
        )
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")
        parts.append(
            f'<text x="{x + bar_w/2:.1f}" y="{chart_y + chart_h + 16}" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="9" text-anchor="middle">{label[0]}</text>'
        )
        if i == best_i and total > 0:
            parts.append(
                f'<text x="{x + bar_w/2:.1f}" y="{y - 8}" fill="{CYAN}" font-family="{SANS}" '
                f'font-size="13" font-weight="700" text-anchor="middle">{total}</text>'
            )

    stats = [
        ("Streak", f"{streak.get('length', 0)} day"),
        ("Longest", f"{longest.get('length', 0)} day"),
        ("Active days", str(data.get("active_days", 0))),
        ("Busiest", f"{best.get('count', 0)} · {fmt_date(best.get('date'))}"),
    ]
    sx = 580
    for i, (k, v) in enumerate(stats):
        yy = 56 + i * 36
        parts.append(
            f'<text x="{sx}" y="{yy}" fill="{MUTED}" font-family="{SANS}" font-size="12">{esc_text(k)}</text>'
            f'<text x="{sx}" y="{yy + 18}" fill="{TEXT}" font-family="{SANS}" font-size="16" '
            f'font-weight="700">{esc_text(v)}</text>'
        )
    return card_shell(W, H, "Monthly contributions", style, "\n".join(parts))


def render_tile(title: str, metric: str, blurb: str, accent: str, delay: float) -> str:
    W, H = 270, 150
    style = css()
    body = f"""
<g>
  <rect width="{W}" height="{H}" rx="14" fill="{BG2}"/>
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>
  <circle cx="{W-26}" cy="26" r="7" fill="{accent}"/>
  <text x="22" y="34" fill="{MUTED}" font-family="{SANS}" font-size="11" font-weight="700"
    letter-spacing=".16em">{esc_text(title.upper())}</text>
  <text x="22" y="78" fill="{TEXT}" font-family="{SANS}" font-size="34" font-weight="800"
    letter-spacing="-.03em">{esc_text(metric)}</text>
  <text x="22" y="108" fill="{MUTED}" font-family="{SANS}" font-size="13">{esc_text(blurb)}</text>
  <text x="22" y="132" fill="{accent}" font-family="{SANS}" font-size="13"
    font-weight="600">Explore →</text>
</g>
"""
    # outer shell already draws BG; tile fills itself — use transparent shell
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{html.escape(title, True)}">'
        f"<defs><style>{style}</style></defs>{body}</svg>"
    )


def render_repos() -> str:
    repos = [
        ("maali-portfolio-website", "public", "Client portfolio website"),
        ("yext-workflow-automation", "private", "Fairplay Yext n8n workflows"),
        ("cafe-highway", "private", "Cafe POS / ledger dashboard"),
        ("prashant-dev83", "public", "This profile README"),
    ]
    W, H = 860, 48 + len(repos) * 42 + 16
    style = css()
    parts = [
        f'<text x="40" y="30" fill="{MUTED}" font-family="{SANS}" font-size="12" font-weight="700" '
        f'letter-spacing=".14em">WHAT I\'M CODING</text>',
    ]
    for i, (name, vis, desc) in enumerate(repos):
        y = 58 + i * 42
        if i:
            parts.append(
                f'<line x1="40" y1="{y - 18}" x2="{W-40}" y2="{y - 18}" stroke="{FRAME}" stroke-width="1"/>'
            )
        parts.append(
            f'<g>'
            f'<text x="40" y="{y}" fill="{CYAN}" font-family="{MONO}" font-size="14">{esc_text(name)}</text>'
            f'<text x="400" y="{y}" fill="{MUTED}" font-family="{SANS}" font-size="13">{esc_text(desc)}</text>'
            f'<text x="{W-40}" y="{y}" fill="{MUTED}" font-family="{SANS}" font-size="12" '
            f'text-anchor="end">{esc_text(vis)}</text></g>'
        )
    return card_shell(W, H, "Featured repositories", style, "\n".join(parts))


def main() -> None:
    data = load_data()
    write("hero.svg", render_hero())
    write("graph.svg", render_graph(data))
    write("activity.svg", render_activity(data))
    write("tile-automate.svg", render_tile("Automate", "n8n", "Agents · workflows · ops", CYAN, T_TILES))
    write("tile-build.svg", render_tile("Build", "Web", "Portfolios · POS · apps", GREEN, T_TILES + 0.12))
    write("tile-ship.svg", render_tile("Ship", "Live", "Clients in production", BLUE, T_TILES + 0.24))
    write("repos.svg", render_repos())


if __name__ == "__main__":
    main()
