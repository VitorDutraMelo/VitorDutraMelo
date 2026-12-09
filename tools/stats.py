"""Builds the GitHub stats cards (light and dark) from live GitHub data.

Runs inside GitHub Actions with the workflow's GITHUB_TOKEN, so no third-party
stats service is involved. Writes:
  <out>/stats-{dark,light}.svg   contributions, streaks, repositories, stars
  <out>/langs-{dark,light}.svg   most used languages by bytes across public repos
  <out>/heatmap-{dark,light}.svg pixel contribution calendar for the last year

Usage:  GITHUB_TOKEN=... python3 tools/stats.py <login> <out-dir>
"""

import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import THEME, ptext, ptext_width, sprite  # noqa: E402
from make_assets import esc  # noqa: E402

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
        "days": days,
    }


def fmt(n):
    return f"{n:,}"


TILE = {
    "dark": dict(bg="#10142B", bg2="#1A2045", tile="#1E2552", edge="#323C7A", ink="#F4F1E8", sub="#9FB3D9", gold="#F2C14E"),
    "light": dict(bg="#FFF8EA", bg2="#FCEBCB", tile="#FFFFFF", edge="#E6CF9F", ink="#1B2340", sub="#5A6788", gold="#C9781A"),
}
K = "#1B1B2F"
ICON = {
    "commit": ([".KKKK.", "KWWWWK", "KWKKWK", "KWKKWK", "KWWWWK", ".KKKK."], "#5CC8FF"),
    "pr": (["KK..KK", "KWK.KW", "KK..KW", "K...KW", "K..KKK", "K..KWK"], "#8E5CF5"),
    "star": (["..KK..", "..KW..", "KKWWKK", ".KWWK.", ".KWWK.", "KK..KK"], "#FFD447"),
    "repo": (["KKKKK.", "KWWWKK", "KWKWWK", "KWWWWK", "KWKKWK", "KKKKKK"], "#5BE38B"),
    "trophy": (["KKKKKK", "KWWWWK", ".KWWK.", "..KK..", ".KKKK.", ".KKKK."], "#FF9F43"),
}
FLAME = [["..R...", ".RRR..", ".RYR.R", "RRYYRR", "RYYYYR", ".RYYR."],
         ["...R..", "..RRR.", "R.RYR.", "RRYYRR", "RYYYYR", ".RYYR."]]


def frame(t, W, H):
    return (f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}"/>'
            f'<rect x="6" y="6" width="{W-12}" height="{H-12}" rx="12" fill="none" stroke="{t["edge"]}" stroke-width="4" stroke-dasharray="8 4"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="10" height="10" fill="{t["gold"]}"/>' for x, y in ((10, 10), (W-20, 10), (10, H-20), (W-20, H-20))))


def stats_card(name, s):
    t = TILE[name]
    W, H = 600, 300
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="st">',
           f'<title id="st">GitHub activity: {fmt(s["contributions"])} public contributions in the last year, {fmt(s["commits"])} commits, {s["prs"]} pull requests, current streak {s["current"]} days, longest {s["longest"]} days, {s["repos"]} public repositories.</title>',
           frame(t, W, H),
           ptext("PLAYER STATS", 34, 32, 3, t["gold"]),
           ptext("PUBLIC · 12 MONTHS", W - 34 - ptext_width("PUBLIC · 12 MONTHS", 2), 36, 2, t["sub"])]
    # big streak tile with animated flame
    out.append(f'<rect x="34" y="70" width="176" height="196" fill="{t["tile"]}" stroke="{t["edge"]}" stroke-width="3"/>')
    for i, g in enumerate(FLAME):
        vis = "1;0" if i == 0 else "0;1"
        out.append(f'<g opacity="{1-i}">{sprite(g, {"R": "#FF5C3B", "Y": "#FFD447"}, 86, 86, 12)}'
                   f'<animate attributeName="opacity" values="{vis}" dur="0.5s" calcMode="discrete" repeatCount="indefinite"/></g>')
    val = f'{s["current"]}'
    out.append(ptext(val, 122 - ptext_width(val, 6) / 2, 168, 6, t["ink"]))
    out.append(ptext("DAY STREAK", 122 - ptext_width("DAY STREAK", 2) / 2, 224, 2, t["sub"]))
    out.append(ptext(f"BEST {s['longest']}", 122 - ptext_width(f"BEST {s['longest']}", 2) / 2, 244, 2, t["gold"]))
    tiles = [("commit", fmt(s["commits"]), "COMMITS"), ("pr", fmt(s["prs"]), "PULL REQS"),
             ("trophy", fmt(s["contributions"]), "CONTRIBS"), ("repo", fmt(s["repos"]), "REPOS")]
    for i, (ic, v, lab) in enumerate(tiles):
        x, y = 226 + (i % 2) * 178, 70 + (i // 2) * 102
        grid, col = ICON[ic]
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.2*i:.1f}s" dur="0.4s" fill="freeze"/>'
                   f'<rect x="{x}" y="{y}" width="166" height="92" fill="{t["tile"]}" stroke="{t["edge"]}" stroke-width="3"/>'
                   f'<g>{sprite(grid, {"K": K, "W": col}, x + 14, y + 16, 5)}<animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="1.6s" begin="{0.3*i:.1f}s" repeatCount="indefinite"/></g>'
                   + ptext(v, x + 58, y + 18, 4 if len(v) < 6 else 3, t["ink"])
                   + ptext(lab, x + 14, y + 64, 2, t["sub"]) + "</g>")
    out.append("</svg>")
    return "\n".join(out)


