"""Proposal agent: drafts a quote from your price book. Zero AI tokens. YOU check and send it.

python agents/proposal.py --client "Sample Dental Care" --tier launch --price 25000 --notes "Add a booking form"
For a client in India use a rupee plan: --tier growth --price 25000 (starter, basic, growth, pro, premium).
Add --issue 12 inside GitHub Actions to post the draft as a comment on lead #12.
"""
import argparse
import re

from common import ROOT, cfg, fill, money, today


def draft(client, tier_id, price, notes="", currency=None):
    c = cfg()
    plans = c.get("india_plans", [])
    t = next(x for x in c["tiers"] + plans if x["id"] == tier_id)
    care = c["care_plan"]
    care_name, extras = care["name"], "Domain name and any paid third-party services."
    if t in plans:  # fixed rupee plan: list everything it builds on, and what is paid to others
        cur = "INR"
        lo = hi = t["price"]
        upto = plans[:plans.index(t) + 1]
        t = {**t, "includes": t["adds"] + [f"Everything in {p['name']}: " + "; ".join(p["adds"]) for p in reversed(upto[:-1])]}
        extras = "\n".join(f"- {e['name']}: {e['cost']}. {e['note']}" for e in c["india_extras"])
        if t.get("care_months"):
            care_name += f" after your first {t['care_months']} months"
    else:
        cur = currency or c.get("currency", "USD")
        lo, hi = (t["inr_from"], t["inr_to"]) if cur == "INR" else (t["price_from"], t["price_to"])
    inr = lambda n: money(n, cur)  # noqa: E731
    if not (lo <= price <= hi):
        print(f"Note: {inr(price)} is outside your {t['name']} range {inr(lo)}–{inr(hi)}.")
    n = t.get("free_changes", 2)
    ai = ("We use AI tools to speed up design and coding; a person reviews and tests everything before you see it."
          if c["company"].get("open_about_ai") else "")
    tpl = (ROOT / "templates/proposal.md").read_text(encoding="utf-8")
    return fill(tpl, {"client": client, "date": today().strftime("%d %b %Y"), "tier_name": t["name"],
                      "tier_days": t["days"], "includes": "\n".join(f"- {i}" for i in t["includes"]),
                      "notes": notes or "None", "price": inr(price), "half": inr(price - price // 2), "rest": inr(price // 2),
                      "payment_terms": c["payment_terms_india"] if t["id"] in [p["id"] for p in plans] else c["payment_terms"],
                      "tax_line": "GST is not charged." if cur == "INR" and not c["company"]["gst_registered"] else "Taxes extra where applicable.",
                      "pay_step": "we'll send the UPI QR code for the advance" if t["id"] in [p["id"] for p in plans] else "we'll send the advance payment link", "care_name": care_name, "extras": extras,
                      "rounds": f"{n} round{'s' if n > 1 else ''}",
                      "care.price": money(care["inr_month"] if cur == "INR" else care["price_month"], cur), "ai_line": ai})


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--client", required=True)
    a.add_argument("--tier", required=True, choices=[t["id"] for t in cfg()["tiers"] + cfg().get("india_plans", [])])
    a.add_argument("--price", required=True, type=int)
    a.add_argument("--notes", default="")
    a.add_argument("--currency", choices=["USD", "INR"], help="default: currency in the config")
    a.add_argument("--issue", type=int)
    x = a.parse_args()
    md = draft(x.client, x.tier, x.price, x.notes, x.currency)
    if x.issue:
        import gh
        gh.comment(x.issue, "**Draft proposal. Check it, then send it to the client yourself.**\n\n" + md)
        gh.call("POST", f"/issues/{x.issue}/labels", {"labels": ["stage:proposal-draft"]})
    out = ROOT / "proposals" / (re.sub(r"[^a-z0-9]+", "-", x.client.lower()).strip("-") + f"-{today()}.md")
    out.parent.mkdir(exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(md)
