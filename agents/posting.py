"""Posting agent: publishes today's approved post through official APIs only.

Approved = the post is in a content/week-*.yaml file on the main branch (you merged the weekly PR).
A channel only posts when it is switched on in config/business.yaml AND its keys are set.
Otherwise it runs dry and prints what it would post, so the digest can show it for manual posting.
Never likes, comments, follows or sends DMs.
"""
import json
import sys
import urllib.parse
import urllib.request

import yaml

from common import CONTENT, cfg, env, http, today

GRAPH = "https://graph.facebook.com/" + (env("GRAPH_VERSION") or "v23.0")


def todays_post(day):
    for f in sorted(CONTENT.glob("week-*.yaml")):
        for p in yaml.safe_load(f.read_text(encoding="utf-8"))["posts"]:
            if p["date"] == day.isoformat():
                return p
    return None


def form_post(url, params):
    data = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method="POST"), timeout=60) as r:
        return json.loads(r.read().decode())


def facebook(p, img):
    page, tok = env("FB_PAGE_ID"), env("FB_PAGE_TOKEN")
    if not (page and tok):
        return "skipped: FB_PAGE_ID / FB_PAGE_TOKEN not set"
    r = form_post(f"{GRAPH}/{page}/photos", {"url": img, "caption": p["caption"], "access_token": tok})
    return f"posted (id {r.get('post_id') or r.get('id')})"


def instagram(p, img):
    ig, tok = env("IG_USER_ID"), env("FB_PAGE_TOKEN")
    if not (ig and tok):
        return "skipped: IG_USER_ID / FB_PAGE_TOKEN not set"
    c = form_post(f"{GRAPH}/{ig}/media", {"image_url": img, "caption": p["caption"], "access_token": tok})
    r = form_post(f"{GRAPH}/{ig}/media_publish", {"creation_id": c["id"], "access_token": tok})
    return f"posted (id {r.get('id')})"


def linkedin(p, img):
    tok, author = env("LINKEDIN_TOKEN"), env("LINKEDIN_AUTHOR_URN")  # urn:li:person:xxx or urn:li:organization:123
    if not (tok and author):
        return "skipped: LINKEDIN_TOKEN / LINKEDIN_AUTHOR_URN not set"
    site = cfg()["company"]["site_url"]
    body = {"author": author, "commentary": p["caption"] + f"\n\n{site}", "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    http("POST", "https://api.linkedin.com/rest/posts", body, {
        "Authorization": f"Bearer {tok}", "LinkedIn-Version": env("LINKEDIN_VERSION") or "202511",
        "X-Restli-Protocol-Version": "2.0.0"})
    return "posted"


def run(day=None):
    day = day or today()
    p = todays_post(day)
    if not p:
        return day, None, {"all": "no approved post for today (merge the weekly PR, or it's Sunday)"}
    c = cfg()
    img = c["company"]["site_url"].rstrip("/") + "/" + p["image"]
    results = {}
    for name, fn in (("facebook", facebook), ("instagram", instagram), ("linkedin", linkedin)):
        if not c["channels"].get(name):
            results[name] = "off in config: post it by hand from the digest"
            continue
        try:
            results[name] = fn(p, img)
        except Exception as e:  # one channel failing must not stop the others
            results[name] = f"FAILED: {e}"
    return day, p, results


if __name__ == "__main__":
    d, p, res = run()
    print(d, p["card"] if p else "-")
    for k, v in res.items():
        print(f"  {k}: {v}")
    if any(v.startswith("FAILED") for v in res.values()):
        sys.exit(1)
