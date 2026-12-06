#!/usr/bin/env python3
"""Render terminal-style project showcase cards + intro/outro frames for the reel."""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "projects" / "cards"
FRAMES = ROOT / "projects" / "frames"

W, H = 1280, 720
BG = (13, 17, 23)
BG2 = (17, 23, 34)
FRAME = (48, 54, 61)
MUTED = (125, 133, 144)
TEXT = (201, 209, 217)
CYAN = (34, 211, 238)
GREEN = (57, 211, 83)
GOLD = (242, 204, 96)

PROJECTS = [
    ("Cafe Highway", "Cafe POS / ledger dashboard", "private", "cafe"),
    ("Maali Study Support", "Study support web app", "private", "study"),
    ("Yext Workflow Automation", "Fairplay Yext n8n workflows", "private", "n8n"),
    ("Maali Portfolio", "Client portfolio website", "public", "web"),
    ("Haris Portfolio 2.0", "Portfolio redesign", "private", "web"),
    ("Haris Portfolio 1.0", "Earlier portfolio build", "private", "web"),
    ("Profile README", "Terminal animated GitHub profile", "public", "cli"),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\CascadiaMono.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_window(draw: ImageDraw.ImageDraw, title: str) -> None:
    draw.rounded_rectangle((24, 24, W - 24, H - 24), radius=16, fill=BG2, outline=FRAME, width=2)
    draw.line((24, 78, W - 24, 78), fill=FRAME, width=1)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse((48 + i * 28, 42, 66 + i * 28, 60), fill=col)
    draw.text((W // 2, 51), title, fill=MUTED, font=font(22), anchor="mm")


def card(title: str, blurb: str, visibility: str, tag: str, index: int, total: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_window(draw, "prashant@github: ~ $ ./projects.sh")

    y = 140
    draw.text((72, y), f"[{index}/{total}]", fill=GOLD, font=font(28, bold=True))
    y += 56
    draw.text((72, y), title, fill=CYAN, font=font(48, bold=True))
    y += 72
    draw.text((72, y), blurb, fill=TEXT, font=font(32))
    y += 70
    badge = f"#{tag}  ·  {visibility}"
    draw.text((72, y), badge, fill=GREEN, font=font(26))

    prompt = "prashant@github:~$ "
    draw.text((72, H - 100), prompt, fill=MUTED, font=font(26))
    tw = draw.textlength(prompt, font=font(26))
    draw.rectangle((72 + tw, H - 118, 72 + tw + 16, H - 88), fill=TEXT)
    return img


def title_frame(heading: str, sub: str) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_window(draw, "prashant@github: ~ $ ./projects.sh")
    draw.text((W // 2, H // 2 - 30), heading, fill=CYAN, font=font(52, bold=True), anchor="mm")
    draw.text((W // 2, H // 2 + 40), sub, fill=TEXT, font=font(30), anchor="mm")
    return img


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)

    intro = title_frame("projects/", "7 builds · AI automation · full-stack")
    intro.save(FRAMES / "00-intro.png")
    intro.save(OUT / "intro.png")

    total = len(PROJECTS)
    for i, (title, blurb, visibility, tag) in enumerate(PROJECTS, start=1):
        im = card(title, blurb, visibility, tag, i, total)
        slug = title.lower().replace(" ", "-").replace(".", "")
        im.save(OUT / f"{i:02d}-{slug}.png")
        im.save(FRAMES / f"{i:02d}-{slug}.png")
        print("wrote", title)

    outro = title_frame("done.", "prashant@github:~$ _")
    outro.save(FRAMES / "99-outro.png")
    outro.save(OUT / "outro.png")
    print(f"cards -> {OUT}")
    print(f"frames -> {FRAMES}")


if __name__ == "__main__":
    main()
