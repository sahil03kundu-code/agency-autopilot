"""Content agent: plans next week's posts from the post bank. Zero AI tokens.

python agents/content.py            -> writes content/week-<monday>.yaml for next week
python agents/content.py 2026-12-07 -> for the week starting that Monday
"""
import datetime as dt
import sys

import yaml

from common import CONTENT, cfg, fill, load_yaml, today

HASHTAGS = "#{city} #{niche} #smallbusiness #website #madeinindia"


def plan(monday):
    c = cfg()
    bank = load_yaml("templates/posts.yaml")
    week_no = monday.isocalendar()[1]
    tags = HASHTAGS.format(city=c["company"]["city"].replace(" ", "").lower(),
                           niche=c["company"]["niche"].replace(" ", "").lower())
    posts = []
    for i, theme in enumerate(c["themes"][:6]):
        options = bank[theme]
        p = options[week_no % len(options)]
        day = monday + dt.timedelta(days=i)
        posts.append({
            "date": day.isoformat(),
            "theme": theme,
            "card": fill(p["card"]),
            "caption": fill(p["caption"]) + "\n\n" + tags,
            "image": f"cards/{day.isoformat()}.png",
        })
    return {"week_of": monday.isoformat(), "posts": posts}


def main():
    if len(sys.argv) > 1:
        monday = dt.date.fromisoformat(sys.argv[1])
    else:
        t = today()
        monday = t + dt.timedelta(days=7 - t.weekday())
    CONTENT.mkdir(exist_ok=True)
    out = CONTENT / f"week-{monday.isoformat()}.yaml"
    data = plan(monday)
    out.write_text("# Edit anything below, delete a post to skip that day. Merging the PR approves the week.\n"
                   + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    print(out.relative_to(CONTENT.parent))


if __name__ == "__main__":
    main()
