"""Posting agent: publishes today's approved post through official APIs only.

Approved = the post is in a content/week-*.yaml file on the main branch (you merged the weekly PR).
A channel only posts when it is switched on in config/business.yaml AND its keys are set.
Otherwise it runs dry and prints what it would post, so the digest can show it for manual posting.
Never likes, comments, follows or sends DMs.
"""
import json
import sys
import time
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


def image_is_public(img):
    try:
        with urllib.request.urlopen(urllib.request.Request(img, method="HEAD"), timeout=20) as r:
            return r.status == 200 and r.headers.get("Content-Type", "").startswith("image/")
    except Exception:
        return False


def instagram(p, img):
    """Two ways in, both free:
    IG_TOKEN            -> Instagram API with Instagram Login (no Facebook Page needed). Recommended.
    FB_PAGE_TOKEN + IG_USER_ID -> Instagram linked to a Facebook Page."""
    tok = env("IG_TOKEN")
    if tok:
        base = "https://graph.instagram.com/" + (env("GRAPH_VERSION") or "v23.0")
        ig = env("IG_USER_ID") or http("GET", f"{base}/me?fields=user_id&access_token={tok}")["user_id"]
    else:
        base, ig, tok = GRAPH, env("IG_USER_ID"), env("FB_PAGE_TOKEN")
        if tok and not ig and env("FB_PAGE_ID"):  # Instagram linked to the Facebook Page: look it up
            ig = (http("GET", f"{GRAPH}/{env('FB_PAGE_ID')}?fields=instagram_business_account&access_token={tok}")
                  .get("instagram_business_account") or {}).get("id")
    if not (ig and tok):
        return "skipped: add IG_TOKEN, or link Instagram to your Facebook Page (see README)"
    if not image_is_public(img):
        return f"FAILED: image not found at {img}. Is the landing site deployed and site_url set in the config?"
    c = form_post(f"{base}/{ig}/media", {"image_url": img, "caption": p["caption"], "access_token": tok})
    for _ in range(10):  # wait until Instagram has fetched the image
        st = http("GET", f"{base}/{c['id']}?fields=status_code&access_token={tok}").get("status_code")
        if st in ("FINISHED", None):
            break
        if st == "ERROR":
            return "FAILED: Instagram could not process the image"
        time.sleep(3)
    r = form_post(f"{base}/{ig}/media_publish", {"creation_id": c["id"], "access_token": tok})
    return f"posted (id {r.get('id')})"


def refresh_instagram_token():
    """Keeps the 60-day Instagram token alive. Safe to run weekly; returns days left or an error."""
    tok = env("IG_TOKEN")
    if not tok:
        return None
    try:
        r = http("GET", "https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=" + tok)
        days = int(r.get("expires_in", 0)) // 86400
        note = "" if r.get("access_token") == tok else " (a NEW token was issued: update the IG_TOKEN secret)"
        return f"Instagram token refreshed, valid {days} more days{note}"
    except Exception as e:
        return f"Instagram token refresh FAILED: {e}. Make a new token (README) before it expires."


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
