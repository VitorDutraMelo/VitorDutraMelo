"""Builds the GitHub stats cards (light and dark) from live GitHub data.

Runs inside GitHub Actions with the workflow's GITHUB_TOKEN, so no third-party
stats service is involved. Writes:
  <out>/stats-{dark,light}.svg   contributions, streaks, repositories, stars
  <out>/langs-{dark,light}.svg   most used languages by bytes across public repos

Usage:  GITHUB_TOKEN=... python3 tools/stats.py <login> <out-dir>
"""

import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_assets import THEMES, SANS, MONO, esc, defs, background  # noqa: E402

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, after: $cursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}
"""

# Markup and templating languages are left out so the card reflects code.
EXCLUDE = {"HTML", "CSS", "SCSS", "EJS", "Handlebars", "Procfile", "Dockerfile", "Batchfile", "PowerShell", "Shell"}


def gql(token, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def collect(login, token):
    cursor, repos, user = None, [], None
    while True:
        user = gql(token, {"login": login, "cursor": cursor})
        page = user["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    cc = user["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    # streaks
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    current = 0
    today = dt.date.today().isoformat()
    seq = [d for d in days if d["date"] <= today]
    if seq and seq[-1]["contributionCount"] == 0:
        seq = seq[:-1]  # today may simply not have started yet
    for d in reversed(seq):
        if d["contributionCount"] > 0:
            current += 1
        else:
            break
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE:
                continue
            langs.setdefault(n, [0, e["node"]["color"] or "#888888"])
            langs[n][0] += e["size"]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "current": current,
        "longest": longest,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0]),
    }


def fmt(n):
    return f"{n:,}"


def stats_card(name, s):
    t = THEMES[name]
    W, H = 600, 260
    items = [
        ("CONTRIBUTIONS", fmt(s["contributions"]), "public · 12 months"),
        ("COMMITS", fmt(s["commits"]), "public · 12 months"),
        ("PULL REQUESTS", fmt(s["prs"]), "public · 12 months"),
        ("CURRENT STREAK", f'{s["current"]}d', "days in a row"),
        ("LONGEST STREAK", f'{s["longest"]}d', "last 12 months"),
        ("PUBLIC REPOS", fmt(s["repos"]), f'{fmt(s["stars"])} stars'),
    ]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="st">',
        f'<title id="st">GitHub activity: {fmt(s["contributions"])} public contributions in the last year, current streak {s["current"]} day{"" if s["current"] == 1 else "s"}.</title>',
        defs(t, W, H),
        background(t, W, H),
        f'<circle cx="34" cy="38" r="4" fill="{t["ok"]}"><animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<text x="46" y="42" font-family="{MONO}" font-size="11.5" letter-spacing="2.2" fill="{t["accent"]}">GITHUB ACTIVITY · LIVE</text>',
        f'<text x="{W-28}" y="42" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t["faint"]}">updated {dt.date.today().strftime("%d %b %Y")}</text>',
    ]
    cw, ch = 176, 84
    for i, (label, value, sub) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 28 + col * (cw + 8), 62 + row * (ch + 8)
        b = f"{0.15*i:.2f}s"
        out.append(f"""
<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b}" dur="0.6s" fill="freeze"/>
  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="{t['panel']}" stroke="{t['line']}"/>
  <text x="{x+14}" y="{y+24}" font-family="{MONO}" font-size="10" letter-spacing="1.4" fill="{t['faint']}">{label}</text>
  <text x="{x+14}" y="{y+56}" font-family="{SANS}" font-size="26" font-weight="700" fill="{t['ink']}">{esc(value)}</text>
  <text x="{x+14}" y="{y+74}" font-family="{MONO}" font-size="10.5" fill="{t['muted']}">{esc(sub)}</text>
</g>""")
    out.append("</svg>")
    return "\n".join(out)


def langs_card(name, s):
    t = THEMES[name]
    W, H = 600, 260
    top = s["langs"][:6]
    total = sum(v[0] for _, v in top) or 1
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="lt">',
        '<title id="lt">Most used languages across public repositories: ' + ", ".join(f"{n} {v[0]*100/total:.0f}%" for n, v in top) + "</title>",
        defs(t, W, H),
        background(t, W, H),
        f'<circle cx="34" cy="38" r="4" fill="{t["ok"]}"><animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<text x="46" y="42" font-family="{MONO}" font-size="11.5" letter-spacing="2.2" fill="{t["accent"]}">MOST USED LANGUAGES</text>',
        f'<text x="{W-28}" y="42" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t["faint"]}">by bytes · markup excluded</text>',
        f'<clipPath id="bar"><rect x="28" y="66" width="544" height="12" rx="6"/></clipPath>',
        f'<rect x="28" y="66" width="544" height="12" rx="6" fill="{t["panel"]}" stroke="{t["line"]}"/>',
        '<g clip-path="url(#bar)">',
    ]
    x = 28.0
    for i, (n, (size, color)) in enumerate(top):
        w = 544 * size / total
        out.append(f'<rect x="{x:.1f}" y="66" width="0" height="12" fill="{color}"><animate attributeName="width" from="0" to="{w:.1f}" begin="{0.12*i:.2f}s" dur="0.8s" fill="freeze"/></rect>')
        x += w
    out.append("</g>")
    for i, (n, (size, color)) in enumerate(top):
        col, row = i % 2, i // 2
        x, y = 28 + col * 280, 116 + row * 44
        pct = size * 100 / total
        out.append(f"""
<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.3+0.12*i:.2f}s" dur="0.5s" fill="freeze"/>
  <circle cx="{x+7}" cy="{y-5}" r="6" fill="{color}"/>
  <text x="{x+22}" y="{y}" font-family="{SANS}" font-size="16" font-weight="600" fill="{t['ink']}">{esc(n)}</text>
  <text x="{x+250}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t['muted']}">{pct:.1f}%</text>
</g>""")
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data = collect(login, os.environ["GITHUB_TOKEN"])
    print(json.dumps({k: v for k, v in data.items() if k != "langs"}), [n for n, _ in data["langs"][:6]])
    for n in THEMES:
        with open(f"{out}/stats-{n}.svg", "w") as f:
            f.write(stats_card(n, data) + "\n")
        with open(f"{out}/langs-{n}.svg", "w") as f:
            f.write(langs_card(n, data) + "\n")
