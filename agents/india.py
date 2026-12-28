"""Builds the rupee plans page for clients in India: site/india/index.html, from config/business.yaml.

python agents/india.py
"""
import html
import json
import urllib.parse

from common import ROOT, cfg, inr

E = html.escape


def wa(co, text):
    return f'https://wa.me/{co["whatsapp"]}?text={urllib.parse.quote(text)}'


def lis(items):
    return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>"


def changes(p):
    n = p["free_changes"]
    return f'<p class="fc">{n} round{"s" if n > 1 else ""} of free changes</p>'


def extra_line(p):
    pay = ", payment gateway fee" if "orders" in p["channels"] else ""
    if p.get("care_months"):
        return f'<p class="ex"><b>Extra:</b> domain name{pay}, GST if applicable. Hosting is included for {p["care_months"]} months.</p>'
    return f'<p class="ex"><b>Extra:</b> hosting, domain name{pay}, GST if applicable.</p>'


def build():
    c = cfg()
    co, plans, care = c["company"], c["india_plans"], c["care_plan"]
    top, below = plans[-1], plans[-2]
    care_total = care["inr_month"] * top["care_months"]
    separate = below["price"] + care_total

    def cta(p):
        return wa(co, f'Hi {co["name"]}, I am interested in the {p["name"]} plan ({inr(p["price"])}) for my business.')

    cards = "".join(
        f'<article><h3>{E(p["name"])}</h3><p class="pr">{inr(p["price"])}</p><p class="for">{E(p["for"])}</p>'
        + (f'<p class="plus">Everything in {E(plans[i - 1]["name"])}, plus:</p>' if i else '<p class="plus">You get:</p>')
        + lis(p["adds"]) + changes(p) + f'<p class="t">Ready in {E(p["days"])}</p>{extra_line(p)}'
        f'<a class="b line" href="{cta(p)}">Choose {E(p["name"])}</a></article>'
        for i, p in enumerate(plans[:-1]))
    extras = "".join(f'<tr><th scope="row">{E(x["name"])}</th><td><b>{E(x["cost"])}</b><br>{E(x["note"])}</td></tr>' for x in c["india_extras"])
    ch = c["india_chooser"]
    biz = "".join(f'<button type="button" data-b="{i}" aria-pressed="false">{E(b["name"])}</button>' for i, b in enumerate(ch["businesses"]))
    needs = "".join(f'<label for="n-{k}"><input type="checkbox" id="n-{k}" data-n="{k}"><span>{E(n["text"])}</span></label>' for k, n in ch["needs"].items())
    data = {"plans": [{k: p.get(k) for k in ("id", "name", "price", "days", "adds", "channels", "care_months")} for p in plans], "run": c["india_running"],
            "needs": ch["needs"], "businesses": ch["businesses"], "care": care["inr_month"], "wa": co["whatsapp"], "company": co["name"]}
    icon = (ROOT / "assets/icon.svg").read_text(encoding="utf-8").strip()
    first, _, rest = co["name"].partition(" ")
    byline = f'<small>{E(co["byline"])}</small>' if co.get("byline") else ""
    logo = icon.replace("<svg ", '<svg aria-hidden="true" ', 1) + f'<span><b>{E(first)} <i>{E(rest)}</i></b>{byline}</span>'
    vals = {
        "logo": logo, "favicon": "data:image/svg+xml," + urllib.parse.quote(icon),
        "company": E(co["name"]), "from": inr(plans[0]["price"]), "count": str(len(plans)),
        "top_name": E(top["name"]), "top_price": inr(top["price"]), "top_for": E(top["for"]), "top_adds": lis(top["adds"]),
        "top_changes": changes(top), "top_days": E(top["days"]), "top_extra": extra_line(top), "top_cta": cta(top), "below_name": E(below["name"]),
        "below_price": inr(below["price"]), "care_total": inr(care_total), "care_month": inr(care["inr_month"]),
        "care_months": str(top["care_months"]), "separate": inr(separate), "saving": inr(separate - top["price"]),
        "cards": cards, "biz": biz, "needs": needs, "extras": extras, "terms": E(c["payment_terms"]), "emails": "<br>".join(f'<a href="mailto:{E(m)}">{E(m)}</a>' for m in (co["email"], co.get("email_2")) if m), "phone": E(co["whatsapp"]),
        "mockup": wa(co, f'Hi {co["name"]}, please make a free home page design for my business. Business name and Instagram or website: '),
        "data": json.dumps(data).replace("<", "\\u003c"),
    }
    t = (ROOT / "templates/site/india.html").read_text(encoding="utf-8")
    for k, v in vals.items():
        t = t.replace("{{" + k + "}}", v)
    out = ROOT / "site/india/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build())
