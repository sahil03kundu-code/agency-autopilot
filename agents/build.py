"""Build agent: turns a short site.yaml into a fast, mobile-first, single-page website.

python agents/build.py clients/example-clinic      -> clients/example-clinic/dist/index.html

Claude (or you) only fills site.yaml, which keeps tokens tiny. The template does the rest.
"""
import datetime as dt
import html
import pathlib
import sys
import urllib.parse

import yaml

from common import ROOT

E = html.escape


def buttons(s):
    out = []
    if s.get("whatsapp"):
        msg = urllib.parse.quote(s.get("whatsapp_text", f"Hi {s['name']}, I'd like to know more."))
        out.append(f'<a class="b" href="https://wa.me/{E(s["whatsapp"])}?text={msg}">WhatsApp us</a>')
    if s.get("phone"):
        out.append(f'<a class="b alt" href="tel:{E(s["phone"])}">Call {E(s["phone"])}</a>')
    for extra in s.get("extra_buttons", []):
        out.append(f'<a class="b alt" href="{E(extra["url"])}">{E(extra["label"])}</a>')
    return "".join(out)


def sec(title, body, soft=False, sid=""):
    return f'<section{" class=soft" if soft else ""}{f" id={sid}" if sid else ""}><div class="w"><h2>{E(title)}</h2>{body}</div></section>'


def sections(s):
    out = []
    if s.get("services"):
        cards = "".join(
            f'<div class="card"><h3>{E(x["name"])}</h3>'
            + (f'<div class="price">{E(str(x["price"]))}</div>' if x.get("price") else "")
            + (f'<p>{E(x["desc"])}</p>' if x.get("desc") else "")
            + ("<ul>" + "".join(f"<li>{E(i)}</li>" for i in x["includes"]) + "</ul>" if x.get("includes") else "")
            + "</div>" for x in s["services"])
        n = s.get("services_link")
        note = f'<p style="margin:24px 0 0"><a href="{E(n["url"])}"><strong>{E(n["label"])}</strong></a></p>' if n else ""
        out.append(sec(s.get("services_title", "Services"), f'<div class="grid">{cards}</div>' + note, sid="services"))
    if s.get("steps"):
        out.append(sec(s.get("steps_title", "How it works"),
                       '<ol class="steps">' + "".join(f"<li><strong>{E(a)}</strong><br>{E(b)}</li>" for a, b in s["steps"]) + "</ol>", soft=True))
    if s.get("portfolio"):
        def card(p):
            if not p.get("image"):
                return f'<a class="card" href="{E(p["url"])}"><h3>{E(p["title"])}</h3><p>{E(p.get("note", ""))}</p></a>'
            tag = f'<span class="wtag">{E(p["tag"])}</span>' if p.get("tag") else ""
            return (f'<a class="card work" href="{E(p["url"])}"><img src="{E(p["image"])}" alt="{E(p["title"])} website preview" loading="lazy" width="1200" height="750">'
                    f'<div>{tag}<h3>{E(p["title"])}</h3><p>{E(p.get("note", ""))}</p><span class="wl">View live demo →</span></div></a>')
        intro = f'<p style="max-width:62ch;margin:-8px 0 24px">{E(s["portfolio_intro"])}</p>' if s.get("portfolio_intro") else ""
        out.append(sec(s.get("portfolio_title", "Recent work"), intro + f'<div class="grid">{"".join(card(p) for p in s["portfolio"])}</div>', sid="work"))
    if s.get("about"):
        out.append(sec(s.get("about_title", "About us"), f'<p style="max-width:65ch">{E(s["about"])}</p>'))
    if s.get("reviews"):
        q = "".join(f'<blockquote class="card"><p>“{E(r["text"])}”</p><footer>{E(r["by"])}</footer></blockquote>' for r in s["reviews"])
        out.append(sec("What people say", f'<div class="grid">{q}</div>', soft=True))
    if s.get("faq"):
        out.append(sec("Questions", "".join(f"<details><summary>{E(a)}</summary><p>{E(b)}</p></details>" for a, b in s["faq"])))
    visit = []
    if s.get("hours"):
        visit.append("<div><h3>Timings</h3><table>" + "".join(f"<tr><td>{E(d)}</td><td>{E(t)}</td></tr>" for d, t in s["hours"]) + "</table></div>")
    if s.get("address"):
        m = urllib.parse.quote(s.get("map_query", s["address"]))
        visit.append(f'<div><h3>Find us</h3><p>{E(s["address"])}</p><iframe loading="lazy" title="Map" '
                     f'src="https://www.google.com/maps?q={m}&output=embed"></iframe>'
                     f'<p><a href="https://www.google.com/maps/dir/?api=1&destination={m}">Get directions</a></p></div>')
    if visit:
        out.append(sec(s.get("visit_title", "Visit us"), f'<div class="two">{"".join(visit)}</div>', sid="visit"))
    if s.get("quote_form"):
        q = (ROOT / "templates/site/quote-form.html").read_text(encoding="utf-8")
        out.append(q.replace("{{wa}}", E(s.get("whatsapp", ""))).replace("{{company}}", E(s["name"])))
    out.append(sec(s.get("cta_title", "Get in touch"), f'<p class="sub">{E(s.get("cta_text", ""))}</p><div class="btns">{buttons(s)}</div>', soft=True, sid="contact"))
    return "".join(out)


def render(s):
    t = (ROOT / "templates/site/page.html").read_text(encoding="utf-8")
    bar = []
    if s.get("phone"):
        bar.append(f'<a href="tel:{E(s["phone"])}">Call</a>')
    if s.get("whatsapp"):
        bar.append(f'<a href="https://wa.me/{E(s["whatsapp"])}">WhatsApp</a>')
    if s.get("address"):
        bar.append(f'<a href="https://www.google.com/maps/dir/?api=1&destination={urllib.parse.quote(s["address"])}">Directions</a>')
    for b in s.get("bar_extra", []):
        bar.append(f'<a href="{E(b["url"])}">{E(b["label"])}</a>')
    contact = " · ".join(E(x) for x in [s.get("phone"), s.get("email")] if x)
    if s.get("instagram"):
        ig = E(s["instagram"].lstrip("@"))
        contact += f' · <a href="https://instagram.com/{ig}">Instagram @{ig}</a>'
    vals = {
        "name": E(s["name"]), "tagline": E(s.get("tagline", "")), "description": E(s.get("description", s.get("subheadline", ""))),
        "brand": E(s.get("brand", "#00a862")), "ink": E(s.get("ink", "#0b0b10")),
        "headline": E(s["headline"]), "subheadline": E(s.get("subheadline", "")),
        "hero_buttons": buttons(s), "sections": sections(s), "address": E(s.get("address", s.get("city", ""))),
        "contact_line": contact, "year": str(dt.date.today().year), "bar": "".join(bar),
    }
    for k, v in vals.items():
        t = t.replace("{{" + k + "}}", v)
    return t


def build(folder):
    folder = pathlib.Path(folder)
    s = yaml.safe_load((folder / "site.yaml").read_text(encoding="utf-8"))
    out = folder / "dist" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(s), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "clients/example-clinic"))
