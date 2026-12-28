"""Builds the rupee pricing page for clients in India: site/india/index.html, with a Website / Android app switch.

Website plans: the india_* settings in config/business.yaml
App plans:     config/india-apps.yaml. live: false there hides the app half.
Links: /india/#website and /india/#apps open one half, /india/#app-booking opens one plan.
"""
import html
import json
import urllib.parse

from common import ROOT, cfg, inr, load_yaml

E = html.escape
ROUND = ("What is a round of free changes?", "You check the preview and send us one list of everything you want changed, such as text, photos, colours or layout. "
         "We make all of it. That is one round. Rounds are used before the {thing} goes live. New {parts} or features that are not in your plan are quoted first.")

WEB = {
    "id": "website", "k": "", "store": "bn-calc", "thing": "website", "kind": "Website",
    "free": "We design your home page free within 24 hours.",
    "samples": '<a href="../#work">Sample designs</a>',
    "choose": "Tap your business, then tick what you want your website to do. We'll show the smallest plan that covers it.",
    "want": "I want my website to…", "costs": "typical hosting and domain costs", "end": "We'll design your home page free",
    "mockup": "please make a free home page design for my business. Business name and Instagram or website: ",
    "design": "We design your home page within 24 hours.", "preview": "We send a private preview link.",
    "faq": [ROUND,
            ("What happens after the first year of {top}?", "Your website stays yours. You can continue the {care} at {care_month} a month, which covers hosting, backups and small edits, or arrange your own hosting."),
            ("Can I add the {care} to a smaller plan?", "Yes, at {care_month} a month. It then covers your hosting too."),
            ("Do I own the website?", "Yes. After the final payment, the website, its content and the domain belong to you."),
            ("What do you need from me?", "Your logo, about 10 photos, your services and prices, and your timings.")],
}
APP = {
    "id": "apps", "k": "apps-", "store": "bn-calc-app", "thing": "app", "kind": "Android app",
    "free": "We design your app's home screen free within 24 hours.",
    "samples": "",
    "choose": "An app is best when customers come back often. If new people still need to find you, start with a website. "
              "Tap your business, then tick what you want your app to do. We'll show the smallest plan that covers it.",
    "want": "I want my app to…", "costs": "the Google Play account and typical server costs", "end": "We'll design your app's home screen free",
    "mockup": "please make a free app home screen design for my business. Business name and Instagram or website: ",
    "design": "We design your app's home screen within 24 hours.", "preview": "We send a test version that you install on your Android phone.",
    "faq": [ROUND,
            ("How long until my app is on the Play Store?", "First we build it, in the time shown on your plan. Then a new personal Google Play account must test the app with at least 12 people for 14 days in a row. "
             "After that, Google usually takes up to 7 days to review the request, sometimes longer. So add about 3 to 4 weeks to the build time. "
             "Accounts of registered companies may not need the 12-person test."),
            ("Can Google refuse my app?", "Yes. Google makes the final decision and nobody can promise approval. If Google asks for a change in the work we did, we make it free and send the app again."),
            ("Why must the Google Play account be in my name?", "So the app belongs to you. You open the account with your own ID and give us access to upload the app. Please never send us your password or OTP."),
            ("What happens after the first year of {top}?", "Your app stays yours. You can continue {care} at {care_month} a month, which covers the server, backups, Google's yearly update and small edits, or arrange these yourself."),
            ("Can I add {care} to a smaller plan?", "Yes, at {care_month} a month. It then covers your server too."),
            ("Do you make iPhone apps?", "These plans are for Android. Ask us for a separate price if you need iPhone too."),
            ("Do I own the app?", "Yes. After the final payment, the app, its code and its data belong to you.")],
}


def wa(co, text):
    return f'https://wa.me/{co["whatsapp"]}?text={urllib.parse.quote(text)}'


def lis(items):
    return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>"


def changes(p):
    n = p["free_changes"]
    return f'<p class="fc">{n} round{"s" if n > 1 else ""} of free changes</p>'


