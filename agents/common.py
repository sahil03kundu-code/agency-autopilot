"""Shared helpers: config, paths, tiny templating. Standard library + PyYAML only."""
import datetime as dt
import json
import os
import pathlib
import re
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"


def cfg():
    return yaml.safe_load((ROOT / "config/business.yaml").read_text(encoding="utf-8"))


def load_yaml(rel):
    return yaml.safe_load((ROOT / rel).read_text(encoding="utf-8"))


def inr(n):
    """15000 -> ₹15,000 (Indian grouping)."""
    s = str(int(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = re.sub(r"(\d)(?=(\d{2})+$)", r"\1,", head)
        s = head + "," + tail
    return "₹" + s


def money(n, cur=None):
    """Format a price in the configured currency: 199 -> $199, 15000 -> ₹15,000."""
    cur = cur or cfg().get("currency", "INR")
    return inr(n) if cur == "INR" else "$" + f"{int(n):,}"


def fill(text, extra=None):
    """Replace {company.name}, {tier.launch.price_from} and {key} placeholders."""
    c = cfg()
    flat = {}
    for k, v in c["company"].items():
        flat[f"company.{k}"] = v
    for t in c["tiers"]:
        flat[f"tier.{t['id']}.name"] = t["name"]
        flat[f"tier.{t['id']}.price_from"] = money(t["price_from"], c.get("currency"))
        flat[f"tier.{t['id']}.days"] = t["days"]
    flat["care.price"] = money(c["care_plan"]["price_month"], c.get("currency"))
    flat["wa_link"] = f"https://wa.me/{c['company']['whatsapp']}"
    flat.update(extra or {})
    return re.sub(r"\{([\w.]+)\}", lambda m: str(flat.get(m.group(1), m.group(0))), text)


def today():
    # India time, so "today" matches the owner's day
    return (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()


def http(method, url, data=None, headers=None):
    body = None
    headers = dict(headers or {})
    if data is not None:
        body = json.dumps(data).encode()
        headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
        return json.loads(raw) if raw.strip().startswith(("{", "[")) else raw


def env(name):
    v = os.environ.get(name, "").strip()
    return v or None
