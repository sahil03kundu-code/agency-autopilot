"""Draws a 1080x1350 (4:5, the size that takes the most space in the Instagram feed) image for every
planned post into site/cards/. Same look as the hand-made launch post: logo, a two-part hook,
a picture (phone mockup, before/after, checklist, myth vs truth, big number or poll) and a
"DM a word" call to action. Pillow only, fonts bundled in assets/fonts (Inter, open licence)."""
import math

import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from common import CONTENT, ROOT, cfg

W, H = 1080, 1350
M = 72                      # side margin
ASSETS = ROOT / "assets"
INK, CARD, LINE = (11, 11, 16), (24, 26, 30), (52, 56, 62)
GREY, SOFT, WHITE = (150, 152, 162), (205, 207, 214), (255, 255, 255)
GREEN, GREEN2, SAFFRON, RED = (0, 168, 98), (60, 230, 140), (255, 154, 31), (255, 92, 92)
FILES = {"black": "InterDisplay-ExtraBold.otf", "bold": "InterDisplay-Bold.otf",
         "semi": "Inter-SemiBold.otf", "med": "Inter-Medium.otf"}
_fc = {}


def F(kind, size):
    key = (kind, size)
    if key not in _fc:
        try:
            _fc[key] = ImageFont.truetype(str(ASSETS / "fonts" / FILES[kind]), size)
        except OSError:
            _fc[key] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    return _fc[key]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for word in str(text).split():
        t = (cur + " " + word).strip()
        if tw(d, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, kind, size, maxw, max_lines, min_size=30):
    while size > min_size:
        f = F(kind, size)
        ls = wrap(d, text, f, maxw)
        if len(ls) <= max_lines:
            return f, ls
        size -= 4
    f = F(kind, min_size)
    return f, wrap(d, text, f, maxw)[:max_lines]


