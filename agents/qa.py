"""QA agent: checks a live site before you deliver it. Zero AI tokens, standard library only.

python agents/qa.py https://client-site.netlify.app
Exit code 1 if anything must be fixed. Use with Lighthouse in the QA workflow for speed scores.
"""
import html.parser
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (site-qa)"}


class P(html.parser.HTMLParser):
    def __init__(s):
        super().__init__()
        s.title = s.inh1 = None
        s.meta, s.links, s.imgs_no_alt, s.h1 = {}, set(), 0, 0
        s.intitle = False

    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == "title":
            s.intitle = True
        if tag == "meta" and a.get("name"):
            s.meta[a["name"].lower()] = a.get("content", "")
        if tag == "a" and a.get("href"):
            s.links.add(a["href"])
        if tag == "img" and not a.get("alt"):
            s.imgs_no_alt += 1
        if tag == "h1":
            s.h1 += 1

    def handle_endtag(s, tag):
        if tag == "title":
            s.intitle = False

    def handle_data(s, d):
        if s.intitle:
            s.title = (s.title or "") + d


def status(url):
    for m in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=m, headers=UA), timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if m == "GET":
                return e.code
        except Exception:
            if m == "GET":
                return 0
    return 0


def check(url):
    fails, warns, ok = [], [], []
    t = time.time()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        body = r.read()
    secs = time.time() - t
    p = P()
    p.feed(body.decode("utf-8", "replace"))
    (ok if url.startswith("https://") else fails).append("HTTPS")
    (ok if p.title and len(p.title.strip()) > 5 else fails).append("Page title")
    (ok if p.meta.get("description") else warns).append("Meta description (Google snippet)")
    (ok if "viewport" in p.meta else fails).append("Mobile viewport tag")
    (ok if p.h1 == 1 else warns).append(f"Exactly one H1 (found {p.h1})")
    (ok if not p.imgs_no_alt else warns).append(f"Images with alt text ({p.imgs_no_alt} missing)")
    (ok if len(body) < 500_000 else warns).append(f"HTML size {len(body)//1024} KB")
    (ok if secs < 2 else warns).append(f"Response time {secs:.1f}s")
    hrefs = " ".join(p.links)
    (ok if "tel:" in hrefs else warns).append("Tap-to-call link")
    (ok if "wa.me" in hrefs else warns).append("WhatsApp link")
    broken = []
    for h in list(p.links)[:60]:
        if h.startswith(("#", "tel:", "mailto:", "javascript:", "https://wa.me", "https://www.google.com/maps")):
            continue
        full = urllib.parse.urljoin(url, h)
        code = status(full)
        if code >= 400 or code == 0:
            broken.append(f"{full} ({code or 'no response'})")
    (fails if broken else ok).append("Links work" + (": " + ", ".join(broken) if broken else ""))
    return fails, warns, ok


if __name__ == "__main__":
    url = sys.argv[1]
    f, w, o = check(url)
    print(f"# QA report for {url}\n")
    for title, items, mark in (("Must fix", f, "❌"), ("Should fix", w, "⚠️"), ("Passed", o, "✅")):
        if items:
            print(f"## {title}\n" + "\n".join(f"- {mark} {i}" for i in items) + "\n")
    print("Before delivery: open it on your own phone and click every button. The agent can't replace that.")
    sys.exit(1 if f else 0)
