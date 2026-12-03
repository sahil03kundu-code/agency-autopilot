"""Posting pack: builds site/posts/ (a phone-friendly page to copy each post into Meta Business Suite)
and site/posts/latest.json (used by the Saturday email). Runs inside site.py on every deploy."""
import datetime as dt
import html
import json

import yaml

from common import CONTENT, ROOT, cfg, today

E = html.escape
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Posting pack · {name}</title><style>
body{{margin:0;font:16px/1.5 system-ui,sans-serif;color:#0b0b10;background:#f4f6f5}}
.w{{max-width:640px;margin:0 auto;padding:16px}}
h1{{font-size:26px;margin:8px 0 4px}}h2{{font-size:18px;margin:28px 0 8px;position:sticky;top:0;background:#f4f6f5;padding:8px 0}}
.p{{background:#fff;border-radius:12px;padding:14px;margin:0 0 14px;border:1px solid #e1e5e3}}
.t{{font-weight:700;color:{brand}}}.p img{{width:100%;border-radius:8px;display:block;margin:8px 0}}
pre{{white-space:pre-wrap;font:inherit;margin:8px 0;background:#f7f8f7;padding:10px;border-radius:8px}}
.row{{display:flex;gap:8px;flex-wrap:wrap}}
.row a,.row button{{flex:1;min-width:130px;text-align:center;padding:12px;border-radius:8px;border:0;font:600 15px system-ui;background:#0b0b10;color:#fff;text-decoration:none;cursor:pointer}}
.row a{{background:{brand};color:#0b0b10}}.today{{outline:3px solid {brand}}}
.how{{background:#fff;border-radius:12px;padding:12px 16px;border:1px solid #e1e5e3;font-size:15px}}
</style></head><body><div class="w">
<h1>Posting pack</h1><p>{count} posts. Schedule each one in Meta Business Suite for Facebook and Instagram together.</p>
<div class="how"><b>How:</b> Meta Business Suite › Create post › tick Facebook + Instagram › Add photo (download it below) ›
paste the caption › Schedule › pick the date and time shown. About 1 minute per post.</div>
{body}
</div><script>
document.querySelectorAll('button[data-c]').forEach(b=>b.onclick=async()=>{{
 const t=document.getElementById(b.dataset.c).innerText;
 try{{await navigator.clipboard.writeText(t);b.textContent='Copied ✓'}}catch(e){{b.textContent='Select and copy the text'}}
 setTimeout(()=>b.textContent='Copy caption',2000)}});
</script></body></html>"""


def upcoming(days_back=1):
    cut = today() - dt.timedelta(days=days_back)
    posts = []
    for f in sorted(CONTENT.glob("week-*.yaml")):
        posts += [p for p in yaml.safe_load(f.read_text(encoding="utf-8"))["posts"]
                  if dt.date.fromisoformat(p["date"]) >= cut]
    return sorted(posts, key=lambda p: (p["date"], p["time"]))


def build():
    c = cfg()
    posts = upcoming()
    site = c["company"]["site_url"].rstrip("/")
    body, last = [], None
    for i, p in enumerate(posts):
        d = dt.date.fromisoformat(p["date"])
        if p["date"] != last:
            body.append(f"<h2>{d.strftime('%A %d %b')}</h2>")
            last = p["date"]
        cls = " today" if d == today() else ""
        body.append(f'<div class="p{cls}"><span class="t">{E(p["time"])} IST</span> · {E(p["theme"].replace("_", " "))}'
                    f'<img src="/{E(p["image"])}" alt="{E(p["card"])}" loading="lazy">'
                    f'<pre id="c{i}">{E(p["caption"])}</pre><div class="row">'
                    f'<button data-c="c{i}">Copy caption</button>'
                    f'<a href="/{E(p["image"])}" download>Download image</a></div></div>')
    out = ROOT / "site/posts"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(PAGE.format(name=E(c["company"]["name"]), brand=E(c["company"]["brand_color"]),
                                                count=len(posts), body="".join(body) or "<p>No posts planned yet.</p>"),
                                    encoding="utf-8")
    data = [dict(p, image_url=f'{site}/{p["image"]}') for p in posts]
    (out / "latest.json").write_text(json.dumps({"pack_url": f"{site}/posts/", "posts": data}, ensure_ascii=False, indent=1),
                                     encoding="utf-8")
    return len(posts)


if __name__ == "__main__":
    print(build(), "posts in pack")
