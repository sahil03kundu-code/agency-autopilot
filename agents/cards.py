"""Draws a 1080x1080 image card for every planned post into site/cards/. No design tool needed."""
import textwrap

import yaml
from PIL import Image, ImageDraw, ImageFont

from common import CONTENT, ROOT, cfg

FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def font(size):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def draw_card(text, out, c):
    co = c["company"]
    img = Image.new("RGB", (1080, 1080), co["brand_color"])
    d = ImageDraw.Draw(img)
    big = font(88)
    lines = textwrap.wrap(text, 18)
    y = 540 - len(lines) * 55
    for ln in lines:
        d.text((90, y), ln, font=big, fill=co["ink_color"])
        y += 110
    d.rectangle([0, 930, 1080, 1080], fill=co["ink_color"])
    d.text((90, 975), co["name"], font=font(44), fill="white")
    d.text((990, 980), co["city"], font=font(36), fill=co["brand_color"], anchor="ra")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)


def main():
    c = cfg()
    n = 0
    for f in sorted(CONTENT.glob("week-*.yaml")):
        for p in yaml.safe_load(f.read_text(encoding="utf-8"))["posts"]:
            draw_card(p["card"], ROOT / "site" / p["image"], c)
            n += 1
    print(f"{n} cards drawn")


if __name__ == "__main__":
    main()
