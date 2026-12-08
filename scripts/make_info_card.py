#!/usr/bin/env python3
"""
Render a neofetch-style info card as an animated SVG terminal panel: a
user@host header, key/value rows that fade in one after another, the classic
neofetch color blocks, and a prompt with a blinking cursor.

Static content -- edit INFO below and re-run locally; CI does not touch it.

    python scripts/make_info_card.py [output.svg]
"""
import html
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "info-card.svg")

PROMPT = "prashant@github"
INFO = [
    ("Name", "Prashant Tilwani"),
    ("Company", "Autoanyio"),
    ("Role", "AI Automation Expert & Full-Stack Software Developer"),
    ("Prev", "Custom Portfolio Websites & Cafe Operations Software"),
    ("Stack", "n8n, Cursor, Antigravity, Claude Code, ElevenLabs, Supabase, Airtable, Python, JS"),
    ("Highlights", "Built full cafe POS/ledger dashboard, AI voice & chat agents, "
                   "and automated business workflows"),
    ("GitHub", "github.com/prashant-dev83"),
]

# sized so that at README widths (ascii 370 / card 490) both panels are the same height
CANVAS_W = 620
CANVAS_H = 490
PAD = 26
TITLEBAR_H = 30
FONT_SIZE = 14
CHAR_W = FONT_SIZE * 0.6      # monospace advance
LINE_H = 22

BG = "#0d1117"
BG2 = "#111722"
FRAME = "#30363d"
MUTED = "#7d8590"
TEXT = "#c9d1d9"
KEY = "#39d353"
HEAD = "#22d3ee"
BLOCKS = ["#484f58", "#ff7b72", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#e6edf3"]

START = 0.4       # first line appears after the "command" is typed
STAGGER = 0.14
FADE = 0.45


def esc(s):
    return html.escape(s, quote=False)


def build_lines():
    """Return a list of (kind, payload) rows, one per visual line."""
    key_w = max(len(k) for k, _ in INFO) + 2           # "Highlights: "
    wrap_w = int((CANVAS_W - PAD * 2) / CHAR_W) - key_w
    rows = [("head", None), ("rule", None)]
    for key, value in INFO:
        for i, chunk in enumerate(textwrap.wrap(value, wrap_w)):
            rows.append(("kv", (key if i == 0 else "", chunk, key_w)))
    rows.append(("gap", None))
    rows.append(("blocks", None))
    rows.append(("gap", None))
    rows.append(("prompt", None))
    return rows


def render():
    rows = build_lines()
    css = (
        "@keyframes in { 0% { opacity: 0; transform: translateX(-6px); } "
        "100% { opacity: 1; transform: translateX(0); } } "
        f".l {{ opacity: 0; animation: in {FADE}s ease-out both; }} "
        "@keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } } "
        ".cur { animation: blink 1s step-end infinite; } "
        "@media (prefers-reduced-motion: reduce) { .l { opacity: 1; animation: none; } .cur { animation: none; } }"
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}" height="{CANVAS_H}" '
        f'viewBox="0 0 {CANVAS_W} {CANVAS_H}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">',
        f'<title>{PROMPT} neofetch</title>',
        f'<style>{css}</style>',
        '<defs><linearGradient id="ibg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs>',
        f'<rect width="{CANVAS_W}" height="{CANVAS_H}" rx="12" fill="url(#ibg)"/>',
        f'<rect x="0.5" y="0.5" width="{CANVAS_W-1}" height="{CANVAS_H-1}" rx="12" '
        f'fill="none" stroke="{FRAME}" stroke-width="1"/>',
        f'<line x1="0" y1="{TITLEBAR_H}" x2="{CANVAS_W}" y2="{TITLEBAR_H}" stroke="{FRAME}"/>',
    ]
    for i, dotcol in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        parts.append(f'<circle cx="{20 + i*16}" cy="{TITLEBAR_H/2}" r="5" fill="{dotcol}"/>')
    parts.append(f'<text x="{CANVAS_W/2}" y="{TITLEBAR_H/2 + 4}" fill="{MUTED}" font-size="12" '
                 f'text-anchor="middle">{PROMPT}: ~$ neofetch</text>')

    y = TITLEBAR_H + PAD + FONT_SIZE
    for i, (kind, payload) in enumerate(rows):
        delay = START + i * STAGGER
        attrs = f'class="l" style="animation-delay:{delay:.2f}s"'
        if kind == "head":
            user, host = PROMPT.split("@")
            parts.append(f'<text {attrs} x="{PAD}" y="{y}" font-size="{FONT_SIZE+2}" font-weight="700">'
                         f'<tspan fill="{HEAD}">{user}</tspan><tspan fill="{TEXT}">@</tspan>'
                         f'<tspan fill="{HEAD}">{host}</tspan></text>')
        elif kind == "rule":
            parts.append(f'<text {attrs} x="{PAD}" y="{y}" fill="{MUTED}" font-size="{FONT_SIZE}">'
                         f'{"-" * len(PROMPT)}</text>')
        elif kind == "kv":
            key, value, key_w = payload
            label = f"{key}:" if key else ""
            parts.append(f'<text {attrs} x="{PAD}" y="{y}" font-size="{FONT_SIZE}" xml:space="preserve">'
                         f'<tspan fill="{KEY}" font-weight="700">{esc(label.ljust(key_w))}</tspan>'
                         f'<tspan fill="{TEXT}">{esc(value)}</tspan></text>')
        elif kind == "blocks":
            parts.append(f'<g {attrs}>')
            for bi, col in enumerate(BLOCKS):
                parts.append(f'<rect x="{PAD + bi * 30}" y="{y - FONT_SIZE}" width="30" height="{FONT_SIZE + 4}" fill="{col}"/>')
            parts.append('</g>')
        elif kind == "prompt":
            cmd = f"{PROMPT}:~$ "
            parts.append(f'<g {attrs}><text x="{PAD}" y="{y}" fill="{MUTED}" font-size="{FONT_SIZE}">{cmd}</text>'
                         f'<rect class="cur" x="{PAD + len(cmd) * CHAR_W:.1f}" y="{y - FONT_SIZE + 2}" '
                         f'width="{CHAR_W:.1f}" height="{FONT_SIZE + 2}" fill="{TEXT}"/></g>')
        y += LINE_H

    if y - LINE_H + PAD > CANVAS_H:
        sys.exit(f"content overflows card: needs {y - LINE_H + PAD}px, have {CANVAS_H}px")
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    svg = render()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"wrote {OUT} ({len(svg)} bytes; {CANVAS_W} x {CANVAS_H})")