def grad_text(img, xy, text, f, c1=GREEN2, c2=GREEN):
    """Text filled with a soft vertical green gradient, like the launch post."""
    d = ImageDraw.Draw(img)
    x, y = xy
    box = d.textbbox((x, y), text, font=f)
    w, h = box[2] - box[0] + 4, box[3] - box[1] + 4
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).text((x - box[0], y - box[1]), text, font=f, fill=255)
    g = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(g)
    for i in range(h):
        t = i / max(h - 1, 1)
        gd.line([(0, i), (w, i)], fill=tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    img.paste(g, (box[0], box[1]), mask)


def background():
    img = Image.new("RGB", (W, H), INK)
    glow = Image.new("RGB", (W, H), INK)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([520, 420, 1500, 1300], fill=(0, 80, 48))
    gd.ellipse([-420, -420, 380, 300], fill=(70, 44, 14))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    img = Image.blend(img, glow, 0.9)
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for x in range(0, W, 54):
        od.line([(x, 0), (x, H)], fill=(255, 255, 255, 7))
    for y in range(0, H, 54):
        od.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    img.paste(over, (0, 0), over)
    return img


def panel(d, box, fill=CARD, outline=LINE, r=28, width=2):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def tick(d, cx, cy, r=20, ok=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN if ok else (90, 34, 38))
    if ok:
        d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
               fill=WHITE, width=max(4, r // 4), joint="curve")
    else:
        k = r * .38
        d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=RED, width=max(4, r // 4))
        d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=RED, width=max(4, r // 4))


def wa_pretty(n):
    n = str(n)
    return f"+{n[:2]} {n[2:7]} {n[7:]}" if n.startswith("91") and len(n) == 12 else "+" + n


# ---------- the pictures ----------

def v_list(img, d, box, v):
    x0, y0, x1, y1 = box
    items = v["items"][:4]
    gap = 16
    rh = min(112, (y1 - y0 - gap * (len(items) - 1)) / len(items))
    fn = F("semi", 36 if rh > 90 else 32)
    for i, it in enumerate(items):
        top = y0 + i * (rh + gap)
        panel(d, [x0, top, x1, top + rh], r=24)
        cx, cy = x0 + 30 + 26, top + rh / 2
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=GREEN)
        d.text((cx, cy), str(i + 1), font=F("black", 32), fill=INK, anchor="mm")
        ls = wrap(d, it, fn, x1 - x0 - 140)[:2]
        lh = fn.size + 8
        ty = cy - (len(ls) * lh) / 2 + 2
        for ln in ls:
            d.text((x0 + 110, ty), ln, font=fn, fill=WHITE)
            ty += lh


def v_compare(img, d, box, v):
    x0, y0, x1, y1 = box
    mid = (x0 + x1) / 2
    for side, (lx, rx) in (("before", (x0, mid - 10)), ("after", (mid + 10, x1))):
        ok = side == "after"
        panel(d, [lx, y0, rx, y1], fill=(16, 52, 36) if ok else (40, 22, 26),
              outline=GREEN if ok else (110, 44, 50), r=28, width=3)
        d.text((lx + 30, y0 + 28), side.upper(), font=F("black", 30),
               fill=GREEN2 if ok else RED)
        items = v[side][:4]
        fn = F("semi", 29)
        step = (y1 - y0 - 100) / len(items)
        for i, it in enumerate(items):
            cy = y0 + 100 + step * i + step / 2 - 4
            tick(d, lx + 46, cy, 17, ok)
            ls = wrap(d, it, fn, rx - lx - 100)[:2]
            ty = cy - len(ls) * 19 + 2
            for ln in ls:
                d.text((lx + 78, ty), ln, font=fn, fill=WHITE if ok else SOFT)
                ty += 38


def v_myth(img, d, box, v):
    x0, y0, x1, y1 = box
    h = (y1 - y0 - 24) / 2
    for i, (lab, txt, ok) in enumerate((("MYTH", v["myth"], False), ("TRUTH", v["truth"], True))):
        top = y0 + i * (h + 24)
        panel(d, [x0, top, x1, top + h], fill=(16, 52, 36) if ok else (40, 22, 26),
              outline=GREEN if ok else (110, 44, 50), width=3)
        tick(d, x0 + 64, top + 62, 26, ok)
        d.text((x0 + 108, top + 44), lab, font=F("black", 32), fill=GREEN2 if ok else RED)
        f, ls = fit(d, txt, "bold", 46, x1 - x0 - 80, 2 if h < 200 else 3, 30)
        ty = top + 104
        for ln in ls:
            d.text((x0 + 40, ty), ln, font=f, fill=WHITE if ok else SOFT)
            if not ok:
                lw = tw(d, ln, f)
                d.line([(x0 + 38, ty + f.size * .58), (x0 + 42 + lw, ty + f.size * .58)], fill=RED, width=4)
            ty += f.size + 10


def v_stat(img, d, box, v):
    x0, y0, x1, y1 = box
    panel(d, [x0, y0, x1, y1])
    f, _ = fit(d, v["big"], "black", 190, x1 - x0 - 80, 1, 90)
    grad_text(img, (x0 + 40, y0 + 30), v["big"], f, (255, 190, 90), SAFFRON)
    d = ImageDraw.Draw(img)
    fl, ls = fit(d, v["label"], "semi", 38, x1 - x0 - 80, 2, 28)
    ty = y0 + 50 + f.size
    for ln in ls:
        d.text((x0 + 40, ty), ln, font=fl, fill=SOFT)
        ty += fl.size + 8
    bars = v.get("bars", [])[:3]
    if bars:
        fx = F("semi", 27)
        rows, x = [[]], x0 + 40
        for b in bars:
            bw = tw(d, b, fx) + 70
            if x + bw > x1 - 30 and rows[-1]:
                rows.append([])
                x = x0 + 40
            rows[-1].append((b, x, bw))
            x += bw + 14
        by = max(ty + 20, y1 - 30 - len(rows) * 74)
        for row in rows:
            for b, x, bw in row:
                d.rounded_rectangle([x, by, x + bw, by + 60], 30, fill=(16, 52, 36), outline=GREEN, width=2)
                tick(d, x + 30, by + 30, 13)
                d.text((x + 52, by + 30), b, font=fx, fill=WHITE, anchor="lm")
            by += 74


def v_poll(img, d, box, v):
    x0, y0, x1, y1 = box
    opts = [(k.upper(), v[k]) for k in ("a", "b", "c") if v.get(k)]
    gap = 18
    rh = (y1 - y0 - 80 - gap * (len(opts) - 1)) / len(opts)
    fn = F("bold", 40)
    for i, (k, t) in enumerate(opts):
        top = y0 + i * (rh + gap)
        panel(d, [x0, top, x1, top + rh], r=26)
        d.rounded_rectangle([x0 + 24, top + rh / 2 - 38, x0 + 100, top + rh / 2 + 38], 20, fill=GREEN)
        d.text((x0 + 62, top + rh / 2), k, font=F("black", 44), fill=INK, anchor="mm")
        d.text((x0 + 130, top + rh / 2), wrap(d, t, fn, x1 - x0 - 160)[0], font=fn, fill=WHITE, anchor="lm")
    letters = " or ".join(k for k, _ in opts) if len(opts) == 2 else ", ".join(k for k, _ in opts[:-1]) + " or " + opts[-1][0]
    d.text((x0 + (x1 - x0) / 2, y1 - 30), f"Comment {letters} below",
           font=F("semi", 32), fill=SOFT, anchor="mm")


def phone(v, w=330, h=660):
    """A phone showing a sample business website."""
    ph = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 52, fill=(18, 18, 22), outline=(70, 72, 80), width=4)
    sx0, sy0, sx1, sy1 = 14, 14, w - 14, h - 14
    scr = Image.new("RGB", (sx1 - sx0, sy1 - sy0), (250, 247, 242))
    sd = ImageDraw.Draw(scr)
    col = hexrgb(v.get("color", "#00a862"))
    hero = int((sy1 - sy0) * .52)
    for i in range(hero):
        t = i / hero
        sd.line([(0, i), (scr.width, i)], fill=tuple(int(col[k] * (1 - .25 * t) + 255 * .12 * t) for k in range(3)))
    sd.rounded_rectangle([scr.width / 2 - 52, 12, scr.width / 2 + 52, 42], 15, fill=(18, 18, 22))
    sd.text((24, 70), "SAMPLE DESIGN", font=F("semi", 15), fill=(255, 255, 255))
    fb, ls = fit(sd, v["biz"], "black", 40, scr.width - 48, 2, 26)
    y = 100
    for ln in ls:
        sd.text((24, y), ln, font=fb, fill=WHITE)
        y += fb.size + 4
    for ln in wrap(sd, v.get("tag", ""), F("med", 18), scr.width - 48)[:2]:
        sd.text((24, y + 8), ln, font=F("med", 18), fill=(255, 245, 235))
        y += 24
    bt = v.get("button", "Chat on WhatsApp")
    bw = tw(sd, bt, F("semi", 19)) + 40
    sd.rounded_rectangle([24, y + 28, 24 + bw, y + 76], 24, fill=WHITE)
    sd.text((44, y + 52), bt, font=F("semi", 19), fill=col, anchor="lm")
    ty = hero + 22
    tile = (scr.width - 24 * 2 - 16) / 2
    for i, (name, price) in enumerate(v.get("items", [])[:2]):
        tx = 24 + i * (tile + 16)
        sd.rounded_rectangle([tx, ty, tx + tile, ty + 190], 18, fill=WHITE, outline=(232, 228, 222))
        sd.rounded_rectangle([tx + 12, ty + 12, tx + tile - 12, ty + 100], 12,
                             fill=tuple(min(255, int(c * .55 + 255 * .45)) for c in col))
        sd.text((tx + 14, ty + 116), name, font=F("semi", 18), fill=(30, 30, 36))
        sd.text((tx + 14, ty + 146), price, font=F("semi", 18), fill=col)
    mask = Image.new("L", scr.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], 40, fill=255)
    ph.paste(scr, (sx0, sy0), mask)
    return ph


def v_phone(img, d, box, v):
    x0, y0, x1, y1 = box
    ph = phone(v).rotate(5, resample=Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(ph, (x0 - 30, y0), ph)
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rectangle([0, y0 - 40, W, y1 + 12], fill=255)
    alpha = Image.composite(layer.split()[3], Image.new("L", (W, H), 0), clip)
    layer.putalpha(alpha)
    img.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(img)
    # notification bubble
    nx0, ny0, nx1 = x0 + 220, y0 + 70, x0 + 220 + 470
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([nx0 + 6, ny0 + 14, nx1 + 6, ny0 + 112], 26, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    img.paste(shadow, (0, 0), shadow)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([nx0, ny0, nx1, ny0 + 100], 26, fill=(246, 246, 246))
    d.rounded_rectangle([nx0 + 20, ny0 + 22, nx0 + 76, ny0 + 78], 14, fill=(37, 211, 102))
    d.ellipse([nx0 + 32, ny0 + 34, nx0 + 64, ny0 + 66], outline=WHITE, width=4)
    tm = v.get("time", "")
    title, ft = v.get("notif", ""), F("semi", 24)
    room = nx1 - nx0 - 94 - tw(d, tm, F("med", 17)) - 34
    while tw(d, title, ft) > room and len(title) > 4:
        title = title[:-2] + "…"
    d.text((nx0 + 94, ny0 + 22), title, font=ft, fill=(20, 20, 24))
    sub = v.get("notif_sub", "")
    while tw(d, sub, F("med", 19)) > nx1 - nx0 - 120 and len(sub) > 4:
        sub = sub[:-2] + "…"
    d.text((nx0 + 94, ny0 + 58), sub, font=F("med", 19), fill=(80, 80, 88))
    d.text((nx1 - 20, ny0 + 22), v.get("time", ""), font=F("med", 17), fill=(120, 120, 128), anchor="ra")
    # stat cards on the right
    stats = v.get("stats", [])[:2]
    sx0 = x0 + 470
    ch = 128
    sy = max(ny0 + 130, y1 - len(stats) * (ch + 18) + 6)
    for i, (big, small) in enumerate(stats):
        top = sy + i * (ch + 18)
        panel(d, [sx0, top, x1, top + ch], fill=(22, 30, 28), r=26)
        f, _ = fit(d, big, "black", 50, x1 - sx0 - 56, 1, 30)
        if i == 0:
            grad_text(img, (sx0 + 28, top + 20), big, f)
        else:
            grad_text(img, (sx0 + 28, top + 20), big, f, (255, 190, 90), SAFFRON)
        d = ImageDraw.Draw(img)
        fs, _ = fit(d, small, "med", 25, x1 - sx0 - 56, 1, 18)
        d.text((sx0 + 28, top + 84), small, font=fs, fill=SOFT)


LAYOUTS = {"list": v_list, "compare": v_compare, "myth": v_myth, "stat": v_stat, "poll": v_poll, "phone": v_phone}


def draw_post(p, out, c):
    co = c["company"]
    img = background()
    d = ImageDraw.Draw(img)
    # header: logo + kicker pill
    try:
        icon = Image.open(ASSETS / "icon.png").convert("RGBA").resize((66, 66), Image.LANCZOS)
        img.paste(icon, (M, 60), icon)
    except OSError:
        d.rounded_rectangle([M, 60, M + 66, 126], 16, fill=GREEN)
    first, _, rest = co["name"].partition(" ")
    d.text((M + 86, 93), first, font=F("bold", 40), fill=WHITE, anchor="lm")
    d.text((M + 86 + tw(d, first + " ", F("bold", 40)), 93), rest, font=F("bold", 40), fill=GREEN2, anchor="lm")
    kick = p.get("kicker", "").upper()
    if kick:
        fk = F("semi", 24)
        kw = tw(d, kick, fk) + 76
        d.rounded_rectangle([W - M - kw, 66, W - M, 120], 27, fill=(16, 16, 20), outline=LINE, width=2)
        d.ellipse([W - M - kw + 24, 84, W - M - kw + 42, 102], fill=GREEN2)
        d.text((W - M - kw + 54, 93), kick, font=fk, fill=WHITE, anchor="lm")
    # two-part hook
    maxw = W - 2 * M
    y = 172
    fh, ls = fit(d, p["hook"], "bold", 62, maxw, 2, 40)
    for ln in ls:
        d.text((M, y), ln, font=fh, fill=GREY)
        y += fh.size + 10
    fp, ls = fit(d, p["punch"], "black", 112, maxw, 2, 64)
    y += 4
    for ln in ls:
        grad_text(img, (M, y), ln, fp)
        y += int(fp.size * 1.02)
    d = ImageDraw.Draw(img)
    fs, ls = fit(d, p.get("sub", ""), "med", 34, maxw, 2, 26)
    y += 30
    for ln in ls:
        d.text((M, y), ln, font=fs, fill=SOFT)
        y += fs.size + 10
    # picture
    top = y + 38
    LAYOUTS.get(p.get("layout"), v_list)(img, ImageDraw.Draw(img), (M, top, W - M, 1098), p.get("visual", {}))
    d = ImageDraw.Draw(img)
    # call to action bar
    d.rounded_rectangle([M, 1128, W - M, 1290], 34, fill=GREEN)
    word = p.get("word", "WEBSITE")
    fc, _ = fit(d, f"DM “{word}” to start", "black", 46, 470, 1, 30)
    d.text((M + 36, 1176), f"DM “{word}” to start", font=fc, fill=WHITE, anchor="lm")
    d.text((M + 36, 1236), "Free call. Zero obligation.", font=F("med", 27), fill=(225, 255, 238), anchor="lm")
    d.rounded_rectangle([W - M - 430, 1154, W - M - 26, 1264], 22, fill=INK)
    fw = F("semi", 25)
    wa = wa_pretty(co["whatsapp"])
    lx = W - M - 48
    d.text((lx - tw(d, wa, fw), 1192), "WhatsApp ", font=fw, fill=WHITE, anchor="rm")
    d.text((lx, 1192), wa, font=fw, fill=SAFFRON, anchor="rm")
    site = co["site_url"].split("//")[-1].rstrip("/")
    d.text((lx, 1230), site, font=fit(d, site, "semi", 25, 360, 1, 18)[0], fill=WHITE, anchor="rm")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)


def draw_card(text, out, c):
    """Old-style posts (plain text only) still render, with the new look."""
    draw_post({"hook": "", "punch": text, "sub": "", "layout": "list", "visual": {"items": []}}, out, c)


def main():
    c = cfg()
    n = 0
    for f in sorted(CONTENT.glob("week-*.yaml")):
        for p in yaml.safe_load(f.read_text(encoding="utf-8"))["posts"]:
            if "hook" in p:
                draw_post(p, ROOT / "site" / p["image"], c)
            else:
                draw_card(p["card"], ROOT / "site" / p["image"], c)
            n += 1
    print(f"{n} cards drawn")


if __name__ == "__main__":
    main()
