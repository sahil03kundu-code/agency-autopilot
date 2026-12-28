"""Builds the company's own landing page into site/ from config/business.yaml, plus post image cards.
Netlify / Cloudflare Pages run this on every push (build command in README)."""
from build import render
from india import build as build_india
from cards import main as draw_cards
from pack import build as build_pack
import shutil
from common import ROOT, cfg, money as inr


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
        "headline": f'Websites for {co["niche"]} anywhere in the world, live in a week',
        "subheadline": f'Fast, mobile-friendly sites that bring you calls, bookings and enquiries. Fixed price, from {inr(c["tiers"][0]["price_from"])}.',
        "description": co["tagline"],
        "whatsapp": co["whatsapp"], "whatsapp_text": f'Hi {co["name"]}, I want a website for my {co["niche_singular"]}.',
        "email": co["email"], "city": co["city"], "instagram": co.get("instagram", ""),
        "extra_buttons": [{"label": "Get a free quote", "url": "#quote"}] + ([{"label": "See our work", "url": "#work"}] if c.get("portfolio") else []),
        "quote_form": True,
        "bar_extra": [{"label": "Free quote", "url": "#quote"}],
        "services_title": "Simple, fixed prices", "services": services,
        "services_link": {"label": "Business in India? See our rupee plans", "url": "india/"} if c.get("india_plans") else None,
        "steps_title": "How it works",
        "steps": [["Tell us about your business", "Fill the 1 minute form or WhatsApp us."],
                  ["20 minute call", "We understand what you need and send a fixed quote."],
                  ["We build", f'Your site is ready to review in about {c["tiers"][0]["days"]}.'],
                  ["You approve, we launch", "Two rounds of changes included. Then it's live."]],
        "portfolio": c.get("portfolio") or [], "portfolio_title": c.get("portfolio_title", "Recent work"),
        "portfolio_intro": c.get("portfolio_intro", ""),
        "about": f'{co["name"]} is run by {co["owner"]} from {co.get("based_in", "India")} and works with clients worldwide, fully online. We build websites and apps for small businesses at a fair, fixed price.{ai}',
        "faq": [["How do I pay?", c["payment_terms"]],
                ["Do I own the website?", "Yes. Once the final payment is made, the site, domain and content are yours."],
                ["What do you need from me?", "Your logo, about 10 photos, your services and prices, and your timings."],
                ["Can I update it myself later?", "Yes on the Business plan, or we do it for you on the Care plan."]],
        "cta_title": "Prefer to talk?", "cta_text": "Message us on WhatsApp. We usually reply within minutes.",
    }


def main():
    out = ROOT / "site/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(agency_site()), encoding="utf-8")
    if (ROOT / "samples").is_dir():  # portfolio demo sites, served at /work/
        shutil.copytree(ROOT / "samples", ROOT / "site/work", dirs_exist_ok=True)
    if cfg().get("india_plans"):
        for page in build_india():
            print(page)
    draw_cards()
    print(build_pack(), "posts in the posting pack")
    print(out)


if __name__ == "__main__":
    main()
