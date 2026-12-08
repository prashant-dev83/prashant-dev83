#!/usr/bin/env python3
"""Freeze prashant-ascii.svg into cards/portrait.svg (no SMIL wipe)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "prashant-ascii.svg").read_text(encoding="utf-8")
out = re.sub(r"<animate\b[^>]*/>", "", raw)
out = re.sub(r"<animate\b[^>]*>.*?</animate>", "", out, flags=re.S)
out = re.sub(r"<set\b[^>]*/>", "", out)
out = re.sub(r'(<rect\b[^>]*\b)width="0"', r'\1width="800.0"', out)
out = re.sub(
    r'<rect y="[0-9.]+" width="[0-9.]+" height="[0-9.]+" fill="[^"]+" opacity="0"></rect>',
    "",
    out,
)
dest = ROOT / "cards" / "portrait.svg"
dest.write_text(out, encoding="utf-8", newline="\n")
print("wrote", dest)
