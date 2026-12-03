"""Content agent: plans 2 posts a day (morning + evening) from the post bank. Zero AI tokens.

python agents/content.py                 -> content/week-<next monday>.yaml (7 days, 14 posts)
python agents/content.py 2026-12-04 3    -> 3 days starting that date
"""
import datetime as dt
import sys

import yaml

from common import CONTENT, cfg, fill, load_yaml, today

HASHTAGS = "#{city} #{niche} #smallbusiness #website #webdesign #madeinindia"


def plan(start, days=7):
    c = cfg()
    bank = load_yaml("templates/posts.yaml")
    week_no = start.isocalendar()[1]
    tags = HASHTAGS.format(city=c["company"]["city"].replace(" ", "").lower(),
                           niche=c["company"]["niche"].replace(" ", "").lower())
    used = {}
    posts = []
    for d in range(days):
        day = start + dt.timedelta(days=d)
        for slot in ("morning", "evening"):
            s = c["schedule"][slot]
            theme = s["themes"][day.weekday()]
            k = used.get(theme, 0)
            used[theme] = k + 1
            options = bank[theme]
            p = options[(week_no * 3 + k) % len(options)]  # rotates so weeks differ
            posts.append({
                "date": day.isoformat(), "time": s["time"], "slot": slot, "theme": theme,
                "card": fill(p["card"]),
                "caption": fill(p["caption"]) + "\n\n" + tags,
                "image": f"cards/{day.isoformat()}-{'am' if slot == 'morning' else 'pm'}.png",
            })
    return {"week_of": start.isoformat(), "posts": posts}


def main():
    if len(sys.argv) > 1:
        start = dt.date.fromisoformat(sys.argv[1])
    else:
        t = today()
        start = t + dt.timedelta(days=7 - t.weekday())
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    CONTENT.mkdir(exist_ok=True)
    out = CONTENT / f"week-{start.isoformat()}.yaml"
    out.write_text("# Edit anything below; delete a post to skip it.\n"
                   + yaml.safe_dump(plan(start, days), allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    print(out.relative_to(CONTENT.parent))


if __name__ == "__main__":
    main()