class Product:
    """One half of the page: its texts (t), settings and plans."""

    def __init__(self, t, c, s):
        self.t, self.c, self.co, self.plans = t, c, c["company"], s["plans"]
        self.explain, self.chooser, self.run = s["explain"], s["chooser"], s["running"]
        self.calc, self.extras, self.care = s["calc"], s["extras"], s["care"]
        self.app = t is APP

    def at(self, pid):
        return next(i for i, p in enumerate(self.plans) if p["id"] == pid)

    def needs(self, i):
        """Running costs that plan i has: (item, included in the price?)."""
        return [(x, bool(x.get("care") and self.plans[i].get("care_months"))) for x in self.run["items"] if i >= self.at(x.get("from", self.plans[0]["id"]))]

    def ready(self, p):
        return f'Built in {p["days"]}, then Play Store testing' if self.app else f'Ready in {p["days"]}'

    def note(self, i):
        p = self.plans[i]
        out = [x["short"] for x, inc in self.needs(i) if not inc]
        if "orders" in p["channels"]:
            out.append("payment gateway fee")
        free = "".join(f' {x["short"].capitalize()} is included for {p["care_months"]} months.' for x, inc in self.needs(i) if inc)
        return f'<b>Extra:</b> {", ".join(out)}{", GST" if self.co["gst_registered"] else ""}.{free}'

    def cta(self, p):
        return wa(self.co, f'Hi {self.co["name"]}, I am interested in the {p["name"]} plan ({inr(p["price"])}) for my business.')

    def steps(self, p):
        t, n, half = self.t, p["free_changes"], p["price"] // 2
        login = "booking" in p["channels"]
        s = [f"<b>See a free design.</b> Send us your business name on WhatsApp. {t['design']} No payment.",
             f"<b>Say yes and pay half.</b> You pay {inr(p['price'] - half)} to start. We send you a QR code on WhatsApp; scan it with any UPI app.",
             "<b>Send us your details.</b> We give you a simple list to fill in. You don't need any technical knowledge.",
             f"<b>Check it on your phone.</b> {t['preview']} The {t['thing']} is ready in {E(p['days'])}, once we have your advance and details.",
             f"<b>Ask for changes.</b> You have {n} round{'s' if n > 1 else ''} of free changes. One round is one list of everything you want changed."]
        if not self.app:
            return s + [f"<b>Pay the rest and go live.</b> You pay {inr(half)} by UPI in the same way. We put the website online and hand it over to you"
                        + (", with your login and a short guide." if login else ".")]
        return s + ["<b>Open your Google Play account.</b> We guide you on a call. You use your own ID and card, and give us access to upload the app.",
                    f"<b>Pay the rest.</b> You pay {inr(half)} by UPI in the same way, before we send the app to Google.",
                    "<b>Test with 12 people.</b> A new personal account needs 12 people with Android phones to keep the app for 14 days. We send you the link to share with them.",
                    "<b>Go live on the Play Store.</b> We send the app for Google's review and fix anything they ask for in our work. Then we hand it over"
                    + (", with your login and a short guide." if login else ".")]

    def needed(self, p):
        need = ["Your logo, if you have one", "About 10 photos", "Your services and prices", "Your timings, address and phone number"]
        if self.app:
            need += ["Your ID and a bank card that works for international payments, to open your own Google Play account", "12 people with Android phones for the test, such as family, staff and regular customers"]
        if "orders" in p["channels"]:
            need += ["Product photos, prices and stock", "Your PAN and bank details, given only to the payment company, to open your payment account"]
        if "loyalty" in p["channels"]:
            need.append("Names of the staff who need a login, and your rules for points")
        if p.get("care_months"):
            need.append("Someone who can check the second language")
        return need

    def after(self, i):
        p, up = self.plans[i], self.run.get("yearly_update")
        yearly = [x["range"] for x, inc in self.needs(i) if not x.get("once") and not inc]
        lo, hi = sum(a for a, _ in yearly) + (up or 0), sum(b for _, b in yearly) + (up or 0)
        month = f"{self.care['name']} at {inr(self.care['month'])} a month"
        if p.get("care_months"):
            own = "arrange your own server and updates" if self.app else "your own hosting"
            s = (f"From the second year you choose {month}, or {own}." if self.app
                 else f"From the second year you pay for the domain, and either the {month} or {own}.")
            if yearly and self.app:
                s += f" The website's domain name, about {inr(yearly[0][0])} to {inr(yearly[0][1])} a year, is also extra."
        elif self.app:
            what = "the server and Google's yearly update" if yearly else "Google's yearly update"
            s = f"From the second year you pay for {what}, about {inr(lo)}{f' to {inr(hi)}' if hi > lo else ''} a year."
        else:
            s = f"From the second year you pay only for hosting and domain, about {inr(lo)} to {inr(hi)} a year."
        if "orders" in p["channels"]:
            s += " The payment company also keeps about 2% + GST of each online payment."
        return s + (" GST is extra." if self.co["gst_registered"] else " We don't charge GST on our price.")

    def details(self, i):
        """The full plain-words view of one plan, opened from its card (or by a link such as /india/#growth)."""
        plans, p = self.plans, self.plans[i]

        def group(q, title):
            return f"<h4>{E(title)}</h4><dl>" + "".join(f"<dt>{E(a)}</dt><dd>{E(self.explain[a])}</dd>" for a in q["adds"]) + "</dl>"

        first = group(p, f"What {p['name']} adds" if i else "What you get")
        rest = "".join(group(q, f"From {q['name']}") for q in reversed(plans[:i]))
        if rest:
            rest = f"<details><summary>Also included: everything in {E(plans[i - 1]['name'])}</summary>{rest}</details>"
        cost, lo, hi = f'<div><span>{E(p["name"])} plan, one time</span><span>{inr(p["price"])}</span></div>', p["price"], p["price"]
        for x, inc in self.needs(i):
            a, b = x["range"]
            cost += f'<div><span>{E(x["name"])}</span><span>{"Included" if inc else f"{inr(a)} to {inr(b)}"}</span></div>'
            lo, hi = lo + (0 if inc else a), hi + (0 if inc else b)
        cost += f'<div class="tot"><span>First year, about</span><span>{inr(lo)} to {inr(hi)}</span></div>'
        no = ""
        if i + 1 < len(plans):
            up = plans[i + 1]
            no = f'<h4>Not in this plan</h4><p>These start from {E(up["name"])}, {inr(up["price"])}:</p>' + lis(up["adds"]).replace("<ul>", '<ul class="no">')
        return (f'<dialog id="{p["id"]}" aria-labelledby="h-{p["id"]}"><div class="dh"><div><h3 id="h-{p["id"]}">{E(p["name"])}</h3><p>{E(p["for"])}</p></div>'
                f'<button type="button" class="x" aria-label="Close">Close</button></div><div class="db"><p class="pr">{inr(p["price"])}</p>{first}{rest}'
                f'<h4>What you pay in the first year</h4><div class="sum">{cost}</div><p class="ex">{self.after(i)}</p>'
                f'<h4>What happens, step by step</h4><ol>{"".join(f"<li>{s}</li>" for s in self.steps(p))}</ol>'
                f"<h4>What we need from you</h4>{lis(self.needed(p))}{no}</div>"
                f'<div class="df"><a class="b" href="{self.cta(p)}">Choose {E(p["name"])} on WhatsApp</a></div></dialog>')

    def build(self, hidden):
        """Returns the filled parts of india-panel.html, the plan dialogs and the data for the script."""
        c, co, t, plans, ch = self.c, self.co, self.t, self.plans, self.chooser
        top, below, month = plans[-1], plans[-2], self.care["month"]
        rows = [(f'{below["name"]} plan', below["price"]), (f'{self.care["name"]}, {top["care_months"]} months at {inr(month)}', month * top["care_months"])]
        if top.get("bundle"):
            w = next(p for p in c["india_plans"] if p["id"] == top["bundle"])
            rows.append((f'{w["name"]} website plan', w["price"]))
        separate = sum(n for _, n in rows)
        cards = "".join(
            f'<article><h3>{E(p["name"])}</h3><p class="pr">{inr(p["price"])}</p><p class="for">{E(p["for"])}</p>'
            + (f'<p class="plus">Everything in {E(plans[i - 1]["name"])}, plus:</p>' if i else '<p class="plus">You get:</p>')
            + lis(p["adds"]) + changes(p) + f'<p class="t">{E(self.ready(p))}</p><p class="ex">{self.note(i)}</p>'
            f'<a class="b line" href="#{p["id"]}">See {E(p["name"])} details</a></article>'
            for i, p in enumerate(plans[:-1]))
        words = {"thing": t["thing"], "parts": "screens" if self.app else "pages", "top": top["name"], "care": self.care["name"], "care_month": inr(month)}
        data = {"k": t["k"], "plans": [{**{k: p.get(k) for k in ("id", "name", "price", "adds", "channels", "care_months")}, "ready": self.ready(p), "note": self.note(i),
                           "extra": sum(x["typical"] for x, inc in self.needs(i) if not inc)} for i, p in enumerate(plans)],
                "gateway": self.run["gateway_percent"], "keys": [q[0] for q in self.calc], "store": t["store"], "needs": ch["needs"],
                "businesses": ch["businesses"], "care": month, "careName": self.care["name"], "wa": co["whatsapp"], "company": co["name"]}
        vals = {
            "id": t["id"], "k": t["k"], "hidden": " hidden" if hidden else "",
            **{f"t_{k}": E(t[k]) for k in ("free", "choose", "want", "costs", "end")}, "t_samples": t["samples"],
            "count": str(len(plans)),
            "top_name": E(top["name"]), "top_price": inr(top["price"]), "top_for": E(top["for"]), "top_adds": lis(top["adds"]), "top_id": top["id"],
            "top_changes": changes(top), "top_ready": E(self.ready(top)), "top_extra": f'<p class="ex">{self.note(len(plans) - 1)}</p>', "below_name": E(below["name"]),
            "sum_rows": "".join(f"<div><span>{E(a)}</span><span>{inr(n)}</span></div>" for a, n in rows), "separate": inr(separate), "saving": inr(separate - top["price"]),
            "cards": cards,
            "biz": "".join(f'<button type="button" data-b="{i}" aria-pressed="false">{E(b["name"])}</button>' for i, b in enumerate(ch["businesses"])),
            "needs": "".join(f'<label for="{t["k"]}n-{k}"><input type="checkbox" id="{t["k"]}n-{k}" data-n="{k}"><span>{E(n["text"])}</span></label>' for k, n in ch["needs"].items()),
            "questions": "".join(f'<label class="q" for="{t["k"]}{k}"><span>{E(q)}<small>{E(who)}</small></span><input id="{t["k"]}{k}" inputmode="numeric" value="{n}"></label>' for k, q, who, n in self.calc),
            "extras": "".join(f'<tr><th scope="row">{E(x["name"])}</th><td><b>{E(x["cost"])}</b><br>{E(x["note"])}</td></tr>' for x in self.extras),
            "faq": "\n".join(f"<details><summary>{E(q.format(**words))}</summary><p>{E(a.format(**words))}</p></details>" for q, a in t["faq"]),
            "terms": E(c["payment_terms_india"]), "phone": E(co["whatsapp"]),
            "mockup": wa(co, f'Hi {co["name"]}, {t["mockup"]}'),
        }
        html_ = fill("india-panel.html", vals)
        return html_.split("<!--split-->"), "".join(self.details(i) for i in range(len(plans))), data


