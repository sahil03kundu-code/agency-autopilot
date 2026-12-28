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


def details(c, plans, i, cta):
    """The full plain-words view of one plan, opened from its card (or by the link /india/#growth)."""
    p, ex, run = plans[i], c["india_explain"], c["india_running"]
    has = lambda pid: i >= next(n for n, x in enumerate(plans) if x["id"] == pid)  # noqa: E731
    group = lambda q, title: f"<h4>{E(title)}</h4><dl>" + "".join(f"<dt>{E(a)}</dt><dd>{E(ex[a])}</dd>" for a in q["adds"]) + "</dl>"  # noqa: E731
    first = group(p, "What you get" if i == 0 else f"What {p['name']} adds")
    rest = "".join(group(q, f"From {q['name']}") for q in reversed(plans[:i]))
    if rest:
        rest = f"<details><summary>Also included: everything in {E(plans[i - 1]['name'])}</summary>{rest}</details>"
    adv, n = p["price"] - p["price"] // 2, p["free_changes"]
    steps = ["<b>See a free design.</b> Send us your business name on WhatsApp. We design your home page within 24 hours. No payment.",
             f"<b>Say yes and pay half.</b> You pay {inr(adv)} to start. We send you a QR code on WhatsApp; scan it with any UPI app.",
             "<b>Send us your details.</b> We give you a simple list to fill in. You don't need any technical knowledge.",
             f"<b>Check it on your phone.</b> We send a private preview link. The website is ready in {E(p['days'])}, once we have your advance and details.",
             f"<b>Ask for changes.</b> You have {n} round{'s' if n > 1 else ''} of free changes. One round is one list of everything you want changed.",
             f"<b>Pay the rest and go live.</b> You pay {inr(p['price'] // 2)} by UPI in the same way. We put the website online and hand it over to you"
             + (", with your login and a short guide." if has("growth") else ".")]
    need = ["Your logo, if you have one", "About 10 photos", "Your services and prices", "Your timings, address and phone number"]
    if has("pro"):
        need += ["Product photos, prices and stock", "Your PAN and bank details, given only to the payment company, to open your payment account"]
    if has("premium"):
        need.append("Someone who can check the second language")
    (hl, hh), (dl, dh) = run["hosting_range"], run["domain_range"]
    care = p.get("care_months")
    lo, hi = p["price"] + dl + (0 if care else hl), p["price"] + dh + (0 if care else hh)
    cost = f'<div><span>{E(p["name"])} plan, one time</span><span>{inr(p["price"])}</span></div>'
    cost += "<div><span>Hosting, which keeps your website online</span><span>" + ("Included" if care else f"{inr(hl)} to {inr(hh)}") + "</span></div>"
    cost += f'<div><span>Domain, which is your web address</span><span>{inr(dl)} to {inr(dh)}</span></div>'
    cost += f'<div class="tot"><span>First year, about</span><span>{inr(lo)} to {inr(hi)}</span></div>'
    after = (f"From the second year you pay for the domain, and either the Care plan at {inr(c['care_plan']['inr_month'])} a month or your own hosting."
             if care else f"From the second year you pay only for hosting and domain, about {inr(hl + dl)} to {inr(hh + dh)} a year.")
    if has("pro"):
        after += " The payment company also keeps about 2% + GST of each online payment."
    no = ""
    if i + 1 < len(plans):
        up = plans[i + 1]
        no = f'<h4>Not in this plan</h4><p>These start from {E(up["name"])}, {inr(up["price"])}:</p>' + '<ul class="no">' + "".join(f"<li>{E(a)}</li>" for a in up["adds"]) + "</ul>"
    return (f'<dialog id="{p["id"]}" aria-labelledby="h-{p["id"]}"><div class="dh"><div><h3 id="h-{p["id"]}">{E(p["name"])}</h3><p>{E(p["for"])}</p></div>'
            f'<button type="button" class="x" aria-label="Close">Close</button></div><div class="db"><p class="pr">{inr(p["price"])}</p>{first}{rest}'
            f'<h4>What you pay in the first year</h4><div class="sum">{cost}</div><p class="ex">{after} GST is extra if applicable.</p>'
            f'<h4>What happens, step by step</h4><ol>{"".join(f"<li>{s}</li>" for s in steps)}</ol>'
            f"<h4>What we need from you</h4>{lis(need)}{no}</div>"
            f'<div class="df"><a class="b" href="{cta}">Choose {E(p["name"])} on WhatsApp</a></div></dialog>')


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
        f'<a class="b line" href="#{p["id"]}">See {E(p["name"])} details</a></article>'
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
        "top_changes": changes(top), "top_days": E(top["days"]), "top_extra": extra_line(top), "below_name": E(below["name"]),
        "below_price": inr(below["price"]), "care_total": inr(care_total), "care_month": inr(care["inr_month"]),
        "care_months": str(top["care_months"]), "separate": inr(separate), "saving": inr(separate - top["price"]),
        "dialogs": "".join(details(c, plans, i, cta(p)) for i, p in enumerate(plans)), "top_id": top["id"],
        "cards": cards, "biz": biz, "needs": needs, "extras": extras, "terms": E(c["payment_terms_india"]), "emails": "<br>".join(f'<a href="mailto:{E(m)}">{E(m)}</a>' for m in (co["email"], co.get("email_2")) if m), "phone": E(co["whatsapp"]),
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
