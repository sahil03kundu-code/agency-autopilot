"""Daily digest agent: runs the posting agent, then opens one GitHub issue with everything you need
to do today (GitHub emails it to you). Closes yesterday's digest. Zero AI tokens."""
import datetime as dt
import os
import sys

import gh
from common import cfg
from posting import refresh_instagram_token, run

STAGES = [("stage:new", "New, reply or call", 1), ("stage:call-booked", "Call booked", 0),
          ("stage:proposal-sent", "Proposal sent, follow up", 3), ("stage:advance-paid", "Building", 0),
          ("stage:review", "Client reviewing", 2)]


def age_days(i):
    t = dt.datetime.fromisoformat(i["updated_at"].replace("Z", "+00:00"))
    return (dt.datetime.now(dt.timezone.utc) - t).days


def main():
    c = cfg()
    day, post, results = run()
    lines = [f"## Today's post", ""]
    if post:
        img = c["company"]["site_url"].rstrip("/") + "/" + post["image"]
        lines += [f"**{post['card']}**", "", f"![card]({img})", "", "```", post["caption"], "```", ""]
    for k, v in results.items():
        lines.append(f"- {k}: {v}")
    if day.weekday() == 0:
        note = refresh_instagram_token()
        if note:
            lines.append(f"- {note}")
    lines += ["", "## Leads"]
    todo = 0
    for label, name, stale in STAGES:
        items = gh.issues(label)
        if not items:
            continue
        lines.append(f"**{name}** ({len(items)})")
        for i in items:
            flag = " ⚠️ waiting %dd" % age_days(i) if stale and age_days(i) >= stale else ""
            todo += bool(flag)
            lines.append(f"- #{i['number']} {i['title']}{flag}")
    if todo == 0:
        lines.append("Nothing overdue.")
    lines += ["", "Your gates: take calls, approve prices, collect payments, check every delivery.",
              f"cc @{os.environ.get('GITHUB_REPOSITORY_OWNER', '')}"]
    for old in gh.issues("digest"):
        gh.call("PATCH", f"/issues/{old['number']}", {"state": "closed"})
    gh.call("POST", "/issues", {"title": f"Daily digest {day.isoformat()}", "body": "\n".join(lines), "labels": ["digest"]})
    print("\n".join(lines))
    if any(str(v).startswith("FAILED") for v in results.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