def fill(template, vals):
    page = (ROOT / "templates/site" / template).read_text(encoding="utf-8")
    for k, v in vals.items():
        page = page.replace("{{" + k + "}}", v)
    return page


def build():
    c, a = cfg(), load_yaml("config/india-apps.yaml")
    co = c["company"]
    web = {k: c[f"india_{k}"] for k in ("plans", "explain", "chooser", "running", "calc", "extras")}
    web["care"] = {"name": c["care_plan"]["name"], "month": c["care_plan"]["inr_month"]}
    products = [Product(WEB, c, web)] + ([Product(APP, c, a)] if a["live"] else [])
    parts = [p.build(hidden=i > 0) for i, p in enumerate(products)]
    switch = ""
    if len(products) > 1:
        switch = ('<div class="sw" role="group" aria-label="What do you need?">'
                  + "".join(f'<button type="button" data-sw="{p.t["id"]}" aria-pressed="{"false" if i else "true"}">{p.t["kind"]}</button>' for i, p in enumerate(products))
                  + f'</div><p class="lead">Want new customers to find you? Choose {products[0].t["kind"]}. Do your customers come back often? Choose {products[1].t["kind"]}.</p>')
    icon = (ROOT / "assets/icon.svg").read_text(encoding="utf-8").strip()
    first, _, rest = co["name"].partition(" ")
    byline = f'<small>{E(co["byline"])}</small>' if co.get("byline") else ""
    kinds = [products[0].t["kind"]] + [p.t["kind"] for p in products[1:]]
    page = fill("india.html", {
        "logo": icon.replace("<svg ", '<svg aria-hidden="true" ', 1) + f'<span><b>{E(first)} <i>{E(rest)}</i></b>{byline}</span>',
        "favicon": "data:image/svg+xml," + urllib.parse.quote(icon), "root": "../", "kinds": " and ".join(kinds), "switch": switch,
        "from": inr(min(p.plans[0]["price"] for p in products)), "phone": E(co["whatsapp"]),
        "emails": "<br>".join(f'<a href="mailto:{E(m)}">{E(m)}</a>' for m in (co["email"], co.get("email_2")) if m),
        "lefts": "".join(h[0] for h, _, _ in parts), "bests": "".join(h[1] for h, _, _ in parts), "bodies": "".join(h[2] for h, _, _ in parts),
        "dialogs": "".join(d for _, d, _ in parts),
        "data": json.dumps({p.t["id"]: d for p, (_, _, d) in zip(products, parts)}).replace("<", "\\u003c"),
    })
    out = ROOT / "site/india/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build())
