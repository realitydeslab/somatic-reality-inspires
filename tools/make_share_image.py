#!/usr/bin/env python3
"""Draw the 1200x630 share image (assets/og-image.png) and the icons (favicon.ico, apple-touch-icon.png)
in the site's colours. Needs Pillow and the Inter / Noto Sans CJK fonts. Run once; the output is committed.

Usage: python3 tools/make_share_image.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BG, INK, MUTED, ACCENT, LINE = "#0a0a0a", "#f4f4f4", "#9b9b9b", "#f0a07f", "#272727"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(INTER.format(weight), size)


def share_image() -> None:
    im = Image.new("RGB", (1200, 630), BG)
    d = ImageDraw.Draw(im)
    x = 72
    d.text((x, 60), "reality design lab", font=font("Regular", 34), fill=INK)
    d.text((x, 104), "design new realities", font=font("Regular", 18), fill=MUTED)
    d.text((x, 196), "You don't have a body.", font=font("Medium", 92), fill=INK)
    d.text((x, 306), "You are one.", font=font("Medium", 92), fill=ACCENT)
    d.text((x, 432), "你不是拥有身体，你就是身体。", font=ImageFont.truetype(CJK, 34, index=2), fill=MUTED)
    d.line((x, 512, 1200 - x, 512), fill=LINE, width=2)
    d.text((x, 534), "Somatic Reality Inspire", font=font("Medium", 30), fill=INK)
    d.text((x, 574), "A bilingual gallery of soma design · English / 中文", font=ImageFont.truetype(CJK, 22, index=2), fill=MUTED)
    d.text((1200 - x, 540), "somatic.reality.design", font=font("Regular", 24), fill=ACCENT, anchor="ra")
    im.save(ROOT / "assets" / "og-image.png", optimize=True)


def icons() -> None:
    def icon(n: int) -> Image.Image:
        im = Image.new("RGBA", (n, n), BG)
        d = ImageDraw.Draw(im)
        r = n * 0.3
        d.ellipse((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), fill=ACCENT)
        return im
    icon(180).convert("RGB").save(ROOT / "apple-touch-icon.png", optimize=True)
    icon(64).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    (ROOT / "favicon.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{BG}"/>'
        f'<circle cx="32" cy="32" r="19" fill="{ACCENT}"/></svg>\n')


if __name__ == "__main__":
    share_image()
    icons()
