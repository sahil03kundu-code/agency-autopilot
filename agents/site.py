"""Builds the company's own landing page into site/ from config/business.yaml, plus post image cards.
Netlify / Cloudflare Pages run this on every push (build command in README)."""
from build import render
from cards import main as draw_cards
from pack import build as build_pack
from common import ROOT, cfg, inr


def agency_site():
    c = cfg()
    co = c["company"]
    services = [{"name": t["name"], "price": f'{inr(t["price_from"])} – {inr(t["price_to"])}',
                 "desc": t["days"], "includes": t["includes"]} for t in c["tiers"]]
    cp = c["care_plan"]
    services.append({"name": cp["name"], "price": f'{inr(cp["price_month"])} / month', "includes": cp["includes"]})
    ai = (" We use AI agents for the repetitive work and a person checks every page before it goes live."
          if co.get("open_about_ai") else "")
    return {
        "name": co["name"], "tagline": co["tagline"], "brand": co["brand_color"], "ink": co["ink_color"],
        "headline": f'Websites for {co["niche"]} in {co["city"]}, live in a week',
        "subheadline": f'Fast, mobile-friendly sites that bring you calls and WhatsApp enquiries. From {inr(c["tiers"][0]["price_from"])}.',
        "description": co["tagline"],
        "whatsapp": co["whatsapp"], "whatsapp_text": f'Hi {co["name"]}, I want a website for my {co["niche_singular"]}.',
        "email": co["email"], "city": co["city"], "instagram": co.get("instagram", ""),
        "extra_buttons": [{"label": "Get a free quote", "url": co["lead_form_url"]}],
        "bar_extra": [{"label": "Free quote", "url": co["lead_form_url"]}],
        "services_title": "Simple, fixed prices", "services": services,
        "steps_title": "How it works",
        "steps": [["Tell us about your business", "Fill the 1 minute form or WhatsApp us."],
                  ["20 minute call", "We understand what you need and send a fixed quote."],
                  ["We build", f'Your site is ready to review in about {c["tiers"][0]["days"]}.'],
                  ["You approve, we launch", "Two rounds of changes included. Then it's live."]],
        "portfolio": c.get("portfolio") or [],
        "about": f'{co["name"]} is run by {co["owner"]} in {co["city"]}. We build websites and apps for small businesses at a fair, fixed price.{ai}',
        "faq": [["How do I pay?", c["payment_terms"]],
                ["Do I own the website?", "Yes. Once the final payment is made, the site, domain and content are yours."],
                ["What do you need from me?", "Your logo, about 10 photos, your services and prices, and your timings."],
                ["Can I update it myself later?", "Yes on the Business plan, or we do it for you on the Care plan."]],
        "cta_title": "Get your free quote", "cta_text": "Tell us about your business. We reply within minutes on WhatsApp or email.",
    }


def main():
    out = ROOT / "site/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(agency_site()), encoding="utf-8")
    draw_cards()
    print(build_pack(), "posts in the posting pack")
    print(out)


if __name__ == "__main__":
    main()