def langs_card(name, s):
    t = TILE[name]
    W, H = 600, 300
    top = s["langs"][:6]
    total = sum(v[0] for _, v in top) or 1
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="lt">',
           '<title id="lt">Most used languages across public repositories: ' + ", ".join(f"{esc(n)} {v[0]*100/total:.0f}%" for n, v in top) + "</title>",
           frame(t, W, H),
           ptext("INVENTORY · LANGUAGES", 34, 32, 3, t["gold"])]
    seg, cells = 14, 24
    for i, (n, (size, color)) in enumerate(top):
        y = 74 + i * 36
        pct = size * 100 / total
        lab = n.upper()[:12]
        out.append(f'<rect x="34" y="{y}" width="14" height="14" fill="{color}" stroke="{K}" stroke-width="2"/>')
        out.append(ptext(lab, 58, y, 2, t["ink"]))
        filled = max(1, round(cells * pct / 100)) if pct > 0 else 0
        filled = min(filled, cells)
        bx = 216
        for c in range(cells):
            on = c < filled
            out.append(f'<rect x="{bx + c*(seg+1)}" y="{y-2}" width="{seg}" height="18" fill="{color if on else t["bg2"]}"'
                       + (f' opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.15*i + 0.03*c:.2f}s" dur="0.1s" fill="freeze"/></rect>' if on else "/>"))
        ps = f"{pct:.0f}%"
        out.append(ptext(ps, W - 34 - ptext_width(ps, 2), y, 2, t["sub"]))
    out.append("</svg>")
    return "\n".join(out)


def heatmap(name, s):
    t = TILE[name]
    days = s["days"]
    W, H = 1280, 250
    pal = (["#1E2552", "#0F4C5C", "#1597BB", "#4FE3FF", "#F2C14E"] if name == "dark"
           else ["#F1E4C6", "#BDE7F1", "#5CC1DE", "#1597BB", "#C9781A"])
    mx = max([d["contributionCount"] for d in days] + [1])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ht">',
           f'<title id="ht">Contribution calendar for the last year: {fmt(s["contributions"])} public contributions.</title>',
           frame(t, W, H),
           ptext("QUEST LOG · 365 DAYS", 34, 30, 3, t["gold"]),
           ptext(f'{fmt(s["contributions"])} PUBLIC CONTRIBUTIONS', W - 34 - ptext_width(f'{fmt(s["contributions"])} PUBLIC CONTRIBUTIONS', 2), 34, 2, t["sub"])]
    if days:
        first = dt.date.fromisoformat(days[0]["date"])
        off = (first.weekday() + 1) % 7  # Sunday-first rows, like GitHub
        c = 20
        x0, y0 = 40, 66
        cols = (len(days) + off + 6) // 7
        c = (W - 80) // cols
        for i, d in enumerate(days):
            k = i + off
            col, row = k // 7, k % 7
            n = d["contributionCount"]
            lvl = 0 if n == 0 else min(4, 1 + int(3 * n / mx + 0.5)) if n < mx else 4
            x, y = x0 + col * c, y0 + row * c
            out.append(f'<rect x="{x}" y="{y}" width="{c-3}" height="{c-3}" fill="{pal[lvl]}"/>')
        # scanning cursor
        out.append(f'<rect x="{x0-4}" y="{y0-4}" width="{c+5}" height="{7*c+5}" fill="none" stroke="{t["gold"]}" stroke-width="3">'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;{(cols-1)*c} 0" dur="12s" repeatCount="indefinite"/></rect>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data = collect(login, os.environ["GITHUB_TOKEN"])
    print(json.dumps({k: v for k, v in data.items() if k not in ("langs", "days")}), [n for n, _ in data["langs"][:6]])
    for n in TILE:
        for kind, fn in (("stats", stats_card), ("langs", langs_card)):
            with open(f"{out}/{kind}-{n}.svg", "w") as f:
                f.write(fn(n, data) + "\n")
