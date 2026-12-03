"""Client communication agent: fills a message template and gives you a one-tap WhatsApp link.

python agents/comms.py preview_ready --client "Dr. Rao" --link https://... [--phone 9198...] [--amount ₹12,500]
"""
import argparse
import urllib.parse

from common import fill, load_yaml


def message(kind, client, link="", amount="", phone=""):
    text = fill(load_yaml("templates/messages.yaml")[kind], {"client": client, "link": link, "amount": amount})
    wa = f"https://wa.me/{phone}?text={urllib.parse.quote(text)}" if phone else ""
    return text, wa


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("kind", choices=list(load_yaml("templates/messages.yaml")))
    a.add_argument("--client", required=True)
    a.add_argument("--link", default="")
    a.add_argument("--amount", default="")
    a.add_argument("--phone", default="")
    x = a.parse_args()
    text, wa = message(x.kind, x.client, x.link, x.amount, x.phone)
    print(text)
    if wa:
        print("\nOpen to send on WhatsApp:\n" + wa)
