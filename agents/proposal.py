"""Proposal agent: drafts a quote from your price book. Zero AI tokens. YOU check and send it.

python agents/proposal.py --client "Sample Dental Care" --tier launch --price 25000 --notes "Add a booking form"
Add --issue 12 inside GitHub Actions to post the draft as a comment on lead #12.
"""
import argparse
import re

from common import ROOT, cfg, fill, money, today


def draft(client, tier_id, price, notes="", currency=None):
    c = cfg()
    t = next(x for x in c["tiers"] if x["id"] == tier_id)
    cur = currency or c.get("currency", "USD")
    lo, hi = (t["inr_from"], t["inr_to"]) if cur == "INR" else (t["price_from"], t["price_to"])
    inr = lambda n: money(n, cur)  # noqa: E731
    if not (lo <= price <= hi):
        print(f"Note: {inr(price)} is outside your {t['name']} range {inr(lo)}–{inr(hi)}.")
    ai = ("We use AI tools to speed up design and coding; a person reviews and tests everything before you see it."
          if c["company"].get("open_about_ai") else "")
    tpl = (ROOT / "templates/proposal.md").read_text(encoding="utf-8")
    return fill(tpl, {"client": client, "date": today().strftime("%d %b %Y"), "tier_name": t["name"],
                      "tier_days": t["days"], "includes": "\n".join(f"- {i}" for i in t["includes"]),
                      "notes": notes or "None", "price": inr(price), "half": inr(price / 2),
                      "payment_terms": c["payment_terms"], "care_name": c["care_plan"]["name"], "ai_line": ai})


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--client", required=True)
    a.add_argument("--tier", required=True, choices=[t["id"] for t in cfg()["tiers"]])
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
